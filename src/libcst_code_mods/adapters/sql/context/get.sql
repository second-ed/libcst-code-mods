SELECT path, rule, context
FROM context
WHERE path IN $paths
  AND rule IN $rules
