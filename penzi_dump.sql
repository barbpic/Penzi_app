-- MySQL dump 10.13  Distrib 9.3.0, for Win64 (x86_64)
--
-- Host: localhost    Database: penzi_db
-- ------------------------------------------------------
-- Server version	9.3.0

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
-- Table structure for table `interests`
--

DROP TABLE IF EXISTS `interests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `interests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `requester_id` int NOT NULL,
  `target_id` int NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `status` varchar(20) DEFAULT 'pending',
  PRIMARY KEY (`id`),
  KEY `requester_id` (`requester_id`),
  KEY `target_id` (`target_id`),
  CONSTRAINT `interests_ibfk_1` FOREIGN KEY (`requester_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `interests_ibfk_2` FOREIGN KEY (`target_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `interests`
--

LOCK TABLES `interests` WRITE;
/*!40000 ALTER TABLE `interests` DISABLE KEYS */;
INSERT INTO `interests` VALUES (1,18,15,'2025-07-18 09:11:20','yes'),(2,26,27,'2025-07-18 09:22:21','no'),(3,18,18,'2025-07-18 09:26:04','pending'),(4,18,18,'2025-07-18 09:50:26','pending'),(5,42,41,'2025-07-18 12:28:40','yes'),(6,25,42,'2025-07-24 09:59:31','yes'),(7,24,26,'2025-07-29 10:23:40','no'),(8,45,27,'2025-07-29 12:24:40','yes'),(9,46,26,'2025-07-29 12:35:46','no'),(10,1,16,'2025-07-30 09:40:49','yes'),(11,16,26,'2025-07-30 09:43:04','pending'),(12,16,26,'2025-07-30 09:43:34','pending'),(13,16,26,'2025-07-30 09:43:53','pending'),(14,16,26,'2025-07-30 09:56:49','pending'),(15,47,25,'2025-07-30 10:01:04','pending'),(16,1,26,'2025-07-30 12:50:04','yes'),(17,26,1,'2025-07-30 12:51:11','pending');
/*!40000 ALTER TABLE `interests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `match_requests`
--

DROP TABLE IF EXISTS `match_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `match_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `min_age` int DEFAULT NULL,
  `max_age` int DEFAULT NULL,
  `town` varchar(100) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `match_requests_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=39 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `match_requests`
--

LOCK TABLES `match_requests` WRITE;
/*!40000 ALTER TABLE `match_requests` DISABLE KEYS */;
INSERT INTO `match_requests` VALUES (1,39,20,30,'mombasa','2025-07-16 09:19:44'),(2,37,21,35,'nairobi','2025-07-16 09:47:50'),(3,37,20,60,'nairobi','2025-07-16 09:48:17'),(4,40,20,30,'mombasa','2025-07-16 12:28:48'),(5,40,20,30,'nairobi','2025-07-16 12:29:12'),(6,40,20,30,'mombasa','2025-07-16 12:29:36'),(7,1,20,60,'mombasa','2025-07-16 12:38:00'),(8,1,20,50,'kisumu','2025-07-17 07:09:37'),(9,39,20,70,'nairobi','2025-07-17 07:31:55'),(10,1,200,30,'nairobi','2025-07-17 08:02:04'),(11,1,20,30,'nairobi','2025-07-17 08:02:10'),(12,24,20,50,'nairobi','2025-07-17 08:21:43'),(13,14,20,50,'NAIROBI','2025-07-17 08:23:06'),(14,1,20,50,'MOMBASA','2025-07-17 08:26:29'),(15,21,20,30,'mombasa','2025-07-17 10:05:27'),(16,24,20,50,'NAIROBI','2025-07-17 10:21:20'),(17,15,20,30,'KISUMU','2025-07-17 10:30:19'),(18,18,20,40,'MOMBASA','2025-07-17 10:35:27'),(19,25,20,70,'MOMBASA','2025-07-17 12:09:30'),(20,19,20,30,'kisumu','2025-07-17 12:43:14'),(21,18,20,25,'nairobi','2025-07-17 12:45:46'),(22,41,20,40,'nairobi','2025-07-18 06:35:15'),(23,22,20,30,'NAIROBI','2025-07-18 08:03:29'),(24,18,20,30,'nairobi','2025-07-18 09:10:56'),(25,26,20,40,'KISUMU','2025-07-18 09:22:11'),(26,42,20,30,'mombasa','2025-07-18 12:28:15'),(27,42,20,30,'nairobi','2025-07-18 12:28:30'),(28,43,20,30,'nairobi','2025-07-21 09:09:07'),(29,25,20,50,'mombasa','2025-07-24 09:59:21'),(30,44,20,40,'nairobi','2025-07-29 10:28:09'),(31,45,20,30,'kisumu','2025-07-29 12:24:12'),(32,46,18,50,'mombasa','2025-07-29 12:33:06'),(33,1,20,60,'nairobi','2025-07-30 09:39:58'),(34,47,20,40,'mombasa','2025-07-30 10:00:45'),(35,48,20,30,'mombasa','2025-07-30 11:39:42'),(36,48,20,30,'mombasa','2025-07-30 11:39:51'),(37,48,20,30,'mombasa','2025-07-30 11:40:32'),(38,1,20,30,'nairobi','2025-07-30 12:49:50');
/*!40000 ALTER TABLE `match_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `phone` varchar(15) NOT NULL,
  `message` text NOT NULL,
  `seen` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (1,'254734167892','Barbie Logan has accepted your interest request!',0,'2025-07-18 09:13:03'),(2,'254769190440','Marsai Martin has declined your interest request.',0,'2025-07-18 09:23:30'),(3,'254744908765','Belinda Mercy has accepted your interest request!',0,'2025-07-18 12:29:59'),(4,'25','Andrew Nyakundi has accepted your interest request!',0,'2025-07-24 10:00:58'),(5,'24','Kenya Barris has declined your interest request.',0,'2025-07-29 12:21:01'),(6,'45','Marsai Martin has accepted your interest request!',0,'2025-07-29 12:26:02'),(7,'46','Kenya Barris has declined your interest request.',0,'2025-07-30 08:27:31'),(8,'1','Bradley Enos has accepted your interest request!',0,'2025-07-30 09:41:32'),(9,'1','Kenya Barris has accepted your interest request!',0,'2025-07-30 12:50:57');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `potential_matches`
--

DROP TABLE IF EXISTS `potential_matches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `potential_matches` (
  `id` int NOT NULL AUTO_INCREMENT,
  `request_id` int NOT NULL,
  `user_id` int NOT NULL,
  `sent` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id`),
  KEY `request_id` (`request_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `potential_matches_ibfk_1` FOREIGN KEY (`request_id`) REFERENCES `match_requests` (`id`),
  CONSTRAINT `potential_matches_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=107 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `potential_matches`
--

LOCK TABLES `potential_matches` WRITE;
/*!40000 ALTER TABLE `potential_matches` DISABLE KEYS */;
INSERT INTO `potential_matches` VALUES (1,1,28,0),(2,1,31,0),(3,2,26,0),(4,2,2,0),(5,3,2,0),(6,3,26,0),(7,3,24,0),(8,3,30,0),(9,3,22,0),(10,3,16,0),(11,5,15,0),(12,5,1,0),(13,5,33,0),(14,5,21,0),(15,7,28,0),(16,7,31,0),(17,7,23,0),(18,7,17,0),(19,8,36,0),(20,8,18,0),(21,8,29,0),(22,9,30,0),(23,9,2,0),(24,9,16,0),(25,9,26,0),(26,9,22,0),(27,9,24,0),(28,11,26,0),(29,11,2,0),(30,12,15,0),(31,12,1,0),(32,12,21,0),(33,12,33,0),(34,12,34,0),(35,13,22,0),(36,13,16,0),(37,13,26,0),(38,13,2,0),(39,14,31,0),(40,14,28,0),(41,14,17,0),(42,15,28,0),(43,15,31,0),(44,16,34,0),(45,16,15,0),(46,16,1,0),(47,16,33,0),(48,16,21,0),(49,17,18,0),(50,18,25,0),(51,18,20,0),(52,19,28,0),(53,19,17,0),(54,19,23,0),(55,19,31,0),(56,20,18,0),(57,21,1,0),(58,22,26,0),(59,22,22,0),(60,22,2,0),(61,23,33,0),(62,23,41,0),(63,23,15,0),(64,23,21,0),(65,23,1,0),(66,24,33,0),(67,24,41,0),(68,24,1,0),(69,24,15,0),(70,24,21,0),(71,25,39,0),(72,25,27,0),(73,25,3,0),(74,25,14,0),(75,27,41,0),(76,27,33,0),(77,27,1,0),(78,27,15,0),(79,27,21,0),(80,28,1,0),(81,28,15,0),(82,28,33,0),(83,28,21,0),(84,28,41,0),(85,29,31,0),(86,29,17,0),(87,29,42,0),(88,29,28,0),(89,30,22,0),(90,30,2,0),(91,30,26,0),(92,31,27,0),(93,31,3,0),(94,32,20,0),(95,32,25,0),(96,33,24,0),(97,33,2,0),(98,33,26,0),(99,33,30,0),(100,33,22,0),(101,33,16,0),(102,34,20,0),(103,34,25,0),(104,38,2,0),(105,38,26,0),(106,38,48,0);
/*!40000 ALTER TABLE `potential_matches` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sessions`
--

DROP TABLE IF EXISTS `sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sessions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `phone_number` varchar(20) NOT NULL,
  `message` text NOT NULL,
  `response` text NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sessions`
--

LOCK TABLES `sessions` WRITE;
/*!40000 ALTER TABLE `sessions` DISABLE KEYS */;
/*!40000 ALTER TABLE `sessions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `phone` varchar(20) NOT NULL,
  `name` varchar(100) DEFAULT NULL,
  `age` int DEFAULT NULL,
  `gender` enum('Male','Female') DEFAULT NULL,
  `county` varchar(100) DEFAULT NULL,
  `town` varchar(100) DEFAULT NULL,
  `level_of_education` varchar(100) DEFAULT NULL,
  `profession` varchar(100) DEFAULT NULL,
  `marital_status` varchar(50) DEFAULT NULL,
  `religion` varchar(100) DEFAULT NULL,
  `ethnicity` varchar(100) DEFAULT NULL,
  `self_description` text,
  `registration_stage` enum('details','description','complete') DEFAULT 'details',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `phone` (`phone`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'254712345678','Alex Teal',24,'Female','nairobi','nairobi','diploma','chef','single','christian','Ethiopian','kind , athletic , loving','complete','2025-07-14 11:29:56'),(2,'254744789045','Abdul Mohamed',30,'Male','nairobi','nairobi','phd','engineer','single','muslim','kenyan','kind , athletic , loving','complete','2025-07-14 12:53:00'),(3,'254733679845','Naomi Cambell',30,'Female','kisumu','kisumu','lmasters','entrepreneur','divorceds','rchristian','kenyan','self-driven,beautiful,kind','complete','2025-07-14 16:28:05'),(14,'254784126900','Kate Catter',40,'Female','kisumu','kisumu','bachelors','engineer','divorced','christian','kenyan','short, talkertive,kind','complete','2025-07-14 21:24:54'),(15,'254712456789','Barbie Logan',26,'Female','nairobi','nairobi','masters','lecturer','single','christian','south african','ambitious,dedicated,clever','complete','2025-07-14 21:24:54'),(16,'254778364726','Bradley Enos',50,'Male','nairobi','nairobi','diploma','mechanic','single','christian','kenyan','loving, caring ,happy','complete','2025-07-14 21:24:54'),(17,'254735678967','Jimmy Andrew',39,'Male','mombasa','mombasa','bachelors','developer','divorced','christian','ugandan','God-fearing,dedicated ,loving','complete','2025-07-14 21:24:54'),(18,'254734167892','Felix King',22,'Male','kisumu','kisumu','bachelors','entrepreneur','single','christian','tanzanian','gentle ,funny,hardworking','complete','2025-07-14 21:24:54'),(19,'254787364578','Eliza Mary',45,'Female','kisumu','kisumu','bachelors','manager','single','christian','kenyan','helpful,dedicated ,caring','complete','2025-07-14 21:24:54'),(20,'254763567849','Heaven Lucky',34,'Female','mombasa','mombasa','diploma','tailor','widowed','christian','kenyan','gentle ,funny,hardworking','complete','2025-07-14 21:24:54'),(21,'254790645728','Brenda Smith',27,'Female','nairobi','nairobi','masters','senior manager','single','christian','kenyan','loving ,adventurous,wholesome','complete','2025-07-14 21:24:54'),(22,'254765738928','Tate Matthew',37,'Male','nairobi','nairobi','phd','lecturer','divorced','christian','kenyan','strong ,fun,intelligent','complete','2025-07-14 21:24:54'),(23,'254763791828','Kelly James',60,'Male','mombasa','mombasa','bachelors','critic','single','christian','kenyan','tall, dark and handsome','complete','2025-07-14 21:24:54'),(24,'254722291216','Charles Miruka',54,'Male','nairobi','nairobi','bachelors','accountant','single','christian','kenyan','family guy,loving,caring','complete','2025-07-14 21:24:54'),(25,'254722992423','Rukia Kenny',33,'Female','mombasa','mombasa','diploma','writer','single','christian','kenyan','creative ,brave,compassionate','complete','2025-07-14 21:24:54'),(26,'254769190440','Kenya Barris',29,'Male','nairobi','nairobi','phd','journalist','divorced','christian','kenyan','kind , loving , caring','complete','2025-07-14 21:24:54'),(27,'254715051305','Marsai Martin',23,'Female','kisumu','kisumu','masters','author','single','christian','kenyan','plump , clever , hardworking','complete','2025-07-14 21:24:54'),(28,'254754678203','Kennedy Kimani',25,'Male','mombasa','mombasa','bachelors','singer','single','christian','kenyan','tall, dark and handsome','complete','2025-07-14 21:24:54'),(29,'254782849182','Bobby Otieno',36,'Male','kisumu','kisumu','bachelors','artist','widowed','christian','kenyan','gentle ,funny,hardworking','complete','2025-07-14 21:24:54'),(30,'254793843678','Jonny Mathenge',56,'Male','nairobi','nairobi','diploma','software engineer','single','christian','kenyan','strong ,fun,intelligent','complete','2025-07-14 21:24:54'),(31,'254722778940','Moses Matogi',21,'Male','mombasa','mombasa','masters','professor','single','christian','kenyan','kind , clever , loving','complete','2025-07-14 21:28:53'),(33,'254755783278','Grace Mercy',30,'Female','nairobi','nairobi','bachelors','teacher','single','christian','ugandan','tall , dark and lovely','complete','2025-07-15 07:38:26'),(34,'254755687890','Wendy',45,'Female','nairobi','nairobi','diploma','chef','single','christian','kenyan','lovely , kind','complete','2025-07-15 08:15:49'),(35,'254734188900','Chris Reed',39,'Male','nakuru','nakuru','diploma','waiter','divorced','christian','nigerian','kind , fair','complete','2025-07-15 11:42:13'),(36,'254768190440','Fredrick Seed',45,'Male','kisumu','kisumu','bachelors','accountant','single','christian','kenyan','kind','complete','2025-07-15 13:07:43'),(37,'254702207012','judy',21,'Female','Nairobi','juja','undergraduate','farmer','single','christian','kikuyu','polite,patientandhumble','complete','2025-07-15 13:52:24'),(39,'254734598090','Nicole Kamau',34,'Female','kisumu','kisumu','diploma','hr','divorced','none','kikuyu','heavenly','complete','2025-07-16 08:28:45'),(40,'254765880990','Harry Kibet',27,'Male','narok','narok','DIPLOMA','FARMER','SINGLE','NONE','KENYAN','loving','complete','2025-07-16 12:27:35'),(41,'254788793455','Belinda Mercy',25,'Female','nairobi','nairobi','diploma','waitress','single','christian','luo','loving , kind','complete','2025-07-18 06:34:10'),(42,'254744908765','Andrew Nyakundi',40,'Male','mombasa','mombasa','phd','mechatronics','single','christian','kisii','wise ,rich,able','complete','2025-07-18 12:26:40'),(43,'254768345654','Sam',20,'Male','machakos','machakos','bachelors','developer','single','christian','Kenyan','kind , compassionate','complete','2025-07-21 09:08:01'),(44,'254712345578','maribel kamau',30,'Female','nairobi','nairobi','phd','chef','divorced','none','kenyan','loving, beautiful','complete','2025-07-29 10:26:45'),(45,'254734567890','nathan',23,'Male','kisumu','kisumu','diploma','baker','single','none','kenyan','loving dad, caretaker','complete','2025-07-29 12:22:50'),(46,'254797534476','antonio',67,'Male','nairobi','nairobi','phd','engineer','single','christian','kamba','Bora anapumua','complete','2025-07-29 12:30:32'),(47,'254723678956','Norman Allan',30,'Male','mombasa','mombasa','doctorate','consultant','divorced','christian','kikuyu','healthy,kind ,smart','complete','2025-07-30 09:59:11'),(48,'254708462058','sam peter',21,'Male','nairobi','nairobi','bachelors','fullstack developer ','single','christian','kamba','clever, hardworking,creative','complete','2025-07-30 11:37:26');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-08-01 18:24:36
