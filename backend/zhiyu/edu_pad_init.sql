-- Pad 端作业/考试/任务初始化表
-- 幂等脚本：可在 MySQL 5.7+/8.0 上重复执行，已存在的表/列自动跳过

CREATE TABLE IF NOT EXISTS edu_homework (
  homework_id BIGINT NOT NULL AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  content TEXT,
  class_name VARCHAR(100) DEFAULT NULL,
  teacher_id BIGINT NOT NULL,
  teacher_name VARCHAR(100) DEFAULT NULL,
  due_time DATETIME DEFAULT NULL,
  status VARCHAR(20) DEFAULT 'PUBLISHED',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (homework_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_homework_submission (
  submission_id BIGINT NOT NULL AUTO_INCREMENT,
  homework_id BIGINT NOT NULL,
  student_id BIGINT NOT NULL,
  student_name VARCHAR(100) DEFAULT NULL,
  answer_content TEXT,
  submit_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  score INT DEFAULT NULL,
  feedback VARCHAR(500) DEFAULT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (submission_id),
  UNIQUE KEY uk_homework_student (homework_id, student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_exam (
  exam_id BIGINT NOT NULL AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  class_name VARCHAR(100) DEFAULT NULL,
  teacher_id BIGINT NOT NULL,
  teacher_name VARCHAR(100) DEFAULT NULL,
  exam_time DATETIME DEFAULT NULL,
  total_score INT DEFAULT 100,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (exam_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_exam_score (
  score_id BIGINT NOT NULL AUTO_INCREMENT,
  exam_id BIGINT NOT NULL,
  student_id BIGINT NOT NULL,
  student_name VARCHAR(100) DEFAULT NULL,
  score INT DEFAULT NULL,
  remark VARCHAR(500) DEFAULT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (score_id),
  UNIQUE KEY uk_exam_student (exam_id, student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_teacher_task (
  task_id BIGINT NOT NULL AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  content TEXT,
  teacher_id BIGINT NOT NULL,
  teacher_name VARCHAR(100) DEFAULT NULL,
  due_time DATETIME DEFAULT NULL,
  status VARCHAR(20) DEFAULT 'TODO',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (task_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_forum_post (
  post_id BIGINT NOT NULL AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  content TEXT,
  author_id BIGINT NOT NULL,
  author_name VARCHAR(100) DEFAULT NULL,
  author_role VARCHAR(20) DEFAULT NULL,
  target_role VARCHAR(20) DEFAULT 'ALL',
  class_name VARCHAR(50) DEFAULT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (post_id),
  KEY idx_forum_post_create_time (create_time),
  KEY idx_forum_post_target_role (target_role),
  KEY idx_forum_post_class_name (class_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_forum_reply (
  reply_id BIGINT NOT NULL AUTO_INCREMENT,
  post_id BIGINT NOT NULL,
  content TEXT,
  author_id BIGINT NOT NULL,
  author_name VARCHAR(100) DEFAULT NULL,
  author_role VARCHAR(20) DEFAULT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (reply_id),
  KEY idx_forum_reply_post_id (post_id),
  KEY idx_forum_reply_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_forum_read_state (
  user_id BIGINT NOT NULL,
  last_read_time DATETIME DEFAULT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS edu_user_class_profile (
  user_id BIGINT NOT NULL,
  role_key VARCHAR(20) NOT NULL,
  grade_no INT NOT NULL,
  class_no INT NOT NULL,
  class_name VARCHAR(50) NOT NULL,
  head_teacher TINYINT(1) DEFAULT 0,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT NULL,
  PRIMARY KEY (user_id),
  KEY idx_profile_class_name (class_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 为 student_performance 补充班级字段（MySQL 不支持 ADD COLUMN IF NOT EXISTS，
-- 改用 information_schema 判断 + 动态 SQL，列已存在则跳过）
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'student_performance' AND COLUMN_NAME = 'grade_no');
SET @ddl = IF(@col_exists = 0,
  'ALTER TABLE student_performance ADD COLUMN grade_no INT DEFAULT NULL',
  'SELECT ''grade_no already exists'' AS msg');
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'student_performance' AND COLUMN_NAME = 'class_no');
SET @ddl = IF(@col_exists = 0,
  'ALTER TABLE student_performance ADD COLUMN class_no INT DEFAULT NULL',
  'SELECT ''class_no already exists'' AS msg');
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'student_performance' AND COLUMN_NAME = 'class_name');
SET @ddl = IF(@col_exists = 0,
  'ALTER TABLE student_performance ADD COLUMN class_name VARCHAR(50) DEFAULT NULL',
  'SELECT ''class_name already exists'' AS msg');
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;