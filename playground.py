import streamlit as st

from misconception import save_playground_attempt
from tutor import analyse_code_submission, format_ai_error


def show_playground(language="English", user_id=None, level="Beginner"):

    st.header("💻 AI-Powered Coding & Debugging Sandbox")

    if not user_id:
        st.error("Visitor session unavailable. Please refresh.")
        return

    st.write(
        "Practise Python, C and Java with personalised "
        "AI-powered coding guidance."
    )

    st.divider()

    # LANGUAGE SELECTION

    programming_language = st.selectbox(
        "Choose Programming Language",
        ["Python", "C", "Java"],
        key="playground_language"
    )

    # CHALLENGE LIBRARY

    challenges = {

        "Python": {
            "Print a Message": 'print("Hello, World!")',

            "Add Two Numbers":
                "a = 10\nb = 20\nprint(a + b)",

            "Even or Odd":
                "number = 7\n\nif number % 2 == 0:\n"
                "    print('Even')\nelse:\n"
                "    print('Odd')",

            "Sum Using Loop":
                "total = 0\nfor i in range(1, 11):\n"
                "    total += i\nprint(total)",

            "Find Largest Number":
                "a = 10\nb = 25\nc = 15\n"
                "print(max(a, b, c))",

            "Reverse a String":
                'text = "LearnAble"\nprint(text[::-1])'
        },

        "C": {
            "Print a Message":
                '#include <stdio.h>\n\nint main() {\n'
                '    printf("Hello, World!");\n'
                '    return 0;\n}',

            "Add Two Numbers":
                '#include <stdio.h>\n\nint main() {\n'
                '    int a = 10, b = 20;\n'
                '    printf("%d", a + b);\n'
                '    return 0;\n}',

            "Even or Odd":
                '#include <stdio.h>\n\nint main() {\n'
                '    int n = 7;\n'
                '    if (n % 2 == 0)\n'
                '        printf("Even");\n'
                '    else\n'
                '        printf("Odd");\n'
                '    return 0;\n}',

            "Sum Using Loop":
                '#include <stdio.h>\n\nint main() {\n'
                '    int sum = 0;\n'
                '    for(int i = 1; i <= 10; i++) {\n'
                '        sum += i;\n'
                '    }\n'
                '    printf("%d", sum);\n'
                '    return 0;\n}',

            "Find Largest Number":
                '#include <stdio.h>\n\nint main() {\n'
                '    int a = 10, b = 25, c = 15;\n'
                '    int largest = a;\n'
                '    if(b > largest) largest = b;\n'
                '    if(c > largest) largest = c;\n'
                '    printf("%d", largest);\n'
                '    return 0;\n}',

            "Reverse a Number":
                '#include <stdio.h>\n\nint main() {\n'
                '    int n = 123, rev = 0;\n'
                '    while(n > 0) {\n'
                '        rev = rev * 10 + n % 10;\n'
                '        n /= 10;\n'
                '    }\n'
                '    printf("%d", rev);\n'
                '    return 0;\n}'
        },

        "Java": {
            "Print a Message":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        System.out.println("Hello, World!");\n'
                '    }\n}',

            "Add Two Numbers":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        int a = 10, b = 20;\n'
                '        System.out.println(a + b);\n'
                '    }\n}',

            "Even or Odd":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        int n = 7;\n'
                '        if(n % 2 == 0)\n'
                '            System.out.println("Even");\n'
                '        else\n'
                '            System.out.println("Odd");\n'
                '    }\n}',

            "Sum Using Loop":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        int sum = 0;\n'
                '        for(int i = 1; i <= 10; i++) {\n'
                '            sum += i;\n'
                '        }\n'
                '        System.out.println(sum);\n'
                '    }\n}',

            "Find Largest Number":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        int a = 10, b = 25, c = 15;\n'
                '        System.out.println(Math.max(a, Math.max(b, c)));\n'
                '    }\n}',

            "Reverse a Number":
                'public class Main {\n'
                '    public static void main(String[] args) {\n'
                '        int n = 123, rev = 0;\n'
                '        while(n > 0) {\n'
                '            rev = rev * 10 + n % 10;\n'
                '            n /= 10;\n'
                '        }\n'
                '        System.out.println(rev);\n'
                '    }\n}'
        }
    }

    st.divider()

    # CHALLENGE SELECTION

    st.subheader("🎯 Choose Your Challenge")

    selected_challenge = st.selectbox(
        "Select a programming problem",
        list(challenges[programming_language].keys()),
        key="selected_playground_challenge"
    )

    starter_code = challenges[programming_language][selected_challenge]

    st.info(selected_challenge)

    with st.expander("💡 View Starter Code"):

        st.code(
            starter_code,
            language=programming_language.lower()
        )

    # CODE EDITOR

    st.subheader("⌨️ Your Code Editor")

    code = st.text_area(
        "Write or modify your solution:",
        value=starter_code,
        height=280,
        key=f"editor_{programming_language}_{selected_challenge}"
    )

    st.caption(
        "Write your solution and ask LearnAble AI to analyse it."
    )

    # AI ANALYSIS

    if st.button("🔍 Analyse My Code", type="primary", use_container_width=True):

        if not code.strip():
            st.warning("Please enter your code first.")

        else:
            with st.spinner("🤖 Analysing your code..."):

                try:
                    feedback = analyse_code_submission(
                        code,
                        selected_challenge,
                        programming_language,
                        explanation_language=language,
                        level=level
                    )

                    # Save feedback in session
                    st.session_state["coding_feedback"] = feedback

                    # Identify result from AI response
                    first_line = feedback.strip().splitlines()[0].strip().upper()

                    passed = first_line == "RESULT: CORRECT"

                    # Save attempt for learning analytics
                    save_playground_attempt(
                        selected_challenge,
                        programming_language,
                        code,
                        feedback,
                        passed,
                        user_id
                    )

                    st.success("Code analysis completed!")

                except Exception as e:
                    st.error(format_ai_error(e))


    # Display feedback
    if st.session_state.get("coding_feedback"):

        st.divider()
        st.subheader("🧠 AI Code Analysis")

        raw_feedback = st.session_state["coding_feedback"].strip()
        lines = raw_feedback.splitlines()
        first_line = lines[0].strip().upper() if lines else ""

        if first_line == "RESULT: CORRECT":
            st.success("✅ Result: Correct! Your solution solves this challenge.")
            body = "\n".join(lines[1:]).strip()
        elif first_line == "RESULT: NEEDS_IMPROVEMENT":
            st.warning("🛠️ Result: Needs Improvement. Review the feedback below.")
            body = "\n".join(lines[1:]).strip()
        else:
            body = raw_feedback

        st.markdown(body)