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
), reverse_dependents(to_node, from_node) AS (
    SELECT dependency.to_node, dependency.from_node
    FROM dependency
    JOIN changed_files
        ON dependency.from_node = changed_files.path

    UNION

    SELECT dependency.to_node, dependency.from_node
    FROM dependency
    JOIN reverse_dependents
        ON dependency.from_node = reverse_dependents.to_node
)
SELECT path FROM changed_files
UNION
SELECT DISTINCT to_node FROM reverse_dependents
