import datetime as dt
import pickle
from importlib.metadata import version
from pathlib import Path
from typing import Self

import attrs
import duckdb
import libcst as cst
import polars as pl

from libcst_code_mods.adapters.queries import SqlQuery

CACHE_VERSION = 1


@attrs.frozen
class DuckDbAdapter:
    conn: duckdb.DuckDBPyConnection

    @classmethod
    def new(cls, db_name: str = ":memory:") -> Self:
        return cls(duckdb.connect(db_name))

    def query(self, query: str, parameters: object | None = None) -> pl.DataFrame:
        return self.conn.sql(query, params=parameters).pl()

    def list_tables(self) -> pl.DataFrame:
        return self.query("SHOW TABLES;")

    def create_tables(self) -> None:
        self.conn.execute(SqlQuery.CREATE_TABLE_CONFIG_CACHE)
        self.insert_config_cache()
        self.conn.execute(SqlQuery.CREATE_TABLE_DEPENDENCY)
        self.conn.execute(SqlQuery.CREATE_TABLE_REPO_FILE)

    def delete_config_cache(self, key: str) -> None:
        self.conn.execute(SqlQuery.DELETE_CONFIG_CACHE, {"key": key})

    def get_config_cache(self, key: str) -> pl.DataFrame:
        return self.query(SqlQuery.GET_CONFIG_CACHE, {"key": key})

    def insert_config_cache(self) -> None:
        config = {"libcst_version": version("libcst"), "cache_version": CACHE_VERSION}
        self.conn.executemany(
            SqlQuery.INSERT_OR_REPLACE_CONFIG_CACHE, [{"key": k, "value": v} for k, v in config.items()]
        )

    def delete_dependency(self, source_path: Path, target_path: Path, dependency_type: str = "import") -> None:
        self.conn.execute(
            SqlQuery.DELETE_DEPENDENCY,
            {"source_path": str(source_path), "target_path": str(target_path), "dependency_type": dependency_type},
        )

    def get_dependency(self, source_path: Path) -> pl.DataFrame:
        return self.query(SqlQuery.GET_DEPENDENCY, {"source_path": str(source_path)})

    def insert_dependency(self, source_path: Path, target_path: Path, dependency_type: str = "import") -> None:
        self.conn.execute(
            SqlQuery.INSERT_OR_REPLACE_DEPENDENCY,
            {"source_path": str(source_path), "target_path": str(target_path), "dependency_type": dependency_type},
        )

    def delete_repo_file(self, path: Path) -> None:
        self.conn.execute(SqlQuery.DELETE_REPO_FILE, {"path": str(path)})

    def get_repo_file(self, path: Path) -> pl.DataFrame:
        return self.query(SqlQuery.GET_REPO_FILE, {"path": str(path)})

    def insert_repo_file(
        self, path: Path, content_hash: str, tree: cst.MetadataWrapper, last_modified: dt.datetime | None
    ) -> None:
        self.conn.execute(
            SqlQuery.INSERT_OR_REPLACE_REPO_FILE,
            {
                "path": str(path),
                "content_hash": content_hash,
                "tree": pickle.dumps(tree),
                "last_modified": last_modified,
            },
        )
