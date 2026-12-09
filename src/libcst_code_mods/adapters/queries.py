from enum import StrEnum, unique
from pathlib import Path

CURRENT_DIR = Path(__file__).parent


@unique
class SqlQuery(StrEnum):
    CREATE_TABLE_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/create_table.sql").read_text()
    DELETE_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/delete.sql").read_text()
    GET_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/get.sql").read_text()
    INSERT_OR_REPLACE_CONFIG_CACHE = (CURRENT_DIR / "sql/config_cache/insert_or_replace.sql").read_text()
    CREATE_TABLE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/create_table.sql").read_text()
    DELETE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/delete.sql").read_text()
    GET_DEPENDENCY = (CURRENT_DIR / "sql/dependency/get.sql").read_text()
    INSERT_OR_REPLACE_DEPENDENCY = (CURRENT_DIR / "sql/dependency/insert_or_replace.sql").read_text()
    CREATE_TABLE_METADATA_CACHE = (CURRENT_DIR / "sql/metadata_cache/create_table.sql").read_text()
    DELETE_METADATA_CACHE = (CURRENT_DIR / "sql/metadata_cache/delete.sql").read_text()
    GET_METADATA_CACHE = (CURRENT_DIR / "sql/metadata_cache/get.sql").read_text()
    INSERT_OR_REPLACE_METADATA_CACHE = (CURRENT_DIR / "sql/metadata_cache/insert_or_replace.sql").read_text()
    CREATE_TABLE_REPO_FILE = (CURRENT_DIR / "sql/repo_file/create_table.sql").read_text()
    DELETE_REPO_FILE = (CURRENT_DIR / "sql/repo_file/delete.sql").read_text()
    GET_REPO_FILE = (CURRENT_DIR / "sql/repo_file/get.sql").read_text()
    INSERT_OR_REPLACE_REPO_FILE = (CURRENT_DIR / "sql/repo_file/insert_or_replace.sql").read_text()
