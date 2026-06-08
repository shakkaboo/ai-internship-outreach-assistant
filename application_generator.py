import json
from llm_provider import LLMProvider
from semantic_parser import extract_json_from_response


def generate_application_package(student_profile, target):
    """
    Abstract generator.

    Works for:
    1. Internship opportunity
    2. Professor lead
    """

    llm = LLMProvider()

    prompt = f"""
You are an expert academic internship application assistant.

Create a personalized application package for the student.

Student profile:
{json.dumps(student_profile, indent=2)}

Target:
{json.dumps(target, indent=2)}

Return only valid JSON in this exact structure:

{{
  "contact_email": "",
  "contact_name": "",
  "organization": "",
  "source_url": "",
  "resume_text": "",
  "email_subject": "",
  "email_text": "",
  "personalization_reason": "",
  "recommended_followup_days": 7
}}

Rules:
1. Use only verified information from the student profile and target.
2. Do not invent professor details, internships, publications, or achievements.
3. Resume must be personalized to the target research area or opportunity.
4. Resume must not mention stipend.
5. Email must be concise, polite, and personalized.
6. If target_type is professor and intern_need_status is not openly_hiring, do not say the professor is hiring.
7. If eligibility_status is "eligible", present the student as having relevant background.
8. If eligibility_status is "partially_eligible", present the student as having relevant foundation and currently strengthening missing topics.
9. Never claim missing_skills_or_topics are already mastered.
10. If funding/stipend is unknown and the target is outside Chennai/India, politely ask whether stipend, funding, or assistantship support is available.
11. If contact email is missing, keep contact_email empty but still generate the draft.
12. If skill_gap_analysis exists, use it honestly.
13. Resume may include a short section called "Currently Strengthening" only for topics not yet mastered.
14. Do not claim missing skills as completed skills.
15. Email can mention "I am currently strengthening my knowledge in X" if it is relevant.
16. The resume should make the student look growth-oriented, not underqualified.
17. Return only JSON. No markdown.
18. If ats_friendly_resume_skills exists, include relevant ATS-friendly keywords naturally in the resume.
19. Do not keyword-stuff.
20. Put ATS skills only if they are true, familiar, or currently being strengthened.
21. Add a short "Currently Strengthening" section only for skills not yet mastered.
22. Resume should include clean ATS-readable section headings: Summary, Education, Skills, Experience, Projects, Certifications.
"""

    response = llm.generate_text(prompt)
    return extract_json_from_response(response)