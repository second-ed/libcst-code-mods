from pathlib import Path

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.engine import multi_file_refactor


def test_engine_records_and_replaces_imports(tmp_path: Path) -> None:
    imported = tmp_path / "imported.py"
    importer = tmp_path / "importer.py"
    imported.write_text("value = 1\n")
    importer.write_text("from imported import value\n")
    adapter = DuckDbAdapter.new()

    multi_file_refactor(tmp_path, [importer], [], fix=False, adapter=adapter)

    assert adapter.query("SELECT importer, imported FROM dependency").to_dicts() == [
        {"importer": str(importer), "imported": str(imported)}
    ]

    importer.write_text("value = 1\n")
    multi_file_refactor(tmp_path, [importer], [], fix=False, adapter=adapter)

    assert adapter.query("SELECT * FROM dependency").to_dicts() == []
