SELECT
    rule,
    path,
    start_line,
    start_col,
    end_line,
    end_col,
    code,
    instead
FROM diagnostic
{where_clause}
ORDER BY path, start_line, start_col, rule
