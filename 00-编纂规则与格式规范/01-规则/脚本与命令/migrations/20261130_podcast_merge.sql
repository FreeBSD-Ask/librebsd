-- 播客十库合并为 podcast.duckdb（T7 合并，2026-11-30）
-- 运行：在仓库根执行 duckdb "03-原始史料库/14-播客史料/podcast.duckdb" -f "00-编纂规则与格式规范/01-规则/脚本与命令/migrations/20261130_podcast_merge.sql"
-- 原十库只读挂载，不修改；合并库新增 show_id，原 id 保留。
ATTACH '03-原始史料库/14-播客史料/bsd-now.duckdb' AS bsd_now (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/bsdtalk.duckdb' AS bsdtalk (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/youtube.duckdb' AS youtube (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/software-engineering-daily.duckdb' AS sed (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/the-changelog.duckdb' AS changelog_pod (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/floss-weekly.duckdb' AS floss (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/nerding-out-with-victor.duckdb' AS nerding (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/freebsd-fridays.duckdb' AS fridays (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/bsd-conferences-youtube.duckdb' AS conf (READ_ONLY);
ATTACH '03-原始史料库/14-播客史料/freebsd-office-hours.duckdb' AS office (READ_ONLY);

CREATE TABLE shows (
  show_id VARCHAR PRIMARY KEY,
  title VARCHAR NOT NULL,
  source_db VARCHAR NOT NULL,
  source_url VARCHAR,
  rss_url VARCHAR,
  host VARCHAR,
  bsd_relevance VARCHAR,
  ingest_status VARCHAR,
  episode_count INTEGER,
  description VARCHAR,
  source_type VARCHAR,
  archive_url VARCHAR,
  registered_at VARCHAR,
  review_after VARCHAR,
  value_rating VARCHAR,
  has_transcript VARCHAR,
  content_type VARCHAR
);

INSERT INTO shows VALUES
  ('bsd-now', 'BSD Now', 'bsd-now', 'https://www.bsdnow.tv/', 'https://feeds.fireside.fm/bsdnow/rss', NULL, 'high', 'active', 682,
   'BSD Now 是每周 BSD 新闻与访谈播客，主持人为 Allan Jude、Benedict Reuschling 等。', 'podcast', NULL, NULL, NULL, 'high', '1', 'audio');
INSERT INTO shows
SELECT 'bsdtalk', 'BSDTalk', 'bsdtalk', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM bsdtalk.sources;
INSERT INTO shows
SELECT 'youtube', 'YouTube（BSD 相关）', 'youtube', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM youtube.sources;
INSERT INTO shows
SELECT 'software-engineering-daily', 'Software Engineering Daily', 'software-engineering-daily', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM sed.sources;
INSERT INTO shows
SELECT 'the-changelog', 'The Changelog', 'the-changelog', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM changelog_pod.sources;
INSERT INTO shows
SELECT 'floss-weekly', 'FLOSS Weekly', 'floss-weekly', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM floss.sources;
INSERT INTO shows
SELECT 'nerding-out-with-victor', 'Nerding Out with Victor', 'nerding-out-with-victor', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM nerding.sources;
INSERT INTO shows
SELECT 'freebsd-fridays', 'FreeBSD Fridays', 'freebsd-fridays', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM fridays.sources;
INSERT INTO shows
SELECT 'bsd-conferences-youtube', 'BSD Conferences（YouTube）', 'bsd-conferences-youtube', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM conf.sources;
INSERT INTO shows
SELECT 'freebsd-office-hours', 'FreeBSD Office Hours', 'freebsd-office-hours', source_url, rss_url, host, bsd_relevance, ingest_status,
       TRY_CAST(episode_count AS INTEGER), description, source_type, archive_url, registered_at,
       review_after, value_rating, has_transcript, content_type FROM office.sources;

CREATE TABLE episodes AS
SELECT 'bsd-now' AS show_id, id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       NULL::VARCHAR AS source_id, audio_deleted_at
FROM bsd_now.episodes
UNION ALL
SELECT 'bsdtalk', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM bsdtalk.episodes
UNION ALL
SELECT 'youtube', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM youtube.episodes
UNION ALL
SELECT 'software-engineering-daily', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM sed.episodes
UNION ALL
SELECT 'the-changelog', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM changelog_pod.episodes
UNION ALL
SELECT 'floss-weekly', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM floss.episodes
UNION ALL
SELECT 'nerding-out-with-victor', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM nerding.episodes
UNION ALL
SELECT 'freebsd-fridays', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM fridays.episodes
UNION ALL
SELECT 'bsd-conferences-youtube', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM conf.episodes
UNION ALL
SELECT 'freebsd-office-hours', id, episode_number, title, publish_date, guid, link, duration_seconds,
       description, keywords, hosts, audio_url, audio_type, audio_length, selection_status, scraped_at,
       source_id, audio_deleted_at
FROM office.episodes;

CREATE TABLE transcripts AS
SELECT 'bsd-now' AS show_id, id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM bsd_now.transcripts
UNION ALL
SELECT 'bsdtalk', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM bsdtalk.transcripts
UNION ALL
SELECT 'youtube', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM youtube.transcripts
UNION ALL
SELECT 'software-engineering-daily', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM sed.transcripts
UNION ALL
SELECT 'the-changelog', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM changelog_pod.transcripts
UNION ALL
SELECT 'floss-weekly', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM floss.transcripts
UNION ALL
SELECT 'nerding-out-with-victor', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, quality_score, quality_flags, quality_checked_at, orphan_source
FROM nerding.transcripts
UNION ALL
SELECT 'freebsd-fridays', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, NULL::FLOAT, NULL::VARCHAR[], NULL::VARCHAR, orphan_source
FROM fridays.transcripts
UNION ALL
SELECT 'bsd-conferences-youtube', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, NULL::FLOAT, NULL::VARCHAR[], NULL::VARCHAR, orphan_source
FROM conf.transcripts
UNION ALL
SELECT 'freebsd-office-hours', id, episode_id, full_text, model, language, transcribed_at,
       review_status, reviewed_at, NULL::FLOAT, NULL::VARCHAR[], NULL::VARCHAR, orphan_source
FROM office.transcripts;

CREATE TABLE segments AS
SELECT * FROM (
  SELECT 'bsd-now' AS show_id, id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM bsd_now.segments
  UNION ALL
  SELECT 'bsdtalk', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM bsdtalk.segments
  UNION ALL
  SELECT 'youtube', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM youtube.segments
  UNION ALL
  SELECT 'software-engineering-daily', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM sed.segments
  UNION ALL
  SELECT 'the-changelog', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM changelog_pod.segments
  UNION ALL
  SELECT 'floss-weekly', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM floss.segments
  UNION ALL
  SELECT 'nerding-out-with-victor', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM nerding.segments
  UNION ALL
  SELECT 'freebsd-fridays', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM fridays.segments
  UNION ALL
  SELECT 'bsd-conferences-youtube', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM conf.segments
  UNION ALL
  SELECT 'freebsd-office-hours', id, episode_id, transcript_id, segment_index, start_time, end_time, speaker, text, orphan_source FROM office.segments
) ORDER BY show_id, episode_id, segment_index;

CREATE TABLE citations AS
SELECT 'bsd-now' AS show_id, id, episode_id, bibliography_entry, source_url, status FROM bsd_now.citations
UNION ALL SELECT 'bsdtalk', id, episode_id, bibliography_entry, source_url, status FROM bsdtalk.citations
UNION ALL SELECT 'youtube', id, episode_id, bibliography_entry, source_url, status FROM youtube.citations
UNION ALL SELECT 'software-engineering-daily', id, episode_id, bibliography_entry, source_url, status FROM sed.citations
UNION ALL SELECT 'the-changelog', id, episode_id, bibliography_entry, source_url, status FROM changelog_pod.citations
UNION ALL SELECT 'floss-weekly', id, episode_id, bibliography_entry, source_url, status FROM floss.citations
UNION ALL SELECT 'nerding-out-with-victor', id, episode_id, bibliography_entry, source_url, status FROM nerding.citations
UNION ALL SELECT 'freebsd-fridays', id, episode_id, bibliography_entry, source_url, status FROM fridays.citations
UNION ALL SELECT 'bsd-conferences-youtube', id, episode_id, bibliography_entry, source_url, status FROM conf.citations
UNION ALL SELECT 'freebsd-office-hours', id, episode_id, bibliography_entry, source_url, status FROM office.citations;

CREATE TABLE outline_mappings AS
SELECT 'bsd-now' AS show_id, id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM bsd_now.outline_mappings
UNION ALL SELECT 'bsdtalk', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM bsdtalk.outline_mappings
UNION ALL SELECT 'youtube', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM youtube.outline_mappings
UNION ALL SELECT 'software-engineering-daily', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM sed.outline_mappings
UNION ALL SELECT 'the-changelog', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM changelog_pod.outline_mappings
UNION ALL SELECT 'floss-weekly', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM floss.outline_mappings
UNION ALL SELECT 'nerding-out-with-victor', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM nerding.outline_mappings
UNION ALL SELECT 'freebsd-fridays', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM fridays.outline_mappings
UNION ALL SELECT 'bsd-conferences-youtube', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM conf.outline_mappings
UNION ALL SELECT 'freebsd-office-hours', id, episode_id, segment_id, chapter_id, volume, chapter_title, section_id, relevance_score, key_points, mapping_type FROM office.outline_mappings;

CREATE TABLE source_info AS
SELECT 'bsd-now' AS show_id, id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM bsd_now.source_info
UNION ALL SELECT 'bsdtalk', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM bsdtalk.source_info
UNION ALL SELECT 'youtube', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM youtube.source_info
UNION ALL SELECT 'software-engineering-daily', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM sed.source_info
UNION ALL SELECT 'the-changelog', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM changelog_pod.source_info
UNION ALL SELECT 'floss-weekly', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM floss.source_info
UNION ALL SELECT 'nerding-out-with-victor', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM nerding.source_info
UNION ALL SELECT 'freebsd-fridays', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM fridays.source_info
UNION ALL SELECT 'bsd-conferences-youtube', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM conf.source_info
UNION ALL SELECT 'freebsd-office-hours', id, episode_id, audio_url, sha256, file_size, downloaded_at, media_format, duration_seconds, source_url, audio_deleted_at FROM office.source_info;

CREATE TABLE update_log AS
SELECT 'bsd-now' AS show_id, id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM bsd_now.update_log
UNION ALL SELECT 'bsdtalk', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM bsdtalk.update_log
UNION ALL SELECT 'youtube', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM youtube.update_log
UNION ALL SELECT 'software-engineering-daily', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM sed.update_log
UNION ALL SELECT 'the-changelog', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM changelog_pod.update_log
UNION ALL SELECT 'floss-weekly', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM floss.update_log
UNION ALL SELECT 'nerding-out-with-victor', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM nerding.update_log
UNION ALL SELECT 'freebsd-fridays', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM fridays.update_log
UNION ALL SELECT 'bsd-conferences-youtube', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM conf.update_log
UNION ALL SELECT 'freebsd-office-hours', id, file_id, operation, field_changed, old_value, new_value, timestamp, operated_by, notes FROM office.update_log;

CREATE TABLE schema_meta AS
SELECT 'bsd-now' AS show_id, key, value FROM bsd_now.schema_meta
UNION ALL SELECT 'bsdtalk', key, value FROM bsdtalk.schema_meta
UNION ALL SELECT 'youtube', key, value FROM youtube.schema_meta
UNION ALL SELECT 'software-engineering-daily', key, value FROM sed.schema_meta
UNION ALL SELECT 'the-changelog', key, value FROM changelog_pod.schema_meta
UNION ALL SELECT 'floss-weekly', key, value FROM floss.schema_meta
UNION ALL SELECT 'nerding-out-with-victor', key, value FROM nerding.schema_meta
UNION ALL SELECT 'freebsd-fridays', key, value FROM fridays.schema_meta
UNION ALL SELECT 'bsd-conferences-youtube', key, value FROM conf.schema_meta
UNION ALL SELECT 'freebsd-office-hours', key, value FROM office.schema_meta;

ALTER TABLE episodes ADD PRIMARY KEY (show_id, id);
ALTER TABLE transcripts ADD PRIMARY KEY (show_id, id);
ALTER TABLE segments ADD PRIMARY KEY (show_id, id);
ALTER TABLE citations ADD PRIMARY KEY (show_id, id);
ALTER TABLE outline_mappings ADD PRIMARY KEY (show_id, id);
ALTER TABLE source_info ADD PRIMARY KEY (show_id, id);
ALTER TABLE update_log ADD PRIMARY KEY (show_id, id);
