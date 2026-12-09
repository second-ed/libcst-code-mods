from libcst_code_mods.constants import REPO_ROOT

adapters_root = REPO_ROOT / "src/libcst_code_mods/adapters"
files = sorted((adapters_root / "sql").rglob("**/*.sql"))

enum_lines = [
    """from enum import StrEnum, unique
from pathlib import Path

CURRENT_DIR = Path(__file__).parent


@unique
class SqlQuery(StrEnum):"""
]

for f in files:
    rel_path = f.relative_to(adapters_root)
    p = repr(str(rel_path))
    value = f"(CURRENT_DIR / {p}).read_text()"

    _, table, action = rel_path.parts
    key = action.removesuffix(".sql").upper() + "_" + table.upper()
    enum_lines.append(f"    {key} = {value}")


(adapters_root / "queries.py").write_text("\n".join(enum_lines))
