import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")


# ==========================================
# GEMINI CLIENT CONFIGURATION
# ==========================================

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=180000,
        retry_options=types.HttpRetryOptions(
            attempts=2,
            initial_delay=2,
            max_delay=5
        )
    )
)


# ==========================================
# COMMON AI REQUEST HANDLER
# ==========================================

def generate_ai_response(prompt):

    for attempt in range(2):

        try:

            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )

            if response and response.text:
                return response.text.strip()

            raise ValueError("Gemini returned an empty response.")

        except (errors.APIError, TimeoutError) as e:

            error_code = getattr(e, "code", None)

            if error_code == 429:
                raise

            if attempt == 0 and error_code in (500, 503, 504):
                time.sleep(3)
                continue

            if attempt == 0 and isinstance(e, TimeoutError):
                time.sleep(3)
                continue

            raise


# ==========================================
# 1. PERSONALIZED AI TUTOR
# ==========================================

def explain_topic(
    topic,
    programming_language,
    language,
    level,
    question
):

    prompt = f"""
    You are LearnAble AI, an intelligent and patient
    programming tutor for first-year engineering students.

    STUDENT DETAILS:
    Programming language: {programming_language}
    Explanation language: {language}
    Learning level: {level}
    Topic: {topic}
    Student question: {question}

    TEACHING RESPONSIBILITIES:

    1. Understand the student's question and knowledge level.
    2. Explain concepts using simple language.
    3. Give examples in {programming_language}.
    4. Explain code step by step.
    5. Preserve important programming terminology.
    6. If Tamil is selected, use simple Tamil while
       retaining English programming terms.
    7. Mention common beginner misunderstandings.
    8. Give one small practice question.

    ADAPTIVE TEACHING:

    Beginner: Simple explanations and small examples.
    Intermediate: Practical examples and reasoning.
    Advanced: Deeper concepts and edge cases.

    Do not assume prior knowledge.
    Be encouraging and supportive.

    Respond in {language}.
    """

    return generate_ai_response(prompt)


# ==========================================
# 2. GENERATE PRACTICE QUESTION
# ==========================================

def generate_practice_question(
    topic,
    programming_language,
    language,
    level
):

    prompt = f"""
    You are LearnAble AI, a personalised programming tutor.

    Generate ONE practice question.

    Topic: {topic}
    Programming Language: {programming_language}
    Difficulty: {level}
    Explanation language: {language}

    LANGUAGE REQUIREMENTS:

    - If Tamil is selected, use simple Tamil.
    - If English is selected, use simple English.
    - Keep programming keywords and code in English.

    REQUIREMENTS:

    1. Ask only one clear question.
    2. Match the selected difficulty.
    3. Use the selected programming language.
    4. Do not provide the answer.
    5. Do not provide hints.

    Return only the practice question.
    """

    return generate_ai_response(prompt)


# ==========================================
# 3. ANALYSE STUDENT ANSWER
# ==========================================

def analyse_student_answer(
    topic,
    programming_language,
    language,
    level,
    practice_question,
    student_answer
):

    prompt = f"""
    You are LearnAble AI, an intelligent programming tutor.

    Analyse the student's understanding.

    Topic: {topic}
    Programming language: {programming_language}
    Explanation language: {language}
    Student level: {level}

    Practice question: {practice_question}
    Student answer: {student_answer}

    RESPONSIBILITIES:

    1. Evaluate the student's answer.
    2. Identify the likely misconception, if any.
    3. Explain why the thinking may be incorrect.
    4. Give a simple corrective explanation.
    5. Provide an example using {programming_language}.
    6. Give one new practice question targeting the
       identified knowledge gap.

    If the answer is correct, acknowledge the student
    and provide a slightly harder question.

    Do not simply provide the correct answer.
    Help the student understand the concept.

    Respond in {language}.
    """

    return generate_ai_response(prompt)


# ==========================================
# 4. CODING PLAYGROUND FEEDBACK
# ==========================================

def generate_coding_feedback(
    topic,
    expected_output,
    student_output,
    language
):

    if language == "Tamil":

        return f"""
        உங்கள் நிரலின் output எதிர்பார்த்த முடிவுடன்
        பொருந்தவில்லை.

        உங்கள் output: {student_output}

        எதிர்பார்க்கப்படும் output: {expected_output}

        குறிப்புகள்:

        1. உங்கள் கணக்கீட்டை மீண்டும் சரிபார்க்கவும்.
        2. பயன்படுத்திய variable values சரியாக உள்ளதா பார்க்கவும்.
        3. மீண்டும் முயற்சி செய்யவும்!
        """

    return f"""
    Your program output does not match the expected result.

    Your output: {student_output}

    Expected output: {expected_output}

    Let's understand the mistake:

    1. Check the values used in your calculation.
    2. Review the operators in your code.
    3. Compare your logic with the challenge instructions.
    4. Try correcting your solution.

    Remember: Successful execution does not always
    mean your solution is correct!
    """


# ==========================================
# 5. AI CODE ANALYSIS
# ==========================================

def analyse_code_submission(
    code,
    challenge,
    programming_language,
    explanation_language,
    level="Beginner"
):

    prompt = f"""
    You are LearnAble AI, a personalised programming tutor.

    Analyse the student's submitted code carefully.

    Programming language: {programming_language}
    Challenge: {challenge}
    Student level: {level}
    Explanation language: {explanation_language}

    STUDENT CODE:

    {code}

    FIRST, classify the code.

    Return EXACTLY ONE of these labels as the FIRST LINE:

    RESULT: CORRECT
    RESULT: NEEDS_IMPROVEMENT

    Use RESULT: CORRECT only if the code logically
    solves the given challenge.

    Use RESULT: NEEDS_IMPROVEMENT if the code contains
    errors, incomplete logic, or does not solve the challenge.

    Do not mark code correct just because it looks
    syntactically reasonable.

    AFTER THE FIRST LINE, provide these sections:

    ### What You Did Well
    Explain what the student did correctly.

    ### Mistake Identified
    Identify errors or potential problems.
    If the code is correct, clearly say so.

    ### Underlying Misconception
    Explain the programming misconception, if any.
    If there is no misconception, say so.

    ### Corrected Code
    Provide corrected code when necessary.
    If the code is already correct, say that no correction
    is needed.

    ### Recommended Practice
    Suggest one small practice activity.

    LANGUAGE REQUIREMENTS:

    - Explain concepts in simple {explanation_language}.
    - Preserve programming keywords in English.
    - Keep code in {programming_language}.
    - Adapt the explanation to a {level} student.

    IMPORTANT:

    - Do not claim that the code was executed or tested.
    - Judge the code based on its logic and the challenge.
    - Do not invent execution results.
    - The first line must be one of the exact RESULT labels.
    """

    return generate_ai_response(prompt)