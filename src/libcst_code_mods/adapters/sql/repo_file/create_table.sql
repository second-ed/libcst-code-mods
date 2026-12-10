CREATE TABLE IF NOT EXISTS repo_file (
    path VARCHAR NOT NULL,
    content_hash VARCHAR NOT NULL,
    tree BLOB NOT NULL,
    last_modified TIMESTAMP,
    PRIMARY KEY (path)
)
