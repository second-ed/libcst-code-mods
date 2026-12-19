import json
from hashlib import sha256
from pathlib import Path
from typing import Self

import attrs

from libcst_code_mods.v2.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.v2.config.refactoring_config import RefactoringConfig


@attrs.define
class RefactoringCache:
    cache_path: Path
    adapter: DuckDbAdapter
    config_sha256: str
    changed_paths: tuple[Path, ...]
    repo_paths: list[Path]

    @classmethod
    def new(cls, config: RefactoringConfig, paths: list[Path], cache_path: Path | None = None) -> Self:
        cache_path = create_cache_dir_if_not_exists(cache_path)
        adapter = DuckDbAdapter.new(str(cache_path))
        paths = [p.resolve() for p in paths]

        config_sha256 = _json_sha256(config.to_dict())
        changed_paths = adapter.get_changed_files(paths, [_path_sha256(path) for path in paths], config_sha256)

        return cls(
            cache_path=cache_path,
            adapter=adapter,
            config_sha256=config_sha256,
            changed_paths=changed_paths,
            repo_paths=paths.copy(),
        )

    def update(self) -> None:
        self.adapter.insert_config_cache(self.config_sha256)

        for path in self.repo_paths:
            self.adapter.insert_repo_file(path, _path_sha256(path))


def _path_sha256(path: Path) -> str:
    return _sha256(path.read_bytes())


def _sha256(text: bytes) -> str:
    return sha256(text).hexdigest()


def _json_sha256(value: dict) -> str:
    encoded_value = json.dumps(value, sort_keys=True).encode("utf-8")
    return _sha256(encoded_value)


def create_cache_dir_if_not_exists(cache_path: Path | None) -> Path:
    if cache_path in (":memory:", Path(":memory:")):
        return cache_path

    if cache_path is None:
        cache_path = Path.cwd() / ".libcst_code_mods_cache" / "cache"

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    (cache_path.parent / ".gitignore").write_text("# Automatically created by libcst_code_mods.\n*\n")
    return cache_path
