import json
from google.genai import types
from tutor import DEFAULT_MODEL, clean_ai_markdown, client


# Common settings for faster, controlled Gemini requests
request_config = types.GenerateContentConfig(
    temperature=0.4,
    http_options=types.HttpOptions(
        timeout=45000,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)

json_request_config = types.GenerateContentConfig(
    temperature=0.4,
    response_mime_type="application/json",
    http_options=types.HttpOptions(
        timeout=45000,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)


def _clean_quiz_questions(questions):
    for question in questions:
        question["question"] = clean_ai_markdown(question["question"])
        question["explanation"] = clean_ai_markdown(question["explanation"])
        question["options"] = {
            key: clean_ai_markdown(str(val))
            for key, val in question["options"].items()
        }
    return questions

def generate_quiz(topic, programming_language, language, level):

    if language == "Tamil":
        language_instruction = """
        IMPORTANT LANGUAGE RULES:

        - Write ALL questions in simple, natural Tamil.
        - Write ALL four answer options in Tamil.
        - Write ALL explanations in Tamil.
        - Do NOT write questions or explanations in English.
        - Use simple Tamil that a beginner student can understand.
        - Keep programming keywords such as if, else, for, while,
          int, print, class and function names in English.
        - Keep code snippets in the selected programming language.
        - Do not translate programming syntax or keywords.
        """
    else:
        language_instruction = """
        IMPORTANT LANGUAGE RULES:

        - Write all questions in simple English.
        - Write all four answer options in English.
        - Write all explanations in simple English.
        - Keep programming code and keywords unchanged.
        """

    prompt = f"""
    You are LearnAble AI, a personalised programming tutor.

    Create exactly 5 multiple-choice programming questions.

    Topic: {topic}
    Programming Language: {programming_language}
    Difficulty: {level}

    {language_instruction}

    Each question must have:
    - One question.
    - Exactly four options: A, B, C, D.
    - Exactly one correct answer.
    - One simple explanation.

    Questions and code must match the selected programming language.

    Return ONLY a valid JSON object with a "questions" list.

    Each question must contain these four fields:
    - question
    - options
    - correct_answer
    - explanation

    The options must be a JSON object with keys A, B, C, D.

    The correct_answer must contain only A, B, C, or D.

    Do not include Markdown or additional text outside the JSON.
    Write math expressions in plain text or inline backticks, never using LaTeX `$...$` delimiters.
    """

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=json_request_config
    )

    result = json.loads(response.text)
    questions = result["questions"]

    if len(questions) != 5:
        raise ValueError("Gemini did not generate exactly 5 questions.")

    return _clean_quiz_questions(questions)


def generate_misconception_feedback(topic, language, level, mistakes):

    prompt = f"""
    You are LearnAble AI, a friendly programming tutor.

    Topic: {topic}
    Language: {language}

    The student answered these questions incorrectly:
    {mistakes}

    For each mistake:
    1. Explain why the answer is wrong.
    2. Explain the correct answer simply.
    3. Give one small example.
    4. Suggest what to practise next.

    Keep the response short and beginner-friendly.
    Use simple Tamil if Tamil is selected.
    Write math expressions in plain text or inline backticks, never using LaTeX `$...$` delimiters.
    """

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=request_config
    )

    return clean_ai_markdown(response.text)

# ==========================================
# GENERATE QUIZ FROM UPLOADED PDF
# ==========================================

def generate_pdf_quiz(
    pdf_text,
    programming_language,
    language,
    level
):

    if language == "Tamil":

        language_instruction = """
        - Write all questions in simple Tamil.
        - Write all four options in Tamil.
        - Write all explanations in Tamil.
        - Keep programming keywords and code in English.
        """

    else:

        language_instruction = """
        - Write all questions in simple English.
        - Write all options in English.
        - Write all explanations in simple English.
        """

    prompt = f"""
    You are LearnAble AI, an intelligent programming tutor.

    Generate exactly 5 multiple-choice questions
    based STRICTLY on the uploaded PDF material.

    Programming Language: {programming_language}
    Difficulty: {level}

    {language_instruction}

    IMPORTANT:
    - Questions must test understanding of the PDF.
    - Do not introduce unrelated topics.
    - Generate exactly four options: A, B, C, D.
    - Include only one correct answer.
    - Provide a clear explanation for every answer.

    UPLOADED PDF CONTENT:

    {pdf_text[:15000]}

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "question": "Question text",
                "options": {{
                    "A": "Option 1",
                    "B": "Option 2",
                    "C": "Option 3",
                    "D": "Option 4"
                }},
                "correct_answer": "A",
                "explanation": "Explanation"
            }}
        ]
    }}
    """

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=json_request_config
    )

    result = json.loads(response.text)

    questions = result["questions"]

    if len(questions) != 5:
        raise ValueError(
            "Gemini did not generate exactly 5 questions."
        )

    for question in questions:

        if (
            not all(
                key in question
                for key in [
                    "question",
                    "options",
                    "correct_answer",
                    "explanation"
                ]
            )
            or set(question["options"].keys()) != {"A", "B", "C", "D"}
            or question["correct_answer"] not in ["A", "B", "C", "D"]
        ):
            raise ValueError("Invalid quiz question format.")

    return _clean_quiz_questions(questions)