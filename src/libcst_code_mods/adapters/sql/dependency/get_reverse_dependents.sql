WITH RECURSIVE reverse_dependents(importer, imported) AS (
    SELECT dependency.importer, dependency.imported
    FROM dependency
    WHERE dependency.imported IN $imported

    UNION

    SELECT dependency.importer, dependency.imported
    FROM dependency
    JOIN reverse_dependents
        ON dependency.imported = reverse_dependents.importer
)
SELECT DISTINCT importer
FROM reverse_dependents
