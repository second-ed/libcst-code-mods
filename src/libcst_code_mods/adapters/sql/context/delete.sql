DELETE FROM context
WHERE path IN $paths
  AND rule IN $rules
