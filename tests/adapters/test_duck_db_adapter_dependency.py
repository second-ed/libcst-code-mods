from pathlib import Path

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter


def test_dependency_rows_use_importer_and_imported(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    importer = tmp_path / "importer.py"
    imported = tmp_path / "imported.py"

    adapter.insert_dependency(importer, imported)

    rows = adapter.query("SELECT importer, imported FROM dependency").to_dicts()

    assert rows == [{"importer": str(importer), "imported": str(imported)}]


def test_delete_dependencies_removes_only_selected_importers(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    first = tmp_path / "first.py"
    second = tmp_path / "second.py"
    imported = tmp_path / "imported.py"
    adapter.insert_dependency(first, imported)
    adapter.insert_dependency(second, imported)

    adapter.delete_dependencies([first])

    rows = adapter.query("SELECT importer FROM dependency").to_dicts()

    assert rows == [{"importer": str(second)}]


def test_get_reverse_dependents_includes_transitive_importers(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    first = tmp_path / "first.py"
    second = tmp_path / "second.py"
    third = tmp_path / "third.py"
    adapter.insert_dependency(first, second)
    adapter.insert_dependency(second, third)

    assert set(adapter.get_reverse_dependents([third])) == {first, second}
