import streamlit as st
import subprocess
import tempfile
import sys
import os

from misconception import save_playground_attempt
from tutor import generate_coding_feedback


def show_playground(language="English"):

    st.header("💻 Interactive Coding Playground")

    st.write(
        "Practise programming concepts by writing and running "
        "your own code. Learn at your own pace!"
    )

    st.divider()

    st.subheader("🐍 Python Practice")

    challenges = {
        "Print a Message": {
            "description": "Write a Python program to print Hello, World!",
            "starter": 'print("Hello, World!")',
            "expected": "Hello, World!"
        },

        "Add Two Numbers": {
            "description": "Create two variables and print their sum.",
            "starter": "a = 10\nb = 20\nprint(a + b)",
            "expected": "30"
        },

        "Even or Odd": {
            "description": "Write a program to check whether a number is even or odd.",
            "starter": "number = 7\n\nif number % 2 == 0:\n    print('Even')\nelse:\n    print('Odd')",
            "expected": "Odd"
        },

        "Sum of First N Numbers": {
            "description": "Use a loop to calculate the sum of numbers from 1 to 10.",
            "starter": "total = 0\n\nfor i in range(1, 11):\n    total += i\n\nprint(total)",
            "expected": "55"
        }
    }

    # Challenge selection
    selected_challenge = st.selectbox(
        "Choose a coding challenge",
        list(challenges.keys())
    )

    challenge = challenges[selected_challenge]

    # Challenge instructions
    st.info(challenge["description"])

    # Example code
    with st.expander("💡 View Example Code", expanded=True):

        st.code(
            challenge["starter"],
            language="python"
        )

    # Example explanation
    with st.expander("📖 Understand the Example"):

        if selected_challenge == "Print a Message":

            st.write(
                "The print() function displays text on the screen."
            )

        elif selected_challenge == "Add Two Numbers":

            st.write(
                "a stores 10 and b stores 20. "
                "The + operator adds them. The result is 30."
            )

        elif selected_challenge == "Even or Odd":

            st.write(
                "The % operator gives the remainder. "
                "If a number divided by 2 has remainder 0, it is even."
            )

        elif selected_challenge == "Sum of First N Numbers":

            st.write(
                "The for loop visits numbers from 1 to 10. "
                "The total variable keeps adding each number."
            )

    # Code editor
    st.subheader("💻 Your Code Editor")

    code = st.text_area(
        "Write or modify your Python code here:",
        value=challenge["starter"],
        height=220,
        key=f"playground_code_{selected_challenge}"
    )

    st.caption(
        "You can modify the example or write your own solution."
    )

    # Run code
    if st.button("▶ Run Code", use_container_width=True):

        try:

            with tempfile.TemporaryDirectory() as temp_dir:

                file_path = os.path.join(
                    temp_dir,
                    "student_code.py"
                )

                with open(
                    file_path,
                    "w",
                    encoding="utf-8"
                ) as file:

                    file.write(code)

                result = subprocess.run(
                    [sys.executable, "-I", file_path],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    cwd=temp_dir
                )

                if result.returncode == 0:

                    output = result.stdout.strip()
                    expected = challenge["expected"].strip()

                    st.subheader("Your Output")
                    st.code(output or "No output")

                    st.subheader("Expected Output")
                    st.code(expected)

                    if output == expected:

                        st.success(
                            "🎉 Correct! Your solution passed the test."
                        )

                        save_playground_attempt(
                            selected_challenge,
                            "Python",
                            code,
                            output,
                            True
                        )

                    else:

                        st.warning(
                            "Not quite! Your output doesn't match "
                            "the expected answer."
                        )

                        st.subheader("🧠 LearnAble AI Feedback")

                        feedback = generate_coding_feedback(
                            selected_challenge,
                            expected,
                            output,
                            language
                        )

                        st.info(feedback)

                        save_playground_attempt(
                            selected_challenge,
                            "Python",
                            code,
                            output,
                            False
                        )

                else:

                    st.error(
                        "Your code contains an execution error."
                    )

                    st.subheader("Error Details")
                    st.code(result.stderr)

                    save_playground_attempt(
                        selected_challenge,
                        "Python",
                        code,
                        result.stderr,
                        False
                    )

        except subprocess.TimeoutExpired:

            st.error(
                "Execution timed out. Check your loop or program."
            )

        except Exception as e:

            st.error(f"Something went wrong: {e}")