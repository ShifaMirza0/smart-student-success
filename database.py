import sqlite3
import hashlib
import secrets

DB_NAME = "student_success.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        260000
    ).hex()


def register_student(name, email, username, password):

    conn = get_connection()
    cursor = conn.cursor()

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        cursor.execute("""
            INSERT INTO students
            (name, email, username, password_hash, salt)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, username, password_hash, salt))

        conn.commit()
        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "Email or username already exists."

    finally:
        conn.close()


def login_student(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, password_hash, salt
        FROM students
        WHERE username = ?
    """, (username,))

    student = cursor.fetchone()
    conn.close()

    if student:
        student_id, name, stored_hash, salt = student

        entered_hash = hash_password(password, salt)

        if secrets.compare_digest(entered_hash, stored_hash):
            return True, student_id, name

    return False, None, None
def initialize_subjects():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_name TEXT NOT NULL,
            subject_code TEXT,
            target_hours REAL DEFAULT 0,
            FOREIGN KEY (student_id) REFERENCES students(id),
            UNIQUE(student_id, subject_name)
        )
    """)

    conn.commit()
    conn.close()


def add_subject(student_id, name, code, hours):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO subjects
            (student_id, subject_name, subject_code, target_hours)
            VALUES (?, ?, ?, ?)
        """, (student_id, name, code, hours))

        conn.commit()
        return True, "Subject added successfully!"

    except sqlite3.IntegrityError:
        return False, "This subject already exists."

    finally:
        conn.close()


def get_subjects(student_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM subjects
        WHERE student_id = ?
        ORDER BY subject_name
    """, (student_id,))

    subjects = cursor.fetchall()

    conn.close()

    return subjects


def delete_subject(subject_id, student_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM subjects
        WHERE id = ? AND student_id = ?
    """, (subject_id, student_id))

    conn.commit()
    conn.close()
    from datetime import datetime


def initialize_tasks():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            task_name TEXT NOT NULL,
            deadline TEXT NOT NULL,
            study_hours REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (subject_id) REFERENCES subjects(id)
        )
    """)

    conn.commit()
    conn.close()


def add_task(student_id, subject_id, task_name,
             deadline, study_hours):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks
        (student_id, subject_id, task_name, deadline, study_hours)
        SELECT ?, ?, ?, ?, ?
        WHERE EXISTS (
            SELECT 1 FROM subjects
            WHERE id = ? AND student_id = ?
        )
    """, (
        student_id, subject_id, task_name,
        deadline, study_hours, subject_id, student_id
    ))

    success = cursor.rowcount == 1

    conn.commit()
    conn.close()

    return success


def get_tasks(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            tasks.id,
            tasks.task_name,
            subjects.subject_name,
            tasks.deadline,
            tasks.study_hours,
            tasks.status
        FROM tasks
        JOIN subjects
        ON tasks.subject_id = subjects.id
        WHERE tasks.student_id = subjects.student_id
        AND tasks.student_id = ?
        ORDER BY tasks.deadline ASC
    """, (student_id,))

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def complete_task(task_id, student_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET status = 'Completed'
        WHERE id = ? AND student_id = ?
    """, (task_id, student_id))

    conn.commit()
    conn.close()


def delete_task(task_id, student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ? AND student_id = ?
    """, (task_id, student_id))

    conn.commit()
    conn.close()


def initialize_quiz():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL NOT NULL,
            attempted_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (subject_id) REFERENCES subjects(id)
        )
    """)

    conn.commit()
    conn.close()

def save_quiz_result(student_id, subject_id,
                     score, total_questions):

    conn = get_connection()
    cursor = conn.cursor()

    percentage = (score / total_questions) * 100

    cursor.execute("""
        INSERT INTO quiz_results
        (student_id, subject_id, score,
         total_questions, percentage)
        SELECT ?, ?, ?, ?, ?
        WHERE EXISTS (
            SELECT 1 FROM subjects
            WHERE id = ? AND student_id = ?
        )
    """, (
        student_id, subject_id, score,
        total_questions, percentage,
        subject_id, student_id
    ))

    conn.commit()
    success = cursor.rowcount == 1
    conn.close()

    return success


def get_quiz_history(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT quiz_results.id,
               subjects.subject_name,
               quiz_results.score,
               quiz_results.total_questions,
               quiz_results.percentage,
               quiz_results.attempted_at
        FROM quiz_results
        JOIN subjects
        ON quiz_results.subject_id = subjects.id
        WHERE quiz_results.student_id = subjects.student_id
        AND quiz_results.student_id = ?
        ORDER BY quiz_results.id DESC
    """, (student_id,))

    results = cursor.fetchall()
    conn.close()

    return results