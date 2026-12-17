CREATE DATABASE IF NOT EXISTS technova_exam_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE technova_exam_db;

CREATE TABLE IF NOT EXISTS admins (
  admin_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  email VARCHAR(160) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS students (
  student_id VARCHAR(40) PRIMARY KEY,
  full_name VARCHAR(160) NOT NULL,
  department VARCHAR(100) NOT NULL,
  academic_year VARCHAR(30) DEFAULT '',
  section VARCHAR(20) DEFAULT '',
  email VARCHAR(160) DEFAULT '',
  phone_number VARCHAR(30) DEFAULT '',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS examinations (
  exam_id VARCHAR(40) PRIMARY KEY,
  examination_name VARCHAR(200) NOT NULL,
  subject VARCHAR(160) NOT NULL,
  examination_date DATE NOT NULL,
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  department VARCHAR(100) DEFAULT 'All Departments',
  examination_type VARCHAR(50) DEFAULT 'Semester',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CHECK (end_time > start_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS examination_halls (
  hall_id VARCHAR(40) PRIMARY KEY,
  hall_name VARCHAR(160) NOT NULL,
  building_name VARCHAR(120) NOT NULL,
  floor VARCHAR(80) DEFAULT '',
  capacity INT NOT NULL,
  total_rows INT NOT NULL,
  total_columns INT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CHECK (capacity > 0),
  CHECK (total_rows > 0 AND total_columns > 0 AND total_rows * total_columns >= capacity)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS exam_eligible_students (
  eligibility_id INT AUTO_INCREMENT PRIMARY KEY,
  exam_id VARCHAR(40) NOT NULL,
  student_id VARCHAR(40) NOT NULL,
  UNIQUE KEY uq_exam_eligible_student (exam_id, student_id),
  CONSTRAINT fk_eligible_exam FOREIGN KEY (exam_id) REFERENCES examinations(exam_id) ON DELETE CASCADE,
  CONSTRAINT fk_eligible_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS seat_allocations (
  allocation_id INT AUTO_INCREMENT PRIMARY KEY,
  exam_id VARCHAR(40) NOT NULL,
  student_id VARCHAR(40) NOT NULL,
  hall_id VARCHAR(40) NOT NULL,
  seat_number INT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_exam_student (exam_id, student_id),
  UNIQUE KEY uq_exam_hall_seat (exam_id, hall_id, seat_number),
  KEY ix_alloc_exam (exam_id),
  CONSTRAINT fk_alloc_exam FOREIGN KEY (exam_id) REFERENCES examinations(exam_id) ON DELETE CASCADE,
  CONSTRAINT fk_alloc_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE RESTRICT,
  CONSTRAINT fk_alloc_hall FOREIGN KEY (hall_id) REFERENCES examination_halls(hall_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS activity_logs (
  log_id INT AUTO_INCREMENT PRIMARY KEY,
  action VARCHAR(120) NOT NULL,
  details TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
