-- 修改 call_records 表结构
-- 将 audio 字段从 mediumblob 改为 varchar(512)，用于存储文件路径
-- 将 audio_size 字段改为 varchar(50)，用于存储格式化的大小（如 "2.50 MB"）

USE speech_qc_system;

-- 1. 修改 audio 字段类型
ALTER TABLE `call_records` 
MODIFY COLUMN `audio` VARCHAR(512) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '音频文件路径';

-- 2. 修改 audio_size 字段类型和注释
ALTER TABLE `call_records` 
MODIFY COLUMN `audio_size` VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '音频文件大小(KB/MB)';

-- 查看修改后的表结构
DESC `call_records`;
