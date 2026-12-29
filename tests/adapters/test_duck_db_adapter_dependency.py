from pathlib import Path

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter


def test_dependency_rows_use_importer_and_imported(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    to_node = tmp_path / "to_node.py"
    from_node = tmp_path / "from_node.py"

    adapter.insert_dependency(to_node, from_node)

    rows = adapter.query("SELECT to_node, from_node FROM dependency").to_dicts()

    assert rows == [{"to_node": str(to_node), "from_node": str(from_node)}]


def test_delete_dependencies_removes_only_selected_importers(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    first = tmp_path / "first.py"
    second = tmp_path / "second.py"
    from_node = tmp_path / "from_node.py"
    adapter.insert_dependency(first, from_node)
    adapter.insert_dependency(second, from_node)

    adapter.delete_dependencies([first])

    rows = adapter.query("SELECT to_node FROM dependency").to_dicts()

    assert rows == [{"to_node": str(second)}]


def test_get_reverse_dependents_includes_transitive_importers(adapter: DuckDbAdapter, tmp_path: Path) -> None:
    first = tmp_path / "first.py"
    second = tmp_path / "second.py"
    third = tmp_path / "third.py"
    adapter.insert_dependency(first, second)
    adapter.insert_dependency(second, third)

    assert set(adapter.get_reverse_dependents([third])) == {first, second}
