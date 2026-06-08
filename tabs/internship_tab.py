import streamlit as st

from opportunity_searcher import search_verified_opportunities
from local_opportunity_filter import prefilter_results
from opportunity_extractor import extract_opportunity_details, fetch_url_content
from opportunity_filter import check_opportunity_fit
from database import (
    get_latest_structured_profile,
    insert_opportunity,
    get_all_opportunities,
    insert_skill_enhancement,
    source_already_analysed,
    mark_source_as_analysed
)


def save_skill_enhancements_from_opportunity(opp, fit, source_url):
    """
    Saves target-specific skills, ATS resume skills, and learning-flow steps
    into the Skill Enhancement tab.
    """

    opportunity_name = opp.get("opportunity_title", "")
    skill_gap = fit.get("skill_gap_analysis", {})

    target_skills = skill_gap.get("target_specific_missing_or_weak_skills", [])
    ats_skills = skill_gap.get("ats_friendly_resume_skills", [])
    learning_flow = skill_gap.get("learning_flow", [])

    for skill in target_skills:
        insert_skill_enhancement(
            topic=skill.get("skill", ""),
            reason=skill.get("why_needed", ""),
            suggested_action=(
                f"Type: Target-specific skill. "
                f"Category: {skill.get('category', '')}. "
                f"Priority: {skill.get('priority', '')}. "
                f"Current status: {skill.get('current_status', '')}."
            ),
            source_type="Internship Target Skill",
            source_name=opportunity_name,
            source_url=source_url
        )

    for skill in ats_skills:
        insert_skill_enhancement(
            topic=skill.get("skill", ""),
            reason=skill.get("why_it_improves_ats", ""),
            suggested_action=(
                f"Type: ATS-friendly resume skill. "
                f"Category: {skill.get('category', '')}. "
                f"Priority: {skill.get('priority', '')}. "
                f"Current status: {skill.get('current_status', '')}. "
                f"Include in resume: {skill.get('include_in_resume', True)}."
            ),
            source_type="ATS Resume Skill",
            source_name=opportunity_name,
            source_url=source_url
        )

    for step in learning_flow:
        insert_skill_enhancement(
            topic=step.get("learn", ""),
            reason=f"Supports: {', '.join(step.get('because_it_supports', []))}",
            suggested_action=(
                f"Type: Learning flow step. "
                f"Mini project/proof: {step.get('mini_project_or_proof', '')}. "
                f"Estimated time: {step.get('estimated_time', '')}."
            ),
            source_type="Internship Learning Flow",
            source_name=opportunity_name,
            source_url=source_url
        )


def render_skill_gap_section(fit, idx):
    """
    Displays target-specific skill gaps, ATS-friendly skills,
    keywords, hierarchy, and learning flow.
    """

    skill_gap = fit.get("skill_gap_analysis", {})

    target_skills = skill_gap.get("target_specific_missing_or_weak_skills", [])
    ats_skills = skill_gap.get("ats_friendly_resume_skills", [])
    common_keywords = skill_gap.get("common_resume_keywords_to_add", [])
    skill_hierarchy = skill_gap.get("skill_hierarchy", [])
    learning_flow = skill_gap.get("learning_flow", [])

    if target_skills:
        st.subheader("Target-Specific Skills to Improve")

        for skill in target_skills:
            priority = skill.get("priority", "")
            name = skill.get("skill", "")
            category = skill.get("category", "")
            reason = skill.get("why_needed", "")
            current_status = skill.get("current_status", "")

            if priority == "high":
                st.error(f"High Priority: {name}")
            elif priority == "medium":
                st.warning(f"Medium Priority: {name}")
            else:
                st.info(f"Low Priority: {name}")

            st.write(f"**Category:** {category}")
            st.write(f"**Current Status:** {current_status}")
            st.write(f"**Why Needed:** {reason}")

    if ats_skills:
        st.subheader("ATS-Friendly Resume Skills to Add / Strengthen")

        for skill in ats_skills:
            priority = skill.get("priority", "")
            name = skill.get("skill", "")
            category = skill.get("category", "")
            reason = skill.get("why_it_improves_ats", "")
            current_status = skill.get("current_status", "")
            include_in_resume = skill.get("include_in_resume", True)

            if priority == "high":
                st.error(f"High ATS Priority: {name}")
            elif priority == "medium":
                st.warning(f"Medium ATS Priority: {name}")
            else:
                st.info(f"Low ATS Priority: {name}")

            st.write(f"**Category:** {category}")
            st.write(f"**Current Status:** {current_status}")
            st.write(f"**Include in Resume:** {include_in_resume}")
            st.write(f"**Why It Improves ATS:** {reason}")

    if common_keywords:
        with st.expander(f"Common Resume Keywords to Include {idx}"):
            cleaned_keywords = []

            for keyword in common_keywords:
                if isinstance(keyword, str):
                    cleaned_keywords.append(keyword)
                elif isinstance(keyword, dict):
                    value = (
                        keyword.get("keyword")
                        or keyword.get("skill")
                        or keyword.get("name")
                        or keyword.get("term")
                        or str(keyword)
                    )
                    cleaned_keywords.append(value)
                else:
                    cleaned_keywords.append(str(keyword))

            st.write(", ".join(cleaned_keywords))

    if skill_hierarchy:
        with st.expander(f"Skill Hierarchy {idx}"):
            for stage in skill_hierarchy:
                st.write(
                    f"### Level {stage.get('level', '')}: "
                    f"{stage.get('stage_name', '')}"
                )
                st.write(", ".join(stage.get("skills", [])))
                st.write(stage.get("why_this_stage_comes_first", ""))

    if learning_flow:
        with st.expander(f"Learning Flow {idx}"):
            for step in learning_flow:
                st.write(f"### Step {step.get('step', '')}: {step.get('learn', '')}")
                st.write(f"**Supports:** {', '.join(step.get('because_it_supports', []))}")
                st.write(f"**Mini Project / Proof:** {step.get('mini_project_or_proof', '')}")
                st.write(f"**Estimated Time:** {step.get('estimated_time', '')}")

    if skill_gap.get("resume_improvement_positioning"):
        st.info(
            f"**Resume Positioning:** "
            f"{skill_gap.get('resume_improvement_positioning', '')}"
        )

    if skill_gap.get("acceptance_strengthening_summary"):
        st.info(skill_gap.get("acceptance_strengthening_summary", ""))

def render_internship_tab():
    st.header("🔎 Internship Search")

    st.write("""
    Search verified official sources for internships/research opportunities.
    The app skips already analysed links, checks deadline, eligibility, stipend/funding,
    identifies target-specific skill gaps, and recommends ATS-friendly resume skills.
    """)

    latest_profile = get_latest_structured_profile()

    if not latest_profile:
        st.warning("Upload and analyze your resume first.")
        return

    student_profile = latest_profile["profile_json"]

    search_mode = st.radio(
        "Search Mode",
        ["All Domains", "Specific Domain"],
        horizontal=True,
        key="internship_search_mode"
    )

    domain = ""

    if search_mode == "Specific Domain":
        domain = st.text_input(
            "Research Domain",
            placeholder="Example: Computer Vision, NLP, Data Science",
            key="internship_domain"
        )
    else:
        st.info(
            "All Domains mode searches AI, ML, Data Science, CV, NLP, Robotics, "
            "Software Engineering, AR/VR, and related fields."
        )

    country = st.text_input(
        "Country Optional",
        placeholder="Example: India, Japan, Singapore, USA",
        key="internship_country"
    )

    university = st.text_input(
        "University Optional",
        placeholder="Example: IISc, NUS, University of Tokyo, IIT Madras",
        key="internship_university"
    )

    max_results = st.slider(
        "Maximum trusted search results",
        min_value=10,
        max_value=50,
        value=30,
        step=10,
        key="internship_max_results"
    )

    deep_analyze_count = st.slider(
        "How many new top results should local LLM analyze?",
        min_value=1,
        max_value=5,
        value=2,
        key="internship_deep_analyze_count"
    )

    only_show_apply = st.checkbox(
        "Show only opportunities I should apply for",
        value=True,
        key="internship_only_show_apply"
    )

    prioritize_stipend = st.checkbox(
        "Prioritize stipended / funded opportunities",
        value=True,
        key="internship_prioritize_stipend"
    )

    if st.button("Search Internships", key="internship_search_button"):
        if search_mode == "Specific Domain" and not domain:
            st.error("Enter a research domain.")
            return

        with st.spinner("Searching trusted sources..."):
            results = search_verified_opportunities(
                domain=domain,
                country=country,
                university=university,
                max_results=max_results,
                all_domains=(search_mode == "All Domains")
            )

        if not results:
            st.warning("No trusted results found.")
            return

        st.success(f"Found {len(results)} trusted result(s).")

        raw_shortlisted = prefilter_results(
            results,
            domain=domain,
            top_n=max_results
        )

        shortlisted = []
        skipped_count = 0

        for result in raw_shortlisted:
            url = result.get("url", "")

            if source_already_analysed(url):
                skipped_count += 1
                continue

            shortlisted.append(result)

            if len(shortlisted) >= deep_analyze_count:
                break

        if skipped_count:
            st.info(f"Skipped {skipped_count} already analysed link(s).")

        if not shortlisted:
            st.warning(
                "No new promising result passed local filter. "
                "All promising links may already have been analysed."
            )
            return

        st.subheader("Shortlisted New Results")

        valid_opportunities = []

        for i, result in enumerate(shortlisted, start=1):
            st.markdown("---")
            st.write(f"### Result {i}")
            st.write(f"**Title:** {result.get('title', '')}")
            st.write(f"**URL:** {result.get('url', '')}")
            st.write(f"**Local Score:** {result.get('local_score', '')}")
            st.write(f"**Deadline Guess:** {result.get('local_deadline_guess', '')}")

            try:
                with st.spinner(f"Fetching result {i}..."):
                    source_text = fetch_url_content(result["url"])

                if not source_text.strip():
                    source_text = result.get("raw_content", "") or result.get("content", "")

                with st.spinner(f"Extracting opportunity {i}..."):
                    opportunity_json = extract_opportunity_details(
                        result["url"],
                        source_text
                    )

                with st.spinner(f"Checking eligibility, ATS skills, and skill gaps {i}..."):
                    fit_result = check_opportunity_fit(
                        opportunity_json,
                        student_profile
                    )

                mark_source_as_analysed(
                    source_url=result["url"],
                    source_type="Internship Opportunity",
                    title=result.get("title", ""),
                    status="analysed"
                )

                opportunity_json["fit_result"] = fit_result

                should_show = True

                if only_show_apply:
                    should_show = fit_result.get("should_apply", False)

                if should_show:
                    valid_opportunities.append({
                        "opportunity_json": opportunity_json,
                        "source_url": result["url"],
                        "source_text": source_text,
                        "fit_result": fit_result
                    })

            except Exception as e:
                mark_source_as_analysed(
                    source_url=result.get("url", ""),
                    source_type="Internship Opportunity",
                    title=result.get("title", ""),
                    status="failed"
                )

                st.warning(f"Skipped result {i}: {e}")

        st.subheader("Open & Eligible Opportunities")

        if not valid_opportunities:
            st.warning("No open and eligible opportunities found. Use Professor Discovery next.")
            return

        for idx, item in enumerate(valid_opportunities, start=1):
            opp = item["opportunity_json"]
            fit = item["fit_result"]

            st.markdown("---")
            st.write(f"## Opportunity {idx}")
            st.write(f"**Title:** {opp.get('opportunity_title', '')}")
            st.write(f"**Organization:** {opp.get('university_or_organization', '')}")
            st.write(f"**Position Type:** {opp.get('position_type', '')}")
            st.write(f"**Research Areas:** {', '.join(opp.get('research_areas', []))}")
            st.write(f"**Deadline:** {opp.get('deadline', '')}")
            st.write(f"**Stipend:** {opp.get('stipend', '')}")
            st.write(f"**Funding Available:** {opp.get('funding_available', '')}")
            st.write(f"**Contact Email:** {opp.get('contact_email', '')}")
            st.write(f"**Application Link:** {opp.get('application_link', '')}")
            st.write(f"**Deadline Status:** {fit.get('deadline_status', '')}")
            st.write(f"**Eligibility:** {fit.get('eligibility_status', '')}")
            st.write(f"**Priority Score:** {fit.get('priority_score', '')}")
            st.write(f"**Reason:** {fit.get('reason_summary', '')}")
            st.write(f"**Source:** {item['source_url']}")

            render_skill_gap_section(fit, idx)

            with st.expander(f"Full Opportunity JSON {idx}"):
                st.json(opp)

            if st.button(f"Save Opportunity {idx}", key=f"save_opp_{idx}"):
                insert_opportunity(
                    opp,
                    item["source_url"],
                    item["source_text"]
                )

                save_skill_enhancements_from_opportunity(
                    opp=opp,
                    fit=fit,
                    source_url=item["source_url"]
                )

                st.success(
                    "Opportunity saved. Target-specific skills, ATS-friendly resume skills, "
                    "and learning flow added to Skill Enhancement."
                )

    st.subheader("Saved Opportunities")

    opportunities = get_all_opportunities()

    if opportunities:
        for item in opportunities:
            opp = item["opportunity_json"]

            st.markdown("---")
            st.write(f"**ID:** {item['id']}")
            st.write(f"**Title:** {opp.get('opportunity_title', '')}")
            st.write(f"**Organization:** {opp.get('university_or_organization', '')}")
            st.write(f"**Stipend:** {opp.get('stipend', '')}")
            st.write(f"**Source:** {item['source_url']}")

            fit = opp.get("fit_result", {})
            skill_gap = fit.get("skill_gap_analysis", {})

            ats_skills = skill_gap.get("ats_friendly_resume_skills", [])
            target_skills = skill_gap.get("target_specific_missing_or_weak_skills", [])

            if ats_skills or target_skills:
                with st.expander(f"Saved Skill Suggestions for Opportunity {item['id']}"):
                    if target_skills:
                        st.write("### Target-Specific Skills")
                        for skill in target_skills:
                            st.write(f"- {skill.get('skill', '')} ({skill.get('priority', '')})")

                    if ats_skills:
                        st.write("### ATS-Friendly Resume Skills")
                        for skill in ats_skills:
                            st.write(f"- {skill.get('skill', '')} ({skill.get('priority', '')})")
    else:
        st.info("No opportunities saved yet.")