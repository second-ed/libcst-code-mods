DELETE FROM dependency
WHERE to_node IN $importers
