from enum import StrEnum, unique
from pathlib import Path

CURRENT_DIR = Path(__file__).parent


@unique
class SqlQuery(StrEnum):
    # config_cache
    CREATE_TABLE_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/create_table.sql").read_text()
    INSERT_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/insert_or_replace.sql").read_text()

    # dependency
    CREATE_TABLE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/create_table.sql").read_text()
    INSERT_DEPENDENCY = (CURRENT_DIR / "sql/dependency/insert_or_replace.sql").read_text()

    # diagnostic
    CREATE_TABLE_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/create_table.sql").read_text()
    DELETE_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/delete.sql").read_text()
    GET_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/get.sql").read_text()
    INSERT_DIAGNOSTIC = (CURRENT_DIR / "sql/diagnostic/insert_or_replace.sql").read_text()

    # function_param
    CREATE_TABLE_FUNCTION_PARAM = (CURRENT_DIR / "sql/function_param/create_table.sql").read_text()
    DELETE_FUNCTION_PARAM = (CURRENT_DIR / "sql/function_param/delete.sql").read_text()
    GET_FUNCTION_PARAM = (CURRENT_DIR / "sql/function_param/get.sql").read_text()
    INSERT_FUNCTION_PARAM = (CURRENT_DIR / "sql/function_param/insert_or_replace.sql").read_text()

    # misc
    GET_CHANGED_FILES = (CURRENT_DIR / "sql/misc/get_changed_files.sql").read_text()

    # repo_file
    CREATE_TABLE_REPO_FILE = (CURRENT_DIR / "sql/repo_file/create_table.sql").read_text()
    INSERT_REPO_FILE = (CURRENT_DIR / "sql/repo_file/insert_or_replace.sql").read_text()


@unique
class SqlType(StrEnum):
    # _db_types
    ARG_TYPE = (CURRENT_DIR / "sql/_db_types/arg_type.sql").read_text()
    DEPENDENCY_TYPE = (CURRENT_DIR / "sql/_db_types/dependency_type.sql").read_text()
    PARAM_TYPE = (CURRENT_DIR / "sql/_db_types/param_type.sql").read_text()
