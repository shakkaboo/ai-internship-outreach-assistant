import json
import streamlit as st

from database import get_latest_structured_profile, get_all_targets
from matcher import find_relevant_profile_items, build_target_dict
from personalized_generator import generate_personalized_resume

st.title("📄 Generate Personalized Resume")

latest_profile = get_latest_structured_profile()
targets = get_all_targets()

if not latest_profile:
    st.warning("Please upload and analyze your resume first in Student Profile.")
elif not targets:
    st.warning("Please add at least one internship target first.")
else:
    structured_profile = latest_profile["profile_json"]

    target_options = {
        f"{target[1]} - {target[2]} - {target[3]}": target
        for target in targets
    }

    selected_target_name = st.selectbox(
        "Select Target",
        list(target_options.keys())
    )

    selected_target = target_options[selected_target_name]
    target_details = build_target_dict(selected_target)

    st.subheader("Selected Target")
    st.json(target_details)

    if st.button("Generate Personalized Resume"):
        with st.spinner("Matching profile with target..."):
            try:
                match_result = find_relevant_profile_items(
                    structured_profile,
                    selected_target
                )

                st.subheader("Semantic Match Result")
                st.json(match_result)

                resume_text = generate_personalized_resume(
                    structured_profile,
                    target_details,
                    match_result
                )

                st.subheader("Generated Personalized Resume")
                st.text_area("Resume", resume_text, height=700)

                st.download_button(
                    label="Download Resume as TXT",
                    data=resume_text,
                    file_name="personalized_resume.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error(f"Resume generation failed: {e}")
