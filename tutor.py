import logging
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

logger = logging.getLogger(__name__)

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
DEFAULT_TIMEOUT_MS = 30000


# ==========================================
# GEMINI CLIENT CONFIGURATION
# ==========================================

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=DEFAULT_TIMEOUT_MS,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)


# ==========================================
# OUTPUT & ERROR HELPERS
# ==========================================

def clean_ai_markdown(text):
    """Prevent accidental LaTeX math delimiters from rendering blank gaps."""
    if not text:
        return text

    # Split around fenced code blocks so code is never altered
    parts = re.split(r"(```[\s\S]*?```)", text)
    cleaned_parts = []

    for index, part in enumerate(parts):
        if index % 2 == 1:
            cleaned_parts.append(part)
            continue

        # Also preserve inline code spans
        inline_parts = re.split(r"(`[^`\n]+`)", part)
        cleaned_inline = []
        for i, segment in enumerate(inline_parts):
            if i % 2 == 1:
                cleaned_inline.append(segment)
                continue

            # Replace display math $$...$$ with fenced text or inline code
            segment = re.sub(
                r"\$\$([^$]+?)\$\$",
                lambda m: f"`{m.group(1).strip()}`",
                segment,
            )
            # Replace simple inline math $x = 5$ with inline code (skip currency like $100)
            segment = re.sub(
                r"(?<!\\)\$(?!\s)(\d*\.?\d*\s*[A-Za-z_][^$\n]{0,80}?)(?<!\s)\$(?!\d)",
                lambda m: f"`{m.group(1).strip()}`",
                segment,
            )
            segment = re.sub(
                r"(?<!\\)\$(?!\s)([A-Za-z_][^$\n]{0,80}?)(?<!\s)\$(?!\d)",
                lambda m: f"`{m.group(1).strip()}`",
                segment,
            )
            cleaned_inline.append(segment)

        cleaned_parts.append("".join(cleaned_inline))

    return "".join(cleaned_parts)


def format_ai_error(error):
    """Log raw error details server-side and return a learner-friendly message."""
    logger.exception("Gemini request failed: %s", error)

    error_code = getattr(error, "code", None)
    error_text = str(error).lower()

    if error_code == 429 or "resource_exhausted" in error_text or "quota" in error_text:
        return (
            "The AI service has temporarily reached its usage limit. "
            "Please wait a while and try again later."
        )

    if (
        error_code in (500, 503, 504)
        or "unavailable" in error_text
        or "high demand" in error_text
        or "overloaded" in error_text
    ):
        return (
            "The AI model is currently experiencing high demand. "
            "Please try again in a few moments."
        )

    if (
        isinstance(error, TimeoutError)
        or "timeout" in error_text
        or "timed out" in error_text
        or "deadline_exceeded" in error_text
    ):
        return (
            "The AI request took too long and timed out. "
            "Please try again."
        )

    if error_code in (401, 403) or "api_key" in error_text or "api key" in error_text:
        return (
            "The AI service could not be authenticated right now. "
            "Please contact the app maintainer."
        )

    return "Something went wrong while contacting the AI service. Please try again."


# ==========================================
# COMMON AI REQUEST HANDLER
# ==========================================

def generate_ai_response(prompt, timeout_ms=DEFAULT_TIMEOUT_MS, temperature=0.5):

    config = types.GenerateContentConfig(
        temperature=temperature,
        http_options=types.HttpOptions(
            timeout=timeout_ms,
            retry_options=types.HttpRetryOptions(attempts=1)
        )
    )

    for attempt in range(2):

        try:

            response = client.models.generate_content(
                model=DEFAULT_MODEL,
                contents=prompt,
                config=config
            )

            if response and response.text:
                return clean_ai_markdown(response.text.strip())

            raise ValueError("Gemini returned an empty response.")

        except (errors.APIError, TimeoutError) as e:

            error_code = getattr(e, "code", None)

            if error_code == 429 or isinstance(e, TimeoutError):
                raise

            if attempt == 0 and error_code in (500, 503, 504):
                time.sleep(2)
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
    Write math expressions and variable names in plain text or inline backticks (e.g., `x = 5`), never using LaTeX `$...$` or `$$...$$` delimiters.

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
    6. Write math expressions and variables in plain text or inline backticks, never using LaTeX `$...$` delimiters.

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
    Write math expressions and variables in plain text or inline backticks, never using LaTeX `$...$` delimiters.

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
    - Write math expressions and variables in plain text or inline backticks, never using LaTeX `$...$` delimiters.
    """

    return generate_ai_response(prompt, timeout_ms=40000, temperature=0.3)