from __future__ import annotations

from pathlib import Path
from typing import Self

import attrs


@attrs.frozen
class RootsConfig:
    root: Path
    source_root: Path

    @classmethod
    def new(cls, root: Path) -> Self:
        root = root.resolve()
        return cls(root=root, source_root=find_import_root(root))


def find_import_root(path: Path) -> Path:
    package_dir = path.parent if path.is_file() else path

    while (package_dir / "__init__.py").is_file():
        package_dir = package_dir.parent

    return package_dir
