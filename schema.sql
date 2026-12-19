-- ============================================================
-- ATTENDANCE MANAGEMENT SYSTEM - MYSQL DBMS SCHEMA
-- Course: Database Management Systems (DBMS Project)
-- Database Engine: MySQL
-- ============================================================

CREATE DATABASE IF NOT EXISTS attendance_db;
USE attendance_db;

-- ------------------------------------------------------------
-- Table 1: departments
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table 2: students
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    roll_no VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    department_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
);

-- ------------------------------------------------------------
-- Table 3: attendance
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS attendance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late') NOT NULL DEFAULT 'Present',
    remarks VARCHAR(255) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    UNIQUE KEY unique_student_date (student_id, date)
);

-- Indexes for optimized query execution
CREATE INDEX idx_attendance_date ON attendance(date);
CREATE INDEX idx_attendance_student ON attendance(student_id);

-- Initial Departments Data
INSERT INTO departments (id, code, name) VALUES 
(1, 'CS', 'Computer Science & Engineering'),
(2, 'IT', 'Information Technology'),
(3, 'ECE', 'Electronics & Communication'),
(4, 'ME', 'Robotics')
ON DUPLICATE KEY UPDATE name=VALUES(name);

-- 15 Initial Student Seed Data
INSERT INTO students (id, roll_no, name, email, department_id) VALUES
(1, 'CS101', 'Rahul Sharma', 'rahul.sharma@example.com', 1),
(2, 'CS102', 'Priya Patel', 'priya.patel@example.com', 1),
(3, 'CS103', 'Aman Verma', 'aman.verma@example.com', 1),
(4, 'CS104', 'Rohan Mehta', 'rohan.mehta@example.com', 1),
(5, 'CS105', 'Pooja Joshi', 'pooja.joshi@example.com', 1),
(6, 'IT201', 'Sneha Reddy', 'sneha.reddy@example.com', 2),
(7, 'IT202', 'Vikram Singh', 'vikram.singh@example.com', 2),
(8, 'IT203', 'Neha Kapoor', 'neha.kapoor@example.com', 2),
(9, 'IT204', 'Karan Malhotra', 'karan.malhotra@example.com', 2),
(10, 'IT205', 'Aditi Rao', 'aditi.rao@example.com', 2),
(11, 'ECE301', 'Ananya Gupta', 'ananya.gupta@example.com', 3),
(12, 'ECE302', 'Rajesh Kumar', 'rajesh.kumar@example.com', 3),
(13, 'ECE303', 'Simran Kaur', 'simran.kaur@example.com', 3),
(14, 'ECE304', 'Deepak Verma', 'deepak.verma@example.com', 3),
(15, 'ECE305', 'Kavya Nair', 'kavya.nair@example.com', 3)
ON DUPLICATE KEY UPDATE name=VALUES(name);
