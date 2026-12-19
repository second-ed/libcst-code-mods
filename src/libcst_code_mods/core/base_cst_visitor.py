from __future__ import annotations

from collections.abc import Collection
from pathlib import Path
from typing import Any, ClassVar, Self

import attrs
import libcst as cst

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.core.refactoring_rule import RefactoringRule


class BaseMetadataVisitor(cst.BatchableCSTVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = (cst.metadata.PositionProvider,)


@attrs.define
class BaseCstVisitor(BaseMetadataVisitor):
    path: str
    adapter: DuckDbAdapter
    context: dict[str, Any]
    root: Path = attrs.field(default=Path("."), init=False)
    rule_name: str = attrs.field(default="", init=False)

    @classmethod
    def new(cls, adapter: DuckDbAdapter, **kwargs: Any) -> Self:  # noqa: ANN401
        field_names = {field.name for field in attrs.fields(cls)}
        filtered = {name: value for name, value in kwargs.items() if name in field_names}
        return cls(path="", adapter=adapter, context={}, **filtered)

    def set_file(self, path: Path, root: Path, rule_name: str) -> None:
        self.path = str(path)
        self.root = root
        self.rule_name = rule_name
        self.context.clear()

    def finish_file(self, rule_name: str) -> None:
        if self.context:
            self.adapter.insert_context(self.path, rule_name, dict(self.context))

    def insert_context(self) -> None:
        self.adapter.insert_context(self.path, self.rule_name, dict(self.context))

    def add_diagnostic(self, node: cst.CSTNode, rule: str, instead: str | None = None) -> None:
        code_range: cst.metadata.CodeRange = self.get_metadata(cst.metadata.PositionProvider, node)
        self.adapter.insert_diagnostic(
            rule,
            self.path,
            code_range.start.line,
            code_range.start.column,
            code_range.end.line,
            code_range.end.column,
            cst.Module([]).code_for_node(node).strip(),
            instead,
        )

    @classmethod
    def finalize_context(cls, _rule: RefactoringRule, _context: dict[str, Any]) -> list:
        return []
