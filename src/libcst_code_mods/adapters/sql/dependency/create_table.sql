CREATE TABLE IF NOT EXISTS dependency (
    to_node VARCHAR NOT NULL,
    from_node VARCHAR NOT NULL,
    dependency_type dependency_type NOT NULL,
    PRIMARY KEY (to_node, from_node, dependency_type)
)
