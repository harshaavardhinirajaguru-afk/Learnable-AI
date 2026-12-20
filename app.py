import streamlit as st
from pdf_processor import extract_pdf_text

from tutor import (
    explain_topic,
    analyse_student_answer,
    generate_practice_question
)

from quiz import (
    generate_quiz,
    generate_misconception_feedback,
    generate_pdf_quiz
)

from misconception import (
    create_misconception_table,
    save_misconception,
    get_adaptive_recommendations,
    get_adaptive_difficulty,
    get_misconception_context,
    get_misconception_history,
)

from progress import (
    create_database,
    save_progress,
    save_student_profile,
    get_student_profile,
    save_assessment_result,
    get_assessment_results,
    calculate_learning_improvement
)

from dashboard import show_dashboard
from playground import show_playground


# =====================================
# ADAPTIVE ENGINE NAVIGATION CALLBACKS
# =====================================

def open_dashboard():
    st.session_state["selected_page"] = "My Dashboard"


def open_recommendations():
    st.session_state["selected_page"] = "My Dashboard"


def start_adaptive_practice():

    adaptive_result = get_adaptive_difficulty(
        st.session_state.get("current_topic"),
        st.session_state.get("programming_language")
    )

    selected_topic = st.session_state.get("current_topic")
    selected_language = st.session_state.get(
        "current_programming_language"
    )

    st.session_state["pending_learning_path"] = {
        "topic": selected_topic,
        "programming_language": selected_language,
        "difficulty": adaptive_result["difficulty"]
    }

    st.session_state["selected_page"] = "Learn"

def start_recommended_practice(topic, programming_language):

    adaptive_result = get_adaptive_difficulty(
        topic,
        programming_language
    )

    st.session_state["pending_learning_path"] = {
        "topic": topic,
        "programming_language": programming_language,
        "difficulty": adaptive_result["difficulty"]
    }

    st.session_state["selected_page"] = "Learn"
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="LearnAble AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# PROFESSIONAL VISUAL THEME
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(
            ellipse at 8% 8%,
            rgba(169,145,235,.65),
            transparent 42%
        ),
        radial-gradient(
            ellipse at 92% 15%,
            rgba(157,184,245,.62),
            transparent 42%
        ),
        radial-gradient(
            ellipse at 85% 90%,
            rgba(133,175,239,.55),
            transparent 40%
        ),
        radial-gradient(
            ellipse at 12% 90%,
            rgba(207,193,250,.55),
            transparent 42%
        ),
        linear-gradient(
            135deg,
            #e5dcff 0%,
            #f5f2ff 48%,
            #dce9ff 100%
        );

    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
}

h1, h2, h3 {
    color: #172554 !important;
    font-family: 'Manrope', sans-serif !important;
}

div[data-baseweb="select"] > div,
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,.85);
    border: 1px solid #d8d1ef;
    border-radius: 13px;
}

.stButton > button {
    border: none;
    border-radius: 999px;
    color: white;
    font-weight: 700;
    background: linear-gradient(
        105deg,
        #527fce,
        #8068bd,
        #a17bd0
    );
    padding: .62rem 1.35rem;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #20254b,
        #35345f,
        #51447b
    );
}

section[data-testid="stSidebar"] * {
    color: #f8f6ff;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

st.session_state.setdefault("quiz_submitted", False)
st.session_state.setdefault("quiz_answers", {})
st.session_state.setdefault("quiz_score", 0)
st.session_state.setdefault("quiz_version", 0)
st.session_state.setdefault("quiz_questions", [])
st.session_state.setdefault("practice_question", "")


# --------------------------------------------------
# HANDLE PERSONALIZED LEARNING PATH REQUESTS
# --------------------------------------------------

pending_path = st.session_state.pop(
    "pending_learning_path",
    None
)


# =====================================
# HANDLE AI TUTOR RECOMMENDATION
# =====================================

pending_tutor = st.session_state.pop(
    "pending_tutor_path",
    None
)

if pending_tutor:

    selected_language = pending_tutor["programming_language"]

    st.session_state["programming_language"] = selected_language

    st.session_state[f"topic_{selected_language}"] = (
        pending_tutor["topic"]
    )

    st.session_state["level"] = pending_tutor["difficulty"]

    st.session_state["tutor_question"] = (
        f"Please teach me {pending_tutor['topic']} "
        f"from the basics using simple explanations "
        f"and practical examples. My learning level is "
        f"{pending_tutor['difficulty']}."
    )


if pending_path:

    selected_language = pending_path["programming_language"]

    st.session_state["programming_language"] = selected_language

    st.session_state[f"topic_{selected_language}"] = (
        pending_path["topic"]
    )

    st.session_state["level"] = pending_path["difficulty"]

    st.session_state["requested_quiz_difficulty"] = (
        pending_path["difficulty"]
    )

    st.session_state["auto_generate_quiz"] = True

    # Clear the previous quiz
    st.session_state["quiz_questions"] = []
    st.session_state["quiz_answers"] = {}
    st.session_state["quiz_submitted"] = False
    st.session_state["quiz_score"] = 0


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

create_database()
create_misconception_table()


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    ["Learn", "My Dashboard", "Coding Playground"],
    key="selected_page"
)

if page == "My Dashboard":

    show_dashboard()
    st.stop()


if page == "Coding Playground":

    selected_language = st.session_state.get(
        "explanation_language",
        "English"
    )

    if selected_language == "Select a language":
        selected_language = "English"

    show_playground(selected_language)
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_html = """
<div style="text-align:center; padding:35px 10px 25px;">

    <div style="
        font-size:14px;
        letter-spacing:5px;
        color:#8172b5;
        font-weight:700;">
        YOUR PERSONAL LEARNING SPACE
    </div>

    <h1 style="
        font-size:52px;
        color:#20264c;
        font-weight:800;
        margin:15px 0;">
        LearnAble <span style="color:#8973c5;">AI</span>
    </h1>

    <div style="
        font-size:19px;
        color:#596487;
        letter-spacing:2px;">
        Learn • Practice • Grow
    </div>

    <div style="
        display:inline-block;
        margin-top:22px;
        padding:12px 28px;
        border-radius:30px;
        background:rgba(255,255,255,.65);
        border:1px solid rgba(160,145,205,.3);
        color:#34385f;
        font-size:17px;">
        Your Personal AI Learning Companion
    </div>

    <p style="margin-top:18px;color:#777b95;font-size:16px;">
        Learn programming at your own pace.<br>
        Build understanding, not just memorisation.
    </p>

</div>
"""

st.html(header_html)
st.divider()


# --------------------------------------------------
# STUDENT PROFILE
# --------------------------------------------------

st.header("Let's Start Learning!")

name = st.text_input("Enter your name")

programming_language = st.selectbox(
    "Choose your programming language",
    ["Select a language", "Python", "C", "Java"],
    index=0,
    key="programming_language"
)

language = st.selectbox(
    "Choose your explanation language",
    ["Select a language", "English", "Tamil"],
    index=0,
    key="explanation_language"
)

st.caption(
    "🌐 Learn programming in English or Tamil. "
    "Technical programming terms are preserved and explained "
    "in simple language to make learning easier."
)


# --------------------------------------------------
# TOPIC SELECTION
# --------------------------------------------------

topic_options = {

    "Python": [
        "Python Basics",
        "Variables and Data Types",
        "Conditional Statements",
        "Loops",
        "Functions",
        "Lists and Arrays",
        "Strings"
    ],

    "C": [
        "C Basics",
        "Variables and Data Types",
        "Conditional Statements",
        "Loops",
        "Functions",
        "Arrays",
        "Pointers"
    ],

    "Java": [
        "Java Basics",
        "Variables and Data Types",
        "Conditional Statements",
        "Loops",
        "Methods",
        "Arrays",
        "Classes and Objects"
    ]
}

topic = None

if programming_language in topic_options:

    topic = st.selectbox(
        "Choose a programming topic",
        topic_options[programming_language],
        key=f"topic_{programming_language}"
    )

else:

    st.info(
        "Please select a programming language to continue."
    )


# SAVE CURRENT TOPIC FOR ADAPTIVE ENGINE

st.session_state["current_topic"] = topic

st.session_state["current_programming_language"] = (
    programming_language
)


# =====================================
# SELECT LEARNING LEVEL
# =====================================

level = st.selectbox(
    "Choose your learning level",
    ["Select a level", "Beginner", "Intermediate", "Advanced"],
    key="level"
)


# --------------------------------------------------
# SAVE STUDENT PROFILE
# --------------------------------------------------

if st.button("💾 Save My Profile"):

    if (
        not name.strip()
        or programming_language == "Select a language"
        or language == "Select a language"
        or level == "Select a level"
    ):

        st.warning(
            "Please complete all your details before saving."
        )

    else:

        save_student_profile(
            name,
            language,
            programming_language,
            level
        )

        st.success(
            "Your profile has been saved successfully! 🎉"
        )


st.divider()

# --------------------------------------------------
# PERSONALISED AI QUIZ
# --------------------------------------------------

st.header("🎯 Personalised AI Quiz")

st.write(
    "Test your understanding with AI-generated questions "
    "based on your programming language, topic and learning level."
)

generate_clicked = st.button(
    "Generate My Quiz 🎯",
    type="primary"
)

auto_generate = st.session_state.pop(
    "auto_generate_quiz",
    False
)


if generate_clicked or auto_generate:

    if (
        topic is None
        or programming_language == "Select a language"
        or language == "Select a language"
        or level == "Select a level"
    ):

        st.warning(
            "Please complete your learning profile first."
        )

    else:

        with st.spinner(
            "Generating your personalised quiz..."
        ):

            try:

                # Analyse previous performance
                adaptive_result = get_adaptive_difficulty(
                    topic,
                    programming_language
                )

                # Check whether quiz was requested from learning path
                requested_difficulty = st.session_state.pop(
                    "requested_quiz_difficulty",
                    None
                )

                if requested_difficulty:

                    quiz_difficulty = requested_difficulty

                elif adaptive_result["score"] is None:

                    quiz_difficulty = level

                else:

                    quiz_difficulty = adaptive_result["difficulty"]

                st.session_state.adaptive_difficulty = quiz_difficulty

                st.session_state.adaptive_message = (
                    adaptive_result["message"]
                )

                # Generate quiz
                questions = generate_quiz(
                    topic,
                    programming_language,
                    language,
                    quiz_difficulty
                )

                st.session_state.quiz_questions = questions
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_score = 0
                st.session_state.quiz_version += 1

                # IMPORTANT: Reset PDF quiz mode
                st.session_state.pdf_quiz_mode = False

                st.success(
                    f"Your {quiz_difficulty} quiz is ready!"
                )

            except Exception as e:

                st.error(
                    "Unable to generate quiz. Please try again."
                )

                st.caption(str(e))
st.subheader("📊 Measure Your Learning Improvement")

assessment_type = st.selectbox(
    "Choose your assessment stage",
    [
        "Practice Quiz",
        "Pre-Assessment",
        "Post-Assessment"
    ],
    key="assessment_type"
)

if assessment_type == "Pre-Assessment":
    st.info(
        "Test your current knowledge before learning the topic."
    )

elif assessment_type == "Post-Assessment":
    st.info(
        "Test what you have learned after studying the topic."
    )


# --------------------------------------------------
# ADAPTIVE DIFFICULTY DISPLAY
# --------------------------------------------------

if st.session_state.get("adaptive_difficulty"):

    adaptive_message = st.session_state.get(
        "adaptive_message",
        "Your practice difficulty has been personalised based on your learning progress."
    )

    st.info(
        f"🧠 {adaptive_message}"
    )

    st.write(
        f"Recommended difficulty: "
        f"**{st.session_state.adaptive_difficulty}**"
    )


# --------------------------------------------------
# QUIZ QUESTIONS
# --------------------------------------------------

if st.session_state.quiz_questions:

    st.subheader("📝 Answer Your Questions")

    for i, q in enumerate(st.session_state.quiz_questions):

        st.write(
            f"**Q{i+1}. {q['question']}**"
        )

        answer = st.radio(
            f"Choose your answer for Question {i+1}",
            options=list(q["options"].keys()),

            format_func=lambda x, opts=q["options"]: (
                f"{x}. {opts[x]}"
            ),

            index=None,

            key=f"quiz_{st.session_state.quiz_version}_{i}",

            disabled=st.session_state.quiz_submitted
        )

        st.session_state.quiz_answers[i] = answer


    # --------------------------------------------------
    # SUBMIT QUIZ
    # --------------------------------------------------

    if not st.session_state.quiz_submitted:

        if st.button("Submit My Quiz 📝"):

            if any(
                answer is None
                for answer in st.session_state.quiz_answers.values()
            ):

                st.warning(
                    "Please answer all questions before submitting."
                )

            else:

                score = 0
                mistakes = []

                for i, q in enumerate(
                    st.session_state.quiz_questions
                ):

                    correct = str(
                        q["correct_answer"]
                    ).strip().upper()

                    selected = str(
                        st.session_state.quiz_answers[i]
                    ).strip().upper()

                    if selected == correct:

                        score += 1

                    else:

                        mistakes.append(i)


                st.session_state.quiz_score = score

                # Save the actual quiz difficulty
                actual_difficulty = st.session_state.get(
                    "adaptive_difficulty",
                    level
                )

                # =====================================
                # IDENTIFY QUIZ SOURCE
                # =====================================

                if st.session_state.get(
                    "pdf_quiz_mode",
                    False
                ):

                    quiz_topic = st.session_state.get(
                        "pdf_quiz_topic",
                        "Uploaded PDF"
                    )

                else:

                    quiz_topic = topic


                # =====================================
                # SAVE QUIZ PROGRESS
                # =====================================

                save_progress(
                    quiz_topic,
                    language,
                    actual_difficulty,
                    score,
                    len(st.session_state.quiz_questions)
                )

                # Save pre-assessment or post-assessment
                if assessment_type in [
                        "Pre-Assessment",
                        "Post-Assessment"
                    ]:

                        save_assessment_result(
                            quiz_topic,
                            assessment_type,
                            score,
                            len(st.session_state.quiz_questions)
                        )


                # =====================================
                # SAVE INCORRECT ANSWERS
                # =====================================

                for i in mistakes:

                    q = st.session_state.quiz_questions[i]

                    selected = st.session_state.quiz_answers[i]

                    correct = q["correct_answer"]

                    save_misconception(
                        quiz_topic,
                        programming_language,
                        actual_difficulty,
                        q["question"],
                        q["options"].get(selected, selected),
                        q["options"].get(correct, correct),
                        q["explanation"]
                    )


                st.session_state.quiz_submitted = True

                st.rerun()


    # --------------------------------------------------
    # ANSWER REVIEW
    # --------------------------------------------------

    if st.session_state.quiz_submitted:

        st.success(
            f"🎉 Your Score: "
            f"{st.session_state.quiz_score}/"
            f"{len(st.session_state.quiz_questions)}"
        )

        st.subheader("📖 Answer Review")

        mistakes = []

        for i, q in enumerate(
            st.session_state.quiz_questions
        ):

            selected = st.session_state.quiz_answers[i]

            correct = str(
                q["correct_answer"]
            ).strip().upper()

            if selected == correct:

                st.success(
                    f"Question {i+1}: Correct!"
                )

            else:

                st.error(
                    f"Question {i+1}: Incorrect"
                )

                st.write(
                    f"Your answer: {selected}"
                )

                st.write(
                    f"Correct answer: {correct}"
                )

                mistakes.append(
                    f"Question: {q['question']}\n"
                    f"Student answer: {selected}\n"
                    f"Correct answer: {correct}\n"
                    f"Explanation: {q['explanation']}"
                )

            st.info(
                f"Explanation: {q['explanation']}"
            )


        st.divider()

        if mistakes:

            st.subheader(
                "🧠 Understand Your Mistakes"
            )

            if st.button("Analyse My Mistakes 🔍"):

                with st.spinner(
                    "Analysing your misunderstandings..."
                ):

                    try:

                        feedback = generate_misconception_feedback(
                            topic,
                            language,
                            st.session_state.get(
                                "adaptive_difficulty",
                                level
                            ),
                            "\n\n".join(mistakes)
                        )

                        st.markdown(feedback)

                    except Exception as e:

                        st.error(
                            "Unable to generate feedback."
                        )

                        st.caption(str(e))

        else:

            st.success(
                "Amazing! You answered every question correctly!"
            )


        st.divider()

        if st.button("🔄 Generate Another Quiz"):

            for key in [
                "quiz_questions",
                "quiz_answers",
                "quiz_submitted",
                "quiz_score",
                "adaptive_difficulty",
                "adaptive_message",
                "pdf_quiz_mode",
                "pdf_quiz_topic"
            ]:

                st.session_state.pop(key, None)

            st.rerun()


st.divider()

# =====================================
# LEARNING IMPROVEMENT REPORT
# =====================================


st.subheader("📈 My Learning Improvement")

improvement = calculate_learning_improvement(topic)

if improvement:

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Before Learning",
            f"{improvement['pre_percentage']}%"
        )

    with col2:
        st.metric(
            "After Learning",
            f"{improvement['post_percentage']}%"
        )

    with col3:
        st.metric(
            "Score Improvement",
            f"{improvement['improvement']:+.2f}%"
        )

    st.progress(
        min(
            improvement["post_percentage"] / 100,
            1.0
        )
    )

    if improvement["improvement"] > 0:
        st.success(
            "Excellent! Your understanding has improved."
        )

    elif improvement["improvement"] == 0:
        st.info(
            "Your score remained the same. Keep practising!"
        )

    else:
        st.warning(
            "You may need more practice with this topic."
        )

else:

    st.info(
        "Complete a Pre-Assessment and Post-Assessment "
        "for the same topic to measure your improvement."
    )

st.divider()


# --------------------------------------------------
# AI PERSONALISED TUTOR
# --------------------------------------------------

st.header("🤖 AI Personalised Tutor")

question = st.text_area(
    "What would you like to learn or ask LearnAble AI?",
    key="tutor_question"
)


if st.button("Ask LearnAble AI 🚀", type="primary"):

    if not name.strip():

        st.warning(
            "Please enter your name."
        )

    elif (
        topic is None
        or programming_language == "Select a language"
        or language == "Select a language"
        or level == "Select a level"
    ):

        st.warning(
            "Please complete your learning profile first."
        )

    elif not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        with st.spinner(
            "Your AI tutor is preparing an explanation..."
        ):

            try:

                previous_mistakes = get_misconception_context(
                    topic,
                    programming_language
                )

                personalised_question = question

                if previous_mistakes:

                    personalised_question += f"""

IMPORTANT TEACHING INSTRUCTIONS:

The following are this student's previous mistakes.

{previous_mistakes}

Identify the misunderstandings and address them
while explaining the topic.

Use simpler explanations, step-by-step examples,
and practical programming demonstrations.

Do not simply repeat the previous explanation.
Help the student understand why the mistakes happened.
"""

                answer = explain_topic(
                    topic,
                    programming_language,
                    language,
                    level,
                    personalised_question
                )

                st.success(
                    f"Welcome, {name}!"
                )

                st.subheader(
                    "Your Personalised Explanation"
                )

                st.markdown(answer)

            except Exception as e:

                st.error(
                    "Unable to connect to Gemini. Please try again."
                )

                st.caption(str(e))


st.divider()


# --------------------------------------------------
# INTELLIGENT MISCONCEPTION DETECTION
# --------------------------------------------------

st.header(
    "🧠 Intelligent Misconception Detection"
)

st.write(
    "LearnAble AI analyses your answers to identify "
    "misunderstandings, explain why mistakes happen, "
    "and recommend targeted practice."
)


if st.button("✨ Generate My Practice Question"):

    if (
        topic is None
        or programming_language == "Select a language"
        or language == "Select a language"
        or level == "Select a level"
    ):

        st.warning(
            "Please complete your learning profile first."
        )

    else:

        with st.spinner(
            "Creating your personalised question..."
        ):

            try:

                st.session_state.practice_question = (
                    generate_practice_question(
                        topic,
                        programming_language,
                        language,
                        level
                    )
                )

                st.success(
                    "Your practice question is ready!"
                )

            except Exception as e:

                st.error(
                    "Unable to generate your practice question."
                )

                st.caption(str(e))


practice_question = st.text_area(
    "Your AI-generated practice question",
    key="practice_question",
    disabled=True
)


student_answer = st.text_area(
    "Write your answer here"
)


if st.button("Analyse My Understanding 🔍"):

    if not practice_question.strip() or not student_answer.strip():

        st.warning(
            "Please generate a practice question and enter your answer."
        )

    else:

        with st.spinner("LearnAble AI is analysing your understanding..."):

            try:

                feedback = analyse_student_answer(
                    topic,
                    programming_language,
                    language,
                    level,
                    practice_question,
                    student_answer
                )

                save_misconception(
                    topic,
                    programming_language,
                    level,
                    practice_question,
                    student_answer,
                    "Refer to AI evaluation",
                    feedback
                )

                st.subheader("🔍 Your Personalised Feedback")
                st.markdown(feedback)

                st.success("Your learning response has been saved!")

                with st.expander("📋 View Your Recorded Learning Evidence"):
                    st.write("**Topic:**", topic)
                    st.write("**Your Answer:**", student_answer)
                    st.markdown(feedback)

            except Exception as e:

                st.error("Unable to analyse your answer.")
                st.caption(str(e))


# ==================================================
# PERSONALISED LEARNING MATERIALS
# ==================================================

st.divider()

st.header("📚 Personalised Learning Materials")

st.write(
    "Upload your programming notes or textbook PDF. "
    "LearnAble AI will help you understand the material "
    "through personalised explanations and summaries."
)

uploaded_file = st.file_uploader(
    "Upload your learning material (PDF)",
    type=["pdf"],
    key="learning_pdf"
)


# ==================================================
# PROCESS UPLOADED PDF
# ==================================================

if uploaded_file is not None:

    file_id = uploaded_file.file_id if hasattr(
        uploaded_file, "file_id"
    ) else uploaded_file.name

    if st.session_state.get("pdf_file_id") != file_id:

        with st.spinner("Processing your PDF..."):

            pdf_text = extract_pdf_text(uploaded_file)

            st.session_state.pdf_text = pdf_text
            st.session_state.pdf_file_id = file_id

            st.session_state.pdf_summary = ""

    else:

        pdf_text = st.session_state.get("pdf_text")


    if pdf_text:

        st.success("PDF uploaded and processed successfully! 🎉")

        st.write(f"📄 File: {uploaded_file.name}")

        st.write(
            f"📝 Extracted characters: {len(pdf_text)}"
        )

        with st.expander("Preview extracted PDF content"):

            st.text(pdf_text[:4000])


        # ==================================================
        # AI PERSONALISED PDF EXPLANATION
        # ==================================================

        st.divider()

        st.subheader("🤖 Ask LearnAble AI about your PDF")

        pdf_question = st.text_area(
            "What would you like to understand from this material?",
            key="pdf_question"
        )

        if st.button("Understand My Material 📖"):

            if not pdf_question.strip():

                st.warning("Please enter your question.")

            elif not name.strip():

                st.warning("Please enter your name.")

            elif (
                programming_language == "Select a language"
                or language == "Select a language"
                or level == "Select a level"
            ):

                st.warning(
                    "Please complete your learning profile first."
                )

            else:

                with st.spinner(
                    "AI is studying your material..."
                ):

                    try:

                        answer = explain_topic(
                            topic,
                            programming_language,
                            language,
                            level,
                            f"""
                            Answer using the following PDF material.

                            Explain difficult concepts simply.
                            Use step-by-step examples.
                            Respond in the selected explanation language.

                            PDF MATERIAL:
                            {pdf_text[:15000]}

                            STUDENT QUESTION:
                            {pdf_question}
                            """
                        )

                        st.subheader(
                            "📖 Your Personalised Explanation"
                        )

                        st.markdown(answer)

                    except Exception as e:

                        st.error(
                            "Unable to process your question."
                        )

                        st.caption(str(e))


        # ==================================================
        # AI PDF SUMMARY
        # ==================================================

        st.divider()

        st.subheader("📝 Summarise My Learning Material")

        st.write(
            "Generate a beginner-friendly summary "
            "of your uploaded PDF."
        )

        if st.button("Generate PDF Summary ✨"):

            if (
                programming_language == "Select a language"
                or language == "Select a language"
                or level == "Select a level"
            ):

                st.warning(
                    "Please complete your learning profile first."
                )

            else:

                with st.spinner(
                    "Creating your personalised PDF summary..."
                ):

                    try:

                        summary = explain_topic(
                            topic,
                            programming_language,
                            language,
                            level,
                            f"""
                            Summarise the following PDF material.

                            Include:

                            1. Main concepts
                            2. Important definitions
                            3. Key points to remember
                            4. Simple examples
                            5. Quick revision notes

                            Use simple language suitable for beginners.

                            Preserve programming keywords in English.

                            PDF CONTENT:
                            {pdf_text[:15000]}
                            """
                        )

                        st.session_state.pdf_summary = summary

                    except Exception as e:

                        st.error(
                            "Unable to generate PDF summary."
                        )

                        st.caption(str(e))


        # DISPLAY GENERATED SUMMARY

        if st.session_state.get("pdf_summary"):

            st.divider()

            st.subheader("📚 Your Personalised PDF Summary")

# ==================================================
# PERSONALISED LEARNING MATERIALS
# ==================================================

st.divider()

st.header("📚 Personalised Learning Materials")

st.write(
    "Upload your programming notes or textbook PDF "
    "to receive personalised explanations, summaries "
    "and practice quizzes."
)



if uploaded_file is not None:

    with st.spinner("Processing your PDF..."):

        try:
            pdf_text = extract_pdf_text(uploaded_file)

        except Exception as e:

            pdf_text = ""

            st.error("Unable to process your PDF.")
            st.caption(str(e))


    if pdf_text:

        st.success("PDF uploaded and processed successfully! 🎉")

        st.write(f"📄 File: {uploaded_file.name}")

        st.write(
            f"📝 Extracted characters: {len(pdf_text)}"
        )

        with st.expander("Preview extracted PDF content"):

            st.text(pdf_text[:4000])


        # =====================================
        # AI PERSONALISED PDF EXPLANATION
        # =====================================

        st.divider()

        st.subheader("🤖 Ask LearnAble AI about your PDF")

        pdf_question = st.text_area(
            "What would you like to understand from this material?",
            key="pdf_question"
        )

        if st.button("Understand My Material 📖"):

            if not pdf_question.strip():

                st.warning("Please enter your question.")

            elif not name.strip():

                st.warning("Please enter your name.")

            elif (
                topic is None
                or programming_language == "Select a language"
                or language == "Select a language"
                or level == "Select a level"
            ):

                st.warning(
                    "Please complete your learning profile first."
                )

            else:

                with st.spinner("AI is studying your material..."):

                    try:

                        answer = explain_topic(
                            topic,
                            programming_language,
                            language,
                            level,
                            f"""
                            Answer using the following PDF material.

                            Explain difficult concepts simply.
                            Use step-by-step examples.
                            Respond in the selected explanation language.

                            PDF MATERIAL:
                            {pdf_text[:15000]}

                            STUDENT QUESTION:
                            {pdf_question}
                            """
                        )

                        st.subheader(
                            "📖 Your Personalised Explanation"
                        )

                        st.markdown(answer)

                    except Exception as e:

                        st.error(
                            "Unable to process your question."
                        )

                        st.caption(str(e))


        # =====================================
        # AI PDF SUMMARY
        # =====================================

        st.divider()

        st.subheader("📝 Summarise My Learning Material")

        st.write(
            "Generate a beginner-friendly summary "
            "of your uploaded PDF."
        )

        if st.button("Generate PDF Summary ✨"):

            if (
                programming_language == "Select a language"
                or language == "Select a language"
                or level == "Select a level"
            ):

                st.warning(
                    "Please complete your learning profile first."
                )

            else:

                with st.spinner(
                    "Creating your personalised PDF summary..."
                ):

                    try:

                        summary = explain_topic(
                            topic,
                            programming_language,
                            language,
                            level,
                            f"""
                            Summarise the following PDF material.

                            Include:

                            1. Main concepts
                            2. Important definitions
                            3. Key points to remember
                            4. Simple examples
                            5. Quick revision notes

                            Use simple language suitable for beginners.
                            Preserve programming keywords in English.

                            PDF CONTENT:
                            {pdf_text[:15000]}
                            """
                        )

                        st.session_state.pdf_summary = summary

                    except Exception as e:

                        st.error(
                            "Unable to generate PDF summary."
                        )

                        st.caption(str(e))


        if st.session_state.get("pdf_summary"):

            st.divider()

            st.subheader("📚 Your Personalised PDF Summary")

            st.markdown(
                st.session_state.pdf_summary
            )


        # =====================================
        # PDF-BASED AI QUIZ
        # =====================================

        st.divider()

        st.subheader("🎯 Generate Quiz from My PDF")

        st.write(
            "Generate five personalised questions "
            "directly from your uploaded study material."
        )

        if st.button("Generate Quiz from My PDF 🚀"):

            if (
                programming_language == "Select a language"
                or language == "Select a language"
                or level == "Select a level"
            ):

                st.warning(
                    "Please complete your learning profile first."
                )

            else:

                with st.spinner(
                    "Generating your PDF-based quiz..."
                ):

                    try:

                        questions = generate_pdf_quiz(
                            pdf_text,
                            programming_language,
                            language,
                            level
                        )

                        st.session_state.quiz_questions = questions
                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False
                        st.session_state.quiz_score = 0
                        st.session_state.quiz_version += 1

                        st.session_state.adaptive_difficulty = level

                        st.session_state.adaptive_message = (
                            "Your quiz was generated from your uploaded PDF."
                        )

                        st.session_state.pdf_quiz_mode = True

                        st.session_state.pdf_quiz_topic = (
                            f"PDF: {uploaded_file.name}"
                        )

                        st.success(
                            "Your PDF-based quiz is ready! 🎉"
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            "Unable to generate your PDF quiz."
                        )

                        st.caption(str(e))


    else:

        st.warning(
            "No extractable text found. "
            "This may be a scanned PDF."
        )

else:

    st.info(
        "Upload a PDF to access personalised learning materials."
    )


st.divider()


# --------------------------------------------------
# ADAPTIVE LEARNING ENGINE
# --------------------------------------------------
st.header("🧩 Adaptive Learning Engine")

st.write(
    "LearnAble AI adapts to your learning progress. "
    "It identifies areas where you need help and adjusts "
    "explanations and practice difficulty accordingly."
)

col1, col2, col3 = st.columns(3)


# =====================================
# DASHBOARD BUTTON
# =====================================

with col1:

    st.info("📊 Understand your progress")

    st.write(
        "View your quiz scores, learning history "
        "and areas that need improvement."
    )

    st.button(
        "View Dashboard",
        key="adaptive_dashboard",
        on_click=open_dashboard,
        use_container_width=True
    )


# =====================================
# ADAPTIVE PRACTICE BUTTON
# =====================================

with col2:

    st.info("🎯 Adjust question difficulty")

    st.write(
        "Automatically choose practice difficulty "
        "based on your latest quiz performance."
    )

    st.button(
        "Start Adaptive Practice",
        key="adaptive_practice_button",
        on_click=start_adaptive_practice,
        use_container_width=True
    )


# =====================================
# RECOMMENDATIONS BUTTON
# =====================================

with col3:

    st.info("📚 Recommend topics to practise")

    st.write(
        "Explore personalised recommendations "
        "based on your learning progress."
    )

    st.button(
        "View Recommendations",
        key="adaptive_recommendations",
        on_click=open_recommendations,
        use_container_width=True
    )


st.divider()


# --------------------------------------------------
# PERSONALISED RECOMMENDATIONS
# --------------------------------------------------

st.subheader(
    "🎯 Your Personalised Learning Recommendations"
)

recommendations = get_adaptive_recommendations()


if recommendations:

    for index, item in enumerate(recommendations):

        with st.container(border=True):

            st.markdown(
                f"**📌 {item['topic']} — "
                f"{item['programming_language']}**"
            )

            st.write(
                f"Repeated incorrect answers: "
                f"{item['mistake_count']}"
            )

            st.warning(
                item["recommendation"]
            )

else:

    st.success(
        "No repeated mistakes detected yet! "
        "Complete more quizzes to unlock personalised recommendations."
    )


st.caption(
    "Your learning journey, your pace, your way."
)

# --------------------------------------------------
# LEARNING EVIDENCE TRACKER
# --------------------------------------------------

st.divider()

st.header("🔎 Learning Evidence Tracker")

st.write(
    "Track detected misconceptions and review "
    "your learning history."
)

evidence = get_misconception_history()

if evidence:

    st.success(
        f"Showing your latest {len(evidence)} learning records."
    )

    for record in evidence:

        with st.container(border=True):

            st.markdown(
                f"**📌 {record.get('topic', 'Learning Topic')}**"
            )

            st.write(
                f"Language: {record.get('programming_language', 'N/A')}"
            )

            st.write(
                f"Misconception: {record.get('misconception', 'N/A')}"
            )

            st.caption(
                f"Recorded: {record.get('created_at', 'Date unavailable')}"
            )

else:

    st.info(
        "Your learning evidence will appear here "
        "after you complete quizzes and misconception analysis."
    )

# --------------------------------------------------
# EXPLAINABLE PERSONALIZED RECOMMENDATIONS
# --------------------------------------------------

st.subheader(
    "🎯 Your Personalised Learning Recommendations"
)

st.write(
    "Understand your learning gaps and discover "
    "what you should practise next."
)

recommendations = get_adaptive_recommendations()

if recommendations:

    for index, item in enumerate(recommendations):

        topic = item["topic"]
        language = item["programming_language"]

        adaptive_result = get_adaptive_difficulty(
            topic,
            language
        )

        with st.container(border=True):

            st.markdown(
                f"### 📌 {topic}"
            )

            st.caption(
                f"Programming Language: {language}"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**🔍 Why was this flagged?**")

                st.info(
                    item.get(
                        "source",
                        "Learning performance"
                    )
                )

            with col2:

                st.markdown("**📊 Recorded learning issues**")

                st.metric(
                    "Attempts requiring improvement",
                    item["mistake_count"]
                )

            st.markdown("**💡 What should you improve?**")

            st.warning(
                item["recommendation"]
            )

            st.markdown("**🎯 Recommended Difficulty**")

            difficulty = adaptive_result["difficulty"]

            if difficulty == "Beginner":

                st.success("🟢 Beginner")

            elif difficulty == "Intermediate":

                st.info("🔵 Intermediate")

            else:

                st.warning("🟣 Advanced")

            st.caption(
                adaptive_result["message"]
            )

            st.button(
                "🚀 Practise This Topic",
                key=f"practice_recommendation_{index}",
                on_click=start_recommended_practice,
                args=(topic, language),
                use_container_width=True
            )

else:

    st.success(
        "🌟 No repeated learning difficulties detected yet!"
    )

    st.info(
        "Complete quizzes and coding exercises to help "
        "LearnAble AI understand your learning needs."
    )


st.caption(
    "Your learning journey, your pace, your way."
)

# --------------------------------------------------
# LEARNING IMPROVEMENT ANALYTICS
# --------------------------------------------------

st.divider()

st.header("📈 Learning Improvement Analytics")

evidence = get_misconception_history()

if evidence:

    total_records = len(evidence)

    topic_counts = {}

    for record in evidence:

        topic = record.get("topic", "Unknown")

        topic_counts[topic] = topic_counts.get(topic, 0) + 1

    unique_topics = len(topic_counts)

    repeated_topics = sum(
        1 for count in topic_counts.values()
        if count > 1
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Records Analysed",
            total_records
        )

    with col2:
        st.metric(
            "Topics Identified",
            unique_topics
        )

    with col3:
        st.metric(
            "Topics With Repeated Issues",
            repeated_topics
        )

    st.subheader("📊 Topic-wise Learning Insights")

    for topic, count in topic_counts.items():

        st.write(f"**{topic}**")

        st.progress(
            min(count / max(total_records, 1), 1.0)
        )

        st.caption(
            f"{count} recorded learning issue(s)"
        )

    if repeated_topics == 0:

        st.success("🌟 No repeated topics in the analysed records.")

    else:

        st.warning(
            f"🎯 Focus on {repeated_topics} topic(s) "
            "with repeated learning issues."
        )

    st.caption(
        "Analytics are based on the latest 10 misconception records."
    )

else:

    st.info(
        "Complete some learning activities to generate analytics."
    )