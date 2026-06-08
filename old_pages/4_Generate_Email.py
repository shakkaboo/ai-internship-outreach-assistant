import streamlit as st

from database import (
    get_latest_structured_profile,
    get_all_targets,
    insert_application
)
from matcher import find_relevant_profile_items, build_target_dict
from personalized_generator import (
    generate_personalized_resume,
    generate_personalized_email
)

st.title("✉️ Generate Personalized Email")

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

    if st.button("Generate Personalized Email"):
        with st.spinner("Creating personalized email..."):
            try:
                match_result = find_relevant_profile_items(
                    structured_profile,
                    selected_target
                )

                email_text = generate_personalized_email(
                    structured_profile,
                    target_details,
                    match_result
                )

                resume_text = generate_personalized_resume(
                    structured_profile,
                    target_details,
                    match_result
                )

                st.subheader("Semantic Match Result")
                st.json(match_result)

                st.subheader("Generated Email")
                st.text_area("Email", email_text, height=500)

                st.download_button(
                    label="Download Email as TXT",
                    data=email_text,
                    file_name="personalized_email.txt",
                    mime="text/plain"
                )

                insert_application((
                    selected_target[0],
                    resume_text,
                    email_text,
                    "Drafted",
                    ""
                ))

                st.success("Application saved as Drafted.")

            except Exception as e:
                st.error(f"Email generation failed: {e}")
