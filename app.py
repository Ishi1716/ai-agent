
from io import BytesIO
from reportlab.lib.pagesizes import A4

import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai

from tools import calculator, get_current_time
from pdf_tool import search_pdf
from memory import ConversationMemory
from io import BytesIO
from pypdf import PdfReader
from rag import split_text, search_chunks

load_dotenv()

# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NOVA | Intelligence Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# ============================================================
# WARM IVORY + COCOA BROWN THEME
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

    :root {
        color-scheme: light;
        --background: #F7F3EB;
        --surface: #FFFDF8;
        --surface-alt: #EDE3D5;
        --brown: #493528;
        --brown-dark: #302219;
        --muted: #75685B;
        --accent: #795744;
        --border: #DED0BF;
        --shadow: 0 8px 28px rgba(78, 57, 39, 0.07);
        --primary-color: #795744;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* APP CANVAS */
    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: #F7F3EB !important;
        color: #302219 !important;
        color-scheme: light !important;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        background: #F7F3EB !important;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background: #EDE3D5 !important;
        border-right: 1px solid #DED0BF !important;
    }

    [data-testid="stSidebar"] * {
        color: #302219;
    }

    [data-testid="stSidebar"] .stRadio label {
        background: transparent !important;
        border-radius: 10px;
        padding: 5px 8px;
    }

    /* TYPOGRAPHY */
    h1, h2, h3, h4 {
        color: #302219 !important;
        letter-spacing: -0.4px;
    }

    h1 {
        font-family: 'Playfair Display', serif !important;
        font-weight: 600 !important;
    }

    p, li, label, .stMarkdown, .stCaption {
        color: #382B25;
    }

    [data-testid="stMarkdownContainer"] {
        color: #382B25 !important;
    }

    /* METRIC CARDS */
    [data-testid="stMetric"] {
        background: #FFFDF8 !important;
        color: #302219 !important;
        border: 1px solid #DED0BF !important;
        padding: 18px;
        border-radius: 18px;
        box-shadow: var(--shadow);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: #75685B !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #302219 !important;
    }

    /* HOME HERO */
    .nova-eyebrow {
        color: #80654C !important;
        text-transform: uppercase;
        letter-spacing: 3px;
        font-size: 11px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .nova-hero {
        background: linear-gradient(135deg, #FFFDF8 0%, #EEE1D0 100%) !important;
        border: 1px solid #DED0BF;
        border-radius: 26px;
        padding: 36px;
        box-shadow: var(--shadow);
        position: relative;
        overflow: hidden;
        min-height: 250px;
    }

    .nova-hero h1 {
        font-family: 'Playfair Display', serif !important;
        font-size: 43px;
        margin: 0;
        color: #302219 !important;
    }

    .nova-hero p {
        color: #625143 !important;
        font-size: 15px;
        max-width: 520px;
        line-height: 1.8;
    }

    .nova-planet {
        width: 145px;
        height: 145px;
        margin: 10px auto;
        border-radius: 50%;
        background: radial-gradient(
            circle at 30% 25%,
            #FFF9EC 0%,
            #D9C1A2 25%,
            #B2916D 52%,
            #72553F 78%,
            #473326 100%
        );
        box-shadow:
            inset -15px -18px 28px rgba(57, 36, 23, 0.35),
            inset 8px 8px 20px rgba(255, 255, 255, 0.65),
            0 20px 35px rgba(79, 53, 33, 0.18);
        position: relative;
    }

    .nova-planet:after {
        content: "";
        position: absolute;
        width: 190px;
        height: 55px;
        left: -23px;
        top: 45px;
        border: 2px solid rgba(129, 96, 65, 0.7);
        border-radius: 50%;
        transform: rotate(-22deg);
    }

    /* FEATURE CARDS */
    .nova-card {
        background: #FFFDF8 !important;
        color: #302219 !important;
        border: 1px solid #DED0BF !important;
        border-radius: 19px;
        padding: 23px;
        min-height: 145px;
        box-shadow: var(--shadow);
    }

    .nova-card h3 {
        color: #302219 !important;
        font-size: 17px;
        margin-bottom: 8px;
    }

    .nova-card p {
        color: #75685B !important;
        font-size: 13px;
        line-height: 1.7;
    }

    .nova-number {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        color: #92775B !important;
        margin-bottom: 13px;
    }

    .nova-section-label {
        color: #80654C !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* CHAT MESSAGES */
    [data-testid="stChatMessage"] {
        background: #FFFDF8 !important;
        color: #302219 !important;
        border: 1px solid #DED0BF !important;
        border-radius: 17px !important;
        padding: 16px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 4px 14px rgba(72, 48, 30, 0.05) !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] h1,
    [data-testid="stChatMessage"] h2,
    [data-testid="stChatMessage"] h3,
    [data-testid="stChatMessage"] h4,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] em,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        color: #302219 !important;
        opacity: 1 !important;
    }

    /* ========================================================
       GLOBAL INPUT FIX — IVORY BOXES, COCOA TEXT
       Covers Streamlit and BaseWeb nested input components.
       ======================================================== */

    .stApp input,
    .stApp textarea,
    .stApp select,
    .stApp [data-baseweb="input"] input,
    .stApp [data-baseweb="textarea"] textarea,
    .stApp [data-baseweb="base-input"] input,
    .stApp [data-testid="stTextInput"] input,
    .stApp [data-testid="stTextArea"] textarea,
    .stApp [data-testid="stNumberInput"] input,
    .stApp [data-testid="stDateInput"] input,
    .stApp [data-testid="stTimeInput"] input {
        background-color: #FFFDF8 !important;
        color: #302219 !important;
        -webkit-text-fill-color: #302219 !important;
        caret-color: #493528 !important;
        border-color: #CDB9A2 !important;
        opacity: 1 !important;
        color-scheme: light !important;
    }

    /* The actual outer wrappers around text inputs */
    .stApp [data-baseweb="input"],
    .stApp [data-baseweb="textarea"],
    .stApp [data-baseweb="base-input"],
    .stApp [data-testid="stTextInput"] > div > div,
    .stApp [data-testid="stTextArea"] > div > div,
    .stApp [data-testid="stNumberInput"] > div > div,
    .stApp [data-testid="stDateInput"] > div > div {
        background: #FFFDF8 !important;
        border-color: #CDB9A2 !important;
        border-radius: 12px !important;
        box-shadow: none !important;
    }

    /* Text-area inner elements */
    .stApp [data-baseweb="textarea"] *,
    .stApp [data-testid="stTextArea"] * {
        background-color: #FFFDF8 !important;
        color: #302219 !important;
        -webkit-text-fill-color: #302219 !important;
    }

    /* Placeholder text */
    .stApp input::placeholder,
    .stApp textarea::placeholder,
    .stApp [data-baseweb="input"] input::placeholder,
    .stApp [data-baseweb="textarea"] textarea::placeholder {
        color: #8A7969 !important;
        -webkit-text-fill-color: #8A7969 !important;
        opacity: 1 !important;
    }

    /* Focus state */
    .stApp input:focus,
    .stApp textarea:focus,
    .stApp [data-baseweb="input"]:focus-within,
    .stApp [data-baseweb="textarea"]:focus-within,
    .stApp [data-baseweb="base-input"]:focus-within {
        background-color: #FFFFFF !important;
        color: #302219 !important;
        -webkit-text-fill-color: #302219 !important;
        border-color: #896D52 !important;
        box-shadow: 0 0 0 1px #896D52 !important;
        outline: none !important;
    }

    /* Chat composer — including its internal container */
    .stApp [data-testid="stChatInput"],
    .stApp [data-testid="stChatInput"] > div,
    .stApp [data-testid="stChatInput"] > div > div,
    .stApp [data-testid="stChatInput"] [data-baseweb="textarea"],
    .stApp [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background: #FFFDF8 !important;
        border: 1px solid #CDB9A2 !important;
        border-radius: 16px !important;
        box-shadow: 0 5px 18px rgba(72, 48, 30, 0.07) !important;
    }

    .stApp [data-testid="stChatInput"] textarea,
    .stApp [data-testid="stChatInput"] textarea:focus {
        background: #FFFDF8 !important;
        color: #302219 !important;
        -webkit-text-fill-color: #302219 !important;
        caret-color: #493528 !important;
        opacity: 1 !important;
        box-shadow: none !important;
    }

    .stApp [data-testid="stChatInput"] textarea::placeholder {
        color: #8A7969 !important;
        -webkit-text-fill-color: #8A7969 !important;
        opacity: 1 !important;
    }

    .stApp [data-testid="stChatInput"] button {
        background: #E9DCCB !important;
        color: #493528 !important;
        border: none !important;
    }

    .stApp [data-testid="stChatInput"] button svg {
        fill: #493528 !important;
        color: #493528 !important;
    }

    /* SELECT BOXES AND DROPDOWNS */
    .stApp [data-baseweb="select"] > div {
        background: #FFFDF8 !important;
        color: #302219 !important;
        border-color: #CDB9A2 !important;
        border-radius: 12px !important;
        box-shadow: none !important;
    }

    .stApp [data-baseweb="select"] input {
        background: transparent !important;
        color: #302219 !important;
        -webkit-text-fill-color: #302219 !important;
    }

    .stApp [data-baseweb="select"] span,
    .stApp [data-baseweb="select"] div {
        color: #302219 !important;
    }

    /* Dropdown menu surface and options */
    .stApp [data-baseweb="popover"],
    .stApp [data-baseweb="menu"],
    .stApp [role="listbox"],
    .stApp [role="option"] {
        background: #FFFDF8 !important;
        color: #302219 !important;
    }

    .stApp [role="option"] *,
    .stApp [role="listbox"] * {
        color: #302219 !important;
    }

    .stApp [role="option"]:hover,
    .stApp [role="option"][aria-selected="true"] {
        background: #EDE3D5 !important;
        color: #302219 !important;
    }

    /* MULTISELECT TAGS */
    .stApp [data-baseweb="tag"] {
        background: #EDE3D5 !important;
        color: #493528 !important;
        border: 1px solid #DED0BF !important;
    }

    .stApp [data-baseweb="tag"] span {
        color: #493528 !important;
    }

    /* RADIO BUTTONS AND CHECKBOXES */
    .stApp [data-testid="stRadio"] label,
    .stApp [data-testid="stCheckbox"] label {
        color: #302219 !important;
    }

    .stApp [data-testid="stRadio"] label p,
    .stApp [data-testid="stCheckbox"] label p {
        color: #302219 !important;
    }

    /* BUTTONS */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] button {
        background: #795744 !important;
        color: #FFFFFF !important;
        border: 1px solid #795744 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        min-height: 42px;
        transition: all 0.2s ease;
    }

    .stButton > button *,
    .stDownloadButton > button *,
    [data-testid="stFormSubmitButton"] button * {
        color: #FFFFFF !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        background: #604332 !important;
        color: #FFFFFF !important;
        border-color: #604332 !important;
    }

    /* ALERTS */
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div {
        background: #FFFDF8 !important;
        color: #493528 !important;
        border: 1px solid #DED0BF !important;
        border-radius: 13px !important;
    }

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: #493528 !important;
    }

    /* EXPANDERS */
    [data-testid="stExpander"],
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary {
        background: #FFFDF8 !important;
        color: #302219 !important;
        border-color: #DED0BF !important;
        border-radius: 12px !important;
    }

    /* TABS */
    .stTabs [data-baseweb="tab-list"] {
        background: #EDE3D5 !important;
    }

    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] * {
        color: #493528 !important;
    }

    .stTabs [aria-selected="true"] {
        color: #795744 !important;
        border-bottom-color: #795744 !important;
    }

    /* TABLES */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background: #FFFDF8 !important;
        color: #302219 !important;
    }

    /* CODE OUTPUT */
    [data-testid="stCode"],
    .stCode,
    pre,
    code {
        background-color: #EEE5D9 !important;
        color: #49372C !important;
    }

    /* PROGRESS */
    [data-testid="stProgress"] > div > div {
        background: #795744 !important;
    }

    /* SIDEBAR SELECTED NAVIGATION */
    [data-testid="stSidebar"] [aria-selected="true"] {
        background: #DCCBB8 !important;
        color: #302219 !important;
    }

    /* SEPARATORS AND LAYOUT */
    hr {
        border-color: #DED0BF !important;
    }

    [data-testid="stVerticalBlock"],
    [data-testid="stHorizontalBlock"] {
        color: #302219;
    }

    @media (max-width: 768px) {
        .nova-hero {
            padding: 24px;
        }

        .nova-hero h1 {
            font-size: 32px;
        }
    }

    /* Fix PDF upload visibility */
    [data-testid="stFileUploader"] {
        background-color: #F7F3EB !important;
        color: #302219 !important;
        padding: 12px !important;
        border-radius: 12px !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background-color: #FFFDF8 !important;
        border: 1px dashed #BCA58F !important;
    }

    [data-testid="stFileUploaderDropzone"] * {
        color: #302219 !important;
    }

    [data-testid="stFileUploaderDropzone"] button {
        background-color: #E8D8C7 !important;
        color: #302219 !important;
        border: 1px solid #BCA58F !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "activity" not in st.session_state:
    st.session_state.activity = []

if "memory" not in st.session_state:
    try:
        st.session_state.memory = ConversationMemory()
    except Exception:
        st.session_state.memory = None

if "task_plan" not in st.session_state:
    st.session_state.task_plan = ""

if "last_pdf_result" not in st.session_state:
    st.session_state.last_pdf_result = ""

if "last_pdf_question" not in st.session_state:
    st.session_state.last_pdf_question = ""

# ============================================================
# GEMINI CLIENT
# ============================================================

def get_client():
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            api_key = ""

    if not api_key:
        return None

    return genai.Client(api_key=api_key)


def generate_gemini(prompt, history=None):
    """Generate a Gemini answer using recent conversation context."""

    client = get_client()

    if client is None:
        return (
            "Your Gemini API key was not found. Add GEMINI_API_KEY "
            "to your .env file or Streamlit secrets."
        )

    contents = []

    if history:
        for message in history[-12:]:
            role = message.get("role", "user")
            content = message.get("content", message.get("message", ""))

            if role not in ("user", "assistant") or not content:
                continue

            contents.append({
                "role": "model" if role == "assistant" else "user",
                "parts": [{"text": str(content)}],
            })

    contents.append({
        "role": "user",
        "parts": [{
            "text": (
                "You are NOVA, an AI productivity, research, and learning "
                "assistant. Be accurate, clear, practical, and friendly. "
                "Explain technical concepts step by step for beginners. "
                "Do not claim to have performed actions you did not perform.\n\n"
                + str(prompt)
            )
        }],
    })

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
        )

        answer = getattr(response, "text", None)

        if answer:
            return answer

        return "I couldn't generate a response. Please try again."

    except Exception as error:
        return (
            "I couldn't reach Gemini right now.\n\n"
            f"Details: {error}\n\n"
            "Check your API key, model availability, and API quota."
        )


def is_time_question(question):
    """Recognise requests for the India or Chennai current time."""

    text = question.lower().strip()

    phrases = (
        "what time is it",
        "current time",
        "time right now",
        "time in india",
        "time in chennai",
        "india time",
        "chennai time",
    )

    return any(phrase in text for phrase in phrases)


def extract_calculation(question):
    """Extract simple arithmetic requests without evaluating arbitrary code."""

    text = question.strip()

    patterns = [
        r"^\s*(?:what is|calculate|compute|solve)\s+(.+?)\s*[?]?\s*$",
        r"^\s*(\d[\d\s().+\-*/%]*\d|\d+)\s*[?]?\s*$",
    ]

    for pattern in patterns:
        match = re.match(pattern, text, re.IGNORECASE)

        if not match:
            continue

        expression = match.group(1).strip()

        if (
            re.fullmatch(r"[0-9\s()+\-*/%.]+", expression)
            and re.search(r"\d", expression)
            and re.search(r"[+\-*/%]", expression)
        ):
            return expression

    return None


def is_pdf_question(question):
    """Identify explicit requests that refer to the indexed PDF."""

    text = question.lower()

    phrases = (
        "in my pdf",
        "from my pdf",
        "search my pdf",
        "in my notes",
        "from my notes",
        "study material",
        "according to the document",
        "in the document",
        "from the document",
        "in the uploaded file",
        "from the uploaded file",
    )

    return any(phrase in text for phrase in phrases)


def answer_pdf_question(question, history=None):
    """Retrieve PDF passages and ask Gemini to explain those passages."""

    try:
        evidence = search_pdf(question)

        if not evidence:
            return (
                "I couldn't find relevant information in your indexed PDF. "
                "Try rephrasing your question or checking the PDF setup."
            )

        evidence_text = str(evidence).strip()

        if (
            not evidence_text
            or "no relevant information was found" in evidence_text.lower()
        ):
            return (
                "I couldn't find relevant information in your indexed PDF. "
                "Try rephrasing your question or checking the PDF setup."
            )

        prompt = f"""
Answer the user's question using the retrieved PDF passages.

Guidelines:
- Prioritise the supplied passages as evidence.
- Explain concepts clearly and in beginner-friendly language.
- Do not invent facts or claim the PDF contains unsupported details.
- If the passages are insufficient, clearly say so.
- You may add helpful explanations, but distinguish them from PDF evidence.
- Use headings or bullet points when useful.

User's question:
{question}

Retrieved PDF passages:
{evidence_text}
"""

        return generate_gemini(prompt, history)

    except Exception as error:
        return (
            "PDF research could not be completed. Check the PDF file "
            f"and configuration.\n\nDetails: {error}"
        )


def extract_uploaded_paper(uploaded_file, max_chars=12000):
    """Extract readable text from an uploaded PDF research paper."""
    try:
        reader = PdfReader(BytesIO(uploaded_file.getvalue()))
        page_text = []

        for page in reader.pages:
            page_text.append(page.extract_text() or "")

        paper_text = "\n".join(page_text).strip()

        if not paper_text:
            return None, (
                "No readable text was found. This PDF may be scanned or image-only. "
                "Please upload a text-based PDF."
            )

        if len(paper_text) > max_chars:
            paper_text = paper_text[:max_chars]

        return paper_text, None

    except Exception as error:
        return None, f"Could not read this PDF: {error}"


def summarize_research_paper(paper_name, paper_text):
    """Create a structured summary of one uploaded research paper."""
    prompt = f"""
You are NOVA, a careful academic research assistant.
Analyze the uploaded research paper using only the extracted text below.

Paper: {paper_name}

Use these sections:
1. Research problem
2. Main objectives
3. Methodology
4. Dataset or study material, if mentioned
5. Key findings and results
6. Limitations explicitly mentioned by the authors
7. Future work suggested by the authors
8. A short plain-English takeaway

Rules:
- Use clear, beginner-friendly English.
- Do not invent statistics, citations, methods, or findings.
- If information is missing, say "Not stated in the extracted text."
- Clearly distinguish author-stated limitations from your own observations.
- Do not claim that the paper is reliable or novel unless the supplied text supports it.

EXTRACTED PAPER TEXT:
{paper_text}
"""
    return generate_gemini(prompt)


def compare_research_papers(papers):
    """Compare uploaded papers and identify candidate research gaps."""
    paper_evidence = []
    for name, paper_text in papers:
        paper_evidence.append(f"\n--- PAPER: {name} ---\n{paper_text}")

    combined_text = "\n".join(paper_evidence)
    prompt = f"""
You are NOVA, an academic literature-review assistant.
Compare only the research papers supplied below.

Provide these sections:
1. Shared topic and overview
2. Comparison table with one row per paper and columns for research problem,
   objective, methodology, dataset/study material, key findings, and limitations
3. Common themes and differences
4. Candidate research gaps. For each gap, explain what is missing, why it may
   matter, which supplied papers support the observation, and whether it is
   explicitly acknowledged by the authors or inferred from comparison
5. Practical future research directions
6. Missing evidence and confidence notes

Rules:
- Use "Not stated in the extracted text" where details are missing.
- Do not invent paper titles, results, citations, quotations, or statistics.
- Do not claim a gap is novel across all published literature.
- A gap observed across these uploaded papers is a candidate gap, not proof
  that no other researcher has addressed it.
- Separate author-reported limitations from your own comparison-based inferences.
- Use clear, academically appropriate English.

SUPPLIED PAPER TEXTS:
{combined_text}
"""
    return generate_gemini(prompt)


def create_research_pdf(report_text):
    """Create a downloadable PDF from NOVA's research report."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Preformatted,
    )
    from xml.sax.saxutils import escape
    import re

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title="NOVA Research Gap Report",
        author="NOVA AI Workspace",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="NovaTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#493528"),
        alignment=TA_LEFT,
        fontSize=20,
        leading=25,
        spaceAfter=16,
    ))
    styles.add(ParagraphStyle(
        name="NovaHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#765640"),
        spaceBefore=12,
        spaceAfter=6,
    ))

    story = [
        Paragraph("NOVA AI Workspace", styles["NovaTitle"]),
        Paragraph("Research Comparison &amp; Gap Report", styles["Heading2"]),
        Spacer(1, 12),
    ]

    for line in report_text.splitlines():
        line = line.strip()

        if not line:
            story.append(Spacer(1, 6))
        elif line.startswith("#"):
            heading = line.lstrip("#").strip()
            story.append(Paragraph(escape(heading), styles["NovaHeading"]))
        elif line.startswith("|"):
            story.append(Preformatted(
                line,
                ParagraphStyle(
                    "NovaTableLine",
                    parent=styles["Code"],
                    fontSize=7,
                    leading=9,
                ),
            ))
        elif re.match(r"^[-*]\s+", line):
            item = re.sub(r"^[-*]\s+", "", line)
            story.append(Paragraph(
                "&#8226; " + escape(item),
                styles["BodyText"],
            ))
        else:
            story.append(Paragraph(escape(line), styles["BodyText"]))

    def add_footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#8A7767"))
        canvas.drawString(
            0.7 * inch,
            0.4 * inch,
            "Generated by NOVA AI Workspace",
        )
        canvas.drawRightString(
            A4[0] - 0.7 * inch,
            0.4 * inch,
            f"Page {document.page}",
        )
        canvas.restoreState()

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    buffer.seek(0)
    return buffer.getvalue()



def ask_gemini(prompt, history=None):
    """Route requests to a local tool or Gemini."""

    question = str(prompt).strip()

    if not question:
        return "Please enter a question."

    if is_time_question(question):
        try:
            return f"The current time in India is {get_current_time()}."
        except Exception:
            return "I couldn't retrieve the current time."

    expression = extract_calculation(question)

    if expression:
        try:
            result = calculator(expression)
            return (
                f"**Calculation:** `{expression}`\n\n"
                f"**Result:** {result}"
            )
        except Exception:
            return "I couldn't complete that calculation."

    if is_pdf_question(question):
        return answer_pdf_question(question, history)

    return generate_gemini(question, history)


# ============================================================
# MEMORY AND ACTIVITY HELPERS
# ============================================================

def save_memory(role, content):
    memory = st.session_state.memory

    if memory is None:
        return

    try:
        memory.add_message(role, content)
    except Exception:
        try:
            memory.add_message(content, role)
        except Exception:
            pass


def record_activity(category):
    st.session_state.activity.append({
        "time": datetime.now().strftime("%H:%M"),
        "category": category,
    })


def go_to(page):
    st.session_state.page = page


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 15px 5px 24px;">
            <div style="font-size: 12px; letter-spacing: 4px;
                        color: #80654C; font-weight: 700;">
                ✦ NOVA
            </div>
            <div style="font-family: 'Playfair Display', serif;
                        font-size: 24px; color: #302219; margin-top: 5px;">
                Intelligence
            </div>
            <div style="font-size: 13px; color: #75685B;">
                Your personal workspace
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="nova-section-label">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    pages = [
        "Home",
        "AI Chat",
        "Task Planner",
        "PDF Research",
        "Calculator",
        "World Clock",
        "History",
        "About NOVA",
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        index=(
            pages.index(st.session_state.page)
            if st.session_state.page in pages else 0
        ),
        label_visibility="collapsed",
    )

    st.session_state.page = selected_page

    st.divider()
    st.caption("SOFT IVORY EDITION")
    st.caption("Research · Learning · Productivity")


# ============================================================
# HOME DASHBOARD
# ============================================================

if st.session_state.page == "Home":

    left, right = st.columns([1.7, 1], gap="large")

    with left:
        st.markdown(
            """
            <div class="nova-hero">
                <div class="nova-eyebrow">YOUR INTELLIGENCE WORKSPACE</div>
                <h1>Think clearly.<br>Make progress.</h1>
                <p>
                    One calm space for research, ideas, learning and
                    everyday tasks. Welcome to NOVA.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div style="background:#F0E7DA; border:1px solid #E1D4C3;
                        border-radius:26px; height:250px; display:flex;
                        align-items:center; justify-content:center;">
                <div class="nova-planet"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown(
        '<div class="nova-section-label">YOUR WORKSPACE AT A GLANCE</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric("Chat messages", len(st.session_state.messages))
    metric2.metric("Workspace activities", len(st.session_state.activity))
    metric3.metric("Available tools", 5)

    st.write("")
    st.markdown(
        '<div class="nova-section-label">EXPLORE NOVA</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    card_data = [
        ("01", "AI Chat", "Explore ideas, ask questions and brainstorm."),
        ("02", "Task Planner", "Turn your goals into actionable steps."),
        ("03", "PDF Research", "Explore study notes and documents."),
        ("04", "Calculator", "Solve calculations quickly."),
        ("05", "World Clock", "Check the time across cities."),
        ("06", "History", "Review your current-session activity."),
    ]

    for start in range(0, len(card_data), 3):
        cols = st.columns(3, gap="medium")

        for col, item in zip(cols, card_data[start:start + 3]):
            number, title, description = item

            with col:
                st.markdown(
                    f"""
                    <div class="nova-card">
                        <div class="nova-number">{number} / NOVA</div>
                        <h3>{title}</h3>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if st.button(
                    f"Open {title} →",
                    key=f"home_{title}",
                    use_container_width=True,
                ):
                    go_to(title)
                    st.rerun()


# ============================================================
# AI CHAT
# ============================================================

elif st.session_state.page == "AI Chat":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / CONVERSATION</div>',
        unsafe_allow_html=True,
    )
    st.title("AI Chat")
    st.caption(
        "Ask questions, explore ideas, calculate, and research your notes."
    )

    _, clear_col = st.columns([5, 1])

    with clear_col:
        if st.button("New chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    if not st.session_state.messages:
        st.markdown(
            """
            <div style="background:#EEE4D6; border:1px solid #DCCBB7;
                        border-radius:16px; padding:20px; margin:12px 0 20px;">
                <div style="font-size:11px; letter-spacing:2px;
                            color:#71553D; font-weight:700;">
                    A LITTLE STARTER
                </div>
                <div style="color:#302219; font-size:15px; margin-top:8px;">
                    Ask a question, explore a new concept, or tell NOVA
                    what you want to work on today.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Message NOVA...")

    if prompt:
        previous_messages = list(st.session_state.messages)

        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
        })
        save_memory("user", prompt)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("NOVA is thinking..."):
                answer = ask_gemini(prompt, previous_messages)

            st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
        })
        save_memory("assistant", answer)
        record_activity("AI Chat")
        st.rerun()


# ============================================================
# TASK PLANNER
# ============================================================

elif st.session_state.page == "Task Planner":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / PLANNING</div>',
        unsafe_allow_html=True,
    )
    st.title("Task Planner")
    st.caption("Turn a big goal into small, achievable steps.")

    with st.form("task_form"):
        goal = st.text_input(
            "What do you want to achieve?",
            placeholder="Example: Learn Python in 7 days",
        )

        duration = st.selectbox(
            "Planning period",
            ["1 day", "3 days", "7 days", "14 days", "30 days"],
            index=2,
        )

        level = st.selectbox(
            "Your current level",
            ["Beginner", "Intermediate", "Advanced"],
        )

        submitted = st.form_submit_button(
            "Create my plan",
            use_container_width=True,
        )

    if submitted:
        if not goal.strip():
            st.warning("Enter a goal first.")
        else:
            task_prompt = f"""
Create a practical plan for this goal: {goal}

Duration: {duration}
Current level: {level}

Include:
1. A clear objective.
2. A day-by-day plan.
3. Small actionable tasks.
4. A realistic daily time estimate.
5. A final checklist to measure progress.

Keep the plan realistic, clear, and beginner-friendly.
"""

            with st.spinner("Creating your plan..."):
                plan = generate_gemini(task_prompt)

            st.session_state.task_plan = plan
            record_activity("Task Planner")

    if st.session_state.task_plan:
        st.markdown("### Your plan")
        st.markdown(st.session_state.task_plan)

        st.download_button(
            "Download plan",
            data=st.session_state.task_plan,
            file_name="nova_task_plan.md",
            mime="text/markdown",
        )


# ============================================================
# PDF RESEARCH — SMART RESEARCH AGENT
# ============================================================

elif st.session_state.page == "PDF Research":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / SMART RESEARCH</div>',
        unsafe_allow_html=True,
    )
    st.title("Smart Research")
    st.caption(
        "Upload papers, understand their findings, compare studies, and explore candidate research gaps."
    )

    # Persist results across Streamlit reruns within this session.
    if "nova_paper_summaries" not in st.session_state:
        st.session_state.nova_paper_summaries = {}
    if "nova_comparison_result" not in st.session_state:
        st.session_state.nova_comparison_result = ""

    st.markdown("### 1. Upload research papers")
    uploaded_files = st.file_uploader(
        "Choose research paper PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload up to 4 text-based PDFs for summarising and comparison.",
        key="nova_research_upload",
    )

    extracted_papers = []
    if uploaded_files:
        if len(uploaded_files) > 4:
            st.info("You selected more than 4 files. Only the first 4 will be used.")

        for uploaded_file in uploaded_files[:4]:
            with st.spinner(f"Reading {uploaded_file.name}..."):
                paper_text, error = extract_uploaded_paper(uploaded_file)

            if error:
                st.warning(f"{uploaded_file.name}: {error}")
            else:
                extracted_papers.append((uploaded_file.name, paper_text))
                st.success(f"Ready: {uploaded_file.name}")

        if extracted_papers:
            st.caption(
                f"{len(extracted_papers)} readable paper(s) ready. "
                "For long papers, the first section of extracted text is analysed."
            )

    if extracted_papers:
        st.divider()
        st.markdown("### 2. Summarise an individual paper")

        paper_names = [name for name, _ in extracted_papers]
        selected_paper = st.selectbox(
            "Choose a paper",
            paper_names,
            key="nova_selected_paper",
        )

        if st.button(
            "Summarise paper",
            use_container_width=True,
            key="nova_summarize_button",
        ):
            selected_text = next(
                text for name, text in extracted_papers if name == selected_paper
            )
            with st.spinner("NOVA is analysing the paper..."):
                result = summarize_research_paper(selected_paper, selected_text)

            st.session_state.nova_paper_summaries[selected_paper] = result
            record_activity("Smart Research Summary")

        if selected_paper in st.session_state.nova_paper_summaries:
            summary = st.session_state.nova_paper_summaries[selected_paper]
            st.markdown("#### Research summary")
            st.markdown(summary)
            st.download_button(
                "Download paper summary",
                data=summary,
                file_name="nova_research_summary.md",
                mime="text/markdown",
                key="nova_summary_download",
            )

        st.divider()
        st.markdown("### 3. Compare papers and identify research gaps")
        st.write(
            "NOVA compares the supplied papers and separates author-reported "
            "limitations from candidate gaps inferred across the uploaded studies."
        )

        if len(extracted_papers) < 2:
            st.info("Upload at least 2 readable papers to compare them.")
        elif st.button(
            "Compare papers and find gaps",
            use_container_width=True,
            key="nova_compare_button",
        ):
            with st.spinner("NOVA is comparing methods, findings, and limitations..."):
                result = compare_research_papers(extracted_papers)
            st.session_state.nova_comparison_result = result
            record_activity("Research Gap Analysis")

        if st.session_state.nova_comparison_result:
            st.markdown("#### Comparison and research-gap report")
            st.markdown(st.session_state.nova_comparison_result)
            st.download_button(
                "Download comparison report",
                data=st.session_state.nova_comparison_result,
                file_name="nova_research_gap_report.md",
                mime="text/markdown",
                key="nova_comparison_download",
            )
            st.download_button(
                "Download report as PDF",
                data=create_research_pdf(
                    st.session_state.nova_comparison_result
                ),
                file_name="nova_research_gap_report.pdf",
                mime="application/pdf",
                key="nova_comparison_pdf_download",
            )

    st.divider()
    with st.expander("Search my existing indexed PDF", expanded=False):
        st.caption(
            "Your original indexed-PDF question-and-answer feature remains available here. "
            "It is separate from PDFs uploaded above."
        )
        question = st.text_area(
            "What would you like to find in your indexed PDF?",
            placeholder="Example: Explain normalization in DBMS.",
            height=100,
            key="nova_indexed_pdf_question",
        )

        if st.button(
            "Search indexed PDF",
            use_container_width=True,
            key="nova_indexed_pdf_search",
        ):
            if not question.strip():
                st.warning("Enter a question first.")
            else:
                with st.spinner("Searching your indexed PDF..."):
                    result = answer_pdf_question(question)
                st.session_state.last_pdf_question = question
                st.session_state.last_pdf_result = result
                record_activity("PDF Research")

        if st.session_state.last_pdf_result:
            st.markdown("#### Indexed PDF answer")
            st.markdown(st.session_state.last_pdf_result)
            with st.expander("View original retrieved passages"):
                try:
                    st.markdown(str(search_pdf(st.session_state.last_pdf_question)))
                except Exception:
                    st.info("The original passages could not be loaded again.")


# ============================================================
# CALCULATOR
# ============================================================


elif st.session_state.page == "Calculator":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / QUICK TOOLS</div>',
        unsafe_allow_html=True,
    )
    st.title("Calculator")
    st.caption("Quick calculations in a clean and simple workspace.")

    if "calc_input" not in st.session_state:
        st.session_state.calc_input = ""

    if "calc_result" not in st.session_state:
        st.session_state.calc_result = None

    def clear_calculator():
        st.session_state.calc_input = ""
        st.session_state.calc_result = None

    def calculate_result():
        expression = st.session_state.calc_input.strip()

        if not expression:
            st.session_state.calc_result = "Enter a calculation first."
            return

        result = calculator(expression)

        if isinstance(result, str) and result.lower().startswith(
            ("invalid", "cannot")
        ):
            st.session_state.calc_result = result
        else:
            st.session_state.calc_result = str(result)
            record_activity("Calculator")

        st.session_state.calc_input = ""

    st.text_input(
        "Enter a calculation",
        placeholder="Example: 125 * 48",
        key="calc_input",
    )

    col1, col2 = st.columns(2)

    with col1:
        st.button(
            "Calculate",
            use_container_width=True,
            key="calculate_button",
            on_click=calculate_result,
        )

    with col2:
        st.button(
            "Clear",
            use_container_width=True,
            key="clear_calculator_button",
            on_click=clear_calculator,
        )

    if st.session_state.calc_result is not None:
        st.markdown("### Result")

        if st.session_state.calc_result == "Enter a calculation first.":
            st.warning(st.session_state.calc_result)
        elif st.session_state.calc_result.lower().startswith(
            ("invalid", "cannot")
        ):
            st.warning(st.session_state.calc_result)
        else:
            st.success(st.session_state.calc_result)


# ============================================================
# WORLD CLOCK


# ============================================================
# WORLD CLOCK
# ============================================================

elif st.session_state.page == "World Clock":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / WORLD TIME</div>',
        unsafe_allow_html=True,
    )
    st.title("World Clock")
    st.caption("A little window into different time zones.")

    cities = {
        "Chennai": "Asia/Kolkata",
        "London": "Europe/London",
        "New York": "America/New_York",
        "Tokyo": "Asia/Tokyo",
        "Dubai": "Asia/Dubai",
        "Singapore": "Asia/Singapore",
        "Sydney": "Australia/Sydney",
        "Paris": "Europe/Paris",
        "Los Angeles": "America/Los_Angeles",
    }

    selected_cities = st.multiselect(
        "Choose cities",
        list(cities.keys()),
        default=["Chennai", "London", "New York", "Tokyo"],
    )

    if selected_cities:
        for start in range(0, len(selected_cities), 2):
            cols = st.columns(2)

            for col, city in zip(cols, selected_cities[start:start + 2]):
                with col:
                    try:
                        now = datetime.now(ZoneInfo(cities[city]))

                        st.markdown(
                            f"""
                            <div class="nova-card" style="margin-bottom:15px;">
                                <div class="nova-number">LOCAL TIME</div>
                                <h3>{city}</h3>
                                <div style="font-size:30px; font-weight:600;
                                            color:#302219;">
                                    {now.strftime("%I:%M:%S %p")}
                                </div>
                                <p>{now.strftime("%A, %d %B %Y")}</p>
                                <p>{cities[city]}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    except Exception:
                        st.warning(f"Could not load time for {city}.")

        st.caption("Refresh the page to update the displayed clocks.")

    st.write("")
    st.markdown("### Find a time zone")

    timezone_query = st.text_input(
        "Search by city or time-zone name",
        placeholder="Example: Asia/Kolkata",
    )

    if timezone_query:
        matches = [
            timezone
            for timezone in sorted(available_timezones())
            if timezone_query.lower() in timezone.lower()
        ]

        if matches:
            for timezone in matches[:10]:
                try:
                    current = datetime.now(ZoneInfo(timezone))
                    st.write(
                        f"**{timezone}** — "
                        f"{current.strftime('%d %b %Y, %I:%M:%S %p')}"
                    )
                except Exception:
                    continue
        else:
            st.info(
                "No matching time zones found. Try 'Asia', 'London', "
                "or 'America'."
            )


# ============================================================
# HISTORY
# ============================================================

elif st.session_state.page == "History":

    st.markdown(
        '<div class="nova-eyebrow">NOVA / ACTIVITY</div>',
        unsafe_allow_html=True,
    )
    st.title("Workspace History")
    st.caption("A snapshot of your activity in this app session.")

    activity = st.session_state.activity

    if activity:
        history_df = pd.DataFrame(activity)

        st.markdown("### Recent activity")
        st.dataframe(
            history_df.iloc[::-1],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("### Activity overview")
        counts = history_df["category"].value_counts()
        st.bar_chart(counts)

    else:
        st.markdown(
            """
            <div class="nova-card">
                <h3>Your workspace starts here.</h3>
                <p>
                    Chat with NOVA, create a task plan, research a PDF,
                    or calculate something to see activity appear here.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    if st.button("Clear activity history"):
        st.session_state.activity = []
        st.rerun()


# ============================================================
# ABOUT NOVA
# ============================================================

elif st.session_state.page == "About NOVA":

    st.markdown(
        '<div class="nova-eyebrow">THE IDEA BEHIND NOVA</div>',
        unsafe_allow_html=True,
    )
    st.title("A workspace for clearer thinking.")

    st.markdown(
        """
NOVA is an AI-assisted workspace designed to bring everyday productivity
tools into one calm, focused environment.

### What NOVA brings together

- **AI Chat:** Ask questions and explore ideas with Gemini.
- **Task Planner:** Break goals into manageable actions.
- **PDF Research:** Retrieve study material and generate contextual answers.
- **Calculator:** Solve arithmetic through a local calculation tool.
- **World Clock:** Compare time across global cities.
- **History:** Review activity from the current session.

### Design philosophy

Warm ivory surfaces, soft cocoa accents, readable typography, and a
minimal layout help keep the workspace focused on the task.

### Technology

Python · Streamlit · Google Gemini · PDF retrieval · Conversation memory
"""
    )

    st.divider()
    st.caption("NOVA — Intelligence, organised.")
