import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="au@12345678",  # 🔴 change this
        database="attendance_db"
    )

st.title("📚 Student Attendance & Marks Portal")

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Add Student",
        "Mark Attendance",
        "Add Marks",
        "View Attendance",
        "Attendance Percentage"
    ]
)

# ---------------- ADD STUDENT ----------------
if menu == "Add Student":
    st.subheader("Add Student")

    roll_no = st.text_input("Roll Number")
    name = st.text_input("Name")
    class_name = st.text_input("Class")

    if st.button("Add Student"):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (roll_no, name, class) VALUES (%s, %s, %s)",
            (roll_no, name, class_name)
        )
        conn.commit()
        conn.close()
        st.success("Student added successfully")

# ---------------- MARK ATTENDANCE ----------------
elif menu == "Mark Attendance":
    st.subheader("Mark Attendance")

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM students", conn)

    if not df.empty:
        student = st.selectbox(
            "Select Student",
            df["name"] + " (" + df["roll_no"] + ")"
        )

        student_id = int(
            df.loc[
                (df["name"] + " (" + df["roll_no"] + ")") == student,
                "id"
            ].values[0]
        )

        status = st.radio("Attendance Status", ["Present", "Absent"])
        today = date.today()

        if st.button("Submit Attendance"):
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO attendance (student_id, date, status) VALUES (%s, %s, %s)",
                (student_id, today, status)
            )
            conn.commit()
            st.success("Attendance marked successfully")
    else:
        st.warning("No students found")

    conn.close()

# ---------------- ADD MARKS ----------------
elif menu == "Add Marks":
    st.subheader("Add Marks")

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM students", conn)

    if not df.empty:
        student = st.selectbox(
            "Select Student",
            df["name"] + " (" + df["roll_no"] + ")"
        )

        student_id = int(
            df.loc[
                (df["name"] + " (" + df["roll_no"] + ")") == student,
                "id"
            ].values[0]
        )

        subject = st.text_input("Subject")
        marks = int(st.number_input("Marks", min_value=0, max_value=100))

        if st.button("Add Marks"):
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO marks (student_id, subject, marks) VALUES (%s, %s, %s)",
                (student_id, subject, marks)
            )
            conn.commit()
            st.success("Marks added successfully")
    else:
        st.warning("No students found")

    conn.close()

# ---------------- VIEW ATTENDANCE ----------------
elif menu == "View Attendance":
    st.subheader("Attendance Records")

    conn = get_connection()
    query = """
    SELECT s.name, s.roll_no, a.date, a.status
    FROM attendance a
    JOIN students s ON a.student_id = s.id
    """
    df = pd.read_sql(query, conn)
    conn.close()

    if not df.empty:
        st.dataframe(df)
    else:
        st.warning("No attendance records found")

# ---------------- ATTENDANCE PERCENTAGE ----------------
elif menu == "Attendance Percentage":
    st.subheader("Attendance Percentage")

    conn = get_connection()
    query = """
    SELECT s.name,
           ROUND(SUM(a.status='Present') / COUNT(*) * 100, 2) AS attendance_percentage
    FROM attendance a
    JOIN students s ON a.student_id = s.id
    GROUP BY s.name
    """
    df = pd.read_sql(query, conn)
    conn.close()

    if not df.empty:
        st.dataframe(df)
    else:
        st.warning("No data available")