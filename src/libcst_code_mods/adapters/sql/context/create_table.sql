CREATE TABLE IF NOT EXISTS context (
    path VARCHAR NOT NULL,
    rule VARCHAR NOT NULL,
    context JSON NOT NULL,
    PRIMARY KEY (path, rule)
)
