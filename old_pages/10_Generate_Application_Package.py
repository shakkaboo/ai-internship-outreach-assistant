import streamlit as st

from database import (
    get_latest_structured_profile,
    get_all_opportunities,
    get_all_professor_leads,
    email_exists,
    get_contact_by_email,
    register_contact,
    save_application_record
)

from application_generator import generate_application_package


st.title("🧾 Generate Application Package")

st.write("""
Generate a personalized resume and email for a saved internship opportunity or professor lead.
The app checks the contact registry to prevent duplicate emails.
""")

latest_profile = get_latest_structured_profile()

if not latest_profile:
    st.warning("Please upload and analyze your resume first.")
else:
    student_profile = latest_profile["profile_json"]

    target_type = st.radio(
        "Choose target type",
        ["Saved Opportunity", "Saved Professor Lead"],
        horizontal=True
    )

    selected_target = None
    target_data = None

    if target_type == "Saved Opportunity":
        opportunities = get_all_opportunities()

        if not opportunities:
            st.warning("No saved opportunities found.")
        else:
            options = {}

            for opp in opportunities:
                data = opp["opportunity_json"]
                label = f"{opp['id']} - {data.get('opportunity_title', 'Untitled')} - {data.get('university_or_organization', '')}"
                options[label] = opp

            selected_label = st.selectbox("Select Opportunity", list(options.keys()))
            selected_target = options[selected_label]
            target_data = selected_target["opportunity_json"]

            st.subheader("Selected Opportunity")
            st.json(target_data)

    else:
        leads = get_all_professor_leads()

        if not leads:
            st.warning("No saved professor leads found.")
        else:
            options = {}

            for lead in leads:
                data = lead["professor_json"]
                label = f"{lead['id']} - {data.get('professor_name', 'Unknown')} - {data.get('university', '')}"
                options[label] = lead

            selected_label = st.selectbox("Select Professor Lead", list(options.keys()))
            selected_target = options[selected_label]
            target_data = selected_target["professor_json"]

            st.subheader("Selected Professor Lead")
            st.json(target_data)

    if target_data and st.button("Generate Personalized Resume & Email"):
        with st.spinner("Generating application package locally..."):
            try:
                package = generate_application_package(
                    student_profile=student_profile,
                    target_data=target_data,
                    target_type=target_type
                )

                contact_email = package.get("contact_email", "")
                contact_name = package.get("contact_name", "")
                organization = package.get("organization", "")
                source_url = package.get("source_url", "")

                st.subheader("Generated Resume")
                st.text_area("Resume", package.get("resume_text", ""), height=500)

                st.download_button(
                    label="Download Resume TXT",
                    data=package.get("resume_text", ""),
                    file_name="personalized_resume.txt",
                    mime="text/plain"
                )

                st.subheader("Generated Email")
                st.write(f"**Subject:** {package.get('email_subject', '')}")
                st.text_area("Email", package.get("email_text", ""), height=350)

                st.download_button(
                    label="Download Email TXT",
                    data=package.get("email_text", ""),
                    file_name="personalized_email.txt",
                    mime="text/plain"
                )

                st.subheader("Duplicate Contact Check")

                if contact_email and email_exists(contact_email):
                    existing = get_contact_by_email(contact_email)
                    st.warning(
                        f"Already registered: {contact_email}. "
                        f"Contact count: {existing.get('contact_count', '')}. "
                        "Do not send a new first email. Use follow-up instead."
                    )
                else:
                    st.success("No duplicate contact found.")

                if st.button("Save Application Draft"):
                    if contact_email and email_exists(contact_email):
                        st.error("Duplicate email detected. Application draft not saved as a new contact.")
                    else:
                        if contact_email:
                            register_contact(
                                email=contact_email,
                                name=contact_name,
                                organization=organization,
                                contact_type=target_type,
                                source_url=source_url,
                                notes="Application package generated"
                            )

                        save_application_record(
                            contact_email=contact_email,
                            contact_name=contact_name,
                            organization=organization,
                            source_type=target_type,
                            source_url=source_url,
                            resume_text=package.get("resume_text", ""),
                            email_text=package.get("email_text", ""),
                            status="Drafted",
                            followup_date=""
                        )

                        st.success("Application draft saved and contact registered.")

            except Exception as e:
                st.error(f"Generation failed: {e}")
