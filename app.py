import streamlit as st
from database import create_tables

from tabs.resume_tab import render_resume_tab
from tabs.internship_tab import render_internship_tab
from tabs.professor_tab import render_professor_tab
from tabs.application_tab import render_application_tab
from tabs.skill_tab import render_skill_tab

create_tables()

st.set_page_config(
    page_title="AI Internship Application Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Internship Application Assistant")

st.write("""
Upload your resume, find verified internships, discover professors,
generate personalized applications, track contacts, and improve missing skills.
""")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📄 Resume Upload",
    "🔎 Internship Search",
    "🧑‍🏫 Professor Discovery",
    "📬 Application Workspace",
    "📚 Skill Enhancement"
])

with tab1:
    render_resume_tab()

with tab2:
    render_internship_tab()

with tab3:
    render_professor_tab()

with tab4:
    render_application_tab()

with tab5:
    render_skill_tab()