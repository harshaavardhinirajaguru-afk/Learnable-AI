# 🎓 LearnAble AI

### Your Learning. Your Pace. Your Way.

**LearnAble AI** is an AI-powered personalised programming learning
platform designed to make programming education more accessible,
interactive, and student-friendly.

It helps beginner engineering students understand programming concepts
instead of simply memorising them through personalised tutoring,
adaptive assessments, misconception detection, and interactive coding
practice.

------------------------------------------------------------------------

## 💡 The Problem

Many first-year engineering students face difficulties learning
programming due to:

-   Complex English programming terminology.
-   Different levels of prior programming knowledge.
-   Traditional learning methods focused on memorisation.
-   Difficulty identifying conceptual misunderstandings.
-   Lack of personalised learning assistance.

LearnAble AI addresses these challenges through an adaptive and
bilingual learning environment.

------------------------------------------------------------------------

## 🚀 Key Features

### 1. 🤖 Personalised AI Tutor

-   AI-powered programming explanations.
-   Supports English and Tamil.
-   Adapts explanations to the student's learning level.
-   Provides step-by-step programming examples.

### 2. 📝 Adaptive Quiz Generation

-   Generates personalised MCQ quizzes.
-   Evaluates student performance.
-   Identifies topics requiring additional practice.

### 3. 🧠 Intelligent Misconception Detection

-   Analyses student answers.
-   Identifies potential conceptual misunderstandings.
-   Provides corrective explanations.
-   Generates targeted practice questions.

### 4. 🎯 Adaptive Learning Engine

-   Uses student performance and learning records.
-   Recommends topics for improvement.
-   Suggests appropriate difficulty levels.

### 5. 💻 Interactive Coding Playground

-   Provides beginner-friendly Python challenges.
-   Evaluates program outputs.
-   Offers feedback to help students correct mistakes.

### 6. 📚 Personalised Learning Materials

-   Supports PDF uploads.
-   Extracts educational content from documents.
-   Provides PDF-based question answering.
-   Generates summaries and practice quizzes.

### 7. 📊 Learning Analytics Dashboard

-   Tracks quiz performance.
-   Displays learning history.
-   Identifies recurring learning difficulties.
-   Provides topic-wise learning insights.

------------------------------------------------------------------------

## 🛠️ Technology Stack

  Technology          Purpose
  ------------------- -----------------------------------------
  Python              Core development
  Streamlit           Web application interface
  Google Gemini API   Generative AI and personalised tutoring
  SQLite              Student profiles and learning records
  PyMuPDF             PDF text extraction
  Pandas              Data processing and analytics

------------------------------------------------------------------------

## 🏗️ System Architecture

``` text
                STUDENT
                   |
                   v
             STREAMLIT UI
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
    AI Tutor     Quiz      Playground
       |           |           |
       +-----------+-----------+
                   |
                   v
          ADAPTIVE LEARNING
               ENGINE
                   |
       +-----------+-----------+
       |                       |
       v                       v
  MISCONCEPTION            PERFORMANCE
   DETECTION                ANALYSIS
       |                       |
       +-----------+-----------+
                   |
                   v
         PERSONALIZED LEARNING
           RECOMMENDATIONS
                   |
                   v
             SQLITE DATABASE
                   |
                   v
          LEARNING DASHBOARD
```

------------------------------------------------------------------------

## 📂 Project Structure

``` text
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
├── LICENSE
└── .gitignore
```

------------------------------------------------------------------------

## ⚙️ Installation and Setup

### Prerequisites

-   Python 3.10 or later
-   Git
-   Google Gemini API key

### Step 1: Clone the repository

``` bash
git clone https://github.com/harshaavardhinirajaguru-afk/Learnable-AI.git
```

### Step 2: Navigate to the project folder

``` bash
cd Learnable-AI
```

### Step 3: Install dependencies

``` bash
pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file in the project directory.

Add:

``` env
GEMINI_API_KEY=your_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### Step 5: Run the application

``` bash
streamlit run app.py
```

The application will open in your default browser.

------------------------------------------------------------------------

## 🎯 Our Vision

LearnAble AI aims to make programming education more inclusive by
allowing students to:

-   Learn in a language they understand.
-   Progress at their own learning pace.
-   Identify and overcome misconceptions.
-   Practise through interactive activities.
-   Build genuine conceptual understanding.

**Because programming should be about understanding, not memorising.**

------------------------------------------------------------------------

## 🏆 Hackathon Project

**Event:** GHCI 2027 Hackathon\
**Track:** Accessible Learning\
**Project:** LearnAble AI

------------------------------------------------------------------------

## 👩‍💻 Author

Developed as an individual hackathon project.

------------------------------------------------------------------------

⭐ If you find this project interesting, consider giving the repository
a star!
