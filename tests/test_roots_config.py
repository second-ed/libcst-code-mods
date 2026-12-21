from pathlib import Path

from libcst_code_mods.roots_config import RootsConfig, find_import_root
from libcst_code_mods.visitors.dependency_visitor import module_to_path


def test_find_import_root_for_file_inside_package(tmp_path: Path) -> None:
    package = tmp_path / "package"
    source = package / "module.py"
    package.mkdir()
    source.write_text("")
    (package / "__init__.py").write_text("")

    assert find_import_root(source) == tmp_path
    assert RootsConfig.new(source).source_root == tmp_path


def test_module_to_path_resolves_modules_and_package_initializers(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text("")
    package = tmp_path / "package"
    package.mkdir()
    (package / "__init__.py").write_text("")

    assert module_to_path("module", tmp_path) == (tmp_path / "module.py").resolve()
    assert module_to_path("package", tmp_path) == (package / "__init__.py").resolve()
    assert module_to_path("missing", tmp_path) is None
