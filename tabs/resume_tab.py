import json
import streamlit as st

from resume_parser import extract_resume_text
from semantic_parser import semantic_resume_parse
from database import insert_structured_profile, get_latest_structured_profile


def render_resume_tab():
    st.header("📄 Resume Upload")

    st.write("""
    Upload your old resume. The app will extract a structured student profile
    that can be reused for every internship/professor application.
    """)

    uploaded_file = st.file_uploader(
        "Upload Resume",
        type=["pdf", "txt"]
    )

    if uploaded_file:
        resume_text = extract_resume_text(uploaded_file)

        if not resume_text.strip():
            st.error("Could not extract text from this resume.")
        else:
            with st.expander("View Extracted Resume Text"):
                st.text_area("Raw Resume Text", resume_text, height=250)

            if st.button("Analyze & Save Resume Profile"):
                with st.spinner("Analyzing resume..."):
                    try:
                        structured_profile = semantic_resume_parse(resume_text)

                        insert_structured_profile(
                            structured_profile,
                            resume_text
                        )

                        st.success("Structured resume profile saved.")
                        st.json(structured_profile)

                    except Exception as e:
                        st.error(f"Resume analysis failed: {e}")

    st.subheader("Latest Saved Profile")

    latest = get_latest_structured_profile()

    if latest:
        profile = latest["profile_json"]

        basic = profile.get("basic_info", {})
        education = profile.get("education", [])

        st.write(f"**Name:** {basic.get('name', '')}")
        st.write(f"**Email:** {basic.get('email', '')}")
        st.write(f"**LinkedIn:** {basic.get('linkedin', '')}")

        if education:
            st.write(f"**Degree:** {education[0].get('degree', '')}")
            st.write(f"**Institution:** {education[0].get('institution', '')}")
            st.write(f"**CGPA:** {education[0].get('cgpa', '')}")

        with st.expander("Full Profile JSON"):
            st.code(json.dumps(profile, indent=2), language="json")
    else:
        st.info("No resume profile saved yet.")

