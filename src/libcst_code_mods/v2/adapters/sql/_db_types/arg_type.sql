CREATE TYPE IF NOT EXISTS ARG_TYPE AS ENUM (
    'literal',
    'variable',
    'expression',
    'call',
    'starred',
    'keyword_unpacking'
);
