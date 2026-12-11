CREATE TABLE IF NOT EXISTS repo_file (
    path VARCHAR NOT NULL,
    content_hash VARCHAR NOT NULL,
    PRIMARY KEY (path)
)
