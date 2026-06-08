import io
import json
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

from llm_provider import LLMProvider
from semantic_parser import extract_json_from_response


def fetch_url_content(url):
    """
    Fetches text from either an HTML page or a PDF URL.
    """

    headers = {
        "User-Agent": "Mozilla/5.0 InternshipOpportunityFinder/1.0"
    }

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    content_type = response.headers.get("content-type", "").lower()

    if "application/pdf" in content_type or url.lower().endswith(".pdf"):
        return extract_text_from_pdf_bytes(response.content)

    return extract_text_from_html(response.text)


def extract_text_from_pdf_bytes(pdf_bytes):
    pdf_file = io.BytesIO(pdf_bytes)
    reader = PdfReader(pdf_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text.strip()


def extract_text_from_html(html):
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    lines = []

    for line in text.split("\n"):
        clean = line.strip()
        if clean:
            lines.append(clean)

    return "\n".join(lines)


def extract_opportunity_details(source_url, source_text):
    """
    Uses Gen AI to extract verified opportunity details.
    """

    llm = LLMProvider()

    prompt = f"""
You are a strict internship opportunity extraction assistant.

Extract details ONLY from the provided official source text.
Do not guess.
Do not invent missing information.
If something is not present, keep it empty.

Source URL:
{source_url}

Source Text:
\"\"\"
{source_text[:12000]}
\"\"\"

Return only valid JSON in this structure:

{{
  "opportunity_title": "",
  "university_or_organization": "",
  "department_or_lab": "",
  "country": "",
  "location": "",
  "position_type": "",
  "research_areas": [],
  "required_skills": [],
  "eligibility": [],
  "duration": "",
  "deadline": "",
  "stipend": "",
  "funding_available": "",
  "contact_person": "",
  "contact_email": "",
  "application_link": "",
  "source_url": "{source_url}",
  "verification_status": "verified / partial / unverified",
  "confidence_score": 0,
  "evidence": [
    {{
      "claim": "",
      "supporting_text": ""
    }}
  ],
  "missing_fields": []
}}

Rules:
1. Use "verified" only if opportunity title, organization, position type, and application/contact info are present.
2. Use "partial" if only some important fields are present.
3. Use "unverified" if the source does not clearly describe an internship/research opportunity.
4. If stipend is not mentioned, set stipend as empty and funding_available as "unknown".
5. Evidence must contain short supporting text from the source.
6. Return only JSON. No markdown.
"""

    response = llm.generate_text(prompt)
    return extract_json_from_response(response)
