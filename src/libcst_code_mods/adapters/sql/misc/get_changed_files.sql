WITH RECURSIVE requested_files AS (
    SELECT
        files.path,
        list_extract($content_hashes, files.position) AS content_hash
    FROM UNNEST($paths)
        WITH ORDINALITY AS files(path, position)
), changed_files AS (
    SELECT files.path
    FROM requested_files AS files
    LEFT JOIN repo_file
        ON repo_file.path = files.path
    LEFT JOIN config_cache
        ON config_cache.key = 'refactoring-rules-config'
    WHERE config_cache.value IS NULL
        OR config_cache.value <> $config_hash
        OR repo_file.content_hash IS NULL
        OR repo_file.content_hash <> files.content_hash
), reverse_dependents(importer, imported) AS (
    SELECT dependency.importer, dependency.imported
    FROM dependency
    JOIN changed_files
        ON dependency.imported = changed_files.path

    UNION

    SELECT dependency.importer, dependency.imported
    FROM dependency
    JOIN reverse_dependents
        ON dependency.imported = reverse_dependents.importer
)
SELECT path FROM changed_files
UNION
SELECT DISTINCT importer FROM reverse_dependents
