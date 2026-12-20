import streamlit as st
import sqlite3
import pandas as pd

from progress import get_student_profile
from misconception import get_personalized_learning_path


# =====================================
# START PRACTICE CALLBACK
# =====================================

def start_practice(topic, difficulty, programming_language):

    st.session_state["pending_learning_path"] = {
        "topic": topic,
        "programming_language": programming_language,
        "difficulty": difficulty
    }

    st.session_state["selected_page"] = "Learn"


# =====================================
# AI TUTOR CALLBACK
# =====================================

def learn_with_ai_tutor(topic, difficulty, programming_language):

    st.session_state["pending_tutor_path"] = {
        "topic": topic,
        "programming_language": programming_language,
        "difficulty": difficulty
    }

    st.session_state["selected_page"] = "Learn"


# =====================================
# RECOMMENDATION BUTTONS
# =====================================

def show_learning_buttons(topic, difficulty, programming_language, key):

    col1, col2 = st.columns(2)

    with col1:
        st.button(
            "🚀 Start Practice",
            key=f"start_{key}",
            on_click=start_practice,
            args=(topic, difficulty, programming_language),
            use_container_width=True
        )

    with col2:
        st.button(
            "📚 Learn with AI Tutor",
            key=f"tutor_{key}",
            on_click=learn_with_ai_tutor,
            args=(topic, difficulty, programming_language),
            use_container_width=True
        )


# =====================================
# DASHBOARD
# =====================================

def show_dashboard():

    st.title("📊 My Learning Dashboard")

    # =====================================
    # STUDENT PROFILE
    # =====================================

    st.subheader("👤 Student Profile")

    profile = get_student_profile()

    if profile:

        name, explanation_language, programming_language, level = profile

        col1, col2 = st.columns(2)

        with col1:
            st.info(f"👤 **Name:** {name}")
            st.info(f"🌐 **Explanation Language:** {explanation_language}")

        with col2:
            st.info(f"💻 **Programming Language:** {programming_language}")
            st.info(f"🎯 **Learning Level:** {level}")

    else:

        st.warning(
            "No student profile saved yet. "
            "Go to Learn and click Save My Profile."
        )

        programming_language = "Python"

    st.divider()

    # =====================================
    # QUIZ PROGRESS
    # =====================================

    conn = sqlite3.connect("learnable.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, language, level, score, total, date
        FROM quiz_progress
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    # =====================================
    # PERSONALIZED LEARNING PATH
    # =====================================

    learning_path = get_personalized_learning_path()

    if not records:

        st.info("No quiz attempts yet. Start practising!")

        st.subheader("🧭 Personalised Learning Path")

        if learning_path:

            for index, item in enumerate(learning_path, start=1):

                priority = item["priority"]

                if priority == "High":
                    priority_icon = "🔴"
                    difficulty = "Beginner"

                elif priority == "Medium":
                    priority_icon = "🟡"
                    difficulty = "Intermediate"

                else:
                    priority_icon = "🟢"
                    difficulty = "Advanced"

                with st.container(border=True):

                    st.markdown(f"### {index}. {item['topic']}")

                    st.write(
                        f"{priority_icon} **{priority} Priority**"
                    )

                    st.info(item["recommendation"])

                    show_learning_buttons(
                        item["topic"],
                        difficulty,
                        programming_language,
                        f"empty_{index}"
                    )

        else:

            st.info(
                "Complete your first quiz to unlock "
                "personalised learning recommendations."
            )

        return

    # =====================================
    # CREATE DATAFRAME
    # =====================================

    df = pd.DataFrame(
        records,
        columns=[
            "Topic",
            "Language",
            "Level",
            "Score",
            "Total",
            "Date"
        ]
    )

    total_quizzes = len(records)

    total_score = df["Score"].sum()

    total_questions = df["Total"].sum()

    average_score = (
        total_score / total_questions * 100
        if total_questions else 0
    )

    valid_scores = [
        row[3] / row[4] * 100
        for row in records
        if row[4] > 0
    ]

    best_score = max(valid_scores) if valid_scores else 0

    # =====================================
    # OVERALL PERFORMANCE
    # =====================================

    st.subheader("📈 Overall Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric("Quizzes Attempted", total_quizzes)

    col2.metric("Average Score", f"{average_score:.1f}%")

    col3.metric("Best Score", f"{best_score:.1f}%")

    st.divider()

    # =====================================
    # TOPIC-WISE PERFORMANCE
    # =====================================

    st.subheader("📚 Topic-wise Performance")

    topic_scores = df.groupby("Topic").agg(
        Score=("Score", "sum"),
        Total=("Total", "sum")
    )

    topic_scores["Performance"] = (
        topic_scores["Score"] /
        topic_scores["Total"].replace(0, pd.NA) * 100
    )

    st.bar_chart(
        topic_scores["Performance"].dropna()
    )

    # =====================================
    # AREAS TO IMPROVE
    # =====================================

    st.subheader("🎯 Areas to Improve")

    weak_topics = topic_scores[
        topic_scores["Performance"] < 60
    ]

    if weak_topics.empty:

        st.success(
            "Great work! No topics currently below 60%."
        )

    else:

        for topic, row in weak_topics.iterrows():

            st.warning(
                f"{topic}: {row['Performance']:.1f}% "
                "- More practice recommended."
            )

    st.divider()

    # =====================================
    # PERSONALISED LEARNING PATH
    # =====================================

    st.subheader("🧭 Your Personalised Learning Path")

    st.write(
        "LearnAble AI analyses your quiz performance "
        "and repeated mistakes to recommend what you "
        "should study next."
    )

    if learning_path:

        for index, item in enumerate(learning_path, start=1):

            priority = item["priority"]

            if priority == "High":

                priority_icon = "🔴"
                difficulty = "Beginner"

            elif priority == "Medium":

                priority_icon = "🟡"
                difficulty = "Intermediate"

            else:

                priority_icon = "🟢"
                difficulty = "Advanced"

            with st.expander(
                f"{index}. {item['topic']} — "
                f"{priority_icon} {priority} Priority",
                expanded=(index == 1)
            ):

                if item["performance"] is not None:

                    st.metric(
                        "Performance",
                        f"{item['performance']:.1f}%"
                    )

                st.write(
                    f"**Repeated mistakes:** {item['mistakes']}"
                )

                st.info(item["recommendation"])

                show_learning_buttons(
                    item["topic"],
                    difficulty,
                    programming_language,
                    f"path_{index}"
                )

    else:

        st.info(
            "Complete more quizzes to generate your "
            "personalised learning path."
        )

    st.divider()

    # =====================================
    # QUIZ HISTORY
    # =====================================

    st.subheader("📝 Quiz History")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )