from __future__ import annotations

from collections.abc import Collection
from pathlib import Path
from typing import ClassVar, Self

import attrs
import libcst as cst

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.core.cst_context import CstContext
from libcst_code_mods.core.diagnostics import Diagnostic, relative_path
from libcst_code_mods.core.refactoring_rule import RefactoringRule


class BaseMetadataVisitor(cst.BatchableCSTVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = (cst.metadata.PositionProvider,)


@attrs.define
class BaseCstVisitor(BaseMetadataVisitor):
    path: str
    adapter: DuckDbAdapter
    context: CstContext

    def add_diagnostic(self, node: cst.CSTNode, rule: str, instead: str | None = None) -> None:
        code_range: cst.metadata.CodeRange = self.get_metadata(cst.metadata.PositionProvider, node)
        code = cst.Module([]).code_for_node(node).strip()
        self.context.paths.add(self.path)
        self.context.diagnostics.add(
            Diagnostic(
                rule=rule,
                path=relative_path(Path(self.path), self.context.root),
                code_range=code_range,
                code=code,
                instead=instead,
            )
        )
        self.adapter.insert_diagnostic(
            rule,
            self.path,
            code_range.start.line,
            code_range.start.column,
            code_range.end.line,
            code_range.end.column,
            code,
            instead,
        )

    @classmethod
    def from_context(cls, path: str, context: CstContext, adapter: DuckDbAdapter) -> Self:
        filtered = {field.name: context.data[field.name] for field in attrs.fields(cls) if field.name in context.data}

        return cls(path=path, adapter=adapter, context=context, **filtered)

    @classmethod
    def finalize_context(cls, _rule: RefactoringRule, _context: CstContext) -> list:
        return []
