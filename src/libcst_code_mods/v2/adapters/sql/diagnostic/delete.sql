DELETE FROM diagnostic
WHERE path IN $paths
  AND rule IN $rules
