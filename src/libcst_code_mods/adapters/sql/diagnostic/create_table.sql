CREATE TABLE IF NOT EXISTS diagnostic (
    rule VARCHAR NOT NULL,
    path VARCHAR NOT NULL,
    start_line INTEGER NOT NULL,
    start_col INTEGER NOT NULL,
    end_line INTEGER NOT NULL,
    end_col INTEGER NOT NULL,
    code VARCHAR NOT NULL,
    instead VARCHAR,
    PRIMARY KEY (rule, path, start_line, start_col, end_line, end_col, code)
)
