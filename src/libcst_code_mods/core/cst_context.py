from __future__ import annotations

from pathlib import Path
from typing import Any

import attrs


@attrs.frozen
class CstContext:
    root: Path
    paths: set[str] = attrs.field(factory=set)
    data: dict[str, Any] = attrs.field(factory=dict)
