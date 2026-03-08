-- 修改字段名：audio_name -> audio_title

USE speech_qc_system;

-- 删除旧的 audio_name 字段
ALTER TABLE `call_records` DROP COLUMN `audio_name`;

-- 添加新的 audio_title 字段
ALTER TABLE `call_records` 
ADD COLUMN `audio_title` VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '音频文件名';

-- 查看修改后的表结构
DESC `call_records`;
