-- 代码库 T6 commit_files（2026-11-30）：自然键去重→重建→UNIQUE／FK
-- 前置：已跑 core（commits 有 PK）；仅适用于含 commit_files 的库。
DROP INDEX IF EXISTS idx_commit_files_commit_hash;

-- 自然键重复入 quarantine，保留最小 id
CREATE TABLE quarantine_commit_files_dup AS
SELECT c.*
FROM commit_files c
JOIN (
  SELECT repo_name, commit_hash, file_path, min(id) AS keep_id
  FROM commit_files
  GROUP BY 1, 2, 3
  HAVING count(*) > 1
) d
  ON c.repo_name = d.repo_name
 AND c.commit_hash = d.commit_hash
 AND c.file_path = d.file_path
 AND c.id <> d.keep_id;

DELETE FROM commit_files WHERE id IN (SELECT id FROM quarantine_commit_files_dup);

-- 孤儿 commit_files 入 quarantine，保证 FK 可建
CREATE TABLE quarantine_commit_files_orphan AS
SELECT f.*
FROM commit_files f
WHERE NOT EXISTS (
  SELECT 1 FROM commits c
  WHERE c.repo_name = f.repo_name AND c.commit_hash = f.commit_hash
);

DELETE FROM commit_files WHERE id IN (SELECT id FROM quarantine_commit_files_orphan);

-- DuckDB 不支持 ALTER TABLE 加 FK：重建并带回 UNIQUE／FK
CREATE TABLE commit_files_new (
  id BIGINT PRIMARY KEY,
  repo_name VARCHAR,
  commit_hash VARCHAR,
  file_path VARCHAR,
  status VARCHAR,
  additions BIGINT,
  deletions BIGINT,
  UNIQUE (repo_name, commit_hash, file_path),
  FOREIGN KEY (repo_name, commit_hash) REFERENCES commits(repo_name, commit_hash)
);
INSERT INTO commit_files_new
SELECT id, repo_name, commit_hash, file_path, status, additions, deletions
FROM commit_files;
DROP TABLE commit_files;
ALTER TABLE commit_files_new RENAME TO commit_files;
