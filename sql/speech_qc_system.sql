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

 Date: 21/01/2026 14:45:54
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for call_records
-- ----------------------------
DROP TABLE IF EXISTS `call_records`;
CREATE TABLE `call_records`  (
  `record_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `upload_time` datetime NOT NULL,
  `duration` int NULL DEFAULT NULL COMMENT '通话时长(秒)',
  `audio` mediumblob NULL,
  PRIMARY KEY (`record_id`) USING BTREE,
  INDEX `customer_id`(`user_id` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of call_records
-- ----------------------------

-- ----------------------------
-- Table structure for customer_service_quality_records
-- ----------------------------
DROP TABLE IF EXISTS `customer_service_quality_records`;
CREATE TABLE `customer_service_quality_records`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `audio_file_path` varchar(512) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '音频文件完整路径',
  `dominant_emotion` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '主导情感(如: ANGRY)',
  `final_score` decimal(5, 2) NOT NULL COMMENT '最终得分 (0-100)',
  `score_level` char(1) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '评分等级 (A-E)',
  `base_score` decimal(5, 2) NULL DEFAULT 60.00 COMMENT '计算基准分',
  `adjustment_score` decimal(5, 2) NOT NULL COMMENT '情感调节分总计',
  `prob_angry` decimal(5, 4) NULL DEFAULT NULL COMMENT '愤怒概率',
  `prob_happy` decimal(5, 4) NULL DEFAULT NULL COMMENT '开心概率',
  `prob_neutral` decimal(5, 4) NULL DEFAULT NULL COMMENT '中性概率',
  `prob_sad` decimal(5, 4) NULL DEFAULT NULL COMMENT '悲伤概率',
  `prob_surprised` decimal(5, 4) NULL DEFAULT NULL COMMENT '惊讶概率',
  `impact_angry` decimal(5, 2) NULL DEFAULT 0.00,
  `impact_happy` decimal(5, 2) NULL DEFAULT 0.00,
  `impact_neutral` decimal(5, 2) NULL DEFAULT 0.00,
  `impact_sad` decimal(5, 2) NULL DEFAULT 0.00,
  `impact_surprised` decimal(5, 2) NULL DEFAULT 0.00,
  `dist_positive` decimal(5, 2) NULL DEFAULT NULL COMMENT '积极情绪占比(%)',
  `dist_neutral` decimal(5, 2) NULL DEFAULT NULL COMMENT '中立情绪占比(%)',
  `dist_negative` decimal(5, 2) NULL DEFAULT NULL COMMENT '消极情绪占比(%)',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '语音情感质检记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of customer_service_quality_records
-- ----------------------------

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `role` enum('admin','inspector','agent') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'agent',
  `last_login` datetime NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'agent001', '$2b$12$35Ur75IRYH54rNY4m5Hde.kkHaKVMMOmOdXsM0xiVx/KCDT1IrjAi', 'agent', '2026-01-19 09:17:27', '2026-01-19 08:22:32');
INSERT INTO `users` VALUES (2, 'admin6', '$2b$12$3A85Irw7SeR5QV9c2UX/2OjB6y0.8eU7vz.Ws.7F/OnaMXfwBJTlm', 'admin', '2026-01-20 08:19:21', '2026-01-20 06:09:28');

SET FOREIGN_KEY_CHECKS = 1;
