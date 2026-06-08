import streamlit as st
import pandas as pd

from database import (
    get_all_skill_enhancements,
    update_skill_status,
    get_common_skill_priorities,
    get_all_eligibility_criteria
)


def render_skill_tab():
    st.header("📚 Skill Enhancement")

    st.write("""
    This tab stores missing skills, weak areas, learning-flow steps, and eligibility criteria
    discovered from internships and professor outreach.
    Most repeated skills are treated as higher priority.
    """)

    common_skills = get_common_skill_priorities()

    st.subheader("Most Common Skill Priorities")

    if common_skills:
        for item in common_skills:
            if item["priority"] == "high":
                st.error(f"{item['topic']} — High Priority — Appeared {item['frequency']} times")
            elif item["priority"] == "medium":
                st.warning(f"{item['topic']} — Medium Priority — Appeared {item['frequency']} times")
            else:
                st.info(f"{item['topic']} — Low Priority — Appeared {item['frequency']} time(s)")
    else:
        st.info("No common skill priorities yet.")

    st.subheader("Eligibility Criteria Collected")

    criteria = get_all_eligibility_criteria()

    if criteria:
        st.dataframe(pd.DataFrame(criteria), use_container_width=True)
    else:
        st.info("No eligibility criteria saved yet.")

    st.subheader("All Skill Enhancement Items")

    skills = get_all_skill_enhancements()

    if not skills:
        st.info("No skill enhancement topics saved yet.")
        return

    df = pd.DataFrame(skills)
    st.dataframe(df, use_container_width=True)

    st.subheader("Grouped by Source Type")

    source_types = sorted(
        list(set(skill.get("source_type", "Unknown") for skill in skills))
    )

    for source_type in source_types:
        with st.expander(source_type):
            filtered = [
                skill for skill in skills
                if skill.get("source_type", "Unknown") == source_type
            ]

            for skill in filtered:
                st.markdown("---")
                st.write(f"**Topic:** {skill.get('topic', '')}")
                st.write(f"**Reason:** {skill.get('reason', '')}")
                st.write(f"**Suggested Action:** {skill.get('suggested_action', '')}")
                st.write(f"**Source Name:** {skill.get('source_name', '')}")
                st.write(f"**Status:** {skill.get('status', '')}")
                st.write(f"**Source URL:** {skill.get('source_url', '')}")

    st.subheader("Recommended Learning Flow")

    st.write("""
    Use the repeated skills above to decide which path to prioritize.
    General hierarchy:
    """)

    hierarchy = [
        {
            "level": 1,
            "title": "Programming Foundation",
            "skills": ["Python", "Git/GitHub", "Data Structures", "Basic SQL"],
            "why": "Foundation for almost every technical internship."
        },
        {
            "level": 2,
            "title": "Math and Data Handling",
            "skills": ["Linear Algebra", "Probability", "Statistics", "NumPy", "Pandas"],
            "why": "Base for ML, AI, data science, CV, and NLP."
        },
        {
            "level": 3,
            "title": "Machine Learning Core",
            "skills": ["Scikit-learn", "Model Evaluation", "Feature Engineering", "Supervised/Unsupervised Learning"],
            "why": "Common requirement across most AI/Data Science internships."
        },
        {
            "level": 4,
            "title": "Specialization",
            "skills": ["NLP", "Computer Vision", "Data Engineering", "Robotics", "AR/VR", "Deep Learning"],
            "why": "Pick based on the professor or internship target."
        },
        {
            "level": 5,
            "title": "Research Proof",
            "skills": ["Paper Reading", "Paper Implementation", "GitHub Documentation", "Technical Writing"],
            "why": "Important for professor outreach and research internships."
        }
    ]

    for stage in hierarchy:
        st.markdown("---")
        st.write(f"### Level {stage['level']}: {stage['title']}")
        st.write(", ".join(stage["skills"]))
        st.write(stage["why"])

    st.subheader("Update Skill Status")

    options = {
        f"{skill['id']} - {skill['topic']}": skill
        for skill in skills
    }

    selected = st.selectbox(
        "Select Topic",
        list(options.keys()),
        key="skill_select_topic"
    )

    selected_skill = options[selected]

    statuses = ["To Learn", "Learning", "Completed"]
    current_status = selected_skill.get("status", "To Learn")

    if current_status not in statuses:
        current_status = "To Learn"

    new_status = st.selectbox(
        "Status",
        statuses,
        index=statuses.index(current_status),
        key="skill_status"
    )

    if st.button("Update Status", key="update_skill_status"):
        update_skill_status(
            selected_skill["id"],
            new_status
        )

        st.success("Skill status updated.")