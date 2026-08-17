import os
import json
import time
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai
import plotly.graph_objects as go

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="RESUMIND AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

ACCENT = "#34d399"
ACCENT_2 = "#14b8a6"
BG = "#0b1020"


# ============================================================
# GLOBAL STYLE
# ============================================================

def inject_css():
    st.markdown(
        """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(16,185,129,0.16), transparent 32%),
            radial-gradient(circle at 92% 15%, rgba(20,184,166,0.12), transparent 32%),
            radial-gradient(circle at 50% 100%, rgba(45,212,191,0.10), transparent 40%),
            #0b1020;
    }

    .main .block-container {
        max-width: 1240px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    /* ---------- Hero ---------- */
    .hero-wrap {
        position: relative;
        padding: 3rem 2.6rem;
        border-radius: 28px;
        background: linear-gradient(135deg, rgba(30,41,59,0.9), rgba(11,16,32,0.95));
        border: 1px solid rgba(148,163,184,0.16);
        box-shadow: 0 30px 80px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.04);
        overflow: hidden;
        margin-bottom: 1.4rem;
    }
    .hero-wrap::before {
        content: "";
        position: absolute; inset: -40% -10% auto auto;
        width: 420px; height: 420px; border-radius: 50%;
        background: radial-gradient(circle, rgba(52,211,153,0.35), transparent 65%);
        filter: blur(10px);
    }
    .hero-eyebrow {
        display: inline-flex; align-items: center; gap: 0.4rem;
        font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em;
        text-transform: uppercase; color: #6ee7b7;
        background: rgba(52,211,153,0.12);
        border: 1px solid rgba(52,211,153,0.28);
        padding: 0.3rem 0.8rem; border-radius: 999px;
    }
    .hero-title {
        font-size: 3.2rem; font-weight: 900; line-height: 1.05;
        margin: 1rem 0 0.5rem 0;
        background: linear-gradient(120deg, #f8fafc 40%, #6ee7b7 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }
    .hero-subtitle { font-size: 1.12rem; color: #94a3b8; max-width: 640px; line-height: 1.6; }

    .pulse-dot {
        display: inline-block; width: 8px; height: 8px; border-radius: 50%;
        background: #4ade80; margin-right: 6px;
        box-shadow: 0 0 0 rgba(74,222,128,0.5);
        animation: pulse 1.8s infinite;
    }
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(74,222,128,0.55); }
        70% { box-shadow: 0 0 0 9px rgba(74,222,128,0); }
        100% { box-shadow: 0 0 0 0 rgba(74,222,128,0); }
    }

    /* ---------- Glass cards ---------- */
    .glass-card {
        padding: 1.4rem 1.3rem;
        border-radius: 18px;
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.14);
        backdrop-filter: blur(6px);
        transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
        height: 100%;
    }
    .glass-card:hover {
        transform: translateY(-3px);
        border-color: rgba(52,211,153,0.4);
        box-shadow: 0 14px 34px rgba(0,0,0,0.28);
    }
    .glass-icon { font-size: 1.6rem; margin-bottom: 0.35rem; }
    .glass-title { font-weight: 700; color: #f1f5f9; font-size: 0.98rem; margin-bottom: 0.2rem; }
    .glass-text { color: #94a3b8; font-size: 0.85rem; line-height: 1.4; }

    /* ---------- Step badges ---------- */
    .step-badge {
        display: inline-flex; align-items: center; justify-content: center;
        width: 34px; height: 34px; border-radius: 10px;
        background: linear-gradient(135deg, #10b981, #14b8a6);
        color: white; font-weight: 800; font-size: 0.95rem;
        margin-bottom: 0.6rem;
    }

    /* ---------- Section label ---------- */
    .section-label {
        font-size: 0.72rem; font-weight: 800; letter-spacing: 0.14em;
        color: #34d399; text-transform: uppercase; margin-bottom: 0.5rem;
    }

    /* ---------- Result verdict card ---------- */
    .verdict-card {
        padding: 1.3rem 1.4rem;
        border-radius: 16px;
        background: linear-gradient(135deg, rgba(16,185,129,0.14), rgba(20,184,166,0.06));
        border: 1px solid rgba(52,211,153,0.28);
        color: #e2e8f0; font-size: 1rem; line-height: 1.6;
    }

    /* ---------- Pills ---------- */
    .pill {
        display: inline-block; padding: 0.4rem 0.85rem; margin: 0.22rem;
        border-radius: 999px; font-size: 0.84rem; font-weight: 600;
        background: rgba(248,113,113,0.12); color: #fca5a5;
        border: 1px solid rgba(248,113,113,0.28);
    }
    .pill-good {
        background: rgba(74,222,128,0.10); color: #86efac;
        border: 1px solid rgba(74,222,128,0.25);
    }

    /* ---------- Bullet rows ---------- */
    .bullet-row {
        display: flex; gap: 0.6rem; align-items: flex-start;
        padding: 0.6rem 0.7rem; border-radius: 12px;
        background: rgba(148,163,184,0.06); margin-bottom: 0.5rem;
        border-left: 3px solid var(--accent, #34d399);
        font-size: 0.92rem; color: #cbd5e1; line-height: 1.5;
    }

    /* ---------- Buttons ---------- */
    .stButton > button {
        border-radius: 14px; font-weight: 700; min-height: 3.1rem;
        border: none;
        background: linear-gradient(135deg, #10b981, #14b8a6);
        color: white;
        transition: filter 0.15s ease, transform 0.15s ease;
    }
    .stButton > button:hover { filter: brightness(1.12); transform: translateY(-1px); }

    .stDownloadButton > button {
        border-radius: 14px; font-weight: 700; min-height: 3rem;
        background: linear-gradient(135deg, #22c55e, #16a34a); border: none; color: white;
    }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a, #0b1020);
        border-right: 1px solid rgba(148,163,184,0.1);
    }

    [data-testid="stFileUploader"] {
        border-radius: 16px;
    }

    hr { border-color: rgba(148, 163, 184, 0.12); }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 6px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0; padding: 0.5rem 1rem;
        background: rgba(148,163,184,0.06); color: #94a3b8; font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(52,211,153,0.16) !important; color: #d1fae5 !important;
    }

    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-thumb { background: rgba(52,211,153,0.35); border-radius: 4px; }

    /* ---------- Landing page ---------- */
    .landing-wrap { position: relative; padding: 1rem 0 0 0; }

    .orb {
        position: fixed; border-radius: 50%; filter: blur(60px);
        opacity: 0.55; pointer-events: none; z-index: 0;
        animation: float 9s ease-in-out infinite;
    }
    .orb-1 { top: -120px; left: -100px; width: 380px; height: 380px;
        background: radial-gradient(circle, rgba(16,185,129,0.55), transparent 70%); }
    .orb-2 { top: 200px; right: -140px; width: 420px; height: 420px;
        background: radial-gradient(circle, rgba(20,184,166,0.45), transparent 70%);
        animation-delay: 2s; }
    .orb-3 { bottom: -140px; left: 30%; width: 380px; height: 380px;
        background: radial-gradient(circle, rgba(45,212,191,0.40), transparent 70%);
        animation-delay: 4s; }
    @keyframes float {
        0%, 100% { transform: translateY(0px) translateX(0px); }
        50% { transform: translateY(-24px) translateX(14px); }
    }

    .landing-hero {
        position: relative; z-index: 1;
        text-align: center;
        padding: 3.4rem 1.5rem 2.6rem 1.5rem;
    }

    .landing-badge {
        display: inline-flex; align-items: center; gap: 0.45rem;
        font-size: 0.76rem; font-weight: 700; letter-spacing: 0.1em;
        text-transform: uppercase; color: #a7f3d0;
        background: rgba(52,211,153,0.14);
        border: 1px solid rgba(52,211,153,0.32);
        padding: 0.4rem 1rem; border-radius: 999px;
        box-shadow: 0 0 24px rgba(52,211,153,0.18);
    }

    .landing-title {
        font-size: 4.2rem; font-weight: 900; line-height: 1.02;
        margin: 1.3rem 0 0.9rem 0; letter-spacing: -0.03em;
        background: linear-gradient(120deg, #ffffff 20%, #6ee7b7 55%, #14b8a6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }

    .landing-subtitle {
        font-size: 1.2rem; color: #94a3b8; line-height: 1.65;
        max-width: 640px; margin: 0 auto;
    }

    .glow-btn-wrap {
        position: relative; z-index: 1;
        display: flex; justify-content: center; margin-top: 2.1rem;
    }
    .glow-btn-wrap .stButton > button {
        font-size: 1.05rem; padding: 0.4rem 1rem;
        box-shadow: 0 10px 40px rgba(16,185,129,0.45);
    }
    .glow-btn-wrap .stButton > button:hover {
        box-shadow: 0 14px 50px rgba(16,185,129,0.65);
    }

    /* stat strip */
    .stat-strip {
        position: relative; z-index: 1;
        display: flex; justify-content: center; gap: 3.2rem;
        flex-wrap: wrap; margin: 2.6rem 0 0.4rem 0;
    }
    .stat-item { text-align: center; }
    .stat-num {
        font-size: 2rem; font-weight: 900; color: #f8fafc;
        background: linear-gradient(120deg, #f8fafc, #6ee7b7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .stat-label { color: #64748b; font-size: 0.8rem; font-weight: 600; letter-spacing: 0.03em; }

    /* mock preview card */
    .mock-card {
        position: relative; z-index: 1;
        max-width: 560px; margin: 2.8rem auto 0 auto;
        padding: 1.3rem 1.5rem;
        border-radius: 20px;
        background: linear-gradient(160deg, rgba(30,41,59,0.85), rgba(15,23,42,0.9));
        border: 1px solid rgba(148,163,184,0.16);
        box-shadow: 0 30px 90px rgba(0,0,0,0.45);
    }
    .mock-dots { display: flex; gap: 6px; margin-bottom: 0.9rem; }
    .mock-dot { width: 10px; height: 10px; border-radius: 50%; }
    .mock-row {
        display: flex; align-items: center; justify-content: space-between;
        padding: 0.55rem 0; border-bottom: 1px dashed rgba(148,163,184,0.14);
        font-size: 0.86rem; color: #cbd5e1;
    }
    .mock-row:last-child { border-bottom: none; }
    .mock-score {
        font-weight: 800; font-size: 1.4rem;
        background: linear-gradient(120deg, #4ade80, #14b8a6);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }

    /* timeline connector for steps */
    .timeline-wrap { position: relative; z-index: 1; margin-top: 0.6rem; }
    .timeline-wrap::before {
        content: "";
        position: absolute; top: 17px; left: 8%; right: 8%; height: 2px;
        background: linear-gradient(90deg, rgba(16,185,129,0.5), rgba(20,184,166,0.5));
        z-index: 0;
    }

    </style>
    """,
        unsafe_allow_html=True,
    )


inject_css()


# ============================================================
# SMALL UI HELPERS
# ============================================================

def feature_card(icon, title, text):
    st.markdown(
        f"""
        <div class="glass-card">
            <div class="glass-icon">{icon}</div>
            <div class="glass-title">{title}</div>
            <div class="glass-text">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def bullet_row(text, color="#34d399"):
    st.markdown(
        f"""<div class="bullet-row" style="--accent:{color}">{text}</div>""",
        unsafe_allow_html=True,
    )


def score_gauge(score):
    if score >= 80:
        bar_color = "#4ade80"
    elif score >= 60:
        bar_color = "#facc15"
    else:
        bar_color = "#f87171"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": " / 100", "font": {"size": 40, "color": "#f8fafc"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#475569", "tickfont": {"color": "#64748b"}},
                "bar": {"color": bar_color, "thickness": 0.28},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 60], "color": "rgba(248,113,113,0.12)"},
                    {"range": [60, 80], "color": "rgba(250,204,21,0.12)"},
                    {"range": [80, 100], "color": "rgba(74,222,128,0.12)"},
                ],
            },
        )
    )
    fig.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#e2e8f0"},
    )
    return fig


# ============================================================
# PDF REPORT GENERATION
# ============================================================

def generate_pdf_report(result, score):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.alignment = TA_CENTER
    heading_style = styles["Heading2"]
    body_style = styles["BodyText"]

    story = [
        Paragraph("🎯 RESUMIND AI", title_style),
        Paragraph("Professional Resume Audit Report", heading_style),
        Spacer(1, 15),
        Paragraph(f"<b>ATS Score:</b> {score}/100", body_style),
        Spacer(1, 10),
        Paragraph("<b>Recruiter Verdict</b>", heading_style),
        Paragraph(str(result.get("recruiter_verdict", "Not available")), body_style),
        Spacer(1, 12),
    ]

    sections = [
        ("💪 Strong Points", "strong_points"),
        ("🔎 Missing Keywords", "missing_keywords"),
        ("⚠️ Weak Resume Bullets", "weak_bullets"),
        ("🛠️ How To Improve", "improvements"),
        ("🚀 Skills To Highlight", "skills_to_highlight"),
        ("✨ Improved Bullet Points", "improved_bullets"),
        ("📐 Recommended Resume Structure", "recommended_structure"),
        ("🎨 Formatting Tips", "formatting_tips"),
    ]

    for title, key in sections:
        story.append(Paragraph(title, heading_style))
        items = result.get(key, [])
        if items:
            story.append(
                ListFlowable(
                    [ListItem(Paragraph(str(item), body_style)) for item in items],
                    bulletType="bullet",
                )
            )
        else:
            story.append(Paragraph("No information available.", body_style))
        story.append(Spacer(1, 10))

    story.append(Paragraph("📝 Suggested Professional Summary", heading_style))
    story.append(Paragraph(str(result.get("professional_summary", "Not available")), body_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("🏁 Final Recommendation", heading_style))
    story.append(Paragraph(str(result.get("recommendation", "Not available")), body_style))
    story.append(Spacer(1, 20))

    story.append(Paragraph("Generated by RESUMIND AI • Powered by Gemini", body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ============================================================
# GEMINI CLIENT
# ============================================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("❌ GEMINI_API_KEY is missing. Please check your .env file.")
    st.stop()

client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-2.5-flash"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def extract_resume_text(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        if uploaded_file.name.lower().endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n".join(pages).strip()
        elif uploaded_file.name.lower().endswith(".txt"):
            return uploaded_file.read().decode("utf-8", errors="ignore").strip()
        return ""
    except Exception as e:
        st.error(f"❌ Could not read resume: {e}")
        return ""


def analyze_resume(resume_text, job_description, experience_level, analysis_mode):
    system_prompt = f"""
You are an expert technical recruiter and ATS resume reviewer.

Your job is to critically evaluate a candidate's resume against
a target job description.

Experience Level:
{experience_level}

Recruiter Mode:
{analysis_mode}

Recruiter Mode Rules:

Balanced:
Give honest but constructive feedback.

Strict:
Evaluate like a competitive technical recruiter.

Brutal:
Be brutally honest. Identify weak claims, generic statements,
missing technical skills, poor achievements, and anything that
would make a recruiter reject the candidate.

Analyze the resume against the job description.

You MUST provide:

1. ATS score from 0 to 100.
2. Recruiter verdict.
3. Strong points.
4. Missing keywords and technical skills.
5. Weak resume bullet points.
6. Specific improvements.
7. Skills that should be highlighted.
8. Suggested improved bullet points.
9. Overall recommendation.
10. Recommended resume structure for this candidate.
11. A professional summary tailored to the target job.
12. Specific formatting and ordering suggestions.

Do NOT invent experience or skills that are not supported by the resume.

For the recommended structure:
- Decide which sections should appear.
- Decide the best order.
- Explain briefly why that order is suitable.
- Tailor it to the candidate's experience level and target job.

Return ONLY valid JSON.
Use exactly this structure:

{{
    "ats_score": 0,
    "recruiter_verdict": "",
    "strong_points": [],
    "missing_keywords": [],
    "weak_bullets": [],
    "improvements": [],
    "skills_to_highlight": [],
    "improved_bullets": [],
    "recommendation": "",
    "recommended_structure": [],
    "professional_summary": "",
    "formatting_tips": []
}}
"""

    user_prompt = f"""
TARGET JOB DESCRIPTION
======================

{job_description}


CANDIDATE RESUME
================

{resume_text}
"""

    full_prompt = system_prompt + "\n\n" + user_prompt

    last_error = None
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=MODEL_NAME, contents=full_prompt)

            if not response or not response.text:
                raise ValueError("Gemini returned an empty response.")

            raw_text = response.text.strip()
            raw_text = raw_text.replace("```json", "").replace("```", "").strip()

            result = json.loads(raw_text)
            return result

        except Exception as e:
            last_error = e
            if attempt < 2:
                time.sleep(2)

    raise RuntimeError(f"Gemini analysis failed after 3 attempts: {last_error}")


# ============================================================
# LANDING PAGE
# ============================================================

if "started" not in st.session_state:
    st.session_state.started = False

if not st.session_state.started:

    st.markdown(
        """
        <div class="orb orb-1"></div>
        <div class="orb orb-2"></div>
        <div class="orb orb-3"></div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="landing-hero">
            <span class="landing-badge">✨ AI Resume Intelligence</span>
            <div class="landing-title">RESUMIND AI</div>
            <div class="landing-subtitle">
                Turn your resume into a recruiter-ready application. Upload your resume,
                paste the job description, and let AI analyze your ATS compatibility,
                missing skills, weak bullet points, and recruiter readiness — instantly.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.markdown('<div class="glow-btn-wrap">', unsafe_allow_html=True)
        if st.button("🚀 Analyze My Resume", use_container_width=True, type="primary"):
            st.session_state.started = True
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="stat-strip">
            <div class="stat-item"><div class="stat-num">30s</div><div class="stat-label">AVG. ANALYSIS TIME</div></div>
            <div class="stat-item"><div class="stat-num">12+</div><div class="stat-label">INSIGHT CATEGORIES</div></div>
            <div class="stat-item"><div class="stat-num">100%</div><div class="stat-label">PRIVATE & ON-DEMAND</div></div>
            <div class="stat-item"><div class="stat-num">PDF</div><div class="stat-label">DOWNLOADABLE REPORT</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="mock-card">
            <div class="mock-dots">
                <div class="mock-dot" style="background:#f87171;"></div>
                <div class="mock-dot" style="background:#facc15;"></div>
                <div class="mock-dot" style="background:#4ade80;"></div>
            </div>
            <div class="mock-row"><span>🎯 ATS Score</span><span class="mock-score">87 / 100</span></div>
            <div class="mock-row"><span>🔎 Missing Keywords</span><span>3 found</span></div>
            <div class="mock-row"><span>⚠️ Weak Bullets</span><span>2 flagged</span></div>
            <div class="mock-row"><span>✨ Rewrites Suggested</span><span>5 ready</span></div>
            <div class="mock-row"><span>🧑‍💼 Recruiter Verdict</span><span>Strong Match</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    st.write("")

    col1, col2, col3 = st.columns(3)
    with col1:
        feature_card("🎯", "ATS Analysis", "See how closely your resume matches the target job.")
    with col2:
        feature_card("🤖", "AI Recruiter", "Get honest recruiter-style feedback powered by Gemini.")
    with col3:
        feature_card("✨", "Smart Improvements", "Rewrite weak bullets and improve your resume strategy.")

    st.write("")
    st.markdown('<div class="section-label" style="text-align:center;">How it works</div>', unsafe_allow_html=True)

    st.markdown('<div class="timeline-wrap">', unsafe_allow_html=True)
    step1, step2, step3 = st.columns(3)
    with step1:
        st.markdown('<div class="step-badge">1</div>', unsafe_allow_html=True)
        st.markdown("**Upload**")
        st.caption("Upload your existing resume in PDF or TXT format.")
    with step2:
        st.markdown('<div class="step-badge">2</div>', unsafe_allow_html=True)
        st.markdown("**Target**")
        st.caption("Paste the job description you want to apply for.")
    with step3:
        st.markdown('<div class="step-badge">3</div>', unsafe_allow_html=True)
        st.markdown("**Optimize**")
        st.caption("Get ATS insights, recruiter feedback and actionable improvements.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.divider()
    st.markdown(
        '<div style="text-align:center; color:#64748b; font-size:0.85rem;">'
        "⚡ Powered by Gemini AI • ATS Analysis • Recruiter Intelligence</div>",
        unsafe_allow_html=True,
    )
    st.stop()


# ============================================================
# MAIN APP HEADER
# ============================================================

st.markdown(
    """
    <div class="hero-wrap" style="padding: 2rem 2.4rem;">
        <span class="hero-eyebrow">🎯 Resume Workspace</span>
        <div class="hero-title" style="font-size: 2.2rem; margin-top: 0.7rem;">
            Your Resume. Your Target Job. Your AI Recruiter.
        </div>
        <div class="hero-subtitle" style="font-size:0.98rem;">
            Analyze your resume against any job description and get ATS scoring,
            missing keywords, recruiter feedback, improved bullet points, and a
            personalized resume strategy.
        </div>
        <div style="margin-top:1rem;">
            <span style="color:#4ade80; font-weight:700; font-size:0.85rem;">
                <span class="pulse-dot"></span>Gemini AI Engine Online
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

cap1, cap2, cap3, cap4 = st.columns(4)
with cap1:
    feature_card("🎯", "ATS Score", "Measure your resume-job match.")
with cap2:
    feature_card("🔎", "Keyword Gap", "Find missing technical skills.")
with cap3:
    feature_card("🧑‍💼", "Recruiter Roast", "Get brutally honest feedback.")
with cap4:
    feature_card("✨", "AI Rewrite", "Improve weak resume bullets.")

st.write("")


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown("### ⚙️ Analysis Settings")

experience_level = st.sidebar.selectbox(
    "Experience Level",
    ["Fresher", "Entry Level", "Mid Level", "Experienced"],
)

analysis_mode = st.sidebar.selectbox(
    "Recruiter Mode",
    ["Balanced", "Strict", "Brutal"],
)

st.sidebar.divider()
st.sidebar.info("💡 Tip: Use the exact job description from the position you are applying for.")

with st.sidebar.expander("ℹ️ About RESUMIND AI"):
    st.write(
        "RESUMIND AI uses Google Gemini to evaluate your resume against a job "
        "description, simulating how a recruiter and an ATS system would read it."
    )


# ============================================================
# INPUT SECTION
# ============================================================

left_col, right_col = st.columns(2)

with left_col:
    st.markdown('<div class="section-label">📄 Your Resume</div>', unsafe_allow_html=True)
    resume_file = st.file_uploader(
        "Upload your resume", type=["pdf", "txt"], help="Upload your resume as PDF or TXT.",
        label_visibility="collapsed",
    )
    if resume_file:
        st.markdown(
            f'<span class="pill pill-good">✅ {resume_file.name} uploaded</span>',
            unsafe_allow_html=True,
        )

with right_col:
    st.markdown('<div class="section-label">🎯 Target Job</div>', unsafe_allow_html=True)
    job_description = st.text_area(
        "Paste the Job Description",
        height=220,
        placeholder=(
            "Paste the complete job description here...\n\n"
            "Example:\nWe are looking for a Data Analyst with Python, SQL, "
            "Power BI and Excel experience..."
        ),
        label_visibility="collapsed",
    )

st.write("")
analyze_button = st.button("🚀 Roast My Resume", use_container_width=True, type="primary")
st.write("")


# ============================================================
# ANALYSIS FLOW
# ============================================================

if analyze_button:

    if resume_file is None:
        st.error("❌ Please upload your resume first.")
        st.stop()

    if not job_description.strip():
        st.error("❌ Please paste the target job description.")
        st.stop()

    progress = st.progress(0, text="📄 Reading your resume...")

    resume_text = extract_resume_text(resume_file)
    progress.progress(30, text="📄 Resume parsed...")

    if not resume_text:
        progress.empty()
        st.error("❌ Could not extract text from the resume. Try a text-based PDF or TXT file.")
        st.stop()

    progress.progress(45, text=f"✅ {len(resume_text.split())} words detected. Sending to Gemini...")

    try:
        progress.progress(65, text="🤖 Gemini is judging your resume like a recruiter...")
        result = analyze_resume(resume_text, job_description, experience_level, analysis_mode)
        progress.progress(100, text="✅ Analysis complete!")
        time.sleep(0.4)
        progress.empty()
    except Exception as e:
        progress.empty()
        st.error("❌ AI analysis failed.")
        st.code(str(e))
        st.stop()

    if not isinstance(result, dict):
        st.error("❌ Gemini returned an invalid analysis format.")
        st.stop()

    # --------------------------------------------------------
    # RESULTS
    # --------------------------------------------------------

    st.divider()
    st.markdown('<div class="section-label">📊 Recruiter Analysis</div>', unsafe_allow_html=True)

    score = result.get("ats_score", 0)
    try:
        score = int(score)
    except Exception:
        score = 0
    score = max(0, min(100, score))

    gauge_col, kpi_col = st.columns([1, 1.4])

    with gauge_col:
        st.plotly_chart(score_gauge(score), use_container_width=True, config={"displayModeBar": False})

    with kpi_col:
        k1, k2, k3 = st.columns(3)
        with k1:
            st.metric("🔎 Missing Keywords", len(result.get("missing_keywords", [])))
        with k2:
            st.metric("⚠️ Weak Bullets", len(result.get("weak_bullets", [])))
        with k3:
            st.metric("✨ Rewrites", len(result.get("improved_bullets", [])))

        if score >= 80:
            st.success("🔥 Strong ATS match! Your resume is competitive.")
        elif score >= 60:
            st.warning("⚠️ Decent match, but there are important gaps.")
        else:
            st.error("🚨 Weak ATS match. Significant improvements are needed.")

        st.markdown(
            f'<div class="verdict-card">🧑‍💼 <b>Recruiter\'s Verdict</b><br>'
            f'{result.get("recruiter_verdict", "No verdict returned.")}</div>',
            unsafe_allow_html=True,
        )

    st.write("")

    tab_overview, tab_gaps, tab_rewrites, tab_structure, tab_raw = st.tabs(
        ["💪 Overview", "🔎 Gaps & Weak Points", "✨ Rewrites", "📐 Structure & Summary", "🔧 Raw JSON"]
    )

    with tab_overview:
        st.markdown("##### 💪 What's Working")
        strong_points = result.get("strong_points", [])
        if strong_points:
            for point in strong_points:
                bullet_row(f"✅ {point}", color="#4ade80")
        else:
            st.write("No strong points identified.")

        st.markdown("##### 🚀 Skills To Highlight")
        skills = result.get("skills_to_highlight", [])
        if skills:
            st.markdown(
                "".join(f'<span class="pill pill-good">{s}</span>' for s in skills),
                unsafe_allow_html=True,
            )
        else:
            st.write("No specific skills returned.")

        st.markdown("##### 🏁 Final Recommendation")
        st.warning(result.get("recommendation", "No recommendation returned."))

    with tab_gaps:
        st.markdown("##### 🔎 Missing Keywords")
        missing_keywords = result.get("missing_keywords", [])
        if missing_keywords:
            st.markdown(
                "".join(f'<span class="pill">{k}</span>' for k in missing_keywords),
                unsafe_allow_html=True,
            )
        else:
            st.success("🎉 No major keyword gaps detected.")

        st.write("")
        st.markdown("##### ⚠️ Weak Resume Bullets")
        weak_bullets = result.get("weak_bullets", [])
        if weak_bullets:
            for bullet in weak_bullets:
                bullet_row(bullet, color="#f87171")
        else:
            st.success("No major weak bullets identified.")

        st.write("")
        st.markdown("##### 🛠️ How To Improve")
        improvements = result.get("improvements", [])
        if improvements:
            for improvement in improvements:
                bullet_row(improvement, color="#facc15")
        else:
            st.write("No improvement suggestions returned.")

    with tab_rewrites:
        st.markdown("##### ✨ Improved Bullet Points")
        improved_bullets = result.get("improved_bullets", [])
        if improved_bullets:
            for bullet in improved_bullets:
                bullet_row(f"✨ {bullet}", color="#14b8a6")
        else:
            st.write("No rewritten bullets returned.")

    with tab_structure:
        st.markdown("##### 📐 Recommended Resume Structure")
        recommended_structure = result.get("recommended_structure", [])
        if recommended_structure:
            for i, section in enumerate(recommended_structure, start=1):
                bullet_row(f"<b>{i}.</b> {section}", color="#34d399")
        else:
            st.info("No custom resume structure was returned.")

        st.write("")
        st.markdown("##### 📝 Suggested Professional Summary")
        professional_summary = result.get("professional_summary", "")
        st.info(professional_summary if professional_summary else "No professional summary was generated.")

        st.write("")
        st.markdown("##### 🎨 Resume Formatting Tips")
        formatting_tips = result.get("formatting_tips", [])
        if formatting_tips:
            for tip in formatting_tips:
                bullet_row(f"🎨 {tip}", color="#5eead4")
        else:
            st.write("No formatting tips returned.")

    with tab_raw:
        st.json(result)

    st.divider()
    st.markdown('<div class="section-label">📥 Download Your Resume Audit</div>', unsafe_allow_html=True)

    pdf_file = generate_pdf_report(result, score)

    st.download_button(
        label="📥 Download Professional PDF Report",
        data=pdf_file,
        file_name="RESUMIND_AI_Resume_Audit.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

    st.divider()
    st.caption("🎯 RESUMIND AI | Built with Streamlit + Gemini | AI Resume Intelligence Platform")