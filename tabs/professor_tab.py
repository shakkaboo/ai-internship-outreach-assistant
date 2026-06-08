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
    insert_skill_enhancement,
    insert_eligibility_criterion,
    source_already_analysed,
    mark_source_as_analysed,
    professor_lead_exists,
    get_existing_professor_leads_identity
)


def save_professor_data(professor, email_draft, source_url, source_text):
    professor_name = professor.get("professor_name", "")
    university = professor.get("university", "")
    email = professor.get("email", "")

    if professor_lead_exists(
        professor_name=professor_name,
        university=university,
        email=email,
        source_url=source_url
    ):
        return False, "Professor lead already exists."

    insert_professor_lead(
        professor,
        email_draft,
        source_url,
        source_text
    )

    learning_plan = professor.get("recommended_learning_plan", [])
    criteria = professor.get("eligibility_criteria", [])

    for criterion in criteria:
        insert_eligibility_criterion(
            source_type="Professor Lead",
            source_name=professor_name,
            source_url=source_url,
            criterion=criterion.get("criterion", ""),
            category=criterion.get("category", ""),
            importance=criterion.get("importance", "medium")
        )

    for skill in learning_plan:
        insert_skill_enhancement(
            topic=skill.get("topic", ""),
            reason=skill.get("reason", ""),
            suggested_action=skill.get("suggested_action", ""),
            source_type="Professor Lead",
            source_name=professor_name,
            source_url=source_url
        )

    return True, "Professor lead saved."


def render_professor_tab():
    st.header("🧑‍🏫 Professor Discovery")

    st.write("""
    Search official professor/lab pages. The app skips already analysed URLs
    and also blocks repeated professors using email or professor name + university.
    """)

    latest_profile = get_latest_structured_profile()

    if not latest_profile:
        st.warning("Upload and analyze your resume first.")
        return

    student_profile = latest_profile["profile_json"]

    if "professor_search_results" not in st.session_state:
        st.session_state["professor_search_results"] = []

    search_mode = st.radio(
        "Search Mode",
        ["All Relevant Areas", "Specific Research Area"],
        horizontal=True,
        key="professor_search_mode"
    )

    research_area = ""

    if search_mode == "Specific Research Area":
        research_area = st.text_input(
            "Research Area",
            placeholder="Example: Computer Vision, NLP, Robotics",
            key="professor_research_area"
        )

    country = st.text_input(
        "Country Optional",
        placeholder="Example: India, Japan, Singapore, USA",
        key="professor_country"
    )

    university = st.text_input(
        "University Optional",
        placeholder="Example: IISc, NUS, University of Tokyo, Harvard",
        key="professor_university"
    )

    max_results = st.slider(
        "Maximum professor profile results",
        min_value=10,
        max_value=50,
        value=30,
        step=10,
        key="professor_max_results"
    )

    analyze_count = st.slider(
        "How many NEW professor profiles should local LLM analyze?",
        min_value=1,
        max_value=10,
        value=3,
        key="professor_analyze_count"
    )

    show_unknown = st.checkbox(
        "Show unknown eligibility leads",
        value=True,
        key="professor_show_unknown"
    )

    auto_save = st.checkbox(
        "Automatically save eligible / partially eligible professor leads",
        value=True,
        key="professor_auto_save"
    )

    with st.expander("Already Saved Professor Identities"):
        existing = get_existing_professor_leads_identity()
        if existing:
            st.json(existing)
        else:
            st.info("No saved professor identities yet.")

    if st.button("Find Professors", key="professor_search_button"):
        if search_mode == "Specific Research Area" and not research_area:
            st.error("Enter a research area.")
            return

        st.session_state["professor_search_results"] = []

        with st.spinner("Searching official academic sources..."):
            results = search_professors(
                country=country,
                university=university,
                research_area=research_area,
                max_results=max_results
            )

        if not results:
            st.warning("No professor profiles found.")
            return

        st.success(f"Found {len(results)} trusted result(s).")

        new_results = []
        skipped_url_count = 0

        for result in results:
            url = result.get("url", "")

            if source_already_analysed(url):
                skipped_url_count += 1
                continue

            new_results.append(result)

            if len(new_results) >= analyze_count:
                break

        if skipped_url_count:
            st.info(f"Skipped {skipped_url_count} already analysed URL(s).")

        if not new_results:
            st.warning(
                "All found URLs were already analysed. Try a different university, country, or research area."
            )
            return

        extracted_professors = []
        saved_count = 0
        duplicate_professor_count = 0

        for i, result in enumerate(new_results, start=1):
            source_url = result["url"]

            try:
                with st.spinner(f"Fetching professor profile {i}..."):
                    source_text = fetch_url_content(source_url)

                    if not source_text.strip():
                        source_text = result.get("raw_content", "") or result.get("content", "")

                with st.spinner(f"Extracting professor details {i}..."):
                    professor = extract_professor_details(
                        source_url,
                        source_text,
                        student_profile
                    )

                mark_source_as_analysed(
                    source_url=source_url,
                    source_type="Professor Lead",
                    title=result.get("title", ""),
                    status="analysed"
                )

                professor_name = professor.get("professor_name", "")
                professor_university = professor.get("university", "")
                professor_email = professor.get("email", "")

                if professor_lead_exists(
                    professor_name=professor_name,
                    university=professor_university,
                    email=professor_email,
                    source_url=source_url
                ):
                    duplicate_professor_count += 1
                    continue

                eligibility = professor.get("eligibility_status", "unknown")
                verification = professor.get("verification_status", "partial")

                if eligibility == "not_suitable":
                    continue

                if eligibility == "unknown" and not show_unknown:
                    continue

                with st.spinner(f"Generating unique email draft {i}..."):
                    email_draft = generate_professor_cold_email(
                        student_profile,
                        professor
                    )

                item = {
                    "professor_json": professor,
                    "email_draft": email_draft,
                    "source_text": source_text,
                    "source_url": source_url,
                    "title": result.get("title", "")
                }

                extracted_professors.append(item)

                if auto_save and eligibility in ["eligible", "partially_eligible"] and verification in ["verified", "partial"]:
                    saved, message = save_professor_data(
                        professor,
                        email_draft,
                        source_url,
                        source_text
                    )

                    if saved:
                        saved_count += 1
                    else:
                        duplicate_professor_count += 1

            except Exception as e:
                mark_source_as_analysed(
                    source_url=source_url,
                    source_type="Professor Lead",
                    title=result.get("title", ""),
                    status="failed"
                )

                st.warning(f"Skipped result {i}: {e}")

        st.session_state["professor_search_results"] = extracted_professors

        if duplicate_professor_count:
            st.info(f"Skipped {duplicate_professor_count} duplicate professor lead(s).")

        if saved_count:
            st.success(f"Automatically saved {saved_count} new professor lead(s).")

        if not extracted_professors:
            st.warning(
                "No new eligible, partially eligible, or unknown professor leads found."
            )

    st.subheader("Professor Leads From Current Search")

    professor_results = st.session_state.get("professor_search_results", [])

    if professor_results:
        for idx, item in enumerate(professor_results, start=1):
            professor = item["professor_json"]
            eligibility = professor.get("eligibility_status", "unknown")

            st.markdown("---")

            if eligibility == "eligible":
                st.success("Eligible")
            elif eligibility == "partially_eligible":
                st.warning("Partially Eligible")
            else:
                st.info("Eligibility Unknown")

            st.write(f"### {professor.get('professor_name', 'Unknown Professor')}")
            st.write(f"**Title:** {professor.get('title', '')}")
            st.write(f"**University:** {professor.get('university', '')}")
            st.write(f"**Department:** {professor.get('department', '')}")
            st.write(f"**Country:** {professor.get('country', '')}")
            st.write(f"**Email:** {professor.get('email', '')}")
            st.write(f"**Research Areas:** {', '.join(professor.get('research_areas', []))}")
            st.write(f"**Intern Need Status:** {professor.get('intern_need_status', '')}")
            st.write(f"**Eligibility Reason:** {professor.get('eligibility_reason', '')}")
            st.write(f"**Resume Positioning:** {professor.get('resume_positioning', '')}")
            st.write(f"**Source:** {item['source_url']}")

            with st.expander("Eligibility Criteria"):
                st.json(professor.get("eligibility_criteria", []))

            with st.expander("Missing Skills / Topics"):
                st.write(professor.get("missing_skills_or_topics", []))
                st.json(professor.get("recommended_learning_plan", []))

            with st.expander("Evidence"):
                st.json(professor.get("evidence", []))

            st.subheader("Unique Email Draft")
            st.text_area(
                f"Email Draft {idx}",
                item["email_draft"],
                height=300,
                key=f"professor_email_draft_{idx}"
            )

            if st.button(f"Save Professor Lead {idx}", key=f"save_prof_{idx}"):
                try:
                    saved, message = save_professor_data(
                        professor,
                        item["email_draft"],
                        item["source_url"],
                        item["source_text"]
                    )

                    if saved:
                        st.success("Professor lead saved with eligibility criteria and skill enhancements.")
                    else:
                        st.warning(message)

                except Exception as e:
                    st.error(f"Could not save professor lead: {e}")

    else:
        st.info("No new professor leads generated yet.")

    st.subheader("Saved Professor Leads")

    leads = get_all_professor_leads()

    if leads:
        for lead in leads:
            professor = lead["professor_json"]
            eligibility = professor.get("eligibility_status", "unknown")

            if eligibility == "not_suitable":
                continue

            st.markdown("---")
            st.write(f"**ID:** {lead['id']}")
            st.write(f"**Professor:** {professor.get('professor_name', '')}")
            st.write(f"**University:** {professor.get('university', '')}")
            st.write(f"**Email:** {professor.get('email', '')}")
            st.write(f"**Eligibility:** {eligibility}")
            st.write(f"**Source:** {lead['source_url']}")

            with st.expander("Saved Email Draft"):
                st.write(lead.get("email_draft", ""))
    else:
        st.info("No professor leads saved yet.")