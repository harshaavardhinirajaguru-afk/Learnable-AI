import sqlite3
from datetime import datetime


DATABASE = "learnable.db"


def create_database():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Quiz progress table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            language TEXT,
            level TEXT,
            score INTEGER,
            total INTEGER,
            date TEXT
        )
    """)

    # Student profile table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT,
            explanation_language TEXT,
            programming_language TEXT,
            level TEXT,
            updated_at TEXT
        )
    """)

    # Pre and post assessment table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessment_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            assessment_type TEXT,
            score INTEGER,
            total INTEGER,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()


# Save quiz progress
def save_progress(topic, language, level, score, total):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_progress
        (topic, language, level, score, total, date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        topic,
        language,
        level,
        score,
        total,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# Save student profile
def save_student_profile(
    name,
    explanation_language,
    programming_language,
    level
):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO student_profile
        (id, name, explanation_language,
         programming_language, level, updated_at)

        VALUES (1, ?, ?, ?, ?, ?)

        ON CONFLICT(id) DO UPDATE SET
            name = excluded.name,
            explanation_language = excluded.explanation_language,
            programming_language = excluded.programming_language,
            level = excluded.level,
            updated_at = excluded.updated_at
    """, (
        name,
        explanation_language,
        programming_language,
        level,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# Retrieve saved student profile
def get_student_profile():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, explanation_language,
               programming_language, level
        FROM student_profile
        WHERE id = 1
    """)

    profile = cursor.fetchone()

    conn.close()

    return profile


# Save pre-assessment or post-assessment result
def save_assessment_result(
    topic,
    assessment_type,
    score,
    total
):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO assessment_results
        (topic, assessment_type, score, total, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        topic,
        assessment_type,
        score,
        total,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# Retrieve assessment results
def get_assessment_results(topic):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT assessment_type, score, total, date
        FROM assessment_results
        WHERE topic = ?
        ORDER BY id ASC
    """, (topic,))

    results = cursor.fetchall()

    conn.close()

    return results


# Calculate learning improvement
def calculate_learning_improvement(topic):

    results = get_assessment_results(topic)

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