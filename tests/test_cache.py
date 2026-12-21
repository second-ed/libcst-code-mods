from pathlib import Path

from libcst_code_mods.cache import RefactoringCache
from libcst_code_mods.config import RefactoringConfig


def _config(option: int = 1) -> RefactoringConfig:
    return RefactoringConfig(rules={"rule": {"option": option}}, custom_rules={}, fix=True)


def test_cache_reuses_unchanged_files_and_invalidates_configuration(tmp_path: Path) -> None:
    source = tmp_path / "source.py"
    source.write_text("value = 1\n")
    cache_path = tmp_path / "cache" / "cache"

    first = RefactoringCache.new(_config(), [source], cache_path)
    assert first.paths_to_process == (source.resolve(),)
    first.update()

    unchanged = RefactoringCache.new(_config(), [source], cache_path)
    assert unchanged.paths_to_process == ()

    changed_config = RefactoringCache.new(_config(option=2), [source], cache_path)
    assert changed_config.paths_to_process == (source.resolve(),)


def test_cache_supports_an_in_memory_database(tmp_path: Path) -> None:
    source = tmp_path / "source.py"
    source.write_text("value = 1\n")

    cache = RefactoringCache.new(_config(), [source], ":memory:")

    assert cache.cache_path == ":memory:"
    assert cache.paths_to_process == (source.resolve(),)


def test_cache_invalidates_reverse_dependents(tmp_path: Path) -> None:
    imported = tmp_path / "imported.py"
    importer = tmp_path / "importer.py"
    imported.write_text("value = 1\n")
    importer.write_text("from imported import value\n")
    cache_path = tmp_path / "cache" / "cache"

    first = RefactoringCache.new(_config(), [imported, importer], cache_path)
    first.adapter.insert_dependency(importer.resolve(), imported.resolve())
    first.update()

    imported.write_text("value = 2\n")
    changed = RefactoringCache.new(_config(), [imported, importer], cache_path)

    assert set(changed.paths_to_process) == {imported.resolve(), importer.resolve()}
