import json
import re

from llm_provider import LLMProvider
from resume_parser import parse_resume_to_profile


def extract_json_from_response(response_text):
    response_text = response_text.strip()

    response_text = response_text.replace("```json", "")
    response_text = response_text.replace("```", "")
    response_text = response_text.strip()

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", response_text, re.DOTALL)

    if match:
        json_text = match.group(0)
        return json.loads(json_text)

    raise ValueError("Could not extract valid JSON from AI response")


def convert_local_profile_to_semantic_json(local_profile):
    """
    Converts the rule-based parser output into the same JSON structure
    that our Gen AI parser returns.
    This keeps the app working even when API quota fails.
    """

    return {
        "basic_info": {
            "name": local_profile.get("name", ""),
            "email": local_profile.get("email", ""),
            "phone": local_profile.get("phone", ""),
            "location": "",
            "linkedin": local_profile.get("linkedin", ""),
            "github": local_profile.get("github", ""),
            "portfolio": ""
        },
        "education": [
            {
                "degree": local_profile.get("degree", ""),
                "institution": local_profile.get("college", ""),
                "location": "",
                "cgpa": local_profile.get("cgpa", ""),
                "start_year": "",
                "end_year": ""
            }
        ],
        "summary": local_profile.get("summary", ""),
        "skills": {
            "programming_languages": local_profile.get("skill_categories", {}).get("Programming Languages", []),
            "ai_ml": local_profile.get("skill_categories", {}).get("AI / Machine Learning", []),
            "data_science": local_profile.get("skill_categories", {}).get("Data Science / Analytics", []),
            "databases": local_profile.get("skill_categories", {}).get("Databases / Cloud", []),
            "cloud": [],
            "tools": local_profile.get("skill_categories", {}).get("Tools / Platforms", []),
            "core_concepts": local_profile.get("skill_categories", {}).get("Core Concepts", []),
            "soft_skills": [],
            "other": local_profile.get("skill_categories", {}).get("Other Skills", [])
        },
        "projects": [
            {
                "title": project.get("title", ""),
                "domain": project.get("domain", ""),
                "description": project.get("description", ""),
                "tech_stack": [],
                "keywords": project.get("keywords", []),
                "impact": "",
                "best_for_applications": [project.get("domain", "")]
            }
            for project in local_profile.get("structured_projects", [])
        ],
        "experience": [
            {
                "role": "",
                "organization": "",
                "location": "",
                "duration": "",
                "description": local_profile.get("internships", ""),
                "skills_used": [],
                "keywords": local_profile.get("experience_keywords", []),
                "domain": "",
                "best_for_applications": local_profile.get("experience_keywords", [])
            }
        ],
        "certifications": [
            {
                "name": cert.strip(),
                "issuer": "",
                "year": ""
            }
            for cert in local_profile.get("certifications", "").split("\n")
            if cert.strip()
        ],
        "achievements": [
            line.strip()
            for line in local_profile.get("achievements", "").split("\n")
            if line.strip()
        ],
        "languages": [
            line.strip()
            for line in re.split(r",|\n", local_profile.get("languages", ""))
            if line.strip()
        ],
        "interests": [],
        "retrieval_tags": {
            "nlp": [],
            "computer_vision": [],
            "data_engineering": [],
            "data_science": [],
            "ar_vr": [],
            "automation": [],
            "japan_related": [],
            "research_related": [],
            "software_development": []
        }
    }


def semantic_resume_parse(resume_text):
    llm = LLMProvider()

    prompt = f"""
You are an expert resume parser and career data extraction assistant.

Analyze the resume text semantically and extract a clean structured JSON profile.

Rules:
1. Return only valid JSON.
2. Do not include markdown.
3. Do not invent information.
4. If a value is missing, use an empty string or empty list.
5. Clean messy PDF text.
6. Convert paragraph-style content into structured retrievable data.
7. Extract projects individually.
8. Extract skills into useful categories.
9. Add domains and keywords for each project and experience.
10. Make the data useful for personalized internship resume generation.

Return this exact JSON structure:

{{
  "basic_info": {{
    "name": "",
    "email": "",
    "phone": "",
    "location": "",
    "linkedin": "",
    "github": "",
    "portfolio": ""
  }},
  "education": [
    {{
      "degree": "",
      "institution": "",
      "location": "",
      "cgpa": "",
      "start_year": "",
      "end_year": ""
    }}
  ],
  "summary": "",
  "skills": {{
    "programming_languages": [],
    "ai_ml": [],
    "data_science": [],
    "databases": [],
    "cloud": [],
    "tools": [],
    "core_concepts": [],
    "soft_skills": [],
    "other": []
  }},
  "projects": [
    {{
      "title": "",
      "domain": "",
      "description": "",
      "tech_stack": [],
      "keywords": [],
      "impact": "",
      "best_for_applications": []
    }}
  ],
  "experience": [
    {{
      "role": "",
      "organization": "",
      "location": "",
      "duration": "",
      "description": "",
      "skills_used": [],
      "keywords": [],
      "domain": "",
      "best_for_applications": []
    }}
  ],
  "certifications": [
    {{
      "name": "",
      "issuer": "",
      "year": ""
    }}
  ],
  "achievements": [],
  "languages": [],
  "interests": [],
  "retrieval_tags": {{
    "nlp": [],
    "computer_vision": [],
    "data_engineering": [],
    "data_science": [],
    "ar_vr": [],
    "automation": [],
    "japan_related": [],
    "research_related": [],
    "software_development": []
  }}
}}

Resume text:
\"\"\"
{resume_text}
\"\"\"
"""

    try:
        response_text = llm.generate_text(prompt)
        parsed_json = extract_json_from_response(response_text)
        parsed_json["extraction_method"] = "gen_ai"
        return parsed_json

    except Exception as e:
        local_profile = parse_resume_to_profile(resume_text)
        fallback_json = convert_local_profile_to_semantic_json(local_profile)
        fallback_json["extraction_method"] = "local_fallback"
        fallback_json["ai_error"] = str(e)
        return fallback_json
