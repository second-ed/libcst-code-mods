CREATE TABLE IF NOT EXISTS dependency (
    source_path VARCHAR NOT NULL,
    target_path VARCHAR NOT NULL,
    dependency_type dependency_type NOT NULL,
    PRIMARY KEY (source_path, target_path, dependency_type)
)
