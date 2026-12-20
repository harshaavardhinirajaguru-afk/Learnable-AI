import sqlite3
from datetime import datetime


DB_NAME = "learnable.db"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME)


# ==========================================
# 1. CREATE MISCONCEPTION TABLE
# ==========================================

def create_misconception_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS misconception_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            programming_language TEXT,
            level TEXT,
            question TEXT,
            student_answer TEXT,
            correct_answer TEXT,
            explanation TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 2. SAVE MISCONCEPTION
# ==========================================

def save_misconception(
    topic,
    programming_language,
    level,
    question,
    student_answer,
    correct_answer,
    explanation
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO misconception_history (
            topic, programming_language, level,
            question, student_answer, correct_answer,
            explanation, date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        topic,
        programming_language,
        level,
        question,
        student_answer,
        correct_answer,
        explanation,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# ==========================================
# 3. GET MISCONCEPTION HISTORY
# ==========================================

def get_misconception_history(topic=None):

    conn = sqlite3.connect("learnable.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    if topic:
        cursor.execute(
            """
            SELECT *
            FROM misconception_history
            WHERE topic = ?
            ORDER BY id DESC
            LIMIT 10
            """,
            (topic,)
        )
    else:
        cursor.execute(
            """
            SELECT *
            FROM misconception_history
            ORDER BY id DESC
            LIMIT 10
            """
        )

    records = cursor.fetchall()
    conn.close()

    return [dict(record) for record in records]


# ==========================================
# 4. DETECT REPEATED MISTAKES
# ==========================================

def get_repeated_mistakes(min_attempts=2):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, programming_language, COUNT(*)
        FROM misconception_history
        GROUP BY topic, programming_language
        HAVING COUNT(*) >= ?
        ORDER BY COUNT(*) DESC
    """, (min_attempts,))

    records = cursor.fetchall()
    conn.close()

    return records


# ==========================================
# 5. CREATE PLAYGROUND TABLE
# ==========================================

def create_playground_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS playground_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            programming_language TEXT,
            code TEXT,
            output TEXT,
            passed INTEGER,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 6. SAVE CODING PLAYGROUND ATTEMPT
# ==========================================

def save_playground_attempt(
    topic,
    programming_language,
    code,
    output,
    passed
):

    create_playground_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO playground_history (
            topic, programming_language,
            code, output, passed, date
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        topic,
        programming_language,
        code,
        output,
        int(passed),
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


# ==========================================
# 7. GET ADAPTIVE RECOMMENDATIONS
# ==========================================

def get_adaptive_recommendations():

    recommendations = {}

    # --------------------------------------
    # Analyse misconception history
    # --------------------------------------

    repeated_mistakes = get_repeated_mistakes()

    for topic, language, count in repeated_mistakes:

        key = (topic, language)

        recommendations[key] = {
            "source": "Quiz and Misconception Detection",
            "topic": topic,
            "programming_language": language,
            "mistake_count": count,
            "recommendation": (
                f"You have made {count} mistakes in {topic}. "
                "Revisit the concept and practise simpler examples."
            )
        }

    # --------------------------------------
    # Analyse coding failures
    # --------------------------------------

    create_playground_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, programming_language, COUNT(*)
        FROM playground_history
        WHERE passed = 0
        GROUP BY topic, programming_language
        HAVING COUNT(*) >= 2
    """)

    failed_attempts = cursor.fetchall()
    conn.close()

    for topic, language, count in failed_attempts:

        key = (topic, language)

        if key in recommendations:

            recommendations[key]["source"] += " + Coding Practice"

            recommendations[key]["mistake_count"] += count

            recommendations[key]["recommendation"] += (
                f" You also have {count} unsuccessful coding attempts. "
                "Review your logic and try a guided coding exercise."
            )

        else:

            recommendations[key] = {
                "source": "Coding Practice",
                "topic": topic,
                "programming_language": language,
                "mistake_count": count,
                "recommendation": (
                    f"You have {count} unsuccessful coding attempts "
                    f"in {topic}. Review the logic and practise "
                    "a simpler coding problem."
                )
            }

    return sorted(
        recommendations.values(),
        key=lambda item: item["mistake_count"],
        reverse=True
    )


# ==========================================
# 8. ADAPTIVE DIFFICULTY ENGINE
# ==========================================

def get_adaptive_difficulty(topic, programming_language):

    conn = get_connection()
    cursor = conn.cursor()

    # Latest quiz score
    cursor.execute("""
        SELECT score, total
        FROM quiz_progress
        WHERE topic = ?
        AND total > 0
        ORDER BY id DESC
        LIMIT 1
    """, (topic,))

    result = cursor.fetchone()

    # Misconception count
    cursor.execute("""
        SELECT COUNT(*)
        FROM misconception_history
        WHERE topic = ?
        AND programming_language = ?
    """, (topic, programming_language))

    mistake_count = cursor.fetchone()[0]

    # Failed coding attempts
    create_playground_table()

    cursor.execute("""
        SELECT COUNT(*)
        FROM playground_history
        WHERE topic = ?
        AND programming_language = ?
        AND passed = 0
    """, (topic, programming_language))

    coding_failures = cursor.fetchone()[0]

    conn.close()

    if result is None:

        if mistake_count >= 3 or coding_failures >= 3:

            return {
                "difficulty": "Beginner",
                "score": None,
                "message": (
                    "We noticed some learning difficulties. "
                    "Let's strengthen your fundamentals first."
                )
            }

        return {
            "difficulty": "Beginner",
            "score": None,
            "message": "Let's start with the basics!"
        }

    score, total = result

    percentage = (score / total) * 100

    # Multiple learning signals
    if percentage < 40 or mistake_count >= 4 or coding_failures >= 4:

        difficulty = "Beginner"

        message = (
            "Let's strengthen your fundamentals with "
            "simpler explanations and guided practice."
        )

    elif percentage < 70 or mistake_count >= 2 or coding_failures >= 2:

        difficulty = "Beginner"

        message = (
            "You are progressing! Let's practise this topic "
            "further before increasing the difficulty."
        )

    elif percentage < 90:

        difficulty = "Intermediate"

        message = (
            "Great progress! Let's challenge you "
            "with intermediate questions."
        )

    else:

        difficulty = "Advanced"

        message = (
            "Excellent performance! You're ready "
            "for advanced challenges."
        )

    return {
        "difficulty": difficulty,
        "score": round(percentage, 2),
        "message": message,
        "misconceptions": mistake_count,
        "coding_failures": coding_failures
    }


# ==========================================
# 9. PERSONALISED LEARNING PATH
# ==========================================

def get_personalized_learning_path():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, score, total
        FROM quiz_progress
        WHERE total > 0
        ORDER BY id DESC
    """)

    quiz_records = cursor.fetchall()

    cursor.execute("""
        SELECT topic, COUNT(*)
        FROM misconception_history
        GROUP BY topic
    """)

    mistake_records = dict(cursor.fetchall())

    create_playground_table()

    cursor.execute("""
        SELECT topic, COUNT(*)
        FROM playground_history
        WHERE passed = 0
        GROUP BY topic
    """)

    coding_records = dict(cursor.fetchall())

    conn.close()

    topic_scores = {}

    for topic, score, total in quiz_records:

        if topic not in topic_scores:
            topic_scores[topic] = []

        if len(topic_scores[topic]) < 5:

            topic_scores[topic].append(
                (score / total) * 100
            )

    all_topics = (
        set(topic_scores)
        | set(mistake_records)
        | set(coding_records)
    )

    if not all_topics:

        return [{
            "topic": "Programming Fundamentals",
            "performance": None,
            "mistakes": 0,
            "priority": "High",
            "recommendation": (
                "Start by learning programming fundamentals."
            )
        }]

    learning_path = []

    for topic in all_topics:

        scores = topic_scores.get(topic, [])

        average_score = (
            sum(scores) / len(scores)
            if scores else None
        )

        mistakes = mistake_records.get(topic, 0)

        coding_failures = coding_records.get(topic, 0)

        if (
            average_score is None
            or average_score < 50
            or mistakes >= 3
            or coding_failures >= 3
        ):

            priority = "High"

            recommendation = (
                "Revise fundamentals and complete guided "
                "practice exercises."
            )

        elif (
            average_score < 80
            or mistakes >= 1
            or coding_failures >= 1
        ):

            priority = "Medium"

            recommendation = (
                "Review the concept and practise "
                "intermediate questions."
            )

        else:

            priority = "Low"

            recommendation = (
                "You're doing well! Try advanced challenges."
            )

        learning_path.append({
            "topic": topic,
            "performance": (
                round(average_score, 2)
                if average_score is not None else None
            ),
            "mistakes": mistakes,
            "coding_failures": coding_failures,
            "priority": priority,
            "recommendation": recommendation
        })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    learning_path.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            item["performance"]
            if item["performance"] is not None else -1
        )
    )

    return learning_path


# ==========================================
# 10. PREVIOUS MISTAKE CONTEXT FOR AI TUTOR
# ==========================================

def get_misconception_context(
    topic,
    programming_language,
    limit=5
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT question, student_answer,
               correct_answer, explanation
        FROM misconception_history
        WHERE topic = ?
        AND programming_language = ?
        ORDER BY id DESC
        LIMIT ?
    """, (topic, programming_language, limit))

    records = cursor.fetchall()
    conn.close()

    if not records:
        return ""

    context = "PREVIOUS STUDENT MISTAKES:\n"

    for index, record in enumerate(records, start=1):

        question, answer, correct_answer, explanation = record

        context += f"""
Mistake {index}:
Question: {question}
Student's answer: {answer}
Correct answer: {correct_answer}
Previous explanation: {explanation}
"""

    return context
