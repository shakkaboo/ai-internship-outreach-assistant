import json
from llm_provider import LLMProvider


def generate_personalized_resume(structured_profile, target_details, match_result):
    llm = LLMProvider()

    prompt = f"""
You are an expert resume writer for undergraduate research internships.

Create a personalized one-page resume in plain text.

Use only the student's real information.
Do not invent fake research papers, internships, awards, or skills.

Student structured profile:
{json.dumps(structured_profile, indent=2)}

Target details:
{json.dumps(target_details, indent=2)}

Semantic match result:
{json.dumps(match_result, indent=2)}

Resume rules:
1. Make it suitable for professor/research lab internship outreach.
2. Personalize the summary for the target research area.
3. Highlight only the most relevant skills.
4. Include only the most relevant projects.
5. Include relevant internship experience if useful.
6. Keep it ATS-friendly.
7. Use clear section headings.
8. Keep it concise.
9. Do not include stipend requirement in resume.
10. Output only the resume text, no explanation.

Resume format:

NAME
Email | LinkedIn | GitHub | Location

PROFESSIONAL SUMMARY

EDUCATION

TECHNICAL SKILLS

RELEVANT EXPERIENCE

PROJECTS

CERTIFICATIONS / ACHIEVEMENTS

LANGUAGES
"""

    return llm.generate_text(prompt)


def generate_personalized_email(structured_profile, target_details, match_result):
    llm = LLMProvider()

    prompt = f"""
You are an expert academic internship outreach email writer.

Write a concise personalized email to the professor/recruiter.

Use only the student's real information.
Do not invent anything.

Student structured profile:
{json.dumps(structured_profile, indent=2)}

Target details:
{json.dumps(target_details, indent=2)}

Semantic match result:
{json.dumps(match_result, indent=2)}

Email rules:
1. Keep it professional and short.
2. Mention the professor/university/company name.
3. Mention the target research area.
4. Mention 1 or 2 relevant student projects/experiences.
5. Ask for a possible internship/research opportunity.
6. If stipend_note_required is true, politely ask whether stipend, funding, or assistantship support is available.
7. Avoid sounding desperate.
8. Output only the email text.

Use this structure:

Subject: Research Internship Inquiry - [Relevant Area]

Dear Professor/Dr./Mr./Ms. [Name],

Body...

Sincerely,
Student name
"""

    return llm.generate_text(prompt)
