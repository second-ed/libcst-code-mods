from dataclasses import dataclass

from libcst_code_mods.constants import REPO_ROOT


@dataclass(frozen=True)
class Column:
    name: str
    data_type: str
    nullable: bool = False
    primary_key: bool = False


@dataclass(frozen=True)
class Table:
    name: str
    columns: tuple[Column, ...]

    @property
    def primary_keys(self) -> tuple[Column, ...]:
        return tuple(col for col in self.columns if col.primary_key)

    def create_table(self) -> str:
        definitions = []

        for column in self.columns:
            definition = f"    {column.name} {column.data_type}"

            if not column.nullable:
                definition += " NOT NULL"

            definitions.append(definition)

        primary_keys = ", ".join(column.name for column in self.primary_keys)

        definitions.append(f"    PRIMARY KEY ({primary_keys})")

        columns = ",\n".join(definitions)

        return f"""
        CREATE TABLE IF NOT EXISTS {self.name} (\n{columns}\n)
        """.strip()

    def insert_or_replace(self) -> str:
        columns = ", ".join(column.name for column in self.columns)
        placeholders = ", ".join("?" for _ in self.columns)

        return (f"INSERT OR REPLACE INTO {self.name}\n({columns})\nVALUES ({placeholders})\n").strip()

    def get(self) -> str:
        conditions = " AND ".join(f"{column.name} = ?" for column in self.primary_keys)

        return (f"SELECT *\nFROM {self.name}\nWHERE {conditions}").strip()

    def delete(self) -> str:
        conditions = " AND ".join(f"{column.name} = ?" for column in self.primary_keys)

        return (f"DELETE FROM {self.name}\nWHERE {conditions}\n").strip()  # noqa: S608


TABLES = (
    Table(name="config_cache", columns=(Column("key", "VARCHAR", primary_key=True), Column("value", "VARCHAR"))),
    Table(name="cst_cache", columns=(Column("path", "VARCHAR", primary_key=True), Column("tree", "BLOB"))),
    Table(
        name="dependencies",
        columns=(
            Column("source_path", "VARCHAR", primary_key=True),
            Column("target_path", "VARCHAR", primary_key=True),
            Column("dependency_type", "VARCHAR", primary_key=True),
        ),
    ),
    Table(
        name="metadata_cache",
        columns=(
            Column("path", "VARCHAR", primary_key=True),
            Column("provider", "VARCHAR", primary_key=True),
            Column("provider_version", "VARCHAR"),
            Column("payload", "BLOB"),
        ),
    ),
    Table(
        name="repo_files",
        columns=(
            Column("path", "VARCHAR", primary_key=True),
            Column("content_hash", "VARCHAR"),
            Column("last_modified", "TIMESTAMP", nullable=True),
        ),
    ),
)


for table in TABLES:
    (REPO_ROOT / "src/libcst_code_mods/sql" / table.name).mkdir(parents=True, exist_ok=True)
    (REPO_ROOT / "src/libcst_code_mods/sql" / table.name / "create_table.sql").write_text(table.create_table())
    (REPO_ROOT / "src/libcst_code_mods/sql" / table.name / "insert_or_replace.sql").write_text(
        table.insert_or_replace()
    )
    (REPO_ROOT / "src/libcst_code_mods/sql" / table.name / "get.sql").write_text(table.get())
    (REPO_ROOT / "src/libcst_code_mods/sql" / table.name / "delete.sql").write_text(table.delete())
