from enum import StrEnum, unique
from pathlib import Path

CURRENT_DIR = Path(__file__).parent


@unique
class SqlQuery(StrEnum):
    CREATE_TABLE_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/create_table.sql").read_text()
    INSERT_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/insert_or_replace.sql").read_text()
    CREATE_TABLE_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/create_table.sql").read_text()
    DELETE_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/delete.sql").read_text()
    GET_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/get.sql").read_text()
    INSERT_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/insert_or_replace.sql").read_text()
    CREATE_TABLE_REPO_FILE = (CURRENT_DIR / "sql/repo_file/create_table.sql").read_text()
    INSERT_REPO_FILE = (CURRENT_DIR / "sql/repo_file/insert_or_replace.sql").read_text()
    GET_CHANGED_FILES = (CURRENT_DIR / "sql/misc/get_changed_files.sql").read_text()
    CREATE_TABLE_CONTEXT = (CURRENT_DIR / "sql/context/create_table.sql").read_text()
    DELETE_CONTEXT = (CURRENT_DIR / "sql/context/delete.sql").read_text()
    GET_CONTEXT = (CURRENT_DIR / "sql/context/get.sql").read_text()
    INSERT_CONTEXT = (CURRENT_DIR / "sql/context/insert_or_replace.sql").read_text()
    CREATE_TABLE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/create_table.sql").read_text()
    DELETE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/delete.sql").read_text()
    GET_REVERSE_DEPENDENTS = (CURRENT_DIR / "sql/dependency/get_reverse_dependents.sql").read_text()
    INSERT_DEPENDENCY = (CURRENT_DIR / "sql/dependency/insert_or_replace.sql").read_text()


@unique
class SqlType(StrEnum):
    ARG_TYPE = (CURRENT_DIR / "sql/_db_types/arg_type.sql").read_text()
    DEPENDENCY_TYPE = (CURRENT_DIR / "sql/_db_types/dependency_type.sql").read_text()
    PARAM_TYPE = (CURRENT_DIR / "sql/_db_types/param_type.sql").read_text()
