import json
from llm_provider import LLMProvider
from semantic_parser import extract_json_from_response


def build_target_dict(target):
    """
    Converts target tuple from database into a clean dictionary.

    Target table order:
    0 id
    1 professor_name
    2 university
    3 country
    4 department
    5 research_area
    6 lab_website
    7 email
    8 location
    9 stipend_required
    10 notes
    """

    return {
        "id": target[0],
        "professor_name": target[1],
        "university": target[2],
        "country": target[3],
        "department": target[4],
        "research_area": target[5],
        "lab_website": target[6],
        "email": target[7],
        "location": target[8],
        "stipend_required": target[9],
        "notes": target[10]
    }


def find_relevant_profile_items(structured_profile, target):
    """
    Uses Gen AI to semantically match the student's structured resume profile
    with a specific professor/university/company target.
    """

    llm = LLMProvider()
    target_details = build_target_dict(target)

    prompt = f"""
You are an expert academic internship application assistant.

Your task:
Match the student's structured resume profile with the target professor/university/company.

You must select only the most relevant:
- Skills
- Projects
- Internship experience
- Certifications
- Achievements
- Keywords

Do not invent anything.

Student structured profile:
{json.dumps(structured_profile, indent=2)}

Target details:
{json.dumps(target_details, indent=2)}

Return only valid JSON in this exact format:

{{
  "match_score": 0,
  "target_domain": "",
  "why_this_target_matches": "",
  "relevant_skills": [],
  "relevant_projects": [
    {{
      "title": "",
      "domain": "",
      "why_relevant": "",
      "resume_bullet": ""
    }}
  ],
  "relevant_experience": [
    {{
      "role": "",
      "organization": "",
      "why_relevant": "",
      "resume_bullet": ""
    }}
  ],
  "relevant_certifications": [],
  "relevant_achievements": [],
  "keywords_to_use": [],
  "resume_summary_angle": "",
  "email_angle": "",
  "missing_strengths": [],
  "stipend_note_required": false
}}

Rules:
1. Match semantically, not just by exact keywords.
2. If the target is Computer Vision, Industrial AI, Robotics, Automation, or Manufacturing AI, prioritize Hyundai experience.
3. If the target is NLP, Deep Learning, Transformers, or AI research, prioritize BERT project.
4. If the target is Data Science, Analytics, or Automation, prioritize Automated Data Analyst.
5. If the target is Database, Fintech, or Analytics, prioritize Crypto Management System.
6. If country is outside India or location is outside Chennai, stipend_note_required should be true if stipend_required is Yes or Preferred.
7. Keep resume bullets concise and professional.
8. Do not mention weak areas negatively. Put them only in missing_strengths.
9. Return only valid JSON. No markdown. No explanation.
"""

    response = llm.generate_text(prompt)
    return extract_json_from_response(response)
