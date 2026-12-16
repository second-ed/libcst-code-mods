from __future__ import annotations

from collections.abc import Collection
from pathlib import Path
from typing import ClassVar, Self

import attrs
import libcst as cst

from libcst_code_mods.v2.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.v2.config.roots_config import RootsConfig


class BaseMetadataVisitor(cst.BatchableCSTVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = (cst.metadata.PositionProvider,)


@attrs.define
class BaseCstVisitor(BaseMetadataVisitor):
    adapter: DuckDbAdapter
    roots_config: RootsConfig
    path: Path

    @classmethod
    def new(cls, adapter: DuckDbAdapter, roots_config: RootsConfig) -> Self:
        return cls(adapter=adapter, roots_config=roots_config, path=roots_config.root)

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
