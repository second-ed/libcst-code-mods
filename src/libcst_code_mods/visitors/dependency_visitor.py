from pathlib import Path

import attrs
import libcst as cst
from libcst.helpers import get_full_name_for_node

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.roots_config import RootsConfig


@attrs.define
class DependencyVisitor(cst.CSTVisitor):
    adapter: DuckDbAdapter
    roots_config: RootsConfig
    importer: Path = attrs.field(default=Path("."))

    def set_file(self, path: Path) -> None:
        self.importer = path

    def visit_Import(self, node: cst.Import) -> None:  # noqa: N802
        for alias in node.names:
            if (
                imported := module_to_path(get_full_name_for_node(alias.name), self.roots_config.source_root)
            ) is not None:
                self.adapter.insert_dependency(self.importer, imported)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:  # noqa: N802
        if (imported := module_to_path(get_full_name_for_node(node.module), self.roots_config.source_root)) is not None:
            self.adapter.insert_dependency(self.importer, imported)


def module_to_path(module: str | None, root: Path) -> Path | None:
    if module is None:
        return None
    module_path = root.joinpath(*module.split("."))
    candidates = (module_path / "__init__.py", module_path.with_suffix(".py"))
    return next((candidate.resolve() for candidate in candidates if candidate.is_file()), None)
