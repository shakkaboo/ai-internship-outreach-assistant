import streamlit as st

from opportunity_extractor import (
    fetch_url_content,
    extract_opportunity_details
)

from database import insert_opportunity, get_all_opportunities


st.title("🔎 Verified Opportunity Finder")

st.write("""
Paste an official internship/research opportunity page or PDF URL.
The app will extract only source-backed details like stipend, deadline, eligibility, contact email, and research area.
""")

source_url = st.text_input(
    "Official Opportunity Page / PDF URL",
    placeholder="https://www.university.edu/.../internship.pdf"
)

if st.button("Extract Opportunity Details"):
    if not source_url:
        st.error("Please paste a URL.")
    else:
        try:
            with st.spinner("Fetching official source..."):
                source_text = fetch_url_content(source_url)

            if not source_text.strip():
                st.error("No readable text found in this source.")
            else:
                with st.expander("View Extracted Source Text"):
                    st.text_area("Source Text", source_text[:12000], height=300)

                with st.spinner("Extracting verified opportunity details..."):
                    opportunity_json = extract_opportunity_details(
                        source_url,
                        source_text
                    )

                st.subheader("Verified Opportunity JSON")
                st.json(opportunity_json)

                insert_opportunity(
                    opportunity_json,
                    source_url,
                    source_text
                )

                status = opportunity_json.get("verification_status", "")

                if status == "verified":
                    st.success("Opportunity verified and saved.")
                elif status == "partial":
                    st.warning("Opportunity partially verified and saved. Review missing fields.")
                else:
                    st.error("Source does not clearly verify this opportunity, but it was saved for review.")

        except Exception as e:
            st.error(f"Extraction failed: {e}")


st.subheader("Saved Opportunities")

opportunities = get_all_opportunities()

if opportunities:
    for item in opportunities:
        opp = item["opportunity_json"]

        st.markdown("---")
        st.write(f"**ID:** {item['id']}")
        st.write(f"**Title:** {opp.get('opportunity_title', '')}")
        st.write(f"**Organization:** {opp.get('university_or_organization', '')}")
        st.write(f"**Position Type:** {opp.get('position_type', '')}")
        st.write(f"**Deadline:** {opp.get('deadline', '')}")
        st.write(f"**Stipend:** {opp.get('stipend', '')}")
        st.write(f"**Status:** {opp.get('verification_status', '')}")
        st.write(f"**Source:** {item['source_url']}")

        with st.expander("Full Opportunity JSON"):
            st.json(opp)
else:
    st.info("No opportunities saved yet.")
