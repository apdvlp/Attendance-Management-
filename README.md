
```
Attendance Management
├── .env                  # Database configuration settings
├── index.html            # Professional Single Page Application (HTML, CSS, JS)
├── init_db.py            # Simple database setup & seed script
├── main.py               # FastAPI backend with raw SQL queries
├── attendance_local.db   # Local database storage (created automatically)
├── schema.sql            # MySQL Database DDL & SQL queries for DBMS evaluation
└── requirements.txt      # Python dependencies
```

---

## ⚡ Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python init_db.py
```

### 3. Run FastAPI Backend Server
```bash
python main.py
```
or
```bash
uvicorn main:app --reload
```

### 4. Open in Browser
Open your browser and navigate to:
👉 **`http://127.0.0.1:8000`**

---


- **Relational Tables**: `departments`, `students`, `attendance`
- **Primary & Foreign Keys**: Foreign Keys with `ON DELETE CASCADE` and `ON DELETE SET NULL`
- **Aggregations & Joins**: `GROUP BY`, `COUNT`, `SUM(CASE WHEN ...)`, `LEFT JOIN`
- **Indexing**: Database indexes on `date` and `student_id` for fast query performance
- **Live SQL Schema Viewer**: Dedicated DBMS SQL schema tab inside the web interface for viva presentation!
