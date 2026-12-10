INSERT OR REPLACE INTO repo_file
(path, content_hash, tree, last_modified)
VALUES ($path, $content_hash, $tree, $last_modified)
