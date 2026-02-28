import streamlit as st
import os
import re
from dotenv import load_dotenv
from groq import Groq
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO

# =============================
# LOAD ENV
# =============================
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY not found")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

# =============================
# PAGE CONFIG
# =============================
st.set_page_config(
    page_title="🚀 AI Career Accelerator Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================
# CUSTOM CSS
# =============================
st.markdown("""
<style>
/* Background */
.stApp { background: linear-gradient(135deg, #0f172a, #1e293b); color: #f8f9fa; font-family: 'Segoe UI', Roboto, sans-serif; }
/* Main Title */
.main-title { font-size: 64px !important; font-weight: 900; text-align: center; background: linear-gradient(90deg, #38bdf8, #6366f1); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 3px 3px 10px rgba(0,0,0,0.5); margin-bottom: 30px; }
/* Cards */
.card { background: rgba(255,255,255,0.08); padding: 25px; border-radius: 20px; backdrop-filter: blur(15px); box-shadow: 0 8px 30px rgba(0,0,0,0.4); margin-bottom: 25px; color: #f8f9fa; }
/* Inputs */
input, textarea, .stTextInput>div>input, .stTextArea>div>textarea { color: black !important; background: rgba(255,255,255,0.05) !important; border-radius: 10px !important; border: none !important; padding: 10px; font-size: 15px; }
label, .stTextInput label, .stTextArea label { color: #f8f9fa !important; font-weight: 500; }
/* Buttons */
div.stButton > button { background: linear-gradient(90deg,#6366f1,#22c55e); color: black; border-radius: 12px; height: 50px; font-size: 16px; font-weight: 600; border: none; width: 100%; }
div.stButton > button:hover { transform: scale(1.05); transition: 0.3s; }
/* Sidebar */
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #f0f4f8, #d9e2ec) !important; color: #0f172a !important; border-radius: 0 20px 20px 0; padding-top: 20px; padding-left: 15px; padding-right: 15px; font-weight: 500; }
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4, section[data-testid="stSidebar"] h5, section[data-testid="stSidebar"] h6 { color: #0f172a !important; }
section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] .stRadio label { color: #0f172a !important; font-weight: 500; }
section[data-testid="stSidebar"] img { border-radius: 50%; margin-bottom: 15px; }
/* Scrollbar */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); border-radius: 4px; }
::-webkit-scrollbar-track { background: transparent; }
/* Tabs */
.css-1f6l7tg button { background-color: #6366f1 !important; color: white !important; font-weight: bold !important; border-radius: 8px !important; }
.css-1f6l7tg button:hover { background-color: #22c55e !important; color: black !important; }
.css-1f6l7tg button:focus { outline: 3px solid #ffb347 !important; }
</style>
""", unsafe_allow_html=True)

# =============================
# TITLE
# =============================
st.markdown('<p class="main-title">🚀 AI Career Accelerator Platform</p>', unsafe_allow_html=True)

# =============================
# GROQ TEXT GENERATION
# =============================
def generate_text(prompt, max_tokens=1200):
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are an expert resume writer."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.6,
        max_tokens=max_tokens
    )
    return completion.choices[0].message.content

# =============================
# BUILD RESUME DICTIONARY
# =============================
def build_resume_dict(name, email, phone, location, education, skills, projects, experience, certifications):
    return {
        "name": name,
        "contact": {"email": email, "phone": phone, "location": location, "linkedin": ""},
        "career_objective": "Applying analytical and technical skills to build scalable solutions and contribute to organizational growth.",
        "skills": [s.strip() for s in skills.split(",") if s.strip()],
        "experience": experience.split("\n"),
        "education": education.split("\n"),
        "projects": projects.split("\n"),
        "certifications": certifications.split("\n"),
        "languages": ["English", "Hindi"]
    }

# =============================
# PDF TEMPLATE
# =============================
def generate_resume_pdf_template(resume_dict):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    name_style = ParagraphStyle("Name", fontSize=20, alignment=1, spaceAfter=10)
    section = ParagraphStyle("Section", fontSize=12, textColor=colors.HexColor("#2E3A59"), spaceBefore=8)
    body = ParagraphStyle("Body", fontSize=10, spaceAfter=3)

    elements = []
    elements.append(Paragraph(resume_dict["name"], name_style))

    contact = resume_dict["contact"]
    contact_line = f"{contact['location']} | {contact['email']} | {contact['phone']}"
    elements.append(Paragraph(contact_line, body))
    elements.append(Spacer(1, 15))

    left = [
        [Paragraph("<b>CONTACT</b>", section)],
        [Paragraph(f"Phone: {contact['phone']}", body)],
        [Paragraph(f"Email: {contact['email']}", body)],
        [Paragraph(f"Location: {contact['location']}", body)],
        [Spacer(1, 10)],
        [Paragraph("<b>CERTIFICATIONS</b>", section)],
        *[[Paragraph(c, body)] for c in resume_dict["certifications"] if c],
        [Spacer(1, 10)],
        [Paragraph("<b>LANGUAGES</b>", section)],
        *[[Paragraph(l, body)] for l in resume_dict["languages"]],
    ]

    right = [
        [Paragraph("<b>CAREER OBJECTIVE</b>", section)],
        [Paragraph(resume_dict["career_objective"], body)],
        [Paragraph("<b>KEY SKILLS</b>", section)],
        *[[Paragraph(f"• {s}", body)] for s in resume_dict["skills"]],
        [Paragraph("<b>EXPERIENCE</b>", section)],
        *[[Paragraph(f"• {e}", body)] for e in resume_dict["experience"] if e],
        [Paragraph("<b>EDUCATION</b>", section)],
        *[[Paragraph(f"• {ed}", body)] for ed in resume_dict["education"] if ed],
        [Paragraph("<b>PROJECTS</b>", section)],
        *[[Paragraph(f"• {p}", body)] for p in resume_dict["projects"] if p],
    ]

    table = Table([[left, right]], colWidths=[2.2 * inch, 4 * inch])
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    elements.append(table)

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

# =============================
# SIDEBAR MENU
# =============================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=100)
    st.markdown("## 👩‍💻 Career Tools")

    menu_items = {
        "Resume Generator": "📄",
        "Cover Letter": "✉",
        "ATS Scanner": "📊",
    }

    if "active_menu" not in st.session_state:
        st.session_state.active_menu = "Resume Generator"

    for item, icon in menu_items.items():
        if st.session_state.active_menu == item:
            st.markdown(f"""
                <div style="
                    background: linear-gradient(90deg,#6366f1,#22c55e);
                    color: white;
                    font-weight: bold;
                    border-radius: 12px;
                    padding: 10px 15px;
                    margin-bottom: 5px;
                    text-align: left;
                    cursor: pointer;
                ">{icon} {item}</div>
            """, unsafe_allow_html=True)
        else:
            if st.button(f"{icon} {item}"):
                st.session_state.active_menu = item

    st.markdown("---")
    st.caption("AI Career Platform v1.0")

menu = st.session_state.active_menu

# =============================
# MAIN CONTENT BASED ON MENU
# =============================
if menu == "Resume Generator":
    st.subheader("📄 Resume Generator")
    st.markdown('<div class="card">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        name_input = st.text_input("Full Name")
        email_input = st.text_input("Email")
        phone_input = st.text_input("Phone")
        if name_input: st.session_state["name"] = name_input
        if email_input: st.session_state["email"] = email_input
        if phone_input: st.session_state["phone"] = phone_input
    with col2:
        location_input = st.text_input("Location")
        target_role_input = st.text_input("Target Role")
        if location_input: st.session_state["location"] = location_input
        if target_role_input: st.session_state["target_role"] = target_role_input
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    education_input = st.text_area("Education")
    skills_input = st.text_area("Skills (comma separated)")
    projects_input = st.text_area("Projects")
    experience_input = st.text_area("Experience")
    certifications_input = st.text_area("Certifications")
    if education_input: st.session_state["education"] = education_input
    if skills_input: st.session_state["skills"] = skills_input
    if projects_input: st.session_state["projects"] = projects_input
    if experience_input: st.session_state["experience"] = experience_input
    if certifications_input: st.session_state["certifications"] = certifications_input
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Generate Resume"):
        if not st.session_state.get("name", ""):
            st.error("Enter Name")
        else:
            with st.spinner("Generating Resume..."):
                resume_dict = build_resume_dict(
                    st.session_state.get("name", ""),
                    st.session_state.get("email", ""),
                    st.session_state.get("phone", ""),
                    st.session_state.get("location", ""),
                    st.session_state.get("education", ""),
                    st.session_state.get("skills", ""),
                    st.session_state.get("projects", ""),
                    st.session_state.get("experience", ""),
                    st.session_state.get("certifications", "")
                )
                pdf_file = generate_resume_pdf_template(resume_dict)
            st.success("✅ Resume Generated")
            st.download_button("Download Resume PDF", data=pdf_file, file_name="Resume.pdf", mime="application/pdf")

elif menu == "Cover Letter":
    st.subheader("✉ Cover Letter Generator")
    jd = st.text_area("Job Description")
    if st.button("Generate Cover Letter"):
        target_role = st.session_state.get("target_role", "")
        skills = st.session_state.get("skills", "")
        projects = st.session_state.get("projects", "")
        experience = st.session_state.get("experience", "")

        prompt = f"""
Write professional cover letter for {target_role}

Skills: {skills}
Projects: {projects}
Experience: {experience}
Job Description: {jd}
"""
        result = generate_text(prompt)
        st.text_area("Cover Letter", result, height=400)

elif menu == "ATS Scanner":
    st.subheader("📊 ATS Scanner")
    jd = st.text_area("Paste Job Description")
    if st.button("Scan Resume"):
        skills = st.session_state.get("skills", "")
        projects = st.session_state.get("projects", "")
        experience = st.session_state.get("experience", "")
        resume_text = skills + projects + experience

        jd_keywords = set(re.findall(r"\b\w+\b", jd.lower()))
        resume_words = set(re.findall(r"\b\w+\b", resume_text.lower()))
        score = int(len(jd_keywords & resume_words) / len(jd_keywords) * 100) if jd_keywords else 0
        st.progress(score)
        st.success(f"ATS Score: {score}%")