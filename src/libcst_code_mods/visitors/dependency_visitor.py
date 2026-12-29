from pathlib import Path

import attrs
import libcst as cst
from libcst.helpers import get_full_name_for_node

from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor
from libcst_code_mods.roots_config import RootsConfig


@attrs.define
class DependencyVisitor(BaseCstVisitor):
    roots_config: RootsConfig

    def visit_Import(self, node: cst.Import) -> None:  # noqa: N802
        for alias in node.names:
            if (
                from_node := module_to_path(get_full_name_for_node(alias.name), self.roots_config.source_root)
            ) is not None:
                self.adapter.insert_dependency(Path(self.path), from_node)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:  # noqa: N802
        if (
            from_node := module_to_path(get_full_name_for_node(node.module), self.roots_config.source_root)
        ) is not None:
            self.adapter.insert_dependency(Path(self.path), from_node)


def module_to_path(module: str | None, root: Path) -> Path | None:
    if module is None:
        return None
    module_path = root.joinpath(*module.split("."))
    candidates = (module_path / "__init__.py", module_path.with_suffix(".py"))
    return next((candidate.resolve() for candidate in candidates if candidate.is_file()), None)
