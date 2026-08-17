<img width="1903" height="873" alt="image" src="https://github.com/user-attachments/assets/ff659c3f-1b9e-496c-b458-e56d61f3f69c" />

# 🧠 ResumeMind — AI-Powered Resume Critic

ResumeMind is an **AI-powered resume analysis and improvement platform** designed to help students and job seekers make their resumes more effective, professional, and job-ready.

The application analyzes an uploaded resume and provides **AI-generated feedback, strengths, weaknesses, improvement suggestions, and an overall resume evaluation**.

---

## 🚀 Live Demo

🌐 **Try ResumeMind:**
[Live Demo](https://airesumecritic-cpvqcayg8zpvmy57xnp5xu.streamlit.app/)

## 💻 GitHub Repository

🔗 **Source Code:**
[GitHub Repository](https://github.com/V19Amit/ai_resume_critic)

---

## ✨ Key Features

* 📄 **Resume Upload** — Upload your resume in PDF format.
* 🤖 **AI-Powered Resume Analysis** — Get intelligent feedback on your resume.
* 📊 **Resume Scoring** — Receive an overall evaluation score.
* 💪 **Strength Analysis** — Identify the strongest parts of your resume.
* ⚠️ **Weakness Detection** — Discover areas that need improvement.
* 💡 **Actionable Suggestions** — Get practical recommendations to improve your resume.
* 🎯 **Job-Oriented Feedback** — Understand how well your resume presents your skills and experience.
* 📑 **Clean Interactive Dashboard** — Easy-to-use interface built with Streamlit.
* ⚡ **Fast AI Feedback** — Analyze resumes and receive results quickly.

---

## 🧠 How ResumeMind Works

```text
        ┌──────────────────┐
        │   Upload Resume  │
        │       PDF        │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Extract Resume   │
        │      Text        │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │   AI Analysis    │
        │   & Evaluation   │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Score & Insights │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Improvements &   │
        │ Recommendations  │
        └──────────────────┘
```

---

## 🛠️ Tech Stack

| Technology               | Purpose                       |
| ------------------------ | ----------------------------- |
| 🐍 Python                | Core programming language     |
| 🎨 Streamlit             | Web application and dashboard |
| 🤖 Generative AI         | Resume analysis and feedback  |
| 📄 PDF Processing        | Resume text extraction        |
| 📊 Plotly                | Interactive visualizations    |
| 🔐 Environment Variables | Secure API configuration      |

---

## 📂 Project Structure

```text
ResumeMind/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   └── screenshots/
│
└── ...
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_URL_HERE
```

### 2. Navigate to the project directory

```bash
cd ResumeMind
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the project directory and add your required AI API key:

```env
GOOGLE_API_KEY=your_api_key_here
```

> ⚠️ Never upload your API key or `.env` file to GitHub.

---

## ▶️ Run Locally

Start the Streamlit application using:

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 📊 Application Workflow

### Step 1 — Upload Resume

Upload your resume as a PDF file.

### Step 2 — Resume Processing

ResumeMind extracts and processes the text from the uploaded document.

### Step 3 — AI Evaluation

The AI analyzes important aspects of the resume, including:

* Content quality
* Skills
* Experience
* Projects
* Achievements
* Structure
* Professional presentation
* Overall effectiveness

### Step 4 — Receive Feedback

The application presents:

* ⭐ Overall score
* 💪 Strengths
* ⚠️ Weaknesses
* 💡 Improvement suggestions
* 🎯 Actionable recommendations

---

## 🎯 Why ResumeMind?

Traditional resume checking often requires manually reviewing the entire document.

ResumeMind makes this process faster by combining **resume processing, Generative AI, and an interactive dashboard** into one simple application.

It can help users:

* Identify resume weaknesses
* Improve content quality
* Present their skills more effectively
* Make their resume more job-ready
* Receive instant AI-powered feedback

---

## 🌍 Real-World Use Cases

ResumeMind can be useful for:

* 🎓 College students
* 💼 Job seekers
* 👨‍💻 Software developers
* 📊 Data analysts
* 🤖 AI/ML aspirants
* 🧑‍🎓 Fresh graduates
* 📄 Internship applicants

---

## 🔮 Future Enhancements

Possible future improvements include:

* 🎯 Job Description vs Resume matching
* 📈 ATS compatibility scoring
* 🔍 Missing keyword detection
* 📝 AI-powered resume rewriting
* 💼 Role-specific resume optimization
* 📊 Skill-gap analysis
* 📑 Resume comparison
* 📥 Downloadable AI analysis report
* 🔗 LinkedIn profile analysis
* 💬 AI career recommendations

---

## 🔐 Privacy

ResumeMind should be used responsibly with personal documents.

Users should avoid uploading sensitive information unnecessarily, and API credentials must never be exposed in source code or public repositories.

---

## 👨‍💻 Author

**Amit Verma**

B.Tech — Computer Science (Data Science)

📍 Bhopal, Madhya Pradesh, India

---

## ⭐ Project Highlights

> **ResumeMind combines Generative AI, Python, PDF processing, and Streamlit to create an intelligent resume evaluation platform that provides actionable feedback to job seekers.**

---

## 📜 License

This project is intended for educational and portfolio purposes.

---


