import json
from datetime import datetime
from llm_provider import LLMProvider
from semantic_parser import extract_json_from_response


def check_opportunity_fit(opportunity_json, structured_profile):
    """
    Checks:
    1. Deadline status
    2. Eligibility
    3. Stipend suitability
    4. Target-specific skill gaps
    5. ATS-friendly resume skills
    6. Skill hierarchy and learning flow
    """

    today = datetime.now().strftime("%Y-%m-%d")

    llm = LLMProvider()

    prompt = f"""
You are an internship eligibility, ATS resume optimization, and skill-gap analysis assistant.

Today's date:
{today}

Student profile:
{json.dumps(structured_profile, indent=2)}

Opportunity details:
{json.dumps(opportunity_json, indent=2)}

Your task:
Check whether the student should apply and identify:
1. Target-specific missing skills
2. ATS-friendly resume skills that improve screening chances
3. Skill hierarchy
4. Learning flow
5. Resume positioning

Return only valid JSON in this exact format:

{{
  "deadline_status": "open / closed / unknown",
  "deadline_date": "",
  "is_deadline_valid": false,

  "eligibility_status": "eligible / partially_eligible / not_eligible / unknown",
  "eligibility_reasons": [],
  "missing_requirements": [],
  "student_matching_strengths": [],

  "stipend_status": "available / not_available / unknown",
  "location_suitability": "suitable / not_suitable / unknown",

  "should_apply": false,
  "priority_score": 0,
  "reason_summary": "",

  "skill_gap_analysis": {{
    "target_specific_missing_or_weak_skills": [
      {{
        "skill": "",
        "category": "",
        "why_needed": "",
        "current_status": "missing / basic / familiar / strong",
        "priority": "high / medium / low"
      }}
    ],

    "ats_friendly_resume_skills": [
      {{
        "skill": "",
        "category": "programming / data / ai_ml / cloud / tools / soft_skill / research / other",
        "why_it_improves_ats": "",
        "include_in_resume": true,
        "current_status": "missing / basic / familiar / strong",
        "priority": "high / medium / low"
      }}
    ],

    "common_resume_keywords_to_add": [],

    "skill_hierarchy": [
      {{
        "level": 1,
        "stage_name": "",
        "skills": [],
        "why_this_stage_comes_first": ""
      }}
    ],

    "learning_flow": [
      {{
        "step": 1,
        "learn": "",
        "because_it_supports": [],
        "mini_project_or_proof": "",
        "estimated_time": ""
      }}
    ],

    "resume_improvement_positioning": "",
    "acceptance_strengthening_summary": ""
  }}
}}

Rules:
1. If deadline date is before today's date, deadline_status must be "closed".
2. If deadline is missing, deadline_status must be "unknown".
3. If deadline is still upcoming, deadline_status must be "open".
4. Student is B.Tech AI & Data Science undergraduate, expected graduation 2028.
5. If opportunity requires PhD/Masters only, mark not_eligible.
6. If opportunity accepts undergraduate students, mark eligible or partially_eligible.
7. If education level is unclear, mark partially_eligible or unknown.
8. If outside Chennai and stipend/funding is not mentioned, mention this in reason_summary.
9. priority_score should be 0 to 100.
10. should_apply should be true only if deadline is open or unknown, and eligibility is eligible or partially_eligible.
11. Do not promise 100% acceptance.
12. Instead, explain how to strengthen the application.
13. Target-specific skills should come from the opportunity's domain and requirements.
14. ATS-friendly resume skills should include common screening keywords useful across internships.
15. ATS-friendly skills may include Python, SQL, Git, GitHub, Machine Learning, Data Analysis, Data Preprocessing, APIs, Cloud Basics, Linux/CLI, Documentation, Communication, Teamwork, Research Paper Reading, and Project Deployment if relevant.
16. Do not claim missing skills as mastered.
17. If the student already has a skill, mark current_status as familiar or strong.
18. If one skill is a foundation for another, put it earlier in learning_flow.
19. Example: Python -> NumPy/Pandas -> ML -> Deep Learning -> Transformers.
20. Example: Linear Algebra -> ML -> Computer Vision -> Object Detection.
21. Example: SQL -> ETL -> Data Warehousing -> Data Engineering.
22. Return only JSON. No markdown.
"""

    response = llm.generate_text(prompt)
    return extract_json_from_response(response)