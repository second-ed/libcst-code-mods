from pathlib import Path

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.engine import multi_file_refactor


def test_engine_records_and_replaces_imports(tmp_path: Path) -> None:
    from_node = tmp_path / "from_node.py"
    to_node = tmp_path / "to_node.py"
    from_node.write_text("value = 1\n")
    to_node.write_text("from from_node import value\n")
    adapter = DuckDbAdapter.new()

    multi_file_refactor(tmp_path, [to_node], [], fix=False, adapter=adapter)

    assert adapter.query("SELECT to_node, from_node FROM dependency").to_dicts() == [
        {"to_node": str(to_node), "from_node": str(from_node)}
    ]

    to_node.write_text("value = 1\n")
    multi_file_refactor(tmp_path, [to_node], [], fix=False, adapter=adapter)

    assert adapter.query("SELECT * FROM dependency").to_dicts() == []
