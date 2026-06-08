import json
from llm_provider import LLMProvider
from semantic_parser import extract_json_from_response


def extract_professor_details(source_url, source_text, student_profile):
    llm = LLMProvider()

    prompt = f"""
You are a strict academic professor/lab profile extraction assistant.

Extract professor/lab details ONLY from the provided official source text.
Do not invent anything.
If a field is missing, keep it empty.

Also compare the professor/lab area with the student profile and extract eligibility criteria.

Student profile:
{json.dumps(student_profile, indent=2)}

Source URL:
{source_url}

Source Text:
\"\"\"
{source_text[:10000]}
\"\"\"

Return only valid JSON in this exact structure:

{{
  "professor_name": "",
  "title": "",
  "university": "",
  "department": "",
  "country": "",
  "email": "",
  "profile_url": "{source_url}",
  "lab_url": "",
  "research_areas": [],
  "student_relevant_background": [],
  "eligibility_status": "eligible / partially_eligible / unknown / not_suitable",
  "eligibility_reason": "",
  "eligibility_criteria": [
    {{
      "criterion": "",
      "category": "education / skill / research_area / experience / language / other",
      "importance": "high / medium / low",
      "student_status": "satisfied / partially_satisfied / missing / unknown"
    }}
  ],
  "intern_need_status": "openly_hiring / possible_research_fit / unknown",
  "intern_need_evidence": "",
  "missing_skills_or_topics": [],
  "recommended_learning_plan": [
    {{
      "topic": "",
      "reason": "",
      "suggested_action": ""
    }}
  ],
  "resume_positioning": "",
  "email_personalization_angle": "",
  "evidence": [
    {{
      "claim": "",
      "supporting_text": ""
    }}
  ],
  "missing_fields": [],
  "verification_status": "verified / partial / unverified"
}}

Rules:
1. Do not use fit score.
2. Use "eligible" if the student clearly has enough relevant background to contact this professor.
3. Use "partially_eligible" if the student has some foundation but needs to strengthen specific topics.
4. Use "unknown" if the professor page does not provide enough information.
5. Use "not_suitable" only if the professor area is clearly unrelated to the student profile.
6. Use "openly_hiring" only if the page clearly mentions open positions, internships, prospective students, student opportunities, or research assistant roles.
7. Use "possible_research_fit" if research areas match but no opening is mentioned.
8. Email must only be included if visible in the source text.
9. Every eligibility criterion must come from source text or be clearly inferred from the professor's research area.
10. missing_skills_or_topics should include topics the student should learn or improve.
11. recommended_learning_plan should explain what to learn and why.
12. resume_positioning must be honest. Do not say the student already knows missing topics.
13. Return only JSON. No markdown. No explanation.
"""

    response = llm.generate_text(prompt)
    return extract_json_from_response(response)


def generate_professor_cold_email(student_profile, professor_json):
    llm = LLMProvider()

    prompt = f"""
You are an academic internship outreach email writer.

Write a unique personalized cold email to this professor.

Use ONLY:
1. Verified professor data
2. Student profile
3. Eligibility information

Student profile:
{json.dumps(student_profile, indent=2)}

Professor verified data:
{json.dumps(professor_json, indent=2)}

Rules:
1. Do not use a generic template.
2. Make the email unique to this professor's research area.
3. Do not say the professor is hiring unless intern_need_status is "openly_hiring".
4. If intern_need_status is "possible_research_fit", ask politely whether there may be any research internship opportunity.
5. If eligibility_status is "partially_eligible", present the student as having relevant foundation and currently strengthening missing topics.
6. Do not claim the student has mastered missing_skills_or_topics.
7. Mention 1 or 2 real student projects or experiences relevant to the professor.
8. If outside Chennai/India, politely ask whether stipend, funding, or assistantship support is available.
9. Keep it concise, professional, and natural.
10. Output only the email text.

Format:

Subject: Research Internship Inquiry - [Specific Research Area]

Dear Professor [Name],

[Personalized body]

Sincerely,
[Student Name]
"""

    return llm.generate_text(prompt)