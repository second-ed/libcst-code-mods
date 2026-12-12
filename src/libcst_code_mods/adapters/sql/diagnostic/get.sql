SELECT
    rule,
    CASE
        WHEN STARTS_WITH(path, $root)
        THEN LTRIM(SUBSTRING(path, LENGTH($root) + 1), '/')
        ELSE path
    END AS path,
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
