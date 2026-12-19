# ============================================================
# ATTENDANCE MANAGEMENT SYSTEM - FASTAPI BACKEND
# ============================================================

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import date as DateType, datetime
import os
import sqlite3
from dotenv import load_dotenv

# Load configuration
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "attendance_db")
DB_PORT = int(os.getenv("DB_PORT", 3306))
SQLITE_FILE = "attendance_local.db"

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-initialize database on application launch
    from init_db import init_db
    init_db()
    yield

# Initialize FastAPI App
app = FastAPI(
    title="Attendance Management System API",
    description="Simple  DBMS Project API using FastAPI and SQL",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DATABASE HELPER FUNCTIONS (Direct SQL Execution)
# ============================================================
def get_db():
    """Returns a database connection (MySQL or SQLite fallback)."""
    try:
        import pymysql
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
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn, "SQLite"


def query_db(sql: str, params: tuple = (), fetchone: bool = False):
    """Executes a SQL query and returns results as dictionaries."""
    conn, db_type = get_db()
    cursor = conn.cursor()
    
    # Adjust placeholders for SQLite vs MySQL
    if db_type == "SQLite":
        sql = sql.replace("%s", "?")

    try:
        cursor.execute(sql, params)
        if sql.strip().upper().startswith("SELECT"):
            if fetchone:
                row = cursor.fetchone()
                res = dict(row) if row else None
            else:
                rows = cursor.fetchall()
                res = [dict(row) for row in rows]
        else:
            if db_type == "SQLite":
                conn.commit()
            res = {"success": True, "affected_rows": cursor.rowcount}
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


# ============================================================
# PYDANTIC DATA MODELS FOR REQUEST BODY VALIDATION
# ============================================================
class StudentCreate(BaseModel):
    roll_no: str
    name: str
    email: str
    department_id: Optional[int] = None

class DepartmentCreate(BaseModel):
    code: str
    name: str

class AttendanceItem(BaseModel):
    student_id: int
    status: str  # Present, Absent, Late
    remarks: Optional[str] = ""

class BulkAttendance(BaseModel):
    date: str
    records: List[AttendanceItem]


# ============================================================
# FRONTEND ROUTE
# ============================================================
@app.get("/", response_class=HTMLResponse)
def serve_home():
    """Serves the single-page frontend application from index.html"""
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>Attendance Management System</h1><p>index.html not found</p>")


# ============================================================
# API ENDPOINTS (SQL QUERY DRIVEN FOR DBMS)
# ============================================================

@app.get("/api/stats")
def get_dashboard_stats(date: Optional[str] = None):
    """
    Computes dashboard KPI metrics using DBMS SQL aggregations.
    """
    target_date = date if date else datetime.now().strftime("%Y-%m-%d")

    # 1. Total Student Count
    total_res = query_db("SELECT COUNT(*) AS total FROM students", fetchone=True)
    total_students = total_res["total"] if total_res else 0

    # 2. Today's Attendance Breakdowns
    sql_att = """
        SELECT status, COUNT(*) as count 
        from attendance 
        WHERE date = %s 
        GROUP BY status
    """
    att_rows = query_db(sql_att, (target_date,))

    present_count = 0
    absent_count = 0
    late_count = 0

    for row in att_rows:
        status = row["status"]
        cnt = row["count"]
        if status == "Present":
            present_count = cnt
        elif status == "Absent":
            absent_count = cnt
        elif status == "Late":
            late_count = cnt

    total_marked = present_count + absent_count + late_count
    attendance_pct = round((present_count / total_students * 100), 1) if total_students > 0 else 0.0

    return {
        "date": target_date,
        "total_students": total_students,
        "present_count": present_count,
        "absent_count": absent_count,
        "late_count": late_count,
        "total_marked": total_marked,
        "unmarked_count": max(0, total_students - total_marked),
        "attendance_percentage": attendance_pct
    }


@app.get("/api/departments")
def get_departments():
    """Fetch all department records from database with enrolled student count"""
    sql = """
        SELECT d.id, d.code, d.name, COUNT(s.id) AS student_count
        FROM departments d
        LEFT JOIN students s ON s.department_id = d.id
        GROUP BY d.id, d.code, d.name
        ORDER BY d.name ASC
    """
    return query_db(sql)

@app.post("/api/departments")
def create_department(department: DepartmentCreate):
    """Create a department record with validation and return created data."""
    code = department.code.strip().upper()
    name = department.name.strip()
    if not code or not name:
        raise HTTPException(status_code=400, detail="Department code and name are required.")
    if len(code) > 20 or len(name) > 100:
        raise HTTPException(status_code=400, detail="Department code must be at most 20 characters and name at most 100.")

    # Check for existing code
    existing_code = query_db("SELECT id FROM departments WHERE UPPER(code) = %s", (code,), fetchone=True)
    if existing_code:
        raise HTTPException(status_code=400, detail=f"Department code '{code}' already exists.")

    # Check for existing name
    existing_name = query_db("SELECT id FROM departments WHERE LOWER(name) = LOWER(%s)", (name,), fetchone=True)
    if existing_name:
        raise HTTPException(status_code=400, detail=f"Department name '{name}' already exists.")

    query_db(
        "INSERT INTO departments (code, name) VALUES (%s, %s)",
        (code, name)
    )
    new_dept = query_db("SELECT * FROM departments WHERE code = %s", (code,), fetchone=True)
    dept_id = new_dept["id"] if new_dept else None
    return {
        "message": "Department created successfully",
        "id": dept_id,
        "code": code,
        "name": name,
        "department": new_dept
    }

@app.delete("/api/departments/{dept_id}")
def delete_department(dept_id: int):
    """Deletes a department record and unassigns related students safely."""
    dept = query_db("SELECT id, name FROM departments WHERE id = %s", (dept_id,), fetchone=True)
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found.")

    query_db("UPDATE students SET department_id = NULL WHERE department_id = %s", (dept_id,))
    query_db("DELETE FROM departments WHERE id = %s", (dept_id,))
    return {"message": f"Department '{dept['name']}' deleted successfully"}


@app.get("/api/students")
def get_students(search: Optional[str] = None):
    """
    Fetches all student records with department details using SQL JOIN.
    Supports optional search filter by student name or roll number.
    """
    if search:
        search_pattern = f"%{search}%"
        sql = """
            SELECT s.id, s.roll_no, s.name, s.email, s.department_id, d.name AS department_name, d.code AS department_code
            FROM students s
            LEFT JOIN departments d ON s.department_id = d.id
            WHERE s.name LIKE %s OR s.roll_no LIKE %s OR s.email LIKE %s
            ORDER BY s.roll_no ASC
        """
        return query_db(sql, (search_pattern, search_pattern, search_pattern))
    else:
        sql = """
            SELECT s.id, s.roll_no, s.name, s.email, s.department_id, d.name AS department_name, d.code AS department_code
            FROM students s
            LEFT JOIN departments d ON s.department_id = d.id
            ORDER BY s.roll_no ASC
        """
        return query_db(sql)


@app.post("/api/students")
def create_student(student: StudentCreate):
    """Inserts a new student record into the MySQL database"""
    sql = """
        INSERT INTO students (roll_no, name, email, department_id)
        VALUES (%s, %s, %s, %s)
    """
    query_db(sql, (student.roll_no, student.name, student.email, student.department_id))
    return {"message": "Student created successfully", "roll_no": student.roll_no}


@app.delete("/api/students/{student_id}")
def delete_student(student_id: int):
    """Deletes a student record (demonstrates SQL FOREIGN KEY ON DELETE CASCADE)"""
    sql = "DELETE FROM students WHERE id = %s"
    query_db(sql, (student_id,))
    return {"message": f"Student ID {student_id} deleted successfully"}


@app.get("/api/attendance")
def get_attendance_sheet(date: Optional[str] = None):
    """
    Fetches attendance sheet for a specific date.
    Performs SQL JOIN between students and attendance table.
    """
    target_date = date if date else datetime.now().strftime("%Y-%m-%d")

    sql = """
        SELECT 
            s.id AS student_id,
            s.roll_no,
            s.name,
            s.email,
            d.name AS department_name,
            COALESCE(a.status, 'Present') AS status,
            COALESCE(a.remarks, '') AS remarks,
            a.id AS attendance_id
        FROM students s
        LEFT JOIN departments d ON s.department_id = d.id
        LEFT JOIN attendance a ON s.id = a.student_id AND a.date = %s
        ORDER BY s.roll_no ASC
    """
    return {
        "date": target_date,
        "students": query_db(sql, (target_date,))
    }


@app.post("/api/attendance")
def save_attendance(payload: BulkAttendance):
    """
    Saves bulk attendance records for a specific date.
    Uses INSERT OR REPLACE / ON DUPLICATE KEY UPDATE in SQL.
    """
    conn, db_type = get_db()
    cursor = conn.cursor()

    saved_count = 0
    for rec in payload.records:
        if db_type == "MySQL":
            sql = """
                INSERT INTO attendance (student_id, date, status, remarks)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE status=VALUES(status), remarks=VALUES(remarks)
            """
            cursor.execute(sql, (rec.student_id, payload.date, rec.status, rec.remarks))
        else:
            sql = """
                INSERT OR REPLACE INTO attendance (student_id, date, status, remarks)
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(sql, (rec.student_id, payload.date, rec.status, rec.remarks))
        saved_count += 1

    if db_type == "SQLite":
        conn.commit()
    conn.close()

    return {"message": f"Saved attendance for {saved_count} students", "date": payload.date}


@app.get("/api/reports")
def get_attendance_reports():
    """
    Generates student-level attendance summaries using DBMS aggregate functions (GROUP BY, COUNT, SUM).
    """
    sql = """
        SELECT 
            s.id AS student_id,
            s.roll_no,
            s.name,
            d.name AS department_name,
            COUNT(a.id) AS total_classes,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS total_present,
            SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS total_absent,
            SUM(CASE WHEN a.status = 'Late' THEN 1 ELSE 0 END) AS total_late
        FROM students s
        LEFT JOIN departments d ON s.department_id = d.id
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id, s.roll_no, s.name, d.name
        ORDER BY s.roll_no ASC
    """
    rows = query_db(sql)

    # Compute percentage
    report_list = []
    for r in rows:
        total = r["total_classes"] or 0
        present = r["total_present"] or 0
        percentage = round((present / total * 100), 1) if total > 0 else 100.0

        # Eligibility status (>75% requirement)
        status = "Eligible" if percentage >= 75.0 else "Warning (Low)"

        report_list.append({
            "student_id": r["student_id"],
            "roll_no": r["roll_no"],
            "name": r["name"],
            "department": r["department_name"],
            "total_classes": total,
            "total_present": present,
            "total_absent": r["total_absent"] or 0,
            "total_late": r["total_late"] or 0,
            "percentage": percentage,
            "eligibility": status
        })

    return report_list


@app.get("/api/db-schema")
def get_db_schema_info():
    """Returns raw SQL table schemas for viva presentation & DBMS evaluation"""
    conn, db_type = get_db()
    return {
        "database_type": db_type,
        "database_name": DB_NAME,
        "tables": ["departments", "students", "attendance"],
        "schema_file": "schema.sql"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
