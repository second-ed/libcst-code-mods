from pathlib import Path

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter


def test_context_supports_insert_read_and_delete(tmp_path: Path) -> None:
    adapter = DuckDbAdapter.new()
    path = tmp_path / "module.py"

    adapter.insert_context(path, "example_rule", {"names": ["first"]})
    assert adapter.get_context([path], ["example_rule"])[0]["context"] == {"names": ["first"]}

    adapter.delete_context([path], ["example_rule"])
    assert adapter.get_context([path], ["example_rule"]) == []
