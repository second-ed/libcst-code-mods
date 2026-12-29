WITH RECURSIVE reverse_dependents(to_node, from_node) AS (
    SELECT dependency.to_node, dependency.from_node
    FROM dependency
    WHERE dependency.from_node IN $from_node

    UNION

    SELECT dependency.to_node, dependency.from_node
    FROM dependency
    JOIN reverse_dependents
        ON dependency.from_node = reverse_dependents.to_node
)
SELECT DISTINCT to_node
FROM reverse_dependents
