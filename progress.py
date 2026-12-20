import sqlite3
from datetime import datetime

DATABASE = "learnable.db"


def get_connection():
    return sqlite3.connect(DATABASE)


def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Quiz progress
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            language TEXT,
            level TEXT,
            score INTEGER,
            total INTEGER,
            date TEXT,
            user_id TEXT
        )
    """)

    # Add user_id to existing quiz table
    cursor.execute("PRAGMA table_info(quiz_progress)")
    columns = [row[1] for row in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute(
            "ALTER TABLE quiz_progress ADD COLUMN user_id TEXT"
        )

    # Migrate old student profile table
    cursor.execute("""
        SELECT sql FROM sqlite_master
        WHERE type = 'table' AND name = 'student_profile'
    """)

    table_info = cursor.fetchone()

    if table_info and "CHECK (id = 1)" in table_info[0]:

        cursor.execute("""
            ALTER TABLE student_profile
            RENAME TO student_profile_legacy
        """)

    # New student profile table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profile (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            name TEXT,
            explanation_language TEXT,
            programming_language TEXT,
            level TEXT,
            updated_at TEXT
        )
    """)

    # Assessment results
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessment_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            assessment_type TEXT,
            score INTEGER,
            total INTEGER,
            date TEXT,
            user_id TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(assessment_results)")
    columns = [row[1] for row in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute(
            "ALTER TABLE assessment_results ADD COLUMN user_id TEXT"
        )

    conn.commit()
    conn.close()


def save_progress(
    topic,
    language,
    level,
    score,
    total,
    user_id
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_progress
        (topic, language, level, score, total, date, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        topic,
        language,
        level,
        score,
        total,
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        user_id
    ))

    conn.commit()
    conn.close()


def save_student_profile(
    name,
    explanation_language,
    programming_language,
    level,
    user_id
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO student_profile (
            user_id, name, explanation_language,
            programming_language, level, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)

        ON CONFLICT(user_id) DO UPDATE SET
            name = excluded.name,
            explanation_language = excluded.explanation_language,
            programming_language = excluded.programming_language,
            level = excluded.level,
            updated_at = excluded.updated_at
    """, (
        user_id,
        name,
        explanation_language,
        programming_language,
        level,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


def get_student_profile(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, explanation_language,
               programming_language, level
        FROM student_profile
        WHERE user_id = ?
    """, (user_id,))

    profile = cursor.fetchone()

    conn.close()

    return profile


def save_assessment_result(
    topic,
    assessment_type,
    score,
    total,
    user_id
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO assessment_results
        (topic, assessment_type, score, total, date, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        topic,
        assessment_type,
        score,
        total,
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        user_id
    ))

    conn.commit()
    conn.close()


def get_assessment_results(topic, user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT assessment_type, score, total, date
        FROM assessment_results
        WHERE topic = ?
        AND user_id = ?
        ORDER BY id ASC
    """, (topic, user_id))

    results = cursor.fetchall()

    conn.close()

    return results


def calculate_learning_improvement(topic, user_id):

    results = get_assessment_results(topic, user_id)

    pre_assessments = [
        result for result in results
        if result[0] == "Pre-Assessment"
    ]

    post_assessments = [
        result for result in results
        if result[0] == "Post-Assessment"
    ]

    if not pre_assessments or not post_assessments:
        return None

    pre_score = pre_assessments[-1][1]
    pre_total = pre_assessments[-1][2]

    post_score = post_assessments[-1][1]
    post_total = post_assessments[-1][2]

    if pre_total == 0 or post_total == 0:
        return None

    pre_percentage = (pre_score / pre_total) * 100
    post_percentage = (post_score / post_total) * 100

    improvement = post_percentage - pre_percentage

    return {
        "pre_score": pre_score,
        "pre_total": pre_total,
        "post_score": post_score,
        "post_total": post_total,
        "pre_percentage": round(pre_percentage, 2),
        "post_percentage": round(post_percentage, 2),
        "improvement": round(improvement, 2)
    }