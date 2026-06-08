import streamlit as st
import pandas as pd

from database import (
    get_latest_structured_profile,
    get_all_opportunities,
    get_all_professor_leads,
    email_exists,
    get_contact_by_email,
    register_contact,
    save_application_record,
    get_all_application_records,
    get_all_registered_contacts,
    get_all_analysed_sources
)

from target_adapter import opportunity_to_target, professor_to_target
from application_generator import generate_application_package


def render_application_tab():
    st.header("📬 Application Workspace")

    st.write("""
    Generate personalized resume and email for a saved opportunity or professor lead.
    Saved drafts appear in the pipeline, emails are registered to prevent duplicate outreach,
    and analysed sources are tracked to prevent repeated link analysis.
    """)

    latest_profile = get_latest_structured_profile()

    if not latest_profile:
        st.warning("Upload and analyze your resume first.")
        return

    student_profile = latest_profile["profile_json"]

    opportunities = get_all_opportunities()
    leads = get_all_professor_leads()
    records = get_all_application_records()
    contacts = get_all_registered_contacts()
    analysed_sources = get_all_analysed_sources()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Saved Opportunities", len(opportunities))
    col2.metric("Professor Leads", len(leads))
    col3.metric("Drafts in Pipeline", len(records))
    col4.metric("Registered Contacts", len(contacts))
    col5.metric("Analysed Sources", len(analysed_sources))

    workspace_mode = st.radio(
        "Workspace",
        ["Generate Application", "Pipeline & Contacts"],
        horizontal=True,
        key="application_workspace_mode"
    )

    if workspace_mode == "Generate Application":
        target_type = st.radio(
            "Target Type",
            ["Saved Opportunity", "Saved Professor Lead"],
            horizontal=True,
            key="application_target_type"
        )

        target = None

        if target_type == "Saved Opportunity":
            if not opportunities:
                st.warning("No saved opportunities found. Go to Internship Search and save one first.")
                return

            options = {}

            for opp in opportunities:
                data = opp["opportunity_json"]
                label = f"{opp['id']} - {data.get('opportunity_title', 'Untitled')} - {data.get('university_or_organization', '')}"
                options[label] = opp

            selected = st.selectbox(
                "Select Opportunity",
                list(options.keys()),
                key="application_select_opportunity"
            )

            raw = options[selected]["opportunity_json"]
            target = opportunity_to_target(raw)

        else:
            if not leads:
                st.warning("No saved professor leads found. Go to Professor Discovery and save leads first.")
                return

            options = {}

            for lead in leads:
                data = lead["professor_json"]
                label = f"{lead['id']} - {data.get('professor_name', 'Unknown')} - {data.get('university', '')}"
                options[label] = lead

            selected = st.selectbox(
                "Select Professor Lead",
                list(options.keys()),
                key="application_select_professor"
            )

            raw = options[selected]["professor_json"]
            target = professor_to_target(raw)

        st.subheader("Selected Target")
        st.json(target)

        if st.button("Generate Personalized Resume & Email", key="generate_application_package"):
            with st.spinner("Generating personalized application package..."):
                try:
                    package = generate_application_package(
                        student_profile,
                        target
                    )

                    st.session_state["generated_package"] = package
                    st.session_state["selected_application_target"] = target
                    st.success("Application package generated.")

                except Exception as e:
                    st.error(f"Generation failed: {e}")

        package = st.session_state.get("generated_package")
        selected_target = st.session_state.get("selected_application_target", target)

        if package:
            contact_email = package.get("contact_email", "")
            contact_name = package.get("contact_name", "")
            organization = package.get("organization", "")
            source_url = package.get("source_url", "")

            st.subheader("Personalized Resume")
            st.text_area(
                "Resume",
                package.get("resume_text", ""),
                height=500,
                key="generated_resume_text"
            )

            st.download_button(
                "Download Resume TXT",
                data=package.get("resume_text", ""),
                file_name="personalized_resume.txt",
                mime="text/plain",
                key="download_resume_txt"
            )

            st.subheader("Personalized Email")
            st.write(f"**Subject:** {package.get('email_subject', '')}")

            st.text_area(
                "Email",
                package.get("email_text", ""),
                height=350,
                key="generated_email_text"
            )

            st.download_button(
                "Download Email TXT",
                data=package.get("email_text", ""),
                file_name="personalized_email.txt",
                mime="text/plain",
                key="download_email_txt"
            )

            st.subheader("Duplicate Check")

            duplicate = False

            if contact_email and email_exists(contact_email):
                duplicate = True
                existing = get_contact_by_email(contact_email)
                st.warning(
                    f"Already registered: {contact_email}. "
                    f"Contact count: {existing.get('contact_count', '')}. "
                    "Use follow-up instead of sending a duplicate first email."
                )
            elif contact_email:
                st.success("No duplicate contact found.")
            else:
                st.info("No email found. Draft can be saved, but contact cannot be registered.")

            if st.button("Save Draft to Pipeline", key="save_application_draft"):
                if duplicate:
                    st.error("Duplicate contact detected. Draft not saved as a new first outreach.")
                else:
                    if contact_email:
                        register_contact(
                            email=contact_email,
                            name=contact_name,
                            organization=organization,
                            contact_type=selected_target.get("target_type", ""),
                            source_url=source_url,
                            notes="Application package generated"
                        )

                    save_application_record(
                        contact_email=contact_email,
                        contact_name=contact_name,
                        organization=organization,
                        source_type=selected_target.get("target_type", ""),
                        source_url=source_url,
                        resume_text=package.get("resume_text", ""),
                        email_text=package.get("email_text", ""),
                        status="Drafted",
                        followup_date=""
                    )

                    st.success("Draft saved to pipeline and contact registry updated.")

    else:
        st.subheader("Application Records")

        if records:
            st.dataframe(pd.DataFrame(records), use_container_width=True)
        else:
            st.info("No application records yet. Generate and save a draft first.")

        st.subheader("Contact Registry")

        if contacts:
            st.dataframe(pd.DataFrame(contacts), use_container_width=True)
        else:
            st.info("No contacts registered yet.")

        st.subheader("Analysed Sources")

        if analysed_sources:
            st.dataframe(pd.DataFrame(analysed_sources), use_container_width=True)
        else:
            st.info("No analysed sources yet.")