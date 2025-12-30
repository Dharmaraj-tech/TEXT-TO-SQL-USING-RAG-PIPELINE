import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    department TEXT,
    marks INTEGER
)
""")

cursor.execute("DELETE FROM students")

cursor.executemany("""
INSERT INTO students (name, department, marks)
VALUES (?, ?, ?)
""", [
    ("Ravi", "CSE", 85),
    ("Anita", "ECE", 90),
    ("Kiran", "CSE", 78),
    ("Meena", "IT", 88),
    ("Suresh", "CSE", 92)
])

conn.commit()
conn.close()

print("✅ Database created successfully")
