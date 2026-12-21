INSERT OR REPLACE INTO diagnostic
(rule, path, start_line, start_col, end_line, end_col, code, instead)
VALUES ($rule, $path, $start_line, $start_col, $end_line, $end_col, $code, $instead)
