-- MySQL dump 10.13  Distrib 8.0.28, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: learning_platform
-- ------------------------------------------------------
-- Server version	8.0.28

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `ai_call_log`
--

DROP TABLE IF EXISTS `ai_call_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_call_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `module` text COLLATE utf8mb4_unicode_ci,
  `model` text COLLATE utf8mb4_unicode_ci,
  `ok` int DEFAULT NULL,
  `note` text COLLATE utf8mb4_unicode_ci,
  `created_at` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `prompt_version` text COLLATE utf8mb4_unicode_ci,
  `latency_ms` int DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=107 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_call_log`
--

/*!40000 ALTER TABLE `ai_call_log` DISABLE KEYS */;
INSERT INTO `ai_call_log` VALUES (54,4,'plan','deepseek-flash',1,'真实模型返回','2026-11-24 22:41:29',NULL,NULL),(55,4,'plan','deepseek-flash',1,'真实模型返回','2026-11-24 22:42:15',NULL,NULL),(60,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 22:50:06',NULL,NULL),(61,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 22:50:13',NULL,NULL),(62,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 22:50:17',NULL,NULL),(63,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-24 23:03:42',NULL,NULL),(64,4,'plan','deepseek-flash',1,'真实模型返回','2026-11-24 23:04:36',NULL,NULL),(65,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 23:05:09',NULL,NULL),(66,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 23:05:20',NULL,NULL),(67,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 23:05:22',NULL,NULL),(68,3,'report','deepseek-flash',1,'真实模型返回','2026-11-24 23:11:18',NULL,NULL),(69,4,'report','deepseek-flash',1,'真实模型返回','2026-11-24 23:12:20',NULL,NULL),(70,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:43:43',NULL,NULL),(71,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:43:49',NULL,NULL),(72,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:44:07',NULL,NULL),(73,4,'plan','deepseek-flash',1,'真实模型返回','2026-11-25 08:45:23',NULL,NULL),(74,4,'report','deepseek-flash',1,'真实模型返回','2026-11-25 08:47:40',NULL,NULL),(75,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:51:18',NULL,NULL),(76,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:52:25',NULL,NULL),(77,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:56:30',NULL,NULL),(78,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:56:57',NULL,NULL),(79,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:57:04',NULL,NULL),(80,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 08:58:18',NULL,NULL),(81,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 09:01:30',NULL,NULL),(82,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 09:02:02',NULL,NULL),(83,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-25 09:02:36',NULL,NULL),(84,3,'plan','deepseek-flash',1,'真实模型返回','2026-11-25 09:38:57',NULL,NULL),(85,1,'chat','deepseek-flash',1,'真实模型返回','2026-11-26 08:23:44',NULL,NULL),(86,1,'plan','deepseek-flash',1,'真实模型返回','2026-11-26 08:24:33',NULL,NULL),(87,1,'report','deepseek-flash',1,'真实模型返回','2026-11-26 08:24:56',NULL,NULL),(88,3,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 11:33:36','ai-v1.0-20261124',19959),(89,3,'grading','deepseek-flash',1,'真实模型返回','2026-11-30 11:33:42','ai-v1.0-20261124',6129),(90,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-30 11:33:45','ai-v1.0-20261124',2629),(91,3,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 11:42:54','ai-v1.0-20261124',14980),(92,3,'grading','deepseek-flash',1,'真实模型返回','2026-11-30 11:42:59','ai-v1.0-20261124',4383),(93,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-30 11:43:02','ai-v1.0-20261124',2569),(94,3,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 11:47:56','ai-v1.0-20261124',18834),(95,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-30 11:47:59','ai-v1.0-20261124',2088),(96,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-30 11:48:01','ai-v1.0-20261124',1829),(97,10,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 11:49:07','ai-v1.0-20261124',8582),(98,10,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 12:06:29','ai-v1.0-20261124',18986),(99,11,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 17:46:22','ai-v1.0-20261124',14370),(100,3,'chat','deepseek-flash',1,'真实模型返回','2026-11-30 17:47:45','ai-v1.0-20261124',10071),(101,3,'chat','deepseek-flash',1,'模型调用失败，降级规则兜底：Invalid control character at: line 1 column 251 (char 250)','2026-11-30 19:07:47','ai-v1.0-20261124',16644),(102,12,'plan','deepseek-flash',1,'真实模型返回','2026-11-30 19:32:15','ai-v1.0-20261124',15018),(103,13,'plan','deepseek-flash',1,'真实模型返回','2026-12-01 18:41:40','ai-v1.0-20261124',12056),(104,3,'report','deepseek-flash',1,'真实模型返回','2026-12-01 18:49:20','ai-v1.0-20261124',10667),(105,3,'chat','deepseek-flash',1,'真实模型返回','2026-12-01 18:49:23','ai-v1.0-20261124',3323),(106,14,'plan','deepseek-flash',1,'真实模型返回','2026-12-01 19:26:03','ai-v1.0-20261124',10502);
/*!40000 ALTER TABLE `ai_call_log` ENABLE KEYS */;

--
-- Table structure for table `ai_messages`
--

DROP TABLE IF EXISTS `ai_messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_messages` (
  `id` int NOT NULL AUTO_INCREMENT,
  `session_id` int NOT NULL,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_messages`
--

/*!40000 ALTER TABLE `ai_messages` DISABLE KEYS */;
INSERT INTO `ai_messages` VALUES (1,1,'user','一句话说明四级作文三段式','2026-11-25 01:50:27'),(2,1,'assistant','答案\n四级作文三段式是开头点观点、中间给理由、结尾作总结的固定结构。三段各管一件事，字数大致按二比五比三分配。\n\n解析\n1  第一步 开头段亮观点\n   第一段先用一句背景引入，再用一句表明立场，不要抄题目原句。\n   例：Nowadays reading is often replaced by short videos. In my view, reading is still necessary for college students.\n\n2  第二步 中间段给理由\n   第二段用两到三条理由支撑观点，每条理由后面跟一句例子或细节。\n   例：First, reading broadens our horizons. For instance, history books let us see how past societies lived.\n\n3  第三步 结尾段收束\n   第三段用 In conclusion 复述观点，再给一句建议或展望，不引入新观点。\n   例：In conclusion, we should read at least half an hour a day to keep our minds active.\n\n4  第四步 用模板固定连接词\n   三段骨架先背熟，再替换具体词汇和例子，考场上直接套。\n   例：把 very important 换成 crucial，把 I think 换成 In my view，结构不变。\n\n核心知识点\n· 三段字数比例大致是二比五比三\n· 开头段一句背景加一句观点\n· 中间段用 First、Second 分层展开\n· 结尾段回扣观点并给建议\n· 连接词固定后再换高级词汇\n\n易错提醒\n· 开头段直接抄写题目原句\n· 中间段只堆观点没有例子\n· 结尾段又提出一个全新观点\n· 三段之间没有连接词，读起来像三篇短文\n\n知识点拓展\n· 前置知识：三段式是文章结构问题，虚拟语气是句型问题，两者不是一回事。只有在写建议句时才会用到虚拟语气，例如 It is high time that we took action，注意从句用过去式。\n· 自测小题：请以 On the Importance of Reading 为题，写出开头段两句话，一句背景、一句观点。\n· 关联知识点：四级作文模板精讲中的模板套用，翻译提分技巧中的句式转换。\n\n关联章节\n第二章 写作与翻译\n\n────────────────────\n依据（数据库聚合）：2026-11-19~2026-11-25 学习 110 分钟、计划完成率 40%｜答疑风格：详细拆解｜画像区间：2026-11-19~2026-11-25\nAI 生成内容请结合教材核实，教师端可覆写。','2026-11-25 01:50:27'),(15,8,'user','1+1','2026-11-30 03:03:53'),(16,8,'assistant','（AI 服务暂时不可用：(1054, \"Unknown column \'prompt_version\' in \'field list\'\")）','2026-11-30 03:03:53'),(17,9,'user','1+1','2026-11-30 09:47:46'),(18,9,'assistant','答案\n1+1 等于 2。这是最基础的加法运算：把一个单位和另一个单位合在一起，数下来就是两个单位，所以记作 2。\n在自然数的序数定义里，1 的后继就是 2，加法 a+1 表示“再往后数一个”，于是 1+1 就是 1 的后继，即 2。\nAI 生成内容请结合教材核实。','2026-11-30 09:47:46'),(19,10,'user','四级听力怎么提分？','2026-11-30 11:07:47'),(20,10,'assistant','答案\n「四级听力怎么提分？」建议先定位到《大学英语四级 · 全程班》的「第一章 听力」，再按下面三步补前置知识、练习、验证。\n\n解析\n1  定位与前置知识\n   参考章节「第一章 听力」，对应课时「四级听力精讲·芭比配音素材（B站）」。\n   你的真实记录：本周暂无低于 50% 的记录。\n   本周薄弱点：本周暂无低于 50% 的知识点。\n\n2  整理适用条件\n   把「第一章 听力」的适用条件与易错点单独整理成一条笔记，不要只抄结论。\n\n3  练习并归类错题\n   完成「四级听力精讲·芭比配音素材（B站）」配套练习，做错的题按知识点归类。\n\n4  小测验证\n   正确率过 70% 后再进入下一章，否则系统会提示你调整学习计划。\n\n核心知识点\n· 第一章 听力\n· 第二章 写作与翻译\n\n易错提醒\n· 只改答案不归类错题，会让「第一章 听力」反复失分。\n\n知识点拓展\n· 四级听力精讲·芭比配音素材（B站）\n· 四级作文模板精讲\n· 翻译提分技巧\n· 自测：换一道同知识点的题，限时独立完成。\n\nAI 生成内容请结合教材核实。','2026-11-30 11:07:47');
/*!40000 ALTER TABLE `ai_messages` ENABLE KEYS */;

--
-- Table structure for table `ai_plan_constraint`
--

DROP TABLE IF EXISTS `ai_plan_constraint`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_plan_constraint` (
  `user_id` bigint NOT NULL,
  `plan_mode` text COLLATE utf8mb4_unicode_ci,
  `daily_minutes` int DEFAULT NULL,
  `exam_date` text COLLATE utf8mb4_unicode_ci,
  `priority` text COLLATE utf8mb4_unicode_ci,
  `updated_at` text COLLATE utf8mb4_unicode_ci,
  `goal` text COLLATE utf8mb4_unicode_ci,
  `major` text COLLATE utf8mb4_unicode_ci,
  `subjects` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_plan_constraint`
--

/*!40000 ALTER TABLE `ai_plan_constraint` DISABLE KEYS */;
INSERT INTO `ai_plan_constraint` VALUES (1,'夯实基础',45,'2026-12-25','听力','2026-11-26 08:24:21','四级','','[\"听力\"]'),(3,NULL,NULL,NULL,NULL,'2026-11-30 11:47:38','一周复习四级词汇',NULL,'[]'),(4,'夯实基础',30,'2026-12-12','单词','2026-11-25 08:45:07','四级','','[\"单词\", \"语法\", \"听力\"]'),(10,'夯实基础',45,'2026-12-30','单词','2026-11-30 12:06:10','四级','','[\"单词\", \"听力\", \"写作\"]'),(11,'夯实基础',45,'2026-12-30','单词','2026-11-30 17:46:08','四级','','[\"单词\", \"语法\", \"听力\", \"阅读\", \"写作\", \"翻译\"]'),(12,'夯实基础',45,'2026-12-30','数学','2026-11-30 19:31:59','考研','计算机','[\"数学\", \"数据结构\", \"计算机组成原理\", \"计算机网络\", \"操作系统\", \"数据库\"]'),(13,'夯实基础',45,'2026-12-31','单词','2026-12-01 18:41:28','四级','','[\"单词\", \"语法\", \"听力\", \"阅读\", \"写作\", \"翻译\"]'),(14,'夯实基础',45,'2026-12-31','单词','2026-12-01 19:25:53','四级','','[\"单词\"]');
/*!40000 ALTER TABLE `ai_plan_constraint` ENABLE KEYS */;

--
-- Table structure for table `ai_plan_revision`
--

DROP TABLE IF EXISTS `ai_plan_revision`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_plan_revision` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `plan_id` int NOT NULL,
  `trigger_type` text COLLATE utf8mb4_unicode_ci,
  `reject_reason` text COLLATE utf8mb4_unicode_ci,
  `version_no` int DEFAULT NULL,
  `new_plan_id` int DEFAULT NULL,
  `decided_at` text COLLATE utf8mb4_unicode_ci,
  `stats_json` text COLLATE utf8mb4_unicode_ci,
  `adjustments_json` text COLLATE utf8mb4_unicode_ci,
  `decision` text COLLATE utf8mb4_unicode_ci,
  `accepted_indexes` text COLLATE utf8mb4_unicode_ci,
  `expires_at` text COLLATE utf8mb4_unicode_ci,
  `created_at` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_plan_revision`
--

/*!40000 ALTER TABLE `ai_plan_revision` DISABLE KEYS */;
/*!40000 ALTER TABLE `ai_plan_revision` ENABLE KEYS */;

--
-- Table structure for table `ai_preference`
--

DROP TABLE IF EXISTS `ai_preference`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_preference` (
  `user_id` bigint NOT NULL,
  `answer_style` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT 'auto',
  `report_view` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT '学生自查',
  `reject_reasons` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT '[]',
  `updated_at` text COLLATE utf8mb4_unicode_ci,
  `plan_mode` text COLLATE utf8mb4_unicode_ci,
  `grading_focus` text COLLATE utf8mb4_unicode_ci,
  `feedback_depth` text COLLATE utf8mb4_unicode_ci,
  `daily_minutes_cap` int DEFAULT NULL,
  `avoid_new_tasks` int DEFAULT '0',
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_preference`
--

/*!40000 ALTER TABLE `ai_preference` DISABLE KEYS */;
INSERT INTO `ai_preference` VALUES (1,'auto','学生自查','[]','2026-11-26 08:24:21',NULL,NULL,NULL,NULL,0),(3,'auto','学生自查','[]','2026-11-24 23:03:35',NULL,NULL,NULL,NULL,0),(4,'auto','学生自查','[]','2026-11-25 08:45:07',NULL,NULL,NULL,NULL,0),(10,'auto','学生自查','[]','2026-11-30 12:06:10','夯实基础','正确性优先','给分+提示',NULL,0),(11,'auto','学生自查','[]','2026-11-30 17:46:08','夯实基础','正确性优先','给分+提示',NULL,0),(12,'auto','学生自查','[]','2026-11-30 19:31:59','夯实基础','正确性优先','给分+提示',NULL,0),(13,'auto','学生自查','[]','2026-12-01 18:41:28','夯实基础','正确性优先','给分+提示',NULL,0),(14,'auto','学生自查','[]','2026-12-01 19:25:53','夯实基础','正确性优先','给分+提示',NULL,0);
/*!40000 ALTER TABLE `ai_preference` ENABLE KEYS */;

--
-- Table structure for table `ai_quiz_record`
--

DROP TABLE IF EXISTS `ai_quiz_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_quiz_record` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int DEFAULT NULL,
  `kp_name` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_correct` int NOT NULL,
  `answered_at` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `source` varchar(512) COLLATE utf8mb4_unicode_ci DEFAULT 'quiz',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=123 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_quiz_record`
--

/*!40000 ALTER TABLE `ai_quiz_record` DISABLE KEYS */;
INSERT INTO `ai_quiz_record` VALUES (107,3,1,'等价无穷小替换 / 听力主旨题',1,'2026-11-18 12:00:00','seed'),(108,3,1,'等价无穷小替换 / 听力主旨题',0,'2026-11-19 12:00:00','seed'),(109,3,1,'等价无穷小替换 / 听力主旨题',0,'2026-11-20 12:00:00','seed'),(110,3,1,'等价无穷小替换 / 听力主旨题',1,'2026-11-21 12:00:00','seed'),(111,3,1,'等价无穷小替换 / 听力主旨题',0,'2026-11-22 12:00:00','seed'),(112,3,1,'等价无穷小替换 / 听力主旨题',0,'2026-11-23 12:00:00','seed'),(113,3,1,'虚拟语气 / 作文三段式',1,'2026-11-18 12:00:00','seed'),(114,3,1,'虚拟语气 / 作文三段式',0,'2026-11-19 12:00:00','seed'),(115,3,1,'虚拟语气 / 作文三段式',1,'2026-11-20 12:00:00','seed'),(116,3,1,'虚拟语气 / 作文三段式',0,'2026-11-21 12:00:00','seed'),(117,3,1,'虚拟语气 / 作文三段式',0,'2026-11-22 12:00:00','seed'),(118,3,1,'四级高频词汇',1,'2026-11-18 12:00:00','seed'),(119,3,1,'四级高频词汇',1,'2026-11-19 12:00:00','seed'),(120,3,1,'四级高频词汇',0,'2026-11-20 12:00:00','seed'),(121,3,1,'四级高频词汇',1,'2026-11-21 12:00:00','seed'),(122,3,1,'四级高频词汇',1,'2026-11-22 12:00:00','seed');
/*!40000 ALTER TABLE `ai_quiz_record` ENABLE KEYS */;

--
-- Table structure for table `ai_sessions`
--

DROP TABLE IF EXISTS `ai_sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_sessions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_sessions`
--

/*!40000 ALTER TABLE `ai_sessions` DISABLE KEYS */;
INSERT INTO `ai_sessions` VALUES (1,3,'联调','2026-11-25 01:50:15'),(8,9,'1+1','2026-11-30 03:03:47'),(9,10,'1+1','2026-11-30 09:47:29'),(10,11,'四级听力怎么提分','2026-11-30 09:48:54'),(11,10,'新对话','2026-11-30 11:31:30'),(12,12,'新对话','2026-11-30 11:31:31'),(13,11,'新对话','2026-12-01 10:41:10'),(14,14,'新对话','2026-12-01 10:49:28');
/*!40000 ALTER TABLE `ai_sessions` ENABLE KEYS */;

--
-- Table structure for table `answers`
--

DROP TABLE IF EXISTS `answers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `answers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `question_id` int NOT NULL,
  `user_id` int NOT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_accepted` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `answers`
--

/*!40000 ALTER TABLE `answers` DISABLE KEYS */;
INSERT INTO `answers` VALUES (1,1,2,'建议先精读真题：每篇文章做完对答案后，逐句翻译并标出定位句。每天1篇，坚持两周会有明显提升。',0,'2026-11-23 11:25:59'),(2,2,10,'可以',0,'2026-11-30 11:08:48'),(3,3,11,'1',0,'2026-11-30 12:13:24'),(4,4,10,'111',0,'2026-12-01 10:47:31');
/*!40000 ALTER TABLE `answers` ENABLE KEYS */;

--
-- Table structure for table `comments`
--

DROP TABLE IF EXISTS `comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `comments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int NOT NULL,
  `parent_id` int DEFAULT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `like_count` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comments`
--

/*!40000 ALTER TABLE `comments` DISABLE KEYS */;
INSERT INTO `comments` VALUES (1,2,1,NULL,'评论共享已开启，欢迎同学们留言测试～',0,'2026-11-25 01:49:55'),(2,1,1,NULL,'你好，小聪',0,'2026-11-26 01:45:05'),(3,3,1,NULL,'你好',0,'2026-11-26 01:45:47'),(4,3,1,NULL,'',0,'2026-11-26 01:45:47'),(6,1,1,NULL,'你好，小桐',0,'2026-11-30 01:17:16'),(7,3,1,6,'hi',0,'2026-11-30 01:17:35'),(8,2,2,NULL,'你好，小桐',0,'2026-11-30 02:24:39'),(9,3,2,8,'hi',0,'2026-11-30 02:25:17'),(10,2,2,NULL,'你好，111',0,'2026-11-30 02:55:35'),(11,3,2,NULL,'1',0,'2026-11-30 02:55:49'),(12,3,2,10,'hello',0,'2026-11-30 02:56:08');
/*!40000 ALTER TABLE `comments` ENABLE KEYS */;

--
-- Table structure for table `course_categories`
--

DROP TABLE IF EXISTS `course_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `course_categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `sort_order` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `course_categories`
--

/*!40000 ALTER TABLE `course_categories` DISABLE KEYS */;
INSERT INTO `course_categories` VALUES (1,'考研','考研公共课与专业课',0,'2026-11-23 10:33:27'),(2,'四六级','英语四六级备考',0,'2026-11-23 10:33:27'),(3,'其他','其他技能课程',0,'2026-11-23 10:33:27');
/*!40000 ALTER TABLE `course_categories` ENABLE KEYS */;

--
-- Table structure for table `course_materials`
--

DROP TABLE IF EXISTS `course_materials`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `course_materials` (
  `id` int NOT NULL AUTO_INCREMENT,
  `course_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `file_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `file_url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `duration` int DEFAULT NULL,
  `sort_order` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `uploader_id` int DEFAULT NULL,
  `uploader_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `course_materials`
--

/*!40000 ALTER TABLE `course_materials` DISABLE KEYS */;
INSERT INTO `course_materials` VALUES (1,1,'四级听力精讲·芭比配音素材（B站）','video','https://www.bilibili.com/video/BV1j14y1u7ry/',2520,1,'2026-11-23 11:08:07',NULL,NULL),(3,1,'四级作文模板精讲','doc','courseware/四级作文模板精讲.docx',2300,3,'2026-11-23 11:08:07',NULL,NULL),(4,1,'翻译提分技巧','doc','https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf',2410,4,'2026-11-23 11:08:07',NULL,NULL),(5,1,'【练习题】四级听力配音素材练习题 → 自己在网上找听力资源','doc','courseware/四级听力配音素材练习题.docx',600,5,'2026-11-23 11:36:38',NULL,NULL),(6,1,'【课后作业】2020四级听力A部分新闻一（仅题目）→ 自己在网上找听力资源','doc','courseware/2020四级听力A部分新闻一-课后作业.docx',900,6,'2026-11-23 11:36:38',NULL,NULL),(11,1,'听力','doc','/uploads/materials/86f57c1bc3904ceda26252c6c5796e0c.docx',0,99,'2026-12-01 11:24:05',10,'xiaopan'),(12,1,'1','doc','/uploads/materials/1e2f3324510f44e980f7093d3d00f676.docx',0,99,'2026-12-01 11:25:17',14,'tongtong'),(13,1,'刘晓燕·四级急救班 全集（附讲义）B站','video','https://www.bilibili.com/video/BV1eM1dz5E2y/',38967,2,'2026-12-01 19:34:33',1,'admin');
/*!40000 ALTER TABLE `course_materials` ENABLE KEYS */;

--
-- Table structure for table `courses`
--

DROP TABLE IF EXISTS `courses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `courses` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `category_id` int DEFAULT NULL,
  `cover` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `outline` text COLLATE utf8mb4_unicode_ci,
  `free_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `student_count` int DEFAULT NULL,
  `rating_sum` int DEFAULT NULL,
  `rating_count` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `courses`
--

/*!40000 ALTER TABLE `courses` DISABLE KEYS */;
INSERT INTO `courses` VALUES (1,'大学英语四级 · 全程班','林佳音',2,'','听力、阅读、写作、翻译四大题型全覆盖，零基础到过级一站式备考。听力章节配套B站配音素材视频；练习题与课后作业请下载课程资料，听力音频需自己在网上找资源。','[{\"title\": \"第一章 听力\", \"lessons\": [{\"title\": \"四级听力精讲·芭比配音素材（B站）\", \"duration\": \"07:03\"}, {\"title\": \"刘晓燕·四级急救班 全集（附讲义）B站\", \"duration\": \"10:49:27\", \"isFree\": true}]}, {\"title\": \"第二章 写作与翻译\", \"lessons\": [{\"title\": \"四级作文模板精讲\", \"duration\": \"38:20\"}, {\"title\": \"翻译提分技巧\", \"duration\": \"40:10\"}]}, {\"title\": \"课后练习与作业\", \"lessons\": [{\"title\": \"【练习题】四级听力配音素材练习题 → 自己在网上找听力资源\", \"duration\": \"10:00\"}, {\"title\": \"【课后作业】2020四级听力A部分新闻一（仅题目）→ 自己在网上找听力资源\", \"duration\": \"15:00\"}]}]','free','online',112000,945,201,'2026-11-23 11:08:07','2026-12-01 19:34:33'),(2,'考研数学 · 高等数学全程班','李永华',1,'','覆盖高等数学全部考点，从基础概念到综合题型系统讲解，配套 30 年真题精讲与押题预测，适合基础薄弱、想冲高分的考研学子。','[{\"title\": \"第一章 函数与极限\", \"lessons\": [{\"title\": \"函数的概念与性质\", \"duration\": \"45:12\", \"isFree\": true}, {\"title\": \"极限的定义与计算\", \"duration\": \"52:30\", \"isFree\": true}, {\"title\": \"无穷小与等价代换\", \"duration\": \"38:20\", \"isFree\": false}]}, {\"title\": \"第二章 导数与微分\", \"lessons\": [{\"title\": \"导数定义与求导法则\", \"duration\": \"48:05\", \"isFree\": false}, {\"title\": \"高阶导数与微分\", \"duration\": \"40:18\", \"isFree\": false}]}, {\"title\": \"第三章 定积分\", \"lessons\": [{\"title\": \"定积分的概念与性质\", \"duration\": \"55:40\", \"isFree\": false}, {\"title\": \"换元积分法与分部积分\", \"duration\": \"46:22\", \"isFree\": false}]}]','paid','online',128600,11359,2318,'2026-09-12 00:00:00','2026-12-01 10:40:40'),(3,'考研数学 · 线性代数零基础入门','王建国',1,'','为零基础同学打造的线代入门课，从行列式、矩阵到特征值，用通俗易懂的方式讲透核心概念，免费开放。','[{\"title\": \"第一章 行列式\", \"lessons\": [{\"title\": \"二阶与三阶行列式\", \"duration\": \"32:10\", \"isFree\": true}, {\"title\": \"n 阶行列式的性质\", \"duration\": \"41:25\", \"isFree\": true}]}, {\"title\": \"第二章 矩阵\", \"lessons\": [{\"title\": \"矩阵运算\", \"duration\": \"36:50\", \"isFree\": true}, {\"title\": \"逆矩阵与伴随矩阵\", \"duration\": \"44:15\", \"isFree\": true}]}]','free','online',56200,4103,892,'2026-08-30 00:00:00','2026-11-30 09:25:33'),(4,'考研英语 · 阅读理解精讲','刘雅婷',1,'','精讲考研英语阅读理解命题规律，传授定位、同义替换、干扰项排除等解题技巧，配合近十年真题逐题解析。','[{\"title\": \"第一章 阅读方法论\", \"lessons\": [{\"title\": \"考研阅读命题规律\", \"duration\": \"40:00\", \"isFree\": true}, {\"title\": \"定位与同义替换技巧\", \"duration\": \"47:30\", \"isFree\": false}]}, {\"title\": \"第二章 真题精讲\", \"lessons\": [{\"title\": \"2018 年真题 Text1-Text2\", \"duration\": \"58:20\", \"isFree\": false}, {\"title\": \"2019 年真题 Text1-Text2\", \"duration\": \"56:45\", \"isFree\": false}]}]','paid','online',89000,8064,1680,'2026-09-05 00:00:00','2026-11-30 09:25:33'),(5,'考研英语 · 词汇 5500 速记','陈晓雯',1,'','用词根词缀 + 联想记忆法快速攻克考研核心 5500 词，每天 30 分钟高效背词，配套例句与自测。','[{\"title\": \"第一章 高频词根\", \"lessons\": [{\"title\": \"词根记忆法入门\", \"duration\": \"25:10\", \"isFree\": true}, {\"title\": \"高频词根串讲（一）\", \"duration\": \"33:40\", \"isFree\": true}]}, {\"title\": \"第二章 核心词汇\", \"lessons\": [{\"title\": \"核心词汇 1-500\", \"duration\": \"45:00\", \"isFree\": true}, {\"title\": \"核心词汇 501-1000\", \"duration\": \"45:20\", \"isFree\": true}]}]','free','online',41500,2880,640,'2026-07-20 00:00:00','2026-11-30 09:25:33'),(6,'考研政治 · 全程精讲','张思远',1,'','马原、毛中特、史纲、思修四大板块系统精讲，结合最新时政热点，冲刺阶段配肖四肖八逐题解析。','[{\"title\": \"第一章 马克思主义基本原理\", \"lessons\": [{\"title\": \"哲学基本问题\", \"duration\": \"50:00\", \"isFree\": true}, {\"title\": \"唯物辩证法\", \"duration\": \"55:30\", \"isFree\": false}]}, {\"title\": \"第二章 毛中特\", \"lessons\": [{\"title\": \"毛泽东思想\", \"duration\": \"48:10\", \"isFree\": false}, {\"title\": \"中国特色社会主义\", \"duration\": \"52:40\", \"isFree\": false}]}]','paid','online',76000,6674,1420,'2026-09-01 00:00:00','2026-11-30 09:25:33'),(7,'计算机考研 408 真题精讲','赵启铭',1,'','数据结构、计算机组成原理、操作系统、计算机网络四大科目真题逐题精讲，梳理高频考点与易错点。','[{\"title\": \"第一章 数据结构\", \"lessons\": [{\"title\": \"线性表与栈队列\", \"duration\": \"60:00\", \"isFree\": true}, {\"title\": \"树与图\", \"duration\": \"65:30\", \"isFree\": false}]}, {\"title\": \"第二章 操作系统\", \"lessons\": [{\"title\": \"进程与线程\", \"duration\": \"55:20\", \"isFree\": false}, {\"title\": \"内存管理\", \"duration\": \"58:40\", \"isFree\": false}]}]','paid','online',32000,4831,986,'2026-10-10 00:00:00','2026-11-30 09:25:33'),(8,'大学英语四级 · 听力专项突破','周雨桐',2,'','针对四级听力薄弱项专项突破，从词汇辨音、连读弱读到篇章听力，免费提供精听训练法。','[{\"title\": \"第一章 辨音基础\", \"lessons\": [{\"title\": \"连读与弱读\", \"duration\": \"30:00\", \"isFree\": true}, {\"title\": \"高频场景词汇\", \"duration\": \"35:40\", \"isFree\": true}]}]','free','online',28900,2288,520,'2026-08-15 00:00:00','2026-11-30 09:25:33'),(9,'大学英语六级 · 全程班','郑雅琴',2,'','六级难度提升明显，本课重点突破听力长对话、深度阅读与翻译，冲刺高分，配套模考系统。','[{\"title\": \"第一章 深度阅读\", \"lessons\": [{\"title\": \"仔细阅读解题思路\", \"duration\": \"48:00\", \"isFree\": true}, {\"title\": \"长难句精讲\", \"duration\": \"50:30\", \"isFree\": false}]}]','paid','online',54000,5428,1180,'2026-09-18 00:00:00','2026-11-30 09:25:33'),(10,'大学英语六级 · 翻译写作冲刺','吴文博',2,'','六级翻译写作考前冲刺，积累高级句型与热点话题表达，免费提供范文与模板批改。','[{\"title\": \"第一章 翻译\", \"lessons\": [{\"title\": \"文化类翻译热点\", \"duration\": \"40:00\", \"isFree\": true}, {\"title\": \"经济类翻译热点\", \"duration\": \"42:10\", \"isFree\": true}]}]','free','online',17600,1634,380,'2026-07-28 00:00:00','2026-11-30 09:25:33');
/*!40000 ALTER TABLE `courses` ENABLE KEYS */;

--
-- Table structure for table `favorites`
--

DROP TABLE IF EXISTS `favorites`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `favorites` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int NOT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `favorites`
--

/*!40000 ALTER TABLE `favorites` DISABLE KEYS */;
INSERT INTO `favorites` VALUES (1,2,1,'2026-11-23 11:10:48');
/*!40000 ALTER TABLE `favorites` ENABLE KEYS */;

--
-- Table structure for table `learning_progress`
--

DROP TABLE IF EXISTS `learning_progress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `learning_progress` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int NOT NULL,
  `material_id` int DEFAULT NULL,
  `progress` double DEFAULT NULL,
  `last_position` int DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `learning_progress`
--

/*!40000 ALTER TABLE `learning_progress` DISABLE KEYS */;
INSERT INTO `learning_progress` VALUES (1,3,1,1,25,1800,'2026-11-18 20:30:00'),(2,3,1,1,32,1500,'2026-11-19 20:30:00'),(3,3,1,1,34,900,'2026-11-20 20:30:00'),(4,3,1,1,40,1200,'2026-11-21 20:30:00'),(5,3,1,1,42,600,'2026-11-22 20:30:00'),(6,3,1,1,51,1500,'2026-11-23 20:30:00'),(7,3,1,1,55,900,'2026-11-24 20:30:00');
/*!40000 ALTER TABLE `learning_progress` ENABLE KEYS */;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `type` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content` text COLLATE utf8mb4_unicode_ci,
  `related_id` int DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;

--
-- Table structure for table `plan_tasks`
--

DROP TABLE IF EXISTS `plan_tasks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `plan_tasks` (
  `id` int NOT NULL AUTO_INCREMENT,
  `plan_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `resource_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `course_id` int DEFAULT NULL,
  `due_date` datetime DEFAULT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=585 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `plan_tasks`
--

/*!40000 ALTER TABLE `plan_tasks` DISABLE KEYS */;
INSERT INTO `plan_tasks` VALUES (1,1,'完成四级听力真题一套','精听 2024.6 真题，整理错题','https://www.w3schools.com/html/mov_bbb.mp4',NULL,'2026-11-23 00:00:00','pending','2026-11-23 11:22:47'),(2,1,'背诵四级高频词汇 50 个','用词书 App 复习',NULL,NULL,'2026-11-23 00:00:00','pending','2026-11-23 11:22:47'),(3,1,'练习四级作文一篇','话题：校园生活',NULL,NULL,'2026-11-24 00:00:00','pending','2026-11-23 11:22:47'),(9,3,'仔细阅读：先读题干再回原文定位','板块：阅读 › 仔细阅读｜限时做一篇仔细阅读，标出每题定位句','#/courses',1,'2026-11-24 00:00:00','pending','2026-11-24 22:42:28'),(10,3,'六级高频词：按话题分组记第一组','板块：单词 › 六级高频词｜背一组高频词并各写一个搭配例句','#/resources',1,'2026-11-25 00:00:00','pending','2026-11-24 22:42:28'),(11,3,'长对话：抓转折词与对话结尾信息','板块：听力 › 长对话｜听一段长对话，记下转折处与结尾要点','#/courses',1,'2026-11-26 00:00:00','pending','2026-11-24 22:42:28'),(12,3,'长难句拆解：先抓主干再挂修饰成分','板块：语法 › 长难句拆解｜拆解三个长句，划出主干与修饰','#/courses',1,'2026-11-27 00:00:00','pending','2026-11-24 22:42:28'),(13,3,'长篇阅读：段落主旨与题干关键词匹配','板块：阅读 › 长篇阅读｜做一篇长篇阅读，先概括每段主旨再匹配','#/courses',1,'2026-11-28 00:00:00','pending','2026-11-24 22:42:28'),(14,3,'同义替换：回顾本周词汇并整理替换对','板块：单词 › 同义替换｜把已记单词整理成同义替换小清单','#/report',1,'2026-11-29 00:00:00','pending','2026-11-24 22:42:28'),(15,4,'听力真题一套（精听）','用户自建：每天 60 分钟',NULL,1,'2026-11-19 00:00:00','done','2026-11-24 09:00:00'),(16,4,'背诵四级高频词汇 50 个','用户自建',NULL,1,'2026-11-20 00:00:00','done','2026-11-24 09:00:00'),(17,4,'练习四级作文一篇','用户自建',NULL,1,'2026-11-22 00:00:00','pending','2026-11-24 09:00:00'),(18,4,'翻译真题两篇','用户自建',NULL,1,'2026-11-23 00:00:00','pending','2026-11-24 09:00:00'),(19,4,'章节自测','用户自建',NULL,1,'2026-11-24 00:00:00','pending','2026-11-24 09:00:00'),(20,5,'数据表示与运算：梳理补码与浮点表示','板块：计算机组成原理 › 数据表示与运算｜梳理补码、移码与浮点数表示要点','#/courses',1,'2026-11-25 00:00:00','pending','2026-11-24 23:04:42'),(21,5,'数据表示与运算：定点加减法例题演练','板块：计算机组成原理 › 典型例题｜做定点加减与溢出判断的典型例题','#/courses',1,'2026-11-26 00:00:00','pending','2026-11-24 23:04:42'),(22,5,'存储系统与Cache：梳理层次与映射方式','板块：计算机组成原理 › 存储系统与Cache｜梳理存储层次、Cache 映射与替换策略','#/courses',1,'2026-11-28 00:00:00','pending','2026-11-24 23:04:42'),(23,5,'指令系统与流水线：梳理寻址与流水冲突','板块：计算机组成原理 › 指令系统与流水线｜梳理寻址方式与流水线冲突类型','#/courses',1,'2026-11-29 00:00:00','pending','2026-11-24 23:04:42'),(24,5,'错题复盘：整理本周错题并归因','板块：计算机组成原理 › 错题复盘｜整理本周错题，标注错因与对应知识点','#/report',1,'2026-12-01 00:00:00','pending','2026-11-24 23:04:42'),(25,6,'高频核心词：每日记核心词','板块：单词 › 高频核心词｜按高频词表记词并自测','#/resources',1,'2026-11-25 00:00:00','pending','2026-11-25 08:45:32'),(26,6,'从句结构：识别定语从句','板块：语法 › 从句结构｜学定语从句引导词与成分','#/courses',1,'2026-11-26 00:00:00','pending','2026-11-25 08:45:32'),(27,6,'短篇新闻：抓首尾句定主旨','板块：听力 › 短篇新闻｜听短新闻练首尾句抓主旨','#/courses',1,'2026-11-27 00:00:00','pending','2026-11-25 08:45:32'),(28,6,'高频核心词：回顾错词本','板块：单词 › 高频核心词｜复习错词并做同义替换','#/report',1,'2026-11-28 00:00:00','pending','2026-11-25 08:45:32'),(29,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-26 00:00:00','pending','2026-11-26 08:24:44'),(30,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-11-26 00:00:00','pending','2026-11-26 08:24:44'),(31,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-11-27 00:00:00','pending','2026-11-26 08:24:44'),(32,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-11-27 00:00:00','pending','2026-11-26 08:24:44'),(33,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-28 00:00:00','pending','2026-11-26 08:24:44'),(34,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-11-28 00:00:00','pending','2026-11-26 08:24:44'),(35,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-11-29 00:00:00','pending','2026-11-26 08:24:44'),(36,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-11-29 00:00:00','pending','2026-11-26 08:24:44'),(37,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-26 08:24:44'),(38,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-26 08:24:44'),(39,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-26 08:24:44'),(40,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-26 08:24:44'),(41,7,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-02 00:00:00','pending','2026-11-26 08:24:44'),(42,7,'听力：短篇新闻 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-26 08:24:44'),(43,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-03 00:00:00','pending','2026-11-26 08:24:44'),(44,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-03 00:00:00','pending','2026-11-26 08:24:44'),(45,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-26 08:24:44'),(46,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-26 08:24:44'),(47,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-26 08:24:44'),(48,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-26 08:24:44'),(49,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-06 00:00:00','pending','2026-11-26 08:24:44'),(50,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-06 00:00:00','pending','2026-11-26 08:24:44'),(51,7,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-26 08:24:44'),(52,7,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-26 08:24:44'),(53,7,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-26 08:24:44'),(54,7,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-26 08:24:44'),(55,7,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-09 00:00:00','pending','2026-11-26 08:24:44'),(56,7,'听力：长对话 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-09 00:00:00','pending','2026-11-26 08:24:44'),(57,7,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-26 08:24:44'),(58,7,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-26 08:24:44'),(59,7,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-26 08:24:44'),(60,7,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-26 08:24:44'),(61,7,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-26 08:24:44'),(62,7,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-26 08:24:44'),(63,7,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-26 08:24:44'),(64,7,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-26 08:24:44'),(65,7,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-26 08:24:44'),(66,7,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-26 08:24:44'),(67,7,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-15 00:00:00','pending','2026-11-26 08:24:44'),(68,7,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-15 00:00:00','pending','2026-11-26 08:24:44'),(69,7,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-16 00:00:00','pending','2026-11-26 08:24:44'),(70,7,'听力：数字与地点细节 · 本周自测（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-26 08:24:44'),(71,7,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-26 08:24:44'),(72,7,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-26 08:24:44'),(73,7,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-26 08:24:44'),(74,7,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-26 08:24:44'),(75,7,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-26 08:24:44'),(76,7,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-26 08:24:44'),(77,7,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-26 08:24:44'),(78,7,'听力：数字与地点细节 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-26 08:24:44'),(79,7,'听力：主旨与推断 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-21 00:00:00','pending','2026-11-26 08:24:44'),(80,7,'听力：短篇新闻 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-21 00:00:00','pending','2026-11-26 08:24:44'),(81,7,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-26 08:24:44'),(82,7,'听力：数字与地点细节 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-26 08:24:44'),(83,7,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-23 00:00:00','pending','2026-11-26 08:24:44'),(84,7,'听力：主旨与推断 · 本周自测（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-26 08:24:44'),(85,7,'听力：短篇新闻 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-26 08:24:44'),(86,7,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-26 08:24:44'),(87,7,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-25 00:00:00','pending','2026-11-26 08:24:44'),(88,7,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-25 00:00:00','pending','2026-11-26 08:24:44'),(89,9,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:33:36'),(90,9,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:33:36'),(91,9,'翻译：段落汉译英 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-30 11:33:36'),(92,9,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-01 00:00:00','pending','2026-11-30 11:33:36'),(93,9,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 11:33:36'),(94,9,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-02 00:00:00','pending','2026-11-30 11:33:36'),(95,9,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-03 00:00:00','pending','2026-11-30 11:33:36'),(96,9,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-03 00:00:00','pending','2026-11-30 11:33:36'),(97,9,'听力：听力篇章 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:33:36'),(98,9,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:33:36'),(99,9,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-30 11:33:36'),(100,9,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：基础期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-05 00:00:00','pending','2026-11-30 11:33:36'),(101,9,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 11:33:36'),(102,9,'听力：数字与地点细节 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-06 00:00:00','pending','2026-11-30 11:33:36'),(103,9,'翻译：时态与语态 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-30 11:33:36'),(104,9,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-07 00:00:00','pending','2026-11-30 11:33:36'),(105,9,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:33:36'),(106,9,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:33:36'),(107,9,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-09 00:00:00','pending','2026-11-30 11:33:36'),(108,9,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-09 00:00:00','pending','2026-11-30 11:33:36'),(109,9,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:33:36'),(110,9,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:33:36'),(111,9,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 11:33:36'),(112,9,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-11 00:00:00','pending','2026-11-30 11:33:36'),(113,9,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-30 11:33:36'),(114,9,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-12 00:00:00','pending','2026-11-30 11:33:36'),(115,9,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 11:33:36'),(116,9,'翻译：段落汉译英 · 本周自测（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-30 11:33:36'),(117,9,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:33:36'),(118,9,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:33:36'),(119,9,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-15 00:00:00','pending','2026-11-30 11:33:36'),(120,9,'课后练习与作业：典型例题 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-15 00:00:00','pending','2026-11-30 11:33:36'),(121,9,'听力：听力篇章 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-30 11:33:36'),(122,9,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-16 00:00:00','pending','2026-11-30 11:33:36'),(123,9,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-30 11:33:36'),(124,9,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：强化期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-17 00:00:00','pending','2026-11-30 11:33:36'),(125,9,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:33:36'),(126,9,'写作：高分句型 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:33:36'),(127,9,'翻译：时态与语态 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-30 11:33:36'),(128,9,'课后练习与作业：知识点梳理 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-19 00:00:00','pending','2026-11-30 11:33:36'),(129,9,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 11:33:36'),(130,9,'听力：主旨与推断 · 本周自测（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-30 11:33:36'),(131,9,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-21 00:00:00','pending','2026-11-30 11:33:36'),(132,9,'课后练习与作业：典型例题 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-21 00:00:00','pending','2026-11-30 11:33:36'),(133,9,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:33:36'),(134,9,'写作：常考话题模板 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:33:36'),(135,9,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 11:33:36'),(136,9,'课后练习与作业：知识点梳理 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-23 00:00:00','pending','2026-11-30 11:33:36'),(137,9,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:33:36'),(138,9,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:33:36'),(139,9,'翻译：段落汉译英 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-25 00:00:00','pending','2026-11-30 11:33:36'),(140,9,'课后练习与作业：典型例题 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-25 00:00:00','pending','2026-11-30 11:33:36'),(141,9,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 11:33:36'),(142,9,'写作：连接词与过渡 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-26 00:00:00','pending','2026-11-30 11:33:36'),(143,9,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 11:33:36'),(144,9,'翻译：中国文化词汇 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：翻译 › 中国文化词汇','#/course/7',7,'2026-12-27 00:00:00','pending','2026-11-30 11:33:36'),(145,9,'听力：听力篇章 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:33:36'),(146,9,'写作：三段式结构 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:33:36'),(147,9,'翻译：长句拆分 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 11:33:36'),(148,9,'课后练习与作业：错题复盘 · 错题复盘（3 道错题复盘）','阶段：冲刺期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-29 00:00:00','pending','2026-11-30 11:33:36'),(149,9,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 11:33:36'),(150,9,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 11:33:36'),(151,10,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:42:54'),(152,10,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:42:54'),(153,10,'翻译：段落汉译英 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-30 11:42:54'),(154,10,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-01 00:00:00','pending','2026-11-30 11:42:54'),(155,10,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 11:42:54'),(156,10,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-02 00:00:00','pending','2026-11-30 11:42:54'),(157,10,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-03 00:00:00','pending','2026-11-30 11:42:54'),(158,10,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-03 00:00:00','pending','2026-11-30 11:42:54'),(159,10,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:42:54'),(160,10,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:42:54'),(161,10,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-30 11:42:54'),(162,10,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：基础期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-05 00:00:00','pending','2026-11-30 11:42:54'),(163,10,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 11:42:54'),(164,10,'听力：主旨与推断 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-06 00:00:00','pending','2026-11-30 11:42:54'),(165,10,'翻译：时态与语态 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-30 11:42:54'),(166,10,'课后练习与作业：核心词自测 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：课后练习与作业 › 核心词自测','#/resources',1,'2026-12-07 00:00:00','pending','2026-11-30 11:42:54'),(167,10,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:42:54'),(168,10,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:42:54'),(169,10,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-09 00:00:00','pending','2026-11-30 11:42:54'),(170,10,'课后练习与作业：核心词自测 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：课后练习与作业 › 核心词自测','#/resources',1,'2026-12-09 00:00:00','pending','2026-11-30 11:42:54'),(171,10,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:42:54'),(172,10,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:42:54'),(173,10,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 11:42:54'),(174,10,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-11 00:00:00','pending','2026-11-30 11:42:54'),(175,10,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-30 11:42:54'),(176,10,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-12 00:00:00','pending','2026-11-30 11:42:54'),(177,10,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 11:42:54'),(178,10,'翻译：段落汉译英 · 本周自测（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-30 11:42:54'),(179,10,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:42:54'),(180,10,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:42:54'),(181,10,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-15 00:00:00','pending','2026-11-30 11:42:54'),(182,10,'课后练习与作业：知识点梳理 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-15 00:00:00','pending','2026-11-30 11:42:54'),(183,10,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-30 11:42:54'),(184,10,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-16 00:00:00','pending','2026-11-30 11:42:54'),(185,10,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-30 11:42:54'),(186,10,'课后练习与作业：典型例题 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-17 00:00:00','pending','2026-11-30 11:42:54'),(187,10,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:42:54'),(188,10,'写作：高分句型 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:42:54'),(189,10,'翻译：时态与语态 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-30 11:42:54'),(190,10,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：强化期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-19 00:00:00','pending','2026-11-30 11:42:54'),(191,10,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 11:42:54'),(192,10,'听力：短篇新闻 · 本周自测（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-30 11:42:54'),(193,10,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-21 00:00:00','pending','2026-11-30 11:42:54'),(194,10,'课后练习与作业：核心词自测 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：课后练习与作业 › 核心词自测','#/resources',1,'2026-12-21 00:00:00','pending','2026-11-30 11:42:54'),(195,10,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:42:54'),(196,10,'写作：常考话题模板 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:42:54'),(197,10,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 11:42:54'),(198,10,'课后练习与作业：核心词自测 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：课后练习与作业 › 核心词自测','#/resources',1,'2026-12-23 00:00:00','pending','2026-11-30 11:42:54'),(199,10,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:42:54'),(200,10,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:42:54'),(201,10,'翻译：段落汉译英 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-25 00:00:00','pending','2026-11-30 11:42:54'),(202,10,'课后练习与作业：典型例题 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-25 00:00:00','pending','2026-11-30 11:42:54'),(203,10,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 11:42:54'),(204,10,'写作：连接词与过渡 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-26 00:00:00','pending','2026-11-30 11:42:54'),(205,10,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 11:42:54'),(206,10,'翻译：中国文化词汇 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：翻译 › 中国文化词汇','#/course/7',7,'2026-12-27 00:00:00','pending','2026-11-30 11:42:54'),(207,10,'听力：数字与地点细节 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:42:54'),(208,10,'写作：三段式结构 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:42:54'),(209,10,'翻译：长句拆分 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 11:42:54'),(210,10,'课后练习与作业：知识点梳理 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-29 00:00:00','pending','2026-11-30 11:42:54'),(211,10,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 11:42:54'),(212,10,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 11:42:54'),(213,11,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:47:56'),(214,11,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 11:47:56'),(215,11,'翻译：段落汉译英 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-30 11:47:56'),(216,11,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-01 00:00:00','pending','2026-11-30 11:47:57'),(217,11,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 11:47:57'),(218,11,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-02 00:00:00','pending','2026-11-30 11:47:57'),(219,11,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-03 00:00:00','pending','2026-11-30 11:47:57'),(220,11,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-03 00:00:00','pending','2026-11-30 11:47:57'),(221,11,'听力：听力篇章 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:47:57'),(222,11,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 11:47:57'),(223,11,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-30 11:47:57'),(224,11,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：基础期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-05 00:00:00','pending','2026-11-30 11:47:57'),(225,11,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 11:47:57'),(226,11,'听力：数字与地点细节 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-06 00:00:00','pending','2026-11-30 11:47:57'),(227,11,'翻译：时态与语态 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-30 11:47:57'),(228,11,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-07 00:00:00','pending','2026-11-30 11:47:57'),(229,11,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:47:57'),(230,11,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 11:47:57'),(231,11,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-09 00:00:00','pending','2026-11-30 11:47:57'),(232,11,'课后练习与作业：典型例题 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-09 00:00:00','pending','2026-11-30 11:47:57'),(233,11,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:47:57'),(234,11,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 11:47:57'),(235,11,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 11:47:57'),(236,11,'课后练习与作业：知识点梳理 · 配套例题（1 组练习（限时））','阶段：基础期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-11 00:00:00','pending','2026-11-30 11:47:57'),(237,11,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-30 11:47:57'),(238,11,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-12 00:00:00','pending','2026-11-30 11:47:57'),(239,11,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 11:47:57'),(240,11,'翻译：段落汉译英 · 本周自测（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-30 11:47:57'),(241,11,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:47:57'),(242,11,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 11:47:57'),(243,11,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-15 00:00:00','pending','2026-11-30 11:47:57'),(244,11,'课后练习与作业：典型例题 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-15 00:00:00','pending','2026-11-30 11:47:57'),(245,11,'听力：听力篇章 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-30 11:47:57'),(246,11,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-16 00:00:00','pending','2026-11-30 11:47:57'),(247,11,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-30 11:47:57'),(248,11,'课后练习与作业：错题复盘 · 错题订正（3 道错题复盘）','阶段：强化期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-17 00:00:00','pending','2026-11-30 11:47:57'),(249,11,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:47:57'),(250,11,'写作：高分句型 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 11:47:57'),(251,11,'翻译：时态与语态 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-30 11:47:57'),(252,11,'课后练习与作业：知识点梳理 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-19 00:00:00','pending','2026-11-30 11:47:57'),(253,11,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 11:47:57'),(254,11,'听力：主旨与推断 · 本周自测（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-30 11:47:57'),(255,11,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-21 00:00:00','pending','2026-11-30 11:47:57'),(256,11,'课后练习与作业：典型例题 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-21 00:00:00','pending','2026-11-30 11:47:57'),(257,11,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:47:57'),(258,11,'写作：常考话题模板 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 11:47:57'),(259,11,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 11:47:57'),(260,11,'课后练习与作业：知识点梳理 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：课后练习与作业 › 知识点梳理','#/courses',1,'2026-12-23 00:00:00','pending','2026-11-30 11:47:57'),(261,11,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:47:57'),(262,11,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 11:47:57'),(263,11,'翻译：段落汉译英 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-25 00:00:00','pending','2026-11-30 11:47:57'),(264,11,'课后练习与作业：典型例题 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：课后练习与作业 › 典型例题','#/courses',1,'2026-12-25 00:00:00','pending','2026-11-30 11:47:57'),(265,11,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 11:47:57'),(266,11,'写作：连接词与过渡 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-26 00:00:00','pending','2026-11-30 11:47:57'),(267,11,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 11:47:57'),(268,11,'翻译：中国文化词汇 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：翻译 › 中国文化词汇','#/course/7',7,'2026-12-27 00:00:00','pending','2026-11-30 11:47:57'),(269,11,'听力：听力篇章 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 听力篇章','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:47:57'),(270,11,'写作：三段式结构 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 11:47:57'),(271,11,'翻译：长句拆分 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 11:47:57'),(272,11,'课后练习与作业：错题复盘 · 错题复盘（3 道错题复盘）','阶段：冲刺期｜板块：课后练习与作业 › 错题复盘','#/report',1,'2026-12-29 00:00:00','pending','2026-11-30 11:47:57'),(273,11,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 11:47:57'),(274,11,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 11:47:57'),(275,12,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-11-30 00:00:00','pending','2026-11-30 12:07:00'),(276,12,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-11-30 00:00:00','pending','2026-11-30 12:07:00'),(277,12,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-01 00:00:00','pending','2026-11-30 12:07:00'),(278,12,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-01 00:00:00','pending','2026-11-30 12:07:00'),(279,12,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 12:07:00'),(280,12,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-02 00:00:00','pending','2026-11-30 12:07:00'),(281,12,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-03 00:00:00','pending','2026-11-30 12:07:00'),(282,12,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-03 00:00:00','pending','2026-11-30 12:07:00'),(283,12,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 12:07:00'),(284,12,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-04 00:00:00','pending','2026-11-30 12:07:00'),(285,12,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-30 12:07:00'),(286,12,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-05 00:00:00','pending','2026-11-30 12:07:00'),(287,12,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 12:07:00'),(288,12,'单词：高频核心词 · 本周自测（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/course/8',8,'2026-12-06 00:00:00','pending','2026-11-30 12:07:00'),(289,12,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-30 12:07:00'),(290,12,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-07 00:00:00','pending','2026-11-30 12:07:00'),(291,12,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 12:07:00'),(292,12,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-08 00:00:00','pending','2026-11-30 12:07:00'),(293,12,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-09 00:00:00','pending','2026-11-30 12:07:00'),(294,12,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-09 00:00:00','pending','2026-11-30 12:07:00'),(295,12,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 12:07:00'),(296,12,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-10 00:00:00','pending','2026-11-30 12:07:00'),(297,12,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 12:07:00'),(298,12,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 12:07:00'),(299,12,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-12 00:00:00','pending','2026-11-30 12:07:00'),(300,12,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-12 00:00:00','pending','2026-11-30 12:07:00'),(301,12,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 12:07:00'),(302,12,'写作：三段式结构 · 本周自测（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-30 12:07:00'),(303,12,'听力：短篇新闻 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 12:07:00'),(304,12,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-14 00:00:00','pending','2026-11-30 12:07:00'),(305,12,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-15 00:00:00','pending','2026-11-30 12:07:00'),(306,12,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-15 00:00:00','pending','2026-11-30 12:07:00'),(307,12,'写作：高分句型 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-30 12:07:00'),(308,12,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-16 00:00:00','pending','2026-11-30 12:07:00'),(309,12,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-30 12:07:00'),(310,12,'写作：常考话题模板 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-17 00:00:00','pending','2026-11-30 12:07:00'),(311,12,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-18 00:00:00','pending','2026-11-30 12:07:00'),(312,12,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-18 00:00:00','pending','2026-11-30 12:07:00'),(313,12,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-30 12:07:00'),(314,12,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-19 00:00:00','pending','2026-11-30 12:07:00'),(315,12,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 12:07:00'),(316,12,'听力：短篇新闻 · 本周自测（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-30 12:07:00'),(317,12,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-21 00:00:00','pending','2026-11-30 12:07:00'),(318,12,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-21 00:00:00','pending','2026-11-30 12:07:00'),(319,12,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-22 00:00:00','pending','2026-11-30 12:07:00'),(320,12,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-22 00:00:00','pending','2026-11-30 12:07:00'),(321,12,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 12:07:00'),(322,12,'写作：高分句型 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 12:07:00'),(323,12,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-24 00:00:00','pending','2026-11-30 12:07:00'),(324,12,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-24 00:00:00','pending','2026-11-30 12:07:00'),(325,12,'写作：常考话题模板 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-25 00:00:00','pending','2026-11-30 12:07:00'),(326,12,'单词：高频核心词 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-25 00:00:00','pending','2026-11-30 12:07:00'),(327,12,'听力：短篇新闻 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 12:07:00'),(328,12,'写作：三段式结构 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 12:07:00'),(329,12,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 12:07:00'),(330,12,'单词：熟词僻义 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 熟词僻义','#/course/8',8,'2026-12-27 00:00:00','pending','2026-11-30 12:07:00'),(331,12,'写作：连接词与过渡 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-28 00:00:00','pending','2026-11-30 12:07:00'),(332,12,'单词：词组搭配 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-28 00:00:00','pending','2026-11-30 12:07:00'),(333,12,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 12:07:00'),(334,12,'写作：高分句型 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 12:07:00'),(335,12,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 12:07:00'),(336,12,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 12:07:00'),(338,13,'语法：从句结构 · 基础精讲（1 个语法点 + 10 分钟练习）','阶段：基础期｜板块：语法 › 从句结构','#/courses',1,'2026-11-30 00:00:00','pending','2026-11-30 17:46:46'),(339,13,'听力：短篇新闻 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-01 00:00:00','done','2026-11-30 17:46:46'),(340,13,'阅读：选词填空 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：阅读 › 选词填空','#/resources',1,'2026-12-01 00:00:00','pending','2026-11-30 17:46:46'),(341,13,'写作：三段式结构 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 17:46:46'),(342,13,'翻译：段落汉译英 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-02 00:00:00','pending','2026-11-30 17:46:46'),(343,13,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-03 00:00:00','pending','2026-11-30 17:46:46'),(344,13,'语法：非谓语动词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：语法 › 非谓语动词','#/resources',1,'2026-12-03 00:00:00','pending','2026-11-30 17:46:46'),(345,13,'听力：长对话 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 长对话','#/course/7',7,'2026-12-04 00:00:00','pending','2026-11-30 17:46:46'),(346,13,'阅读：长篇阅读匹配 · 基础精讲（2 篇阅读 + 生词整理）','阶段：基础期｜板块：阅读 › 长篇阅读匹配','#/courses',1,'2026-12-04 00:00:00','pending','2026-11-30 17:46:46'),(347,13,'写作：连接词与过渡 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-05 00:00:00','pending','2026-11-30 17:46:46'),(348,13,'翻译：中国文化词汇 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-05 00:00:00','pending','2026-11-30 17:46:46'),(349,13,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 17:46:46'),(350,13,'单词：词组搭配 · 本周自测（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/course/8',8,'2026-12-06 00:00:00','pending','2026-11-30 17:46:46'),(351,13,'听力：数字与地点细节 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-07 00:00:00','pending','2026-11-30 17:46:46'),(352,13,'阅读：仔细阅读 · 基础精讲（2 篇阅读 + 生词整理）','阶段：基础期｜板块：阅读 › 仔细阅读','#/courses',1,'2026-12-07 00:00:00','pending','2026-11-30 17:46:46'),(353,13,'写作：高分句型 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 17:46:46'),(354,13,'翻译：长句拆分 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-08 00:00:00','pending','2026-11-30 17:46:46'),(355,13,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-09 00:00:00','pending','2026-11-30 17:46:46'),(356,13,'语法：长难句拆解 · 基础精讲（1 个语法点 + 10 分钟练习）','阶段：基础期｜板块：语法 › 长难句拆解','#/courses',1,'2026-12-09 00:00:00','pending','2026-11-30 17:46:46'),(357,13,'听力：主旨与推断 · 基础精讲（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-10 00:00:00','pending','2026-11-30 17:46:46'),(358,13,'阅读：词义猜测 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：阅读 › 词义猜测','#/resources',1,'2026-12-10 00:00:00','pending','2026-11-30 17:46:46'),(359,13,'写作：常考话题模板 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 17:46:46'),(360,13,'翻译：时态与语态 · 基础精讲（1 篇 + 对照范文）','阶段：基础期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-11 00:00:00','pending','2026-11-30 17:46:46'),(361,13,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-12 00:00:00','pending','2026-11-30 17:46:46'),(362,13,'语法：时态与语态 · 基础精讲（1 个语法点 + 10 分钟练习）','阶段：基础期｜板块：语法 › 时态与语态','#/courses',1,'2026-12-12 00:00:00','pending','2026-11-30 17:46:46'),(363,13,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 17:46:46'),(364,13,'听力：短篇新闻 · 本周自测（2 篇精听 + 对答案）','阶段：基础期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-13 00:00:00','pending','2026-11-30 17:46:46'),(365,13,'写作：三段式结构 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 17:46:46'),(366,13,'翻译：段落汉译英 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-14 00:00:00','pending','2026-11-30 17:46:46'),(367,13,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-15 00:00:00','pending','2026-11-30 17:46:46'),(368,13,'语法：从句结构 · 专项刷题（1 个语法点 + 10 分钟练习）','阶段：强化期｜板块：语法 › 从句结构','#/courses',1,'2026-12-15 00:00:00','pending','2026-11-30 17:46:46'),(369,13,'听力：长对话 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 长对话','#/course/7',7,'2026-12-16 00:00:00','pending','2026-11-30 17:46:46'),(370,13,'阅读：选词填空 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：阅读 › 选词填空','#/resources',1,'2026-12-16 00:00:00','pending','2026-11-30 17:46:46'),(371,13,'写作：连接词与过渡 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-17 00:00:00','pending','2026-11-30 17:46:46'),(372,13,'翻译：中国文化词汇 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：翻译 › 中国文化词汇','#/resources',7,'2026-12-17 00:00:00','pending','2026-11-30 17:46:46'),(373,13,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-18 00:00:00','pending','2026-11-30 17:46:46'),(374,13,'语法：非谓语动词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：语法 › 非谓语动词','#/resources',1,'2026-12-18 00:00:00','pending','2026-11-30 17:46:46'),(375,13,'听力：数字与地点细节 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 数字与地点细节','#/course/7',7,'2026-12-19 00:00:00','pending','2026-11-30 17:46:46'),(376,13,'阅读：长篇阅读匹配 · 专项刷题（2 篇阅读 + 生词整理）','阶段：强化期｜板块：阅读 › 长篇阅读匹配','#/courses',1,'2026-12-19 00:00:00','pending','2026-11-30 17:46:46'),(377,13,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 17:46:46'),(378,13,'写作：高分句型 · 本周自测（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 高分句型','#/course/7',7,'2026-12-20 00:00:00','pending','2026-11-30 17:46:46'),(379,13,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-21 00:00:00','pending','2026-11-30 17:46:46'),(380,13,'语法：长难句拆解 · 专项刷题（1 个语法点 + 10 分钟练习）','阶段：强化期｜板块：语法 › 长难句拆解','#/courses',1,'2026-12-21 00:00:00','pending','2026-11-30 17:46:46'),(381,13,'听力：主旨与推断 · 专项刷题（2 篇精听 + 对答案）','阶段：强化期｜板块：听力 › 主旨与推断','#/course/7',7,'2026-12-22 00:00:00','pending','2026-11-30 17:46:46'),(382,13,'阅读：仔细阅读 · 专项刷题（2 篇阅读 + 生词整理）','阶段：强化期｜板块：阅读 › 仔细阅读','#/courses',1,'2026-12-22 00:00:00','pending','2026-11-30 17:46:46'),(383,13,'写作：常考话题模板 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：写作 › 常考话题模板','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 17:46:46'),(384,13,'翻译：长句拆分 · 专项刷题（1 篇 + 对照范文）','阶段：强化期｜板块：翻译 › 长句拆分','#/course/7',7,'2026-12-23 00:00:00','pending','2026-11-30 17:46:46'),(385,13,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-24 00:00:00','pending','2026-11-30 17:46:46'),(386,13,'语法：时态与语态 · 专项刷题（1 个语法点 + 10 分钟练习）','阶段：强化期｜板块：语法 › 时态与语态','#/courses',1,'2026-12-24 00:00:00','pending','2026-11-30 17:46:46'),(387,13,'听力：短篇新闻 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 短篇新闻','#/course/7',7,'2026-12-25 00:00:00','pending','2026-11-30 17:46:46'),(388,13,'阅读：词义猜测 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：阅读 › 词义猜测','#/resources',1,'2026-12-25 00:00:00','pending','2026-11-30 17:46:46'),(389,13,'写作：三段式结构 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：写作 › 三段式结构','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 17:46:46'),(390,13,'翻译：时态与语态 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 时态与语态','#/course/7',7,'2026-12-26 00:00:00','pending','2026-11-30 17:46:46'),(391,13,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 17:46:46'),(392,13,'单词：熟词僻义 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 熟词僻义','#/course/8',8,'2026-12-27 00:00:00','pending','2026-11-30 17:46:46'),(393,13,'听力：长对话 · 真题限时（2 篇精听 + 对答案）','阶段：冲刺期｜板块：听力 › 长对话','#/course/7',7,'2026-12-28 00:00:00','pending','2026-11-30 17:46:46'),(394,13,'阅读：选词填空 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：阅读 › 选词填空','#/resources',1,'2026-12-28 00:00:00','pending','2026-11-30 17:46:46'),(395,13,'写作：连接词与过渡 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：写作 › 连接词与过渡','#/resources',7,'2026-12-29 00:00:00','pending','2026-11-30 17:46:46'),(396,13,'翻译：段落汉译英 · 真题限时（1 篇 + 对照范文）','阶段：冲刺期｜板块：翻译 › 段落汉译英','#/course/7',7,'2026-12-29 00:00:00','pending','2026-11-30 17:46:46'),(397,13,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 17:46:46'),(398,13,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 17:46:46'),(399,14,'数学：极限与连续 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数学 › 极限与连续','#/course/1',1,'2026-11-30 00:00:00','pending','2026-11-30 19:32:24'),(400,14,'数据结构：线性表与栈队列 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据结构 › 线性表与栈队列','#/course/6',6,'2026-11-30 00:00:00','pending','2026-11-30 19:32:24'),(401,14,'计算机组成原理：数据表示 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机组成原理 › 数据表示','#/course/6',6,'2026-12-01 00:00:00','pending','2026-11-30 19:32:24'),(402,14,'计算机网络：分层模型 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机网络 › 分层模型','#/course/6',6,'2026-12-01 00:00:00','pending','2026-11-30 19:32:24'),(403,14,'操作系统：进程与线程 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：操作系统 › 进程与线程','#/course/6',6,'2026-12-02 00:00:00','pending','2026-11-30 19:32:24'),(404,14,'数据库：关系模型 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据库 › 关系模型','#/course/6',6,'2026-12-02 00:00:00','pending','2026-11-30 19:32:24'),(405,14,'数学：一元函数微分学 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数学 › 一元函数微分学','#/course/1',1,'2026-12-03 00:00:00','pending','2026-11-30 19:32:24'),(406,14,'数据结构：树与二叉树 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据结构 › 树与二叉树','#/course/6',6,'2026-12-03 00:00:00','pending','2026-11-30 19:32:24'),(407,14,'计算机组成原理：存储系统 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机组成原理 › 存储系统','#/course/6',6,'2026-12-04 00:00:00','pending','2026-11-30 19:32:24'),(408,14,'计算机网络：可靠传输 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机网络 › 可靠传输','#/course/6',6,'2026-12-04 00:00:00','pending','2026-11-30 19:32:24'),(409,14,'操作系统：调度与同步 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：操作系统 › 调度与同步','#/course/6',6,'2026-12-05 00:00:00','pending','2026-11-30 19:32:24'),(410,14,'数据库：SQL 与范式 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据库 › SQL 与范式','#/course/6',6,'2026-12-05 00:00:00','pending','2026-11-30 19:32:24'),(411,14,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-06 00:00:00','pending','2026-11-30 19:32:24'),(412,14,'数学：一元函数积分学 · 本周自测（1 组练习（限时））','阶段：基础期｜板块：数学 › 一元函数积分学','#/course/1',1,'2026-12-06 00:00:00','pending','2026-11-30 19:32:24'),(413,14,'计算机组成原理：指令系统 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机组成原理 › 指令系统','#/course/6',6,'2026-12-07 00:00:00','pending','2026-11-30 19:32:24'),(414,14,'计算机网络：路由与交换 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机网络 › 路由与交换','#/course/6',6,'2026-12-07 00:00:00','pending','2026-11-30 19:32:24'),(415,14,'操作系统：内存管理 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：操作系统 › 内存管理','#/course/6',6,'2026-12-08 00:00:00','pending','2026-11-30 19:32:24'),(416,14,'数据库：事务与并发 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据库 › 事务与并发','#/course/6',6,'2026-12-08 00:00:00','pending','2026-11-30 19:32:24'),(417,14,'数学：矩阵与行列式 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数学 › 矩阵与行列式','#/course/1',1,'2026-12-09 00:00:00','pending','2026-11-30 19:32:24'),(418,14,'数据结构：图与最短路径 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据结构 › 图与最短路径','#/course/6',6,'2026-12-09 00:00:00','pending','2026-11-30 19:32:24'),(419,14,'计算机组成原理：CPU 与流水线 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机组成原理 › CPU 与流水线','#/course/6',6,'2026-12-10 00:00:00','pending','2026-11-30 19:32:24'),(420,14,'计算机网络：应用层协议 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：计算机网络 › 应用层协议','#/course/6',6,'2026-12-10 00:00:00','pending','2026-11-30 19:32:24'),(421,14,'操作系统：文件系统 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：操作系统 › 文件系统','#/course/6',6,'2026-12-11 00:00:00','pending','2026-11-30 19:32:24'),(422,14,'数据库：关系模型 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据库 › 关系模型','#/course/6',6,'2026-12-11 00:00:00','pending','2026-11-30 19:32:24'),(423,14,'数学：随机变量与分布 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数学 › 随机变量与分布','#/course/1',1,'2026-12-12 00:00:00','pending','2026-11-30 19:32:24'),(424,14,'数据结构：查找与排序 · 基础精讲（15 分钟精讲）','阶段：基础期｜板块：数据结构 › 查找与排序','#/course/6',6,'2026-12-12 00:00:00','pending','2026-11-30 19:32:24'),(425,14,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-13 00:00:00','pending','2026-11-30 19:32:24'),(426,14,'计算机组成原理：数据表示 · 本周自测（1 组练习（限时））','阶段：基础期｜板块：计算机组成原理 › 数据表示','#/course/6',6,'2026-12-13 00:00:00','pending','2026-11-30 19:32:24'),(427,14,'操作系统：进程与线程 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：操作系统 › 进程与线程','#/course/6',6,'2026-12-14 00:00:00','pending','2026-11-30 19:32:24'),(428,14,'数据库：SQL 与范式 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据库 › SQL 与范式','#/course/6',6,'2026-12-14 00:00:00','pending','2026-11-30 19:32:24'),(429,14,'数学：高等数学 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数学 › 高等数学','#/course/1',1,'2026-12-15 00:00:00','pending','2026-11-30 19:32:24'),(430,14,'数据结构：线性表与栈队列 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据结构 › 线性表与栈队列','#/course/6',6,'2026-12-15 00:00:00','pending','2026-11-30 19:32:24'),(431,14,'计算机组成原理：存储系统 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机组成原理 › 存储系统','#/course/6',6,'2026-12-16 00:00:00','pending','2026-11-30 19:32:24'),(432,14,'计算机网络：分层模型 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机网络 › 分层模型','#/course/6',6,'2026-12-16 00:00:00','pending','2026-11-30 19:32:24'),(433,14,'操作系统：调度与同步 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：操作系统 › 调度与同步','#/course/6',6,'2026-12-17 00:00:00','pending','2026-11-30 19:32:24'),(434,14,'数据库：事务与并发 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据库 › 事务与并发','#/course/6',6,'2026-12-17 00:00:00','pending','2026-11-30 19:32:24'),(435,14,'数学：极限与连续 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数学 › 极限与连续','#/course/1',1,'2026-12-18 00:00:00','pending','2026-11-30 19:32:24'),(436,14,'数据结构：树与二叉树 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据结构 › 树与二叉树','#/course/6',6,'2026-12-18 00:00:00','pending','2026-11-30 19:32:24'),(437,14,'计算机组成原理：指令系统 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机组成原理 › 指令系统','#/course/6',6,'2026-12-19 00:00:00','pending','2026-11-30 19:32:24'),(438,14,'计算机网络：可靠传输 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机网络 › 可靠传输','#/course/6',6,'2026-12-19 00:00:00','pending','2026-11-30 19:32:24'),(439,14,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-20 00:00:00','pending','2026-11-30 19:32:24'),(440,14,'操作系统：内存管理 · 本周自测（1 组练习（限时））','阶段：强化期｜板块：操作系统 › 内存管理','#/course/6',6,'2026-12-20 00:00:00','pending','2026-11-30 19:32:24'),(441,14,'数学：一元函数微分学 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数学 › 一元函数微分学','#/course/1',1,'2026-12-21 00:00:00','pending','2026-11-30 19:32:24'),(442,14,'数据结构：图与最短路径 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据结构 › 图与最短路径','#/course/6',6,'2026-12-21 00:00:00','pending','2026-11-30 19:32:24'),(443,14,'计算机组成原理：CPU 与流水线 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机组成原理 › CPU 与流水线','#/course/6',6,'2026-12-22 00:00:00','pending','2026-11-30 19:32:24'),(444,14,'计算机网络：路由与交换 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：计算机网络 › 路由与交换','#/course/6',6,'2026-12-22 00:00:00','pending','2026-11-30 19:32:24'),(445,14,'操作系统：文件系统 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：操作系统 › 文件系统','#/course/6',6,'2026-12-23 00:00:00','pending','2026-11-30 19:32:24'),(446,14,'数据库：关系模型 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据库 › 关系模型','#/course/6',6,'2026-12-23 00:00:00','pending','2026-11-30 19:32:24'),(447,14,'数学：一元函数积分学 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数学 › 一元函数积分学','#/course/1',1,'2026-12-24 00:00:00','pending','2026-11-30 19:32:24'),(448,14,'数据结构：查找与排序 · 专项刷题（1 组练习（限时））','阶段：强化期｜板块：数据结构 › 查找与排序','#/course/6',6,'2026-12-24 00:00:00','pending','2026-11-30 19:32:24'),(449,14,'计算机组成原理：数据表示 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：计算机组成原理 › 数据表示','#/course/6',6,'2026-12-25 00:00:00','pending','2026-11-30 19:32:24'),(450,14,'计算机网络：应用层协议 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：计算机网络 › 应用层协议','#/course/6',6,'2026-12-25 00:00:00','pending','2026-11-30 19:32:24'),(451,14,'操作系统：进程与线程 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：操作系统 › 进程与线程','#/course/6',6,'2026-12-26 00:00:00','pending','2026-11-30 19:32:24'),(452,14,'数据库：SQL 与范式 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：数据库 › SQL 与范式','#/course/6',6,'2026-12-26 00:00:00','pending','2026-11-30 19:32:24'),(453,14,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-27 00:00:00','pending','2026-11-30 19:32:24'),(454,14,'数学：矩阵与行列式 · 本周自测（1 组练习（限时））','阶段：冲刺期｜板块：数学 › 矩阵与行列式','#/course/1',1,'2026-12-27 00:00:00','pending','2026-11-30 19:32:24'),(455,14,'计算机组成原理：存储系统 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：计算机组成原理 › 存储系统','#/course/6',6,'2026-12-28 00:00:00','pending','2026-11-30 19:32:24'),(456,14,'计算机网络：分层模型 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：计算机网络 › 分层模型','#/course/6',6,'2026-12-28 00:00:00','pending','2026-11-30 19:32:24'),(457,14,'操作系统：调度与同步 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：操作系统 › 调度与同步','#/course/6',6,'2026-12-29 00:00:00','pending','2026-11-30 19:32:24'),(458,14,'数据库：事务与并发 · 真题限时（1 组练习（限时））','阶段：冲刺期｜板块：数据库 › 事务与并发','#/course/6',6,'2026-12-29 00:00:00','pending','2026-11-30 19:32:24'),(459,14,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-30 00:00:00','pending','2026-11-30 19:32:25'),(460,14,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-30 00:00:00','pending','2026-11-30 19:32:25'),(523,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-01 00:00:00','pending','2026-12-01 19:26:13'),(524,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-01 00:00:00','pending','2026-12-01 19:26:13'),(525,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-02 00:00:00','pending','2026-12-01 19:26:13'),(526,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-02 00:00:00','pending','2026-12-01 19:26:13'),(527,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-03 00:00:00','pending','2026-12-01 19:26:13'),(528,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-03 00:00:00','pending','2026-12-01 19:26:13'),(529,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-04 00:00:00','pending','2026-12-01 19:26:13'),(530,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-04 00:00:00','pending','2026-12-01 19:26:13'),(531,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-05 00:00:00','pending','2026-12-01 19:26:13'),(532,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-05 00:00:00','pending','2026-12-01 19:26:13'),(533,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-06 00:00:00','pending','2026-12-01 19:26:13'),(534,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-06 00:00:00','pending','2026-12-01 19:26:13'),(535,17,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-07 00:00:00','pending','2026-12-01 19:26:13'),(536,17,'单词：高频核心词 · 本周自测（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/course/8',8,'2026-12-07 00:00:00','pending','2026-12-01 19:26:13'),(537,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-08 00:00:00','pending','2026-12-01 19:26:13'),(538,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-08 00:00:00','pending','2026-12-01 19:26:13'),(539,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-09 00:00:00','pending','2026-12-01 19:26:13'),(540,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-09 00:00:00','pending','2026-12-01 19:26:13'),(541,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-10 00:00:00','pending','2026-12-01 19:26:13'),(542,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-10 00:00:00','pending','2026-12-01 19:26:13'),(543,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-11 00:00:00','pending','2026-12-01 19:26:13'),(544,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-11 00:00:00','pending','2026-12-01 19:26:13'),(545,17,'单词：熟词僻义 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-12 00:00:00','pending','2026-12-01 19:26:13'),(546,17,'单词：词组搭配 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-12 00:00:00','pending','2026-12-01 19:26:13'),(547,17,'单词：同义替换 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 同义替换','#/resources',8,'2026-12-13 00:00:00','pending','2026-12-01 19:26:13'),(548,17,'单词：高频核心词 · 词汇精讲（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-13 00:00:00','pending','2026-12-01 19:26:13'),(549,17,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：基础期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-14 00:00:00','pending','2026-12-01 19:26:13'),(550,17,'单词：熟词僻义 · 本周自测（20 个词 + 5 个搭配）','阶段：基础期｜板块：单词 › 熟词僻义','#/course/8',8,'2026-12-14 00:00:00','pending','2026-12-01 19:26:13'),(551,17,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-15 00:00:00','pending','2026-12-01 19:26:13'),(552,17,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-15 00:00:00','pending','2026-12-01 19:26:13'),(553,17,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-16 00:00:00','pending','2026-12-01 19:26:13'),(554,17,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-16 00:00:00','pending','2026-12-01 19:26:13'),(555,17,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-17 00:00:00','pending','2026-12-01 19:26:13'),(556,17,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-17 00:00:00','pending','2026-12-01 19:26:13'),(557,17,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-18 00:00:00','pending','2026-12-01 19:26:13'),(558,17,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-18 00:00:00','pending','2026-12-01 19:26:13'),(559,17,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-19 00:00:00','pending','2026-12-01 19:26:13'),(560,17,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-19 00:00:00','pending','2026-12-01 19:26:13'),(561,17,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-20 00:00:00','pending','2026-12-01 19:26:13'),(562,17,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-20 00:00:00','pending','2026-12-01 19:26:13'),(563,17,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：强化期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-21 00:00:00','pending','2026-12-01 19:26:13'),(564,17,'单词：词组搭配 · 本周自测（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/course/8',8,'2026-12-21 00:00:00','pending','2026-12-01 19:26:13'),(565,17,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-22 00:00:00','pending','2026-12-01 19:26:13'),(566,17,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-22 00:00:00','pending','2026-12-01 19:26:13'),(567,17,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-23 00:00:00','pending','2026-12-01 19:26:13'),(568,17,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-23 00:00:00','pending','2026-12-01 19:26:13'),(569,17,'单词：同义替换 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 同义替换','#/resources',8,'2026-12-24 00:00:00','pending','2026-12-01 19:26:13'),(570,17,'单词：高频核心词 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-24 00:00:00','pending','2026-12-01 19:26:13'),(571,17,'单词：熟词僻义 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-25 00:00:00','pending','2026-12-01 19:26:13'),(572,17,'单词：词组搭配 · 词汇强化（20 个词 + 5 个搭配）','阶段：强化期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-25 00:00:00','pending','2026-12-01 19:26:13'),(573,17,'单词：同义替换 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 同义替换','#/resources',8,'2026-12-26 00:00:00','pending','2026-12-01 19:26:13'),(574,17,'单词：高频核心词 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-26 00:00:00','pending','2026-12-01 19:26:13'),(575,17,'单词：熟词僻义 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-27 00:00:00','pending','2026-12-01 19:26:13'),(576,17,'单词：词组搭配 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-27 00:00:00','pending','2026-12-01 19:26:13'),(577,17,'本周错题复盘 · 错题归因 + 重做（3 道错题复盘）','阶段：冲刺期｜板块：阶段复盘 › 错题复盘','#/report',1,'2026-12-28 00:00:00','pending','2026-12-01 19:26:13'),(578,17,'单词：同义替换 · 本周自测（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 同义替换','#/course/8',8,'2026-12-28 00:00:00','pending','2026-12-01 19:26:13'),(579,17,'单词：高频核心词 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 高频核心词','#/resources',8,'2026-12-29 00:00:00','pending','2026-12-01 19:26:13'),(580,17,'单词：熟词僻义 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 熟词僻义','#/resources',8,'2026-12-29 00:00:00','pending','2026-12-01 19:26:13'),(581,17,'单词：词组搭配 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 词组搭配','#/resources',8,'2026-12-30 00:00:00','pending','2026-12-01 19:26:13'),(582,17,'单词：同义替换 · 高频词速记（20 个词 + 5 个搭配）','阶段：冲刺期｜板块：单词 › 同义替换','#/resources',8,'2026-12-30 00:00:00','pending','2026-12-01 19:26:13'),(583,17,'考前最后一轮：错题与高频考点 · 错题复盘（3 道错题复盘）','阶段：考前冲刺｜板块：考前冲刺 › 错题与高频考点','#/report',1,'2026-12-31 00:00:00','pending','2026-12-01 19:26:13'),(584,17,'考试流程与时间分配 · 考前速记（1 节资料）','阶段：考前冲刺｜板块：考前冲刺 › 考试流程与时间分配','#/resources',1,'2026-12-31 00:00:00','pending','2026-12-01 19:26:13');
/*!40000 ALTER TABLE `plan_tasks` ENABLE KEYS */;

--
-- Table structure for table `questions`
--

DROP TABLE IF EXISTS `questions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `questions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int DEFAULT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_solved` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `questions`
--

/*!40000 ALTER TABLE `questions` DISABLE KEYS */;
INSERT INTO `questions` VALUES (1,2,NULL,'四级听力怎么提分？','听力一直是弱项，求高效训练方法',0,'2026-11-23 11:22:47'),(2,11,NULL,'你们看得到吗','你们看得到吗',0,'2026-11-30 11:08:35'),(3,10,NULL,'你可以看见吗','1',0,'2026-11-30 12:12:41'),(4,11,NULL,'打招呼','hi',0,'2026-12-01 10:47:11');
/*!40000 ALTER TABLE `questions` ENABLE KEYS */;

--
-- Table structure for table `ratings`
--

DROP TABLE IF EXISTS `ratings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ratings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `course_id` int NOT NULL,
  `score` int NOT NULL,
  `comment` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ratings`
--

/*!40000 ALTER TABLE `ratings` DISABLE KEYS */;
INSERT INTO `ratings` VALUES (1,3,1,5,'你好','2026-11-25 00:42:35'),(2,1,1,5,'你好，小桐','2026-11-26 01:45:05'),(3,2,2,5,'你好，111','2026-11-30 02:24:39'),(4,3,2,5,'1','2026-11-30 02:55:49'),(5,10,2,5,'1','2026-11-30 12:11:59'),(6,13,2,5,'hello','2026-12-01 10:40:40');
/*!40000 ALTER TABLE `ratings` ENABLE KEYS */;

--
-- Table structure for table `study_plans`
--

DROP TABLE IF EXISTS `study_plans`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `study_plans` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `source` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `start_date` datetime DEFAULT NULL,
  `end_date` datetime DEFAULT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `study_plans`
--

/*!40000 ALTER TABLE `study_plans` DISABLE KEYS */;
INSERT INTO `study_plans` VALUES (1,2,'四级 30 天冲刺计划','manual','2026-11-23 00:00:00',NULL,'active','2026-11-23 11:22:47'),(3,4,'六级夯实基础：阅读优先的四周起步计划','ai','2026-11-24 00:00:00','2026-12-12 00:00:00','archived','2026-11-24 22:42:28'),(4,3,'【演示】用户自建计划（每日 60 分钟）','manual','2026-11-24 00:00:00','2026-12-31 00:00:00','active','2026-11-24 09:00:00'),(5,4,'计算机组成原理·考研夯实基础 7 天计划','ai','2026-11-24 00:00:00','2026-12-12 00:00:00','archived','2026-11-24 23:04:42'),(6,4,'四级夯实基础周计划','ai','2026-11-25 00:00:00','2026-12-12 00:00:00','active','2026-11-25 08:45:32'),(7,1,'四级听力 30 天夯实基础计划','ai','2026-11-26 00:00:00','2026-12-25 00:00:00','active','2026-11-26 08:24:44'),(8,2,'数学','manual','2026-11-04 00:00:00','2026-11-18 00:00:00','active','2026-11-30 02:25:49'),(9,3,'CET4 四板块 31 天夯实基础计划（听力·写作·翻译·课后练习）','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 11:33:36'),(10,3,'四级核心词汇 31 天融合提升计划','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 11:42:54'),(11,3,'四级词汇一周复习落地计划（听力·写作·翻译·课后练习）','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 11:47:56'),(12,10,'四级31天夯实基础计划','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 12:07:00'),(13,11,'四级31天夯实基础计划（单词优先）','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 17:46:46'),(14,12,'考研计算机 31 天夯实基础计划（数学优先）','ai','2026-11-30 00:00:00','2026-12-30 00:00:00','active','2026-11-30 19:32:24'),(17,14,'四级单词 31 天夯实基础计划','ai','2026-12-01 00:00:00','2026-12-31 00:00:00','active','2026-12-01 19:26:13');
/*!40000 ALTER TABLE `study_plans` ENABLE KEYS */;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `hashed_password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `real_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `avatar` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin',NULL,'$2b$12$G8mOgSdYfg1VgXKSl9WBJu3M61V931NXXcnszjFv5.iHfh6jrkMHC','系统管理员',NULL,'admin',1,'2026-11-23 10:33:27'),(2,'teacher',NULL,'$2b$12$On.dKrMuooIkKSgyhXyGx.7R4aKhI1DFVjsQ5/yYibmMW2TLeE.Ke','示例讲师',NULL,'teacher',1,'2026-11-23 10:33:27'),(3,'student','student@example.com','$2b$12$Pezdw2LXHLvnQYKgqpn6xuR53H3E.1kCC1FjJC5Mv7aCi5LjwPgQi','张同学',NULL,'student',1,'2026-11-23 11:25:39'),(4,'legacy_student',NULL,'$2b$12$syP9XvmfSHLTuSL6wwHZYebF5x8hvy1HNm0aRBNre5U0AcubpLaRa',NULL,NULL,'student',1,'2026-11-25 03:19:53'),(9,'222',NULL,'$2b$12$E/EzuAsJ6x5Hf9eLmhmhrOr5i.gxg.9LkNKbPw6XOiNe6pluOBavm',NULL,NULL,'student',1,'2026-11-30 03:03:18'),(10,'xiaopan',NULL,'$2b$12$7yQSlDdOqkG1M4lJPoKRxO9zvGSjNnsGSin6T4aiAnQ6ejYH6nvXG',NULL,NULL,'student',1,'2026-11-30 03:19:28'),(11,'tong',NULL,'$2b$12$vl2veucfWE8a1IOGJkplQ.mlKQrx5QbH2kwRtliR0zVZUjLj/2aOi',NULL,NULL,'student',1,'2026-11-30 03:20:12'),(12,'宫廷玉液酒',NULL,'$2b$12$QV5zoWmHtuSXCJDDypmSXOJVQQwW1NYrNUYphCTJtG3N7.OJ5Gwm6',NULL,NULL,'student',1,'2026-11-30 11:31:09'),(13,'晚风',NULL,'$2b$12$/pWFvmPFnCTf0sZRFyIt8OrrpvfPx4R2OMMoLw2Tn0E/Q1UOGWWh2',NULL,NULL,'student',1,'2026-12-01 10:40:18'),(14,'tongtong',NULL,'$2b$12$i5wTUBNw/UrZkhXdZjcTX.AtXXBIIh5.eHgYZ9wz8398a2naq.03C',NULL,NULL,'student',1,'2026-12-01 10:48:57'),(15,'tongtong',NULL,'$2b$12$TqOkYc7azQrKz0aIar5cGeWkZISHKvzVdr5yEPoXIo7toFlXJhx0.',NULL,NULL,'student',1,'2026-12-01 10:48:57');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-01 19:44:14
