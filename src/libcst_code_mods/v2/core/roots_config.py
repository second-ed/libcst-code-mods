from __future__ import annotations

from pathlib import Path

import attrs


@attrs.frozen
class RootsConfig:
    root: Path
    source_root: Path
