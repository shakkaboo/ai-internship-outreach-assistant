import json
import streamlit as st

from resume_parser import extract_resume_text
from semantic_parser import semantic_resume_parse
from database import (
    insert_structured_profile,
    get_latest_structured_profile
)

st.title("👤 Semantic Resume Profile Builder")

st.write("""
Upload your resume. The app will use Gen AI to semantically understand your resume,
extract structured data, and store it for personalized internship applications.
""")

uploaded_file = st.file_uploader(
    "Upload Resume",
    type=["pdf", "txt"]
)

if uploaded_file:
    resume_text = extract_resume_text(uploaded_file)

    if not resume_text.strip():
        st.error("Could not extract text from this resume. Try using a text-based PDF or TXT file.")
    else:
        with st.expander("View Extracted Raw Resume Text"):
            st.text_area("Raw Resume Text", resume_text, height=250)

        if st.button("Analyze Resume with Gen AI"):
            with st.spinner("Analyzing resume semantically..."):
                try:
                    structured_profile = semantic_resume_parse(resume_text)

                    st.success("Resume analyzed successfully!")

                    st.subheader("Structured Profile JSON")
                    st.json(structured_profile)

                    insert_structured_profile(
                        structured_profile,
                        resume_text
                    )

                    st.success("Structured profile saved successfully!")

                except Exception as e:
                    st.error(f"AI extraction failed: {e}")

st.subheader("Latest Saved Structured Profile")

latest_profile = get_latest_structured_profile()

if latest_profile:
    profile_json = latest_profile["profile_json"]

    st.write(f"**Saved At:** {latest_profile['created_at']}")

    basic_info = profile_json.get("basic_info", {})
    education = profile_json.get("education", [])
    skills = profile_json.get("skills", {})
    projects = profile_json.get("projects", [])
    experience = profile_json.get("experience", [])

    st.markdown("---")

    st.write(f"**Name:** {basic_info.get('name', '')}")
    st.write(f"**Email:** {basic_info.get('email', '')}")
    st.write(f"**LinkedIn:** {basic_info.get('linkedin', '')}")
    st.write(f"**GitHub:** {basic_info.get('github', '')}")

    if education:
        st.write(f"**Degree:** {education[0].get('degree', '')}")
        st.write(f"**Institution:** {education[0].get('institution', '')}")
        st.write(f"**CGPA:** {education[0].get('cgpa', '')}")

    with st.expander("Skills"):
        st.json(skills)

    with st.expander("Projects"):
        st.json(projects)

    with st.expander("Experience"):
        st.json(experience)

    with st.expander("Full Structured JSON"):
        st.code(
            json.dumps(profile_json, indent=2),
            language="json"
        )

else:
    st.info("No structured profile saved yet.")
