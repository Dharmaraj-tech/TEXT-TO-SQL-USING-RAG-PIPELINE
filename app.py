import streamlit as st
import sqlite3
import pandas as pd
import google.generativeai as genai
import os


API_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyDwXfrGs-FOy3_FAOkkIyluzXbYqvOhV1o"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

DB_NAME = "company.db"


def create_sample_db():
    if os.path.exists(DB_NAME):
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE departments (
        dept_id INTEGER PRIMARY KEY,
        dept_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE employees (
        emp_id INTEGER PRIMARY KEY,
        emp_name TEXT,
        age INTEGER,
        salary INTEGER,
        dept_id INTEGER,
        FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
    )
    """)

    cursor.executemany("INSERT INTO departments VALUES (?, ?)", [
        (1, 'HR'),
        (2, 'IT'),
        (3, 'Finance'),
        (4, 'Sales')
    ])

    cursor.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", [
        (1, 'Ravi', 25, 30000, 2),
        (2, 'Anita', 28, 45000, 1),
        (3, 'Kiran', 35, 60000, 3),
        (4, 'Suman', 30, 50000, 2),
        (5, 'Arjun', 40, 80000, 4),
        (6, 'Meena', 26, 35000, 1)
    ])

    conn.commit()
    conn.close()

create_sample_db()


st.set_page_config(page_title="Text to SQL", layout="wide")
st.title("🧠 Text-to-SQL Query Generator")

conn = sqlite3.connect(DB_NAME)

def get_schema():
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    schema = ""
    for table in tables:
        schema += f"\nTable: {table[0]}\n"
        cursor.execute(f"PRAGMA table_info({table[0]})")
        for col in cursor.fetchall():
            schema += f"- {col[1]} ({col[2]})\n"
    return schema

schema = get_schema()
st.subheader("📊 Database Schema")
st.code(schema)

question = st.text_input("❓ Ask your question:")

if st.button("Generate SQL & Answer"):
    prompt = f"""
You are an expert SQL developer.

Database Schema:
{schema}

Convert the following question into a valid SQLite SQL query.
Return ONLY the SQL query.

Question:
{question}
"""

    response = model.generate_content(prompt)
    sql_query = response.text.strip()

sql_query = sql_query.replace("```sql", "").replace("```", "")
sql_query = sql_query.replace("SQLite", "").replace("SQL", "")

if "SELECT" in sql_query.upper():
    sql_query = sql_query[sql_query.upper().find("SELECT"):]


    st.subheader("📝 Generated SQL")
    st.code(sql_query, language="sql")

    try:
        df = pd.read_sql_query(sql_query, conn)
        st.subheader("✅ Result")
        st.dataframe(df)
    except Exception as e:
        st.error(f"SQL Error: {e}")

conn.close()
