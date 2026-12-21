CREATE TABLE IF NOT EXISTS dependency (
    importer VARCHAR NOT NULL,
    imported VARCHAR NOT NULL,
    dependency_type dependency_type NOT NULL,
    PRIMARY KEY (importer, imported, dependency_type)
)
