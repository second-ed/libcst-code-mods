import json
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path
from typing import Self

import attrs
import duckdb
import polars as pl

from libcst_code_mods.adapters.queries import SqlQuery, SqlType

CACHE_VERSION = 1
MAX_PENDING_WRITES = 100


@attrs.frozen
class DuckDbAdapter:
    conn: duckdb.DuckDBPyConnection
    _pending: dict[SqlQuery, list[dict[str, object]]] = attrs.field(factory=dict, init=False)

    @classmethod
    def new(cls, db_name: str = ":memory:") -> Self:
        return cls(duckdb.connect(db_name)).create_types().create_tables()

    def query(self, query: str, parameters: object | None = None) -> pl.DataFrame:
        self.flush()
        return self.conn.sql(query, params=parameters).pl()

    def create_tables(self) -> Self:
        for name, member in SqlQuery._member_map_.items():
            if name.startswith("CREATE_TABLE_"):
                self.conn.execute(member.value)
        return self

    def create_types(self) -> Self:
        for sql in SqlType._value2member_map_:
            self.conn.execute(sql)
        return self

    def insert_config_cache(self, config_hash: str) -> Self:
        config = {
            "libcst_version": version("libcst"),
            "cache_version": CACHE_VERSION,
            "refactoring-rules-config": config_hash,
        }
        for key, value in config.items():
            self._queue(SqlQuery.INSERT_CONFIG_CACHE, {"key": key, "value": str(value)})
        return self

    def insert_diagnostic(  # noqa: PLR0913
        self,
        rule: str,
        path: Path | str,
        start_line: int,
        start_col: int,
        end_line: int,
        end_col: int,
        code: str,
        instead: str | None = None,
    ) -> Self:
        self._queue(
            SqlQuery.INSERT_DIAGNOSTIC,
            {
                "rule": rule,
                "path": str(path),
                "start_line": start_line,
                "start_col": start_col,
                "end_line": end_line,
                "end_col": end_col,
                "code": code,
                "instead": instead,
            },
        )
        return self

    def get_diagnostics(self, paths: Sequence[str], rules: Sequence[str], root: Path | str) -> list[dict[str, object]]:
        self.flush()
        return self.query(SqlQuery.GET_DIAGNOSTIC, {"paths": paths, "rules": rules, "root": str(root)}).to_dicts()

    def delete_diagnostics(self, paths: Sequence[str], rules: Sequence[str]) -> Self:
        self.flush()
        self.conn.execute(SqlQuery.DELETE_DIAGNOSTIC, {"paths": paths, "rules": rules})
        return self

    def insert_dependency(self, to_node: Path, from_node: Path, dependency_type: str = "import") -> Self:
        self._queue(
            SqlQuery.INSERT_DEPENDENCY,
            {"to_node": str(to_node), "from_node": str(from_node), "dependency_type": dependency_type},
        )
        return self

    def delete_dependencies(self, importers: Sequence[Path | str]) -> Self:
        self.flush()
        self.conn.execute(SqlQuery.DELETE_DEPENDENCY, {"importers": [str(path) for path in importers]})
        return self

    def get_reverse_dependents(self, from_node: Sequence[Path | str]) -> tuple[Path, ...]:
        self.flush()
        rows = self.conn.execute(
            SqlQuery.GET_REVERSE_DEPENDENTS, {"from_node": [str(path) for path in from_node]}
        ).fetchall()
        return tuple(Path(row[0]) for row in rows)

    def insert_repo_file(self, path: Path, content_hash: str) -> Self:
        self._queue(SqlQuery.INSERT_REPO_FILE, {"path": str(path), "content_hash": content_hash})
        return self

    def delete_context(self, paths: Sequence[Path | str], rules: Sequence[str]) -> Self:
        self.flush()
        self.conn.execute(SqlQuery.DELETE_CONTEXT, {"paths": [str(path) for path in paths], "rules": rules})
        return self

    def get_context(self, paths: Sequence[Path | str], rules: Sequence[str]) -> list[dict[str, object]]:
        self.flush()
        contexts = self.query(SqlQuery.GET_CONTEXT, {"paths": [str(path) for path in paths], "rules": rules}).to_dicts()
        for context in contexts:
            if isinstance(context["context"], str):
                context["context"] = json.loads(context["context"])
        return contexts

    def insert_context(self, path: Path | str, rule: str, context: object) -> Self:
        self._queue(SqlQuery.INSERT_CONTEXT, {"path": str(path), "rule": rule, "context": json.dumps(context)})
        return self

    def get_changed_files(self, paths: Sequence[Path], hashes: Sequence[str], config_hash: str) -> tuple[Path, ...]:
        self.flush()
        rows = self.conn.execute(
            SqlQuery.GET_CHANGED_FILES,
            {"paths": [str(path) for path in paths], "content_hashes": hashes, "config_hash": config_hash},
        ).fetchall()
        return tuple(Path(row[0]) for row in rows)

    def _queue(self, query: SqlQuery, row: dict[str, object]) -> None:
        self._pending.setdefault(query, []).append(row)

        if len(self._pending[query]) >= MAX_PENDING_WRITES:
            self.flush()

    def flush(self) -> Self:
        if not self._pending:
            return self

        try:
            self.conn.execute("BEGIN TRANSACTION")
            for query, rows in self._pending.items():
                self.conn.executemany(query, rows)
            self.conn.execute("COMMIT")
        except Exception:
            self.conn.execute("ROLLBACK")
            raise
        else:
            self._pending.clear()

        return self
