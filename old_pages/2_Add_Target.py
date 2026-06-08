import streamlit as st
from database import insert_target, get_all_targets

st.title("🎯 Add Internship Target")

st.write("""
Add professor, university, research lab, or company details.
This target will be used to personalize your resume and email.
""")

with st.form("target_form"):
    professor_name = st.text_input("Professor / Recruiter Name")

    university = st.text_input("University / Organization")

    country = st.text_input("Country")

    department = st.text_input("Department / Lab / Team")

    research_area = st.text_area(
        "Research Area / Internship Domain",
        placeholder="Example: Natural Language Processing, Deep Learning, Transformer Models, AI Research"
    )

    lab_website = st.text_input("Lab Website / Profile Link")

    email = st.text_input("Email")

    location = st.text_input(
        "Location",
        placeholder="Example: Chennai / Tokyo / Singapore / Remote"
    )

    stipend_required = st.selectbox(
        "Is stipend required?",
        ["Yes", "No", "Preferred"]
    )

    notes = st.text_area(
        "Notes",
        placeholder="Example: Interested in undergraduate research internship. Professor works on NLP and AI safety."
    )

    submitted = st.form_submit_button("Save Target")

    if submitted:
        if not professor_name or not university or not research_area:
            st.error("Please fill at least Professor/Recruiter Name, University/Organization, and Research Area.")
        else:
            data = (
                professor_name,
                university,
                country,
                department,
                research_area,
                lab_website,
                email,
                location,
                stipend_required,
                notes
            )

            insert_target(data)
            st.success("Target saved successfully!")


st.subheader("Saved Targets")

targets = get_all_targets()

if targets:
    for target in targets:
        st.markdown("---")
        st.write(f"**ID:** {target[0]}")
        st.write(f"**Professor / Contact:** {target[1]}")
        st.write(f"**University / Organization:** {target[2]}")
        st.write(f"**Country:** {target[3]}")
        st.write(f"**Department:** {target[4]}")
        st.write(f"**Research Area:** {target[5]}")
        st.write(f"**Lab Website:** {target[6]}")
        st.write(f"**Email:** {target[7]}")
        st.write(f"**Location:** {target[8]}")
        st.write(f"**Stipend Required:** {target[9]}")
        st.write(f"**Notes:** {target[10]}")
else:
    st.info("No targets added yet.")
