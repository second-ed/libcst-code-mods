CREATE TABLE IF NOT EXISTS function_param (
    function_name VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    annotation VARCHAR,
    default_value VARCHAR,
    position INTEGER NOT NULL,
    param_type PARAM_TYPE NOT NULL,
    PRIMARY KEY (function_name, name)
)
