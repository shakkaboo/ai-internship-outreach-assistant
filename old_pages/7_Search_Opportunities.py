import streamlit as st

from opportunity_searcher import search_verified_opportunities
from opportunity_extractor import extract_opportunity_details, fetch_url_content
from opportunity_filter import check_opportunity_fit
from database import insert_opportunity, get_latest_structured_profile


st.title("🌐 Search Open & Eligible Internship Opportunities")

st.write("""
Search trusted university/lab domains for real internship or research opportunities.
The app will filter opportunities whose deadlines are not over and check if you are eligible.
""")

latest_profile = get_latest_structured_profile()

if not latest_profile:
    st.warning("Please upload and analyze your resume first in Student Profile.")
else:
    structured_profile = latest_profile["profile_json"]

    domain = st.text_input(
        "Research / Internship Domain",
        placeholder="Example: NLP, Computer Vision, Robotics, Data Science"
    )

    country = st.text_input(
        "Country Optional",
        placeholder="Example: Japan, Singapore, India, USA"
    )

    university = st.text_input(
        "University Optional",
        placeholder="Example: NUS, University of Tokyo, IIT Madras, Harvard"
    )

    max_results = st.slider(
        "Maximum trusted search results",
        min_value=10,
        max_value=50,
        value=30,
        step=10
    )

    only_show_apply = st.checkbox(
        "Show only opportunities I should apply for",
        value=True
    )

    if st.button("Search Open & Eligible Opportunities"):
        if not domain:
            st.error("Enter at least a research/internship domain.")
        else:
            with st.spinner("Searching trusted sources with Tavily..."):
                results = search_verified_opportunities(
                    domain=domain,
                    country=country,
                    university=university,
                    max_results=max_results
                )

            if not results:
                st.warning("No trusted opportunity results found. Try another domain, university, or country.")
            else:
                st.success(f"Found {len(results)} trusted result(s). Now checking deadlines and eligibility...")

                valid_opportunities = []

                for i, result in enumerate(results, start=1):
                    try:
                        with st.spinner(f"Reading source {i}/{len(results)}..."):
                            source_text = fetch_url_content(result["url"])

                        if not source_text.strip():
                            source_text = result.get("raw_content", "") or result.get("content", "")

                        with st.spinner(f"Extracting opportunity details {i}/{len(results)}..."):
                            opportunity_json = extract_opportunity_details(
                                result["url"],
                                source_text
                            )

                        with st.spinner(f"Checking eligibility {i}/{len(results)}..."):
                            fit_result = check_opportunity_fit(
                                opportunity_json,
                                structured_profile
                            )

                        opportunity_json["fit_result"] = fit_result

                        should_show = True

                        if only_show_apply:
                            should_show = fit_result.get("should_apply", False)

                        if should_show:
                            valid_opportunities.append({
                                "search_result": result,
                                "opportunity_json": opportunity_json,
                                "source_text": source_text,
                                "fit_result": fit_result
                            })

                    except Exception as e:
                        st.warning(f"Skipped one result because extraction failed: {e}")

                st.subheader("Filtered Opportunities")

                if not valid_opportunities:
                    st.warning("No open and eligible opportunities found from these results.")
                else:
                    st.success(f"{len(valid_opportunities)} opportunity/opportunities passed the filter.")

                    sorted_opportunities = sorted(
                        valid_opportunities,
                        key=lambda x: x["fit_result"].get("priority_score", 0),
                        reverse=True
                    )

                    for idx, item in enumerate(sorted_opportunities, start=1):
                        opp = item["opportunity_json"]
                        fit = item["fit_result"]
                        result = item["search_result"]

                        st.markdown("---")
                        st.write(f"## Opportunity {idx}")
                        st.write(f"**Title:** {opp.get('opportunity_title', '')}")
                        st.write(f"**Organization:** {opp.get('university_or_organization', '')}")
                        st.write(f"**Position Type:** {opp.get('position_type', '')}")
                        st.write(f"**Research Areas:** {', '.join(opp.get('research_areas', []))}")
                        st.write(f"**Deadline:** {opp.get('deadline', '')}")
                        st.write(f"**Stipend:** {opp.get('stipend', '')}")
                        st.write(f"**Contact Email:** {opp.get('contact_email', '')}")
                        st.write(f"**Application Link:** {opp.get('application_link', '')}")
                        st.write(f"**Source:** {result.get('url', '')}")

                        st.write("### Fit Check")
                        st.write(f"**Deadline Status:** {fit.get('deadline_status', '')}")
                        st.write(f"**Eligibility:** {fit.get('eligibility_status', '')}")
                        st.write(f"**Stipend Status:** {fit.get('stipend_status', '')}")
                        st.write(f"**Should Apply:** {fit.get('should_apply', '')}")
                        st.write(f"**Priority Score:** {fit.get('priority_score', '')}")
                        st.write(f"**Reason:** {fit.get('reason_summary', '')}")

                        with st.expander("Student Matching Strengths"):
                            st.write(fit.get("student_matching_strengths", []))

                        with st.expander("Missing Requirements"):
                            st.write(fit.get("missing_requirements", []))

                        with st.expander("Full Opportunity JSON"):
                            st.json(opp)

                        if st.button(f"Save Opportunity {idx}", key=f"save_{idx}"):
                            insert_opportunity(
                                opp,
                                result["url"],
                                item["source_text"]
                            )
                            st.success("Opportunity saved.")