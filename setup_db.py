import sqlite3
import os

DB_PATH = "company.db"

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ---------- EMPLOYEES ----------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            department  TEXT NOT NULL,
            role        TEXT NOT NULL,
            salary      REAL NOT NULL,
            hire_date   TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL
        )
    """)

    # ---------- PROJECTS ----------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            department  TEXT NOT NULL,
            status      TEXT NOT NULL,
            budget      REAL NOT NULL,
            start_date  TEXT NOT NULL,
            end_date    TEXT
        )
    """)

    # ---------- ISSUES ----------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            project_id  INTEGER REFERENCES projects(id),
            assigned_to INTEGER REFERENCES employees(id),
            priority    TEXT NOT NULL,
            status      TEXT NOT NULL,
            created_at  TEXT NOT NULL
        )
    """)

    # ---------- EMPLOYEE-PROJECT LINK ----------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employee_projects (
            employee_id INTEGER REFERENCES employees(id),
            project_id  INTEGER REFERENCES projects(id),
            PRIMARY KEY (employee_id, project_id)
        )
    """)

    # ===== SEED DATA =====
    employees = [
        ("Alice Johnson",   "AI",          "ML Engineer",       120000, "2021-03-15", "alice@company.com"),
        ("Bob Smith",       "AI",          "Data Scientist",    110000, "2022-01-10", "bob@company.com"),
        ("Carol White",     "AI",          "AI Researcher",     130000, "2020-06-01", "carol@company.com"),
        ("David Lee",       "Engineering", "Backend Developer",  95000, "2021-09-20", "david@company.com"),
        ("Eva Martinez",    "Engineering", "Frontend Developer", 90000, "2022-04-05", "eva@company.com"),
        ("Frank Brown",     "Engineering", "DevOps Engineer",   100000, "2021-11-12", "frank@company.com"),
        ("Grace Kim",       "HR",          "HR Manager",         85000, "2019-08-15", "grace@company.com"),
        ("Henry Wilson",    "HR",          "Recruiter",          70000, "2023-01-20", "henry@company.com"),
        ("Iris Chen",       "Finance",     "Financial Analyst",  92000, "2020-11-30", "iris@company.com"),
        ("Jack Davis",      "Finance",     "Accountant",         80000, "2022-07-14", "jack@company.com"),
        ("Karen Taylor",    "AI",          "NLP Engineer",      115000, "2021-05-22", "karen@company.com"),
        ("Liam Anderson",   "Engineering", "System Architect",  125000, "2018-03-10", "liam@company.com"),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO employees (name, department, role, salary, hire_date, email)
        VALUES (?, ?, ?, ?, ?, ?)
    """, employees)

    projects = [
        ("LLM Platform",      "AI",          "Active",    500000, "2023-01-01", None),
        ("Vision AI",         "AI",          "Active",    350000, "2023-06-01", None),
        ("Customer Portal",   "Engineering", "Completed", 200000, "2022-01-01", "2023-01-01"),
        ("CI/CD Pipeline",    "Engineering", "Active",    150000, "2023-03-15", None),
        ("Talent System",     "HR",          "Planning",   80000, "2024-01-01", None),
        ("Budget Automation", "Finance",     "Active",    120000, "2023-09-01", None),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO projects (name, department, status, budget, start_date, end_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, projects)

    issues = [
        ("Model accuracy below 90%",       1, 1, "High",   "Open",        "2024-01-10"),
        ("GPU memory leak in training",    1, 3, "Critical","In Progress", "2024-01-15"),
        ("Dataset pipeline slow",          2, 2, "Medium",  "Open",        "2024-01-20"),
        ("API rate limit errors",          3, 4, "High",    "Resolved",    "2023-12-01"),
        ("Docker build failing",           4, 6, "Critical","In Progress", "2024-01-18"),
        ("Salary report mismatch",         6, 9, "Medium",  "Open",        "2024-01-22"),
        ("NLP tokenizer bug",              1, 11,"High",    "Open",        "2024-01-25"),
        ("Frontend 404 on deploy",         3, 5, "Low",     "Resolved",    "2023-11-15"),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO issues (title, project_id, assigned_to, priority, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, issues)

    employee_projects = [
        (1,1),(2,1),(3,1),(11,1),   # AI team -> LLM Platform
        (2,2),(3,2),(1,2),           # AI team -> Vision AI
        (4,3),(5,3),                 # Eng -> Customer Portal
        (4,4),(6,4),(12,4),          # Eng -> CI/CD
        (7,5),(8,5),                 # HR -> Talent
        (9,6),(10,6),                # Finance -> Budget
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO employee_projects (employee_id, project_id)
        VALUES (?, ?)
    """, employee_projects)

    conn.commit()
    conn.close()
    print(f"✅ Database created at: {os.path.abspath(DB_PATH)}")
    return os.path.abspath(DB_PATH)


if __name__ == "__main__":
    create_database()
