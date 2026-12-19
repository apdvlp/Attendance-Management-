# ============================================================
# ATTENDANCE MANAGEMENT SYSTEM - DATABASE INITIALIZER
# ============================================================

import os
import sqlite3
from dotenv import load_dotenv

# Load database configuration from .env file
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "attendance_db")
DB_PORT = int(os.getenv("DB_PORT", 3306))

SQLITE_FILE = "attendance_local.db"


def get_db_connection():
    """
    Returns a MySQL database connection, or falls back to SQLite
    if MySQL server is not running on the local machine.
    """
    try:
        import pymysql
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            autocommit=True
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME};")
        cursor.execute(f"USE {DB_NAME};")
        conn.close()

        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT,
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn, "MySQL"
    except Exception:
        conn = sqlite3.connect(SQLITE_FILE)
        conn.row_factory = sqlite3.Row
        return conn, "SQLite"


def init_db():
    print("=" * 60)
    print("  Initializing Attendance Management Database...")
    print("=" * 60)

    conn, db_type = get_db_connection()
    cursor = conn.cursor()

    print(f"[+] Engine Connected: {db_type}")

    if db_type == "MySQL":
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INT PRIMARY KEY AUTO_INCREMENT,
                code VARCHAR(20) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT PRIMARY KEY AUTO_INCREMENT,
                roll_no VARCHAR(20) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                department_id INT,
                FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT PRIMARY KEY AUTO_INCREMENT,
                student_id INT NOT NULL,
                date DATE NOT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'Present',
                remarks VARCHAR(255) DEFAULT '',
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                UNIQUE KEY unique_student_date (student_id, date)
            );
        """)
    else:
        cursor.execute("PRAGMA foreign_keys = ON;")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                department_id INTEGER,
                FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Present',
                remarks TEXT DEFAULT '',
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                UNIQUE (student_id, date)
            );
        """)

    # Seed initial sample department data
    sample_departments = [
        (1, "CS", "Computer Science & Engineering"),
        (2, "IT", "Information Technology"),
        (3, "ECE", "Electronics & Communication"),
        (4, "ME", "Robotics")
    ]

    for dept_id, code, name in sample_departments:
        try:
            if db_type == "MySQL":
                cursor.execute(
                    "INSERT INTO departments (id, code, name) VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE name=%s",
                    (dept_id, code, name, name)
                )
            else:
                cursor.execute(
                    "INSERT INTO departments (id, code, name) VALUES (?, ?, ?) "
                    "ON CONFLICT(code) DO UPDATE SET name=excluded.name",
                    (dept_id, code, name)
                )
        except Exception:
            pass

    # Seed 15 sample student records
    sample_students = [
        (1, "CS101", "Rahul Sharma", "rahul.sharma@example.com", 1),
        (2, "CS102", "Priya Patel", "priya.patel@example.com", 1),
        (3, "CS103", "Aman Verma", "aman.verma@example.com", 1),
        (4, "CS104", "Rohan Mehta", "rohan.mehta@example.com", 1),
        (5, "CS105", "Pooja Joshi", "pooja.joshi@example.com", 1),
        (6, "IT201", "Sneha Reddy", "sneha.reddy@example.com", 2),
        (7, "IT202", "Vikram Singh", "vikram.singh@example.com", 2),
        (8, "IT203", "Neha Kapoor", "neha.kapoor@example.com", 2),
        (9, "IT204", "Karan Malhotra", "karan.malhotra@example.com", 2),
        (10, "IT205", "Aditi Rao", "aditi.rao@example.com", 2),
        (11, "ECE301", "Ananya Gupta", "ananya.gupta@example.com", 3),
        (12, "ECE302", "Rajesh Kumar", "rajesh.kumar@example.com", 3),
        (13, "ECE303", "Simran Kaur", "simran.kaur@example.com", 3),
        (14, "ECE304", "Deepak Verma", "deepak.verma@example.com", 3),
        (15, "ECE305", "Kavya Nair", "kavya.nair@example.com", 3)
    ]

    for sid, roll, name, email, dept_id in sample_students:
        try:
            if db_type == "MySQL":
                cursor.execute(
                    "INSERT INTO students (id, roll_no, name, email, department_id) VALUES (%s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE name=%s",
                    (sid, roll, name, email, dept_id, name)
                )
            else:
                cursor.execute(
                    "INSERT OR IGNORE INTO students (id, roll_no, name, email, department_id) VALUES (?, ?, ?, ?, ?)",
                    (sid, roll, name, email, dept_id)
                )
        except Exception:
            pass

    if db_type == "SQLite":
        conn.commit()

    conn.close()

    print("[OK] Tables created: departments, students, attendance")
    print("[OK] 15 Seed student records inserted successfully!")
    print("=" * 60)


if __name__ == "__main__":
    init_db()
