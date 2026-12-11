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
WHERE path IN $paths
  AND rule IN $rules
ORDER BY path, start_line, start_col, rule
