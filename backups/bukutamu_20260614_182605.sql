-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: bukutamu_petik
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `bukutamu_petik`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `bukutamu_petik` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `bukutamu_petik`;

--
-- Table structure for table `kunjungan`
--

DROP TABLE IF EXISTS `kunjungan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `kunjungan` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `no_ktp` varchar(32) NOT NULL,
  `nama_tamu` varchar(150) NOT NULL,
  `foto` varchar(255) DEFAULT NULL,
  `klasifikasi` enum('lembaga','pribadi') NOT NULL,
  `keperluan` text DEFAULT NULL,
  `staf_id` int(11) DEFAULT NULL,
  `staf_nama` varchar(150) DEFAULT NULL,
  `jam_masuk` datetime NOT NULL,
  `jam_checkout` datetime DEFAULT NULL,
  `keterangan` text DEFAULT NULL,
  `dibuat` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_ktp` (`no_ktp`),
  KEY `idx_masuk` (`jam_masuk`),
  KEY `idx_checkout` (`jam_checkout`),
  KEY `fk_staf` (`staf_id`),
  CONSTRAINT `fk_staf` FOREIGN KEY (`staf_id`) REFERENCES `staf` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `kunjungan`
--

LOCK TABLES `kunjungan` WRITE;
/*!40000 ALTER TABLE `kunjungan` DISABLE KEYS */;
INSERT INTO `kunjungan` VALUES (1,'321501240090005','Ridho Firdaus Lubis','321501240090005_20260614_124526.jpg','pribadi','berkunjung ponakan',NULL,'Direktur','2026-06-14 12:45:00','2026-06-14 12:45:36','','2026-06-14 05:45:26'),(2,'32150246294356','Fardhan','32150246294356_20260614_124650.jpg','pribadi','berkunjung anak',NULL,'Direktur','2026-06-14 12:50:00','2026-06-14 12:47:01','','2026-06-14 05:46:50');
/*!40000 ALTER TABLE `kunjungan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `staf`
--

DROP TABLE IF EXISTS `staf`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `staf` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(120) NOT NULL,
  `jabatan` varchar(120) DEFAULT NULL,
  `aktif` tinyint(1) NOT NULL DEFAULT 1,
  `dibuat` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `staf`
--

LOCK TABLES `staf` WRITE;
/*!40000 ALTER TABLE `staf` DISABLE KEYS */;
INSERT INTO `staf` VALUES (1,'Direktur','Pimpinan',1,'2026-06-14 11:25:08'),(2,'Kepengasuhan','Kepengasuhan',1,'2026-06-14 11:25:08'),(3,'Kurikulum','Akademik',1,'2026-06-14 11:25:08'),(4,'Dosen PPL','Dosen',1,'2026-06-14 11:25:08'),(5,'Dosen DM','Dosen',1,'2026-06-14 11:25:08'),(6,'K3','Keamanan & Keselamatan',1,'2026-06-14 11:25:08');
/*!40000 ALTER TABLE `staf` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'bukutamu_petik'
--

--
-- Dumping routines for database 'bukutamu_petik'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-06-14 18:26:05
