import streamlit as st

from professor_searcher import search_professors
from professor_extractor import (
    extract_professor_details,
    generate_professor_cold_email
)
from opportunity_extractor import fetch_url_content
from database import (
    get_latest_structured_profile,
    insert_professor_lead,
    get_all_professor_leads,
    email_exists,
    get_contact_by_email,
    register_contact,
    save_application_record
)


st.title("🧑‍🏫 Professor Discovery Fallback")

st.write("""
Use this when no active internship opportunity is found.
The app will find verified professor/lab profiles, extract official contact/research details,
rank fit with your profile, and generate personalized cold emails.
""")

latest_profile = get_latest_structured_profile()

if not latest_profile:
    st.warning("Please upload and analyze your resume first in Student Profile.")
else:
    student_profile = latest_profile["profile_json"]

    search_mode = st.radio(
        "Search Mode",
        ["All Relevant Areas", "Specific Research Area"],
        horizontal=True
    )

    research_area = ""

    if search_mode == "Specific Research Area":
        research_area = st.text_input(
            "Research Area",
            placeholder="Example: Computer Vision, NLP, Robotics"
        )

    country = st.text_input(
        "Country Optional",
        placeholder="Example: Japan, Singapore, India, USA"
    )

    university = st.text_input(
        "University Optional",
        placeholder="Example: NUS, University of Tokyo, IIT Madras, Harvard, IISc"
    )

    max_results = st.slider(
        "Maximum professor profile results",
        min_value=10,
        max_value=50,
        value=20,
        step=10
    )

    deep_analyze_count = st.slider(
        "How many professor profiles should local LLM analyze?",
        min_value=1,
        max_value=10,
        value=3,
        step=1
    )

    if st.button("Find Professors & Generate Emails"):
        if search_mode == "Specific Research Area" and not research_area:
            st.error("Enter a research area.")
        else:
            with st.spinner("Searching official academic sources..."):
                results = search_professors(
                    country=country,
                    university=university,
                    research_area=research_area,
                    max_results=max_results
                )

            if not results:
                st.warning("No verified professor profiles found.")
            else:
                st.success(f"Found {len(results)} trusted professor/lab result(s).")

                shortlisted = results[:deep_analyze_count]
                professor_leads = []

                for i, result in enumerate(shortlisted, start=1):
                    try:
                        st.markdown("---")
                        st.write(f"### Analyzing Result {i}")
                        st.write(f"**Title:** {result.get('title', '')}")
                        st.write(f"**URL:** {result.get('url', '')}")
                        st.write(f"**Query Used:** {result.get('query_used', '')}")

                        with st.spinner("Fetching official profile page..."):
                            source_text = fetch_url_content(result["url"])

                        if not source_text.strip():
                            source_text = result.get("raw_content", "") or result.get("content", "")

                        with st.expander(f"View Source Text {i}"):
                            st.text_area(
                                f"Source Text {i}",
                                source_text[:8000],
                                height=250
                            )

                        with st.spinner("Extracting professor details locally..."):
                            professor_json = extract_professor_details(
                                result["url"],
                                source_text,
                                student_profile
                            )

                        with st.spinner("Generating personalized email draft..."):
                            email_draft = generate_professor_cold_email(
                                student_profile,
                                professor_json
                            )

                        professor_leads.append({
                            "professor_json": professor_json,
                            "email_draft": email_draft,
                            "source_url": result["url"],
                            "source_text": source_text
                        })

                    except Exception as e:
                        st.warning(f"Skipped result {i}: {e}")

                professor_leads = sorted(
                    professor_leads,
                    key=lambda x: x["professor_json"].get("fit_score", 0),
                    reverse=True
                )

                st.subheader("Professor Leads")

                if not professor_leads:
                    st.warning("No usable professor leads extracted.")
                else:
                    for idx, lead in enumerate(professor_leads, start=1):
                        professor = lead["professor_json"]

                        st.markdown("---")
                        st.write(f"## Lead {idx}")
                        st.write(f"**Professor:** {professor.get('professor_name', '')}")
                        st.write(f"**Title:** {professor.get('title', '')}")
                        st.write(f"**University:** {professor.get('university', '')}")
                        st.write(f"**Department:** {professor.get('department', '')}")
                        st.write(f"**Country:** {professor.get('country', '')}")
                        st.write(f"**Email:** {professor.get('email', '')}")
                        st.write(f"**Research Areas:** {', '.join(professor.get('research_areas', []))}")
                        st.write(f"**Intern Need Status:** {professor.get('intern_need_status', '')}")
                        st.write(f"**Fit Score:** {professor.get('fit_score', '')}")
                        st.write(f"**Why Relevant:** {professor.get('why_relevant_to_student', '')}")
                        st.write(f"**Source:** {lead['source_url']}")

                        with st.expander("Evidence"):
                            st.json(professor.get("evidence", []))

                        with st.expander("Full Professor JSON"):
                            st.json(professor)

                        st.subheader("Personalized Email Draft")
                        st.text_area(
                            f"Email Draft {idx}",
                            lead["email_draft"],
                            height=350
                        )

                        if st.button(f"Save Lead {idx}", key=f"save_professor_{idx}"):
                            email = professor.get("email", "")
                            name = professor.get("professor_name", "")
                            organization = professor.get("university", "")
                            source_url = lead["source_url"]

                            if email and email_exists(email):
                                existing_contact = get_contact_by_email(email)

                                st.warning(
                                f"This email is already registered: {email}. "
                                f"Contact count: {existing_contact.get('contact_count', '')}. "
                                "Avoid sending a duplicate email. Use follow-up only if needed."
                            )

                            else:
                                insert_professor_lead(
                                    lead["professor_json"],
                                    lead["email_draft"],
                                    source_url,
                                    lead["source_text"]
                                )

                            if email:
                                register_contact(
                                email=email,
                                name=name,
                                organization=organization,
                                contact_type="Professor",
                                source_url=source_url,
                                notes="Professor discovery lead"
                                )

                            save_application_record(
                                contact_email=email,
                                contact_name=name,
                                organization=organization,
                                source_type="Professor Lead",
                                source_url=source_url,
                                resume_text="",
                                email_text=lead["email_draft"],
                                status="Drafted",
                                followup_date=""
                            )

                            st.success("Professor lead, email draft, and contact record saved.")


st.subheader("Saved Professor Leads")

saved_leads = get_all_professor_leads()

if saved_leads:
    for lead in saved_leads:
        professor = lead["professor_json"]

        st.markdown("---")
        st.write(f"**ID:** {lead['id']}")
        st.write(f"**Professor:** {professor.get('professor_name', '')}")
        st.write(f"**University:** {professor.get('university', '')}")
        st.write(f"**Email:** {professor.get('email', '')}")
        st.write(f"**Fit Score:** {professor.get('fit_score', '')}")
        st.write(f"**Status:** {lead['status']}")
        st.write(f"**Source:** {lead['source_url']}")

        with st.expander("Email Draft"):
            st.write(lead["email_draft"])
else:
    st.info("No professor leads saved yet.")
