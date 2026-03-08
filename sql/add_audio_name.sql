-- 添加 audio_name 字段到 call_records 表
-- 用于存储音频文件名

USE speech_qc_system;

-- 添加 audio_name 字段
ALTER TABLE `call_records` 
ADD COLUMN `audio_name` VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '音频文件名';

-- 查看修改后的表结构
DESC `call_records`;
