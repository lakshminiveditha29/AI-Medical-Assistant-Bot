import os
import re
import random
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

# -------------------- PAGE CONFIGURATION --------------------
st.set_page_config(
    page_title="AI Medical Assistant Bot",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- THEME / CUSTOM CSS --------------------
st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp { background: #0b0d14; color: #f3f4f6; }
    section[data-testid="stSidebar"] {
        background: #111521;
        border-right: 1px solid #252a39;
    }
    .main-title { font-size: 2rem; font-weight: 750; margin-bottom: 0.15rem; }
    .sub-title { color: #aeb5c5; margin-bottom: 1.3rem; }
    .section-title { font-size: 1.35rem; font-weight: 700; margin-top: 1.2rem; }
    .tip-box {
        background: #123b31; border: 1px solid #17634e; color: #d9fff1;
        padding: 12px 14px; border-radius: 9px; margin: 8px 0 14px 0;
    }
    .disclaimer {
        background: #33351d; border: 1px solid #686b31; color: #f4f1c9;
        padding: 12px 14px; border-radius: 9px; font-size: 0.88rem;
    }
    .result-box {
        background: #123b31; border: 1px solid #17634e; color: #e7fff5;
        border-radius: 9px; padding: 13px 16px; margin-top: 10px;
    }
    .info-box {
        background: #142b46; border: 1px solid #24547e; color: #e5f2ff;
        border-radius: 9px; padding: 12px 15px; margin-top: 10px;
    }
    div[data-testid="stForm"] {
        background: #151925; border: 1px solid #272d3d;
        padding: 14px; border-radius: 10px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 7px; font-weight: 650;
    }
    .small-muted { color: #a7afbf; font-size: 0.86rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------- HELPERS --------------------
HEALTH_TIPS = [
    "Drink enough water throughout the day and keep a water bottle nearby.",
    "Try to get 7–9 hours of sleep every night.",
    "Include fruits and vegetables in your daily meals.",
    "Take short movement breaks if you sit for long periods.",
    "Wash your hands regularly to help prevent infections.",
    "Aim for regular physical activity that is suitable for your fitness level.",
    "Avoid self-medicating. Ask a qualified healthcare professional about medicines.",
]

def get_gemini_client():
    """Return a Gemini client when GEMINI_API_KEY is configured."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except Exception:
        return None

def ask_gemini(prompt, system_instruction):
    """Ask Gemini, or return None when no API key / service is available."""
    client = get_gemini_client()
    if client is None:
        return None
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{system_instruction}\n\nUser request:\n{prompt}",
        )
        return response.text or "I could not generate a response. Please try again."
    except Exception as exc:
        return f"AI service error: {exc}"

def extract_pdf_text(uploaded_file):
    """Extract selectable text from a PDF file."""
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()

def detect_emergency(text):
    """Simple keyword-based safety alert; not a medical diagnosis."""
    text_lower = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    emergency_phrases = [
        "chest pain", "can't breathe", "cant breathe", "cannot breathe", "difficulty breathing",
        "shortness of breath", "severe bleeding", "heavy bleeding", "unconscious", "not waking",
        "stroke", "face drooping", "one-sided weakness", "seizure",
        "suicide", "suicidal", "overdose", "poisoning",
        "anaphylaxis", "allergic reaction", "blue lips", "blood in vomit",
        "vomiting blood", "passing out", "fainting", "severe headache",
    ]
    return list(dict.fromkeys(
        phrase for phrase in emergency_phrases
        if re.search(r"\b" + re.escape(phrase) + r"\b", text_lower)
    ))

def safe_symptom_answer(symptoms):
    """Provide a general, non-diagnostic response when Gemini is unavailable."""
    text = re.sub(r"\s+", " ", symptoms.strip())
    if len(text) > 500:
        text = text[:500].rstrip() + "..."
    return (
        f"You described: **{text}**\n\n"
        "General guidance:\n"
        "- Note when the symptom started, how severe it is, and whether it is improving or worsening.\n"
        "- Rest, drink fluids, and avoid medicines or supplements not recommended for you.\n"
        "- Contact a qualified healthcare professional if symptoms persist, recur, or concern you.\n"
        "- Seek urgent care if symptoms become severe or are accompanied by trouble breathing, "
        "chest pain, severe bleeding, confusion, fainting, or blue lips.\n\n"
        "This is general information, not a diagnosis or treatment plan."
    )

def safe_fallback_answer(question):
    return (
        "I can share general health information, but I cannot diagnose a condition "
        "or prescribe treatment. Please describe your concern, how long it has been "
        "happening, and any relevant symptoms. For personal medical advice, contact "
        "a qualified healthcare professional. If symptoms are severe or rapidly "
        "worsening, seek urgent medical care."
    )

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("## 🩺 AI Medical Assistant Bot")
    st.caption("Your personal health information assistant")
    st.markdown("---")
    st.markdown("### Features")
    st.markdown(
        """
        🟢 **Medical Chatbot**  
        🟢 **Emergency Detection**  
        🟢 **BMI Calculator**  
        🟢 **Health Tips**  
        🟢 **Medical Report Analysis**
        """
    )
    st.markdown("---")
    st.markdown("### Daily Health Tip")
    tip = HEALTH_TIPS[date.today().toordinal() % len(HEALTH_TIPS)]
    st.markdown(f'<div class="tip-box">💡 {tip}</div>', unsafe_allow_html=True)
    st.markdown("### Disclaimer")
    st.markdown(
        '<div class="disclaimer">This chatbot provides educational information only. '
        'It is not a substitute for professional medical advice, diagnosis, or treatment. '
        'In an emergency, contact your local emergency service.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    st.caption("Built with Python + Streamlit")

# -------------------- MAIN HEADER --------------------
st.markdown('<div class="main-title">🩺 AI Medical Assistant Bot</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Your smart healthcare assistant for basic health information and wellness support.</div>',
    unsafe_allow_html=True,
)

# Quick navigation links
st.markdown(
    """
    <div class="small-muted">
    Quick navigation:
    <a href="#bmi-calculator">BMI Calculator</a> ·
    <a href="#medical-report-analysis">Medical Report Analysis</a> ·
    <a href="#medical-chatbot">Medical Chatbot</a> ·
    <a href="#emergency-detection">Emergency Detection</a>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------- BMI CALCULATOR --------------------
st.markdown('<div id="bmi-calculator"></div>', unsafe_allow_html=True)
st.markdown("## ⚖️ BMI Calculator")
st.caption("Enter your height and weight to calculate your Body Mass Index (BMI).")

with st.form("bmi_form"):
    col1, col2 = st.columns(2)
    with col1:
        height_cm = st.number_input("Enter Height (cm)", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
    with col2:
        weight_kg = st.number_input("Enter Weight (kg)", min_value=10.0, max_value=350.0, value=65.0, step=0.5)
    bmi_submit = st.form_submit_button("Calculate BMI", use_container_width=True)

if bmi_submit:
    height_m = height_cm / 100
    bmi = weight_kg / (height_m * height_m)
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obesity"
    st.markdown(
        f'<div class="result-box">✅ <b>Your BMI is {bmi:.2f}</b><br>'
        f'Category: <b>{category}</b></div>',
        unsafe_allow_html=True,
    )
    st.caption("BMI is a screening measure, not a diagnosis. Interpretation can vary by age and other factors.")

# -------------------- MEDICAL REPORT ANALYSIS --------------------
st.markdown("---")
st.markdown('<div id="medical-report-analysis"></div>', unsafe_allow_html=True)
st.markdown("## 📄 Medical Report Analysis")
st.caption("Upload a PDF medical report to extract its text and receive a simple explanation.")

uploaded_pdf = st.file_uploader("Upload your medical report (PDF)", type=["pdf"], key="medical_pdf")
if uploaded_pdf is not None:
    try:
        report_text = extract_pdf_text(uploaded_pdf)
        if not report_text:
            st.warning("No selectable text was found. This may be a scanned PDF. Please upload a text-based PDF.")
        else:
            st.success("PDF uploaded successfully.")
            with st.expander("View extracted report content"):
                st.text_area("Report Content", report_text, height=220)
            if st.button("Analyze Report", use_container_width=True):
                with st.spinner("Analyzing your report..."):
                    prompt = (
                        "Explain the following medical report in simple, non-alarming language. "
                        "Summarize the main sections and explain medical terms. Do not diagnose, "
                        "recommend medication, or claim that a value is abnormal unless the report "
                        "itself provides a reference range. Encourage the user to discuss results "
                        "with their clinician.\n\nREPORT:\n" + report_text[:12000]
                    )
                    explanation = ask_gemini(
                        prompt,
                        "You are a careful health education assistant. Do not diagnose or prescribe. "
                        "Protect privacy and explain uncertainty clearly.",
                    )
                if explanation:
                    st.markdown("### Report Explanation")
                    st.markdown(explanation)
                else:
                    st.info("Add your Gemini API key to enable AI report explanations. The extracted report text is shown above.")
    except Exception as exc:
        st.error(f"Could not read this PDF: {exc}")

# -------------------- MEDICAL CHATBOT --------------------
st.markdown("---")
st.markdown('<div id="medical-chatbot"></div>', unsafe_allow_html=True)
st.markdown("## 💬 Medical Chatbot")
st.caption("Ask general health and wellness questions.")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for item in st.session_state.chat_history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

user_question = st.chat_input("Enter your health question...")
if user_question:
    st.session_state.chat_history.append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.markdown(user_question)

    flags = detect_emergency(user_question)
    with st.chat_message("assistant"):
        if flags:
            answer = (
                "⚠️ **This may describe a medical emergency.** Please do not wait for an online "
                "response. Contact your local emergency number or go to the nearest emergency "
                "department now. If possible, ask someone nearby to help. This tool cannot assess "
                "or rule out an emergency."
            )
            st.error(answer)
        else:
            with st.spinner("Preparing an answer..."):
                answer = ask_gemini(
                    user_question,
                    "You are an AI health education assistant. Give clear, concise general "
                    "information. Do not diagnose, prescribe medicines, or replace a clinician. "
                    "Mention urgent warning signs when relevant and advise professional care.",
                )
                if answer is None:
                    answer = safe_fallback_answer(user_question)
                    st.info("Gemini API key not configured. Showing a safe general response.")
            st.markdown(answer)
    st.session_state.chat_history.append({"role": "assistant", "content": answer})

if st.session_state.chat_history:
    if st.button("Clear Chat", key="clear_chat"):
        st.session_state.chat_history = []
        st.rerun()

# -------------------- EMERGENCY DETECTION --------------------
st.markdown("---")
st.markdown('<div id="emergency-detection"></div>', unsafe_allow_html=True)
st.markdown("## 🚨 Emergency Detection")
st.caption("Enter symptoms to check for selected emergency warning phrases. This is not a diagnostic tool.")

with st.form("emergency_form"):
    symptoms = st.text_area("Describe the symptoms", placeholder="Example: chest pain and difficulty breathing...")
    emergency_submit = st.form_submit_button("Check Emergency Warning Signs", use_container_width=True)

if emergency_submit:
    if not symptoms.strip():
        st.warning("Please enter symptoms first.")
    else:
        detected = detect_emergency(symptoms)
        if detected:
            st.error(
                "Possible emergency warning signs were detected. Seek urgent medical help now. "
                "Do not rely on this tool to decide whether care is needed."
            )
        else:
            st.info(
                "No listed emergency phrase was detected. This does NOT mean the symptoms are safe. "
                "If you are worried, symptoms are severe, or they are getting worse, contact a healthcare professional."
            )
            with st.spinner("Preparing general symptom guidance..."):
                answer = ask_gemini(
                    symptoms,
                    "You are a health education assistant. The user is describing symptoms. "
                    "Summarize general information about possible common causes, suggest safe next steps, "
                    "and list warning signs that require prompt medical care. Do not diagnose the user, "
                    "prescribe medicines, or claim that the symptoms are harmless.",
                )
                if answer is None:
                    answer = safe_symptom_answer(symptoms)
            st.markdown("### General Symptom Guidance")
            st.markdown(answer)

st.markdown("---")
st.caption("AI Medical Assistant Bot • For educational use only")
