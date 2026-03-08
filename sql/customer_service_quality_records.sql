/*
 Navicat Premium Data Transfer

 Source Server         : localhost_3306
 Source Server Type    : MySQL
 Source Server Version : 80042 (8.0.42)
 Source Host           : localhost:3306
 Source Schema         : speech_qc_system

 Target Server Type    : MySQL
 Target Server Version : 80042 (8.0.42)
 File Encoding         : 65001

 Date: 23/01/2026 16:44:33
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for customer_service_quality_records
-- ----------------------------
DROP TABLE IF EXISTS `customer_service_quality_records`;
CREATE TABLE `customer_service_quality_records`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `call_record_id` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '关联通话记录ID',
  `audio_file_path` varchar(512) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '音频文件完整路径',
  `dominant_emotion` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '主导情感(ANGRY/HAPPY/NEUTRAL/SAD/SURPRISED)',
  `final_score` decimal(5, 2) NOT NULL COMMENT '最终得分 (0-100)',
  `score_level` char(1) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '评分等级 (A-E)',
  `base_score` decimal(5, 2) NOT NULL DEFAULT 60.00 COMMENT '计算基准分',
  `adjustment_score` decimal(5, 2) NOT NULL COMMENT '情感调节分总计',
  `prob_angry` decimal(5, 4) NOT NULL DEFAULT 0.0000 COMMENT '愤怒概率 (0-1)',
  `prob_happy` decimal(5, 4) NOT NULL DEFAULT 0.0000 COMMENT '开心概率 (0-1)',
  `prob_neutral` decimal(5, 4) NOT NULL DEFAULT 0.0000 COMMENT '中性概率 (0-1)',
  `prob_sad` decimal(5, 4) NOT NULL DEFAULT 0.0000 COMMENT '悲伤概率 (0-1)',
  `prob_surprised` decimal(5, 4) NOT NULL DEFAULT 0.0000 COMMENT '惊讶概率 (0-1)',
  `impact_angry` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '愤怒影响系数',
  `impact_happy` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '开心影响系数',
  `impact_neutral` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '中性影响系数',
  `impact_sad` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '悲伤影响系数',
  `impact_surprised` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '惊讶影响系数',
  `dist_positive` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '积极情绪占比(%)',
  `dist_neutral` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '中立情绪占比(%)',
  `dist_negative` decimal(5, 2) NOT NULL DEFAULT 0.00 COMMENT '消极情绪占比(%)',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_audio_file`(`audio_file_path` ASC) USING BTREE,
  INDEX `idx_call_record`(`call_record_id` ASC) USING BTREE,
  INDEX `idx_dominant_emotion`(`dominant_emotion` ASC) USING BTREE,
  INDEX `idx_final_score`(`final_score` ASC) USING BTREE,
  INDEX `idx_created_at`(`created_at` ASC) USING BTREE,
  CONSTRAINT `fk_call_record` FOREIGN KEY (`call_record_id`) REFERENCES `call_records` (`record_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB AUTO_INCREMENT = 35 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '语音情感质检记录表' ROW_FORMAT = DYNAMIC;

SET FOREIGN_KEY_CHECKS = 1;
