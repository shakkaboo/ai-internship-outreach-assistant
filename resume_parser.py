import re
from pypdf import PdfReader


# -----------------------------
# BASIC FILE TEXT EXTRACTION
# -----------------------------

def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text


def extract_text_from_txt(uploaded_file):
    return uploaded_file.read().decode("utf-8", errors="ignore")


def extract_resume_text(uploaded_file):
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)

    if file_name.endswith(".txt"):
        return extract_text_from_txt(uploaded_file)

    return ""


# -----------------------------
# TEXT CLEANING
# -----------------------------

def clean_text(text):
    text = text.replace("\r", "\n")

    # Fix weird PDF bullet symbols
    text = text.replace("", "\n- ")
    text = text.replace("•", "\n- ")
    text = text.replace("●", "\n- ")
    text = text.replace("▪", "\n- ")
    text = text.replace("➢", "\n- ")
    text = text.replace("", "\n- ")
    text = text.replace("�", "- ")

    # Normalize spaces and newlines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def normalize_line(line):
    line = line.strip()
    line = re.sub(r"^[\-–—•●▪➢\s]+", "", line)
    return line.strip()


# -----------------------------
# CONTACT DETAILS
# -----------------------------

def find_email(text):
    match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    return match.group(0) if match else ""


def find_phone(text):
    match = re.search(r"(\+91[\s-]?)?[6-9]\d{9}", text)
    return match.group(0) if match else ""


def find_linkedin(text):
    match = re.search(
        r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9\-_/%]+",
        text,
        re.IGNORECASE
    )
    return match.group(0) if match else ""


def find_github(text):
    match = re.search(
        r"(https?://)?(www\.)?github\.com/[A-Za-z0-9\-_/%]+",
        text,
        re.IGNORECASE
    )
    return match.group(0) if match else ""


# -----------------------------
# SECTION EXTRACTION
# -----------------------------

SECTION_HEADINGS = [
    "summary",
    "professional summary",
    "career objective",
    "objective",
    "education",
    "academic background",
    "skills",
    "technical skills",
    "core skills",
    "projects",
    "academic projects",
    "personal projects",
    "internship",
    "internships",
    "experience",
    "work experience",
    "industrial exposure",
    "certifications",
    "certificates",
    "achievements",
    "languages",
    "interests",
    "leadership",
    "extracurricular"
]


def is_heading(line):
    clean = line.strip().lower().replace(":", "")

    if clean in SECTION_HEADINGS:
        return True

    # Handles headings like "TECHNICAL SKILLS"
    if clean.isupper() and len(clean.split()) <= 4:
        return True

    return False


def extract_section(text, possible_headings):
    lines = text.split("\n")
    start_index = None

    possible_headings = [h.lower() for h in possible_headings]

    for i, line in enumerate(lines):
        clean = line.strip().lower().replace(":", "")

        for heading in possible_headings:
            if clean == heading or clean.startswith(heading):
                start_index = i + 1
                break

        if start_index is not None:
            break

    if start_index is None:
        return ""

    section_lines = []

    for line in lines[start_index:]:
        clean = line.strip()

        if not clean:
            continue

        if is_heading(clean):
            break

        section_lines.append(normalize_line(clean))

    return "\n".join(section_lines).strip()


# -----------------------------
# BASIC PROFILE GUESSING
# -----------------------------

def guess_name(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines[:10]:
        lower = line.lower()

        if "@" in line:
            continue
        if "linkedin" in lower or "github" in lower:
            continue
        if "phone" in lower or "email" in lower:
            continue
        if re.search(r"\d", line):
            continue
        if len(line.split()) <= 5:
            return normalize_line(line)

    return ""


def guess_cgpa(text):
    match = re.search(r"CGPA[:\s]*([0-9]\.?[0-9]*\s*/\s*10)", text, re.IGNORECASE)
    if match:
        return match.group(1).replace(" ", "")

    match = re.search(r"([0-9]\.[0-9]{1,2})\s*/\s*10", text)
    if match:
        return match.group(0).replace(" ", "")

    return ""


def guess_degree(text):
    patterns = [
        r"B\.?\s?Tech[^,\n]*",
        r"Bachelor[^,\n]*",
        r"Artificial Intelligence\s*&?\s*Data Science[^,\n]*",
        r"Artificial Intelligence and Data Science[^,\n]*"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return normalize_line(match.group(0))

    return ""


def guess_college(text):
    lines = text.split("\n")

    for line in lines:
        lower = line.lower()
        if "college" in lower or "university" in lower or "institute" in lower:
            return normalize_line(line)

    return ""


# -----------------------------
# SMART SKILL CATEGORIZATION
# -----------------------------

def split_skills(skill_text):
    if not skill_text:
        return []

    skill_text = skill_text.replace("\n", ",")
    parts = re.split(r",|/|\|", skill_text)

    skills = []

    for part in parts:
        item = normalize_line(part)
        if item and len(item) > 1:
            skills.append(item)

    return skills


def categorize_skills(skill_text):
    skills = split_skills(skill_text)

    categories = {
        "Programming Languages": [],
        "AI / Machine Learning": [],
        "Data Science / Analytics": [],
        "Databases / Cloud": [],
        "Tools / Platforms": [],
        "Core Concepts": [],
        "Other Skills": []
    }

    keywords = {
        "Programming Languages": [
            "python", "java", "c", "c++", "r", "javascript"
        ],
        "AI / Machine Learning": [
            "machine learning", "deep learning", "bert", "transformer",
            "nlp", "computer vision", "object detection", "ai",
            "tensorflow", "scikit-learn", "sklearn"
        ],
        "Data Science / Analytics": [
            "pandas", "numpy", "matplotlib", "seaborn", "eda",
            "data preprocessing", "data analysis", "visualization"
        ],
        "Databases / Cloud": [
            "mysql", "postgresql", "sql", "aws", "cloud", "database"
        ],
        "Tools / Platforms": [
            "jupyter", "anaconda", "roboflow", "git", "github",
            "streamlit", "n8n", "unity", "blender"
        ],
        "Core Concepts": [
            "dsa", "os", "dbms", "data warehousing", "big data",
            "automation", "industrial automation"
        ]
    }

    for skill in skills:
        placed = False
        lower_skill = skill.lower()

        for category, words in keywords.items():
            for word in words:
                if word in lower_skill:
                    categories[category].append(skill)
                    placed = True
                    break

            if placed:
                break

        if not placed:
            categories["Other Skills"].append(skill)

    # Remove duplicates
    for category in categories:
        categories[category] = list(dict.fromkeys(categories[category]))

    return categories


def format_skill_categories(categories):
    output = []

    for category, skills in categories.items():
        if skills:
            output.append(f"{category}: {', '.join(skills)}")

    return "\n".join(output)


# -----------------------------
# PROJECT EXTRACTION
# -----------------------------

PROJECT_KEYWORDS = {
    "NLP / Deep Learning": [
        "bert", "nlp", "sentiment", "transformer", "tokenization",
        "text classification", "hugging face"
    ],
    "Data Science / Analytics": [
        "data analyst", "analytics", "eda", "visualization", "insights",
        "pandas", "matplotlib"
    ],
    "ETL / Data Engineering": [
        "etl", "api", "postgresql", "pipeline", "database", "streamlit"
    ],
    "Computer Vision": [
        "computer vision", "object detection", "image annotation",
        "basler", "camera", "roboflow"
    ],
    "AR / VR / Simulation": [
        "vr", "ar", "unity", "blender", "simulation", "gamified"
    ],
    "Automation / Industrial AI": [
        "automation", "plc", "industrial", "manufacturing", "quality inspection"
    ],
    "Finance / Crypto": [
        "crypto", "cryptocurrency", "transaction"
    ]
}


def detect_domain(text):
    lower = text.lower()

    scores = {}

    for domain, words in PROJECT_KEYWORDS.items():
        score = 0
        for word in words:
            if word in lower:
                score += 1

        if score > 0:
            scores[domain] = score

    if not scores:
        return "General"

    return max(scores, key=scores.get)


def extract_keywords(text):
    important_words = []

    all_keywords = []
    for words in PROJECT_KEYWORDS.values():
        all_keywords.extend(words)

    lower = text.lower()

    for word in all_keywords:
        if word in lower:
            important_words.append(word)

    return list(dict.fromkeys(important_words))


def split_projects(project_text):
    if not project_text:
        return []

    text = project_text.strip()

    # Split when project title patterns appear
    chunks = re.split(
        r"\n(?=\d+\.)|(?<=\.)\s+(?=[A-Z][A-Za-z0-9\s/&\-]+:)|(?<=\.)\s+(?=[A-Z][A-Za-z0-9\s/&\-]+ AI)|(?<=\.)\s+(?=[A-Z][A-Za-z0-9\s/&\-]+ Database)",
        text
    )

    projects = []

    for chunk in chunks:
        chunk = normalize_line(chunk)

        if len(chunk) < 20:
            continue

        title = ""
        description = chunk

        # Title detection using colon
        if ":" in chunk:
            parts = chunk.split(":", 1)
            title = normalize_line(parts[0])
            description = normalize_line(parts[1])
        else:
            # Use first few words as fallback title
            words = chunk.split()
            title = " ".join(words[:5])
            description = chunk

        domain = detect_domain(chunk)
        keywords = extract_keywords(chunk)

        projects.append({
            "title": title,
            "domain": domain,
            "description": description,
            "keywords": keywords
        })

    return projects


def format_projects(projects):
    output = []

    for i, project in enumerate(projects, start=1):
        output.append(f"{i}. {project['title']}")
        output.append(f"   Domain: {project['domain']}")
        output.append(f"   Description: {project['description']}")

        if project["keywords"]:
            output.append(f"   Keywords: {', '.join(project['keywords'])}")

        output.append("")

    return "\n".join(output).strip()


# -----------------------------
# EXPERIENCE EXTRACTION
# -----------------------------

def structure_experience(experience_text):
    if not experience_text:
        return ""

    domain = detect_domain(experience_text)
    keywords = extract_keywords(experience_text)

    lines = [
        "Experience Summary:",
        normalize_line(experience_text),
        "",
        f"Relevant Domain: {domain}"
    ]

    if keywords:
        lines.append(f"Keywords: {', '.join(keywords)}")

    return "\n".join(lines)


# -----------------------------
# FINAL RESUME PARSER
# -----------------------------

def parse_resume_to_profile(text):
    text = clean_text(text)

    raw_skills = extract_section(text, ["Technical Skills", "Skills", "Core Skills"])
    raw_projects = extract_section(text, ["Projects", "Academic Projects", "Personal Projects"])
    raw_experience = extract_section(text, ["Internship", "Internships", "Experience", "Work Experience", "Industrial Exposure"])

    skill_categories = categorize_skills(raw_skills)
    structured_projects = split_projects(raw_projects)
    structured_experience = structure_experience(raw_experience)

    profile = {
        "name": guess_name(text),
        "email": find_email(text),
        "phone": find_phone(text),
        "college": guess_college(text),
        "degree": guess_degree(text),
        "cgpa": guess_cgpa(text),

        "summary": extract_section(
            text,
            ["Professional Summary", "Summary", "Career Objective", "Objective"]
        ),

        "skills": format_skill_categories(skill_categories),
        "projects": format_projects(structured_projects),
        "internships": structured_experience,

        "certifications": extract_section(
            text,
            ["Certifications", "Certificates"]
        ),

        "achievements": extract_section(
            text,
            ["Achievements"]
        ),

        "languages": extract_section(
            text,
            ["Languages"]
        ),

        "github": find_github(text),
        "linkedin": find_linkedin(text),

        "raw_text": text,

        # These are useful later for AI matching
        "skill_categories": skill_categories,
        "structured_projects": structured_projects,
        "project_domains": list(dict.fromkeys([p["domain"] for p in structured_projects])),
        "experience_keywords": extract_keywords(raw_experience)
    }

    return profile