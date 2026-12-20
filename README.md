# LearnAble AI 🎓

### Your Learning. Your Pace. Your Way.

LearnAble AI is an AI-powered personalised programming learning platform designed to make programming education more accessible, interactive, and student-friendly.

It focuses on helping beginner engineering students understand programming concepts rather than simply memorising them.

By combining Generative AI, adaptive learning techniques, and misconception detection, LearnAble AI creates a personalised learning experience based on each student's understanding and progress.

## 🚀 Problem Statement

Many first-year engineering students struggle to learn programming because of:

- Complex English programming terminology.
- Different levels of prior programming knowledge.
- Traditional learning approaches that focus on memorisation.
- Difficulty identifying and correcting conceptual misunderstandings.
- Limited access to personalised learning support.

LearnAble AI addresses these challenges through an adaptive and bilingual learning environment.

## 💡 Key Features

### 1. Personalised AI Tutor
- AI-generated explanations based on the student's learning level.
- Supports English and Tamil explanations.
- Provides programming examples and step-by-step guidance.

### 2. Adaptive Quiz Generation
- Generates personalised multiple-choice quizzes.
- Evaluates student performance.
- Helps identify topics that need further attention.

### 3. Intelligent Misconception Detection
- Analyses student answers.
- Identifies potential conceptual misunderstandings.
- Provides targeted explanations and practice questions.

### 4. Adaptive Learning Engine
- Uses learning performance and recorded mistakes.
- Recommends topics for additional practice.
- Adjusts suggested difficulty based on student performance.

### 5. Interactive Coding Playground
- Provides beginner-friendly Python coding challenges.
- Evaluates program output.
- Offers feedback to help students correct mistakes.

### 6. Personalised Learning Materials
- Supports PDF uploads.
- Extracts educational content from uploaded documents.
- Provides AI-powered PDF question answering, summarisation, and quiz generation.

### 7. Learning Analytics Dashboard
- Tracks quiz performance.
- Displays learning history.
- Highlights topics with recurring learning difficulties.
- Provides insights into student progress.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| Google Gemini API | Generative AI and personalised tutoring |
| SQLite | Student profiles and learning records |
| PyMuPDF | PDF text extraction |
| Pandas | Data handling and analytics |

## 🏗️ System Architecture

```text
             STUDENT
                |
                v
          STREAMLIT UI
                |
       +--------+--------+
       |        |        |
       v        v        v
     AI Tutor  Quiz   Playground
       |        |        |
       +--------+--------+
                |
                v
       ADAPTIVE LEARNING ENGINE
                |
       +--------+--------+
       |                 |
       v                 v
 MISCONCEPTION       PERFORMANCE
   DETECTION           ANALYSIS
       |                 |
       +--------+--------+
                |
                v
       PERSONALIZED
       RECOMMENDATIONS
                |
                v
          SQLITE DATABASE
                |
                v
       LEARNING DASHBOARD
```

## 📂 Project Structure

```text
LearnAble-AI/
│
├── app.py
├── tutor.py
├── quiz.py
├── misconception.py
├── progress.py
├── dashboard.py
├── playground.py
├── pdf_processor.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/LearnAble-AI.git
```

### 2. Navigate to the project directory

```bash
cd LearnAble-AI
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your API key or `.env` file to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🎯 Our Vision

LearnAble AI aims to make programming education more inclusive by creating a learning environment where students can learn in a language they understand, at a difficulty level suited to their knowledge, and through feedback that helps them genuinely understand concepts.

**Because learning programming should be about understanding, not memorising.**

## 👩‍💻 Developed For

GHCI 2027 Hackathon – Accessible Learning Track

## 📌 Project Status

Prototype developed with personalised tutoring, adaptive quizzes, misconception detection, coding practice, PDF-based learning, and learning analytics.
