from __future__ import annotations

from collections.abc import Collection
from pathlib import Path
from typing import Any, ClassVar, Self

import attrs
import libcst as cst

from libcst_code_mods.v2.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.v2.config.roots_config import RootsConfig


class BaseMetadataVisitor(cst.BatchableCSTVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = ()


@attrs.define
class BaseCstVisitor(BaseMetadataVisitor):
    adapter: DuckDbAdapter
    roots_config: RootsConfig
    path: Path
    context: dict

    @classmethod
    def new(cls, adapter: DuckDbAdapter, roots_config: RootsConfig, **kwargs: Any) -> Self:  # noqa: ANN401
        return cls(adapter=adapter, roots_config=roots_config, path=roots_config.root, context={}, **kwargs)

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

    def set_file(self, path: Path) -> None:
        self.path = path
        self.context.clear()

    def finish_file(self, rule_name: str) -> None:
        if self.context:
            self.adapter.insert_context(self.path, rule_name, self.context)
