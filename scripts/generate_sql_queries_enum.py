from pathlib import Path

from libcst_code_mods.constants import REPO_ROOT

adapters_root = REPO_ROOT / "src/libcst_code_mods/v2/adapters"
files = sorted((adapters_root / "sql").rglob("**/*.sql"))


def add_enum_entry(adapters_root: Path, file: Path, append_lst: list) -> None:
    rel_path = file.relative_to(adapters_root)
    p = repr(str(rel_path))
    value = f"(CURRENT_DIR / {p}).read_text()"

    _, table, action = rel_path.parts
    key = action.removesuffix(".sql").upper() + "_" + table.upper()

    comment = f"\n    # {table}"
    if comment not in append_lst:
        append_lst.append(comment)

    key = key.replace("_OR_REPLACE", "").strip("_").replace("__", "_").removesuffix("_DB_TYPES").removesuffix("_MISC")

    append_lst.append(f"    {key} = {value}")


imports = """from enum import StrEnum, unique
from pathlib import Path

CURRENT_DIR = Path(__file__).parent
"""


query_enum = [
    """@unique
class SqlQuery(StrEnum):"""
]


types_enum = [
    """@unique
class SqlType(StrEnum):"""
]


for f in files:
    if "_db_types" in str(f):
        add_enum_entry(adapters_root, f, types_enum)
        continue

    add_enum_entry(adapters_root, f, query_enum)


(adapters_root / "queries.py").write_text("\n\n".join([imports, "\n".join(query_enum), "\n".join(types_enum)]))
