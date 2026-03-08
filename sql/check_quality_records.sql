-- 检查质检记录是否存在
-- 请在 MySQL 中执行此查询

USE speech_qc_system;

-- 1. 检查是否有这个 call_record_id 的质检记录
SELECT * FROM customer_service_quality_records
WHERE call_record_id = '1ef767fa-a031-410b-a9cb-bb39a660ad24';

-- 2. 检查这个 call_record_id 是否存在于 call_records 表
SELECT * FROM call_records
WHERE record_id = '1ef767fa-a031-410b-a9cb-bb39a660ad24';

-- 3. 查看所有质检记录（最近10条）
SELECT * FROM customer_service_quality_records
ORDER BY created_at DESC
LIMIT 10;

-- 4. 查看所有通话记录（最近10条）
SELECT * FROM call_records
ORDER BY upload_time DESC
LIMIT 10;
