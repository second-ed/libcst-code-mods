from pathlib import Path

import attrs
import libcst as cst
from libcst.helpers import get_full_name_for_node

from libcst_code_mods.v2.core.base_cst_visitor import BaseCstVisitor


@attrs.define
class DependencyVisitor(BaseCstVisitor):
    def visit_Import(self, node: cst.Import) -> None:  # noqa: N802
        for alias in node.names:
            if (
                source_path := module_to_path(get_full_name_for_node(alias.name), self.roots_config.source_root)
            ) is not None:
                self.adapter.insert_dependency(source_path, self.path)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:  # noqa: N802
        module = get_full_name_for_node(node.module)

        if (source_path := module_to_path(module, self.roots_config.source_root)) is not None:
            self.adapter.insert_dependency(source_path, self.path)


def module_to_path(module: str | None, root: Path) -> Path | None:
    if module is None:
        return None

    parts = module.split(".")

    if (init_file := root.joinpath(*parts) / "__init__.py").is_file():
        return init_file

    module_file = root.joinpath(*parts).with_suffix(".py")

    if module_file.is_file():
        return module_file

    return None
