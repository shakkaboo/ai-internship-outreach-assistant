import re
from datetime import datetime


OPPORTUNITY_WORDS = [
    "internship",
    "research internship",
    "summer internship",
    "visiting student",
    "undergraduate research",
    "research assistant",
    "fellowship",
    "studentship",
    "apply",
    "application",
    "deadline",
    "stipend",
    "funded",
    "scholarship"
]


BAD_WORDS = [
    "job vacancy",
    "faculty position",
    "phd position",
    "postdoctoral",
    "postdoc",
    "professor position",
    "full-time",
    "assistant professor",
    "associate professor",
    "staff position"
]


GENERAL_DOMAIN_TERMS = [
    "artificial intelligence",
    "machine learning",
    "data science",
    "computer vision",
    "natural language processing",
    "deep learning",
    "robotics",
    "automation",
    "software engineering",
    "human computer interaction",
    "ar vr",
    "data engineering",
    "research internship",
    "undergraduate research"
]


MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12
}


def contains_opportunity_terms(text):
    lower = text.lower()
    return any(word in lower for word in OPPORTUNITY_WORDS)


def contains_bad_terms(text):
    lower = text.lower()
    return any(word in lower for word in BAD_WORDS)


def extract_possible_deadline(text):
    """
    Local rough deadline extractor.
    Handles dates like:
    - 15 March 2026
    - March 15, 2026
    - 2026-03-15
    - 15/03/2026
    """

    lower = text.lower()

    patterns = [
        r"(\d{1,2})\s+(january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|sept|october|oct|november|nov|december|dec)\s+(\d{4})",
        r"(january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|sept|october|oct|november|nov|december|dec)\s+(\d{1,2}),?\s+(\d{4})",
        r"(\d{4})-(\d{1,2})-(\d{1,2})",
        r"(\d{1,2})/(\d{1,2})/(\d{4})"
    ]

    for pattern in patterns:
        match = re.search(pattern, lower)

        if not match:
            continue

        try:
            groups = match.groups()

            # 15 March 2026
            if pattern.startswith("(\\d{1,2})\\s+"):
                day = int(groups[0])
                month = MONTHS[groups[1]]
                year = int(groups[2])
                return datetime(year, month, day)

            # March 15, 2026
            if pattern.startswith("(january"):
                month = MONTHS[groups[0]]
                day = int(groups[1])
                year = int(groups[2])
                return datetime(year, month, day)

            # 2026-03-15
            if pattern.startswith("(\\d{4})"):
                year = int(groups[0])
                month = int(groups[1])
                day = int(groups[2])
                return datetime(year, month, day)

            # 15/03/2026
            day = int(groups[0])
            month = int(groups[1])
            year = int(groups[2])
            return datetime(year, month, day)

        except Exception:
            continue

    return None


def is_deadline_not_passed_locally(text):
    deadline = extract_possible_deadline(text)

    if deadline is None:
        return True, "unknown"

    today = datetime.now()

    if deadline.date() >= today.date():
        return True, deadline.strftime("%Y-%m-%d")

    return False, deadline.strftime("%Y-%m-%d")


def local_relevance_score(result, domain=""):
    title = result.get("title", "")
    content = result.get("content", "")
    raw_content = result.get("raw_content", "")
    url = result.get("url", "")

    text = f"{title} {content} {raw_content} {url}".lower()
    score = 0

    if domain and domain.lower() in text:
        score += 20

    if not domain:
        for term in GENERAL_DOMAIN_TERMS:
            if term in text:
                score += 10

    for word in OPPORTUNITY_WORDS:
        if word in text:
            score += 8

    if ".pdf" in url.lower():
        score += 10

    if "deadline" in text:
        score += 10

    if "stipend" in text or "funded" in text or "scholarship" in text:
        score += 10

    if "undergraduate" in text or "bachelor" in text or "b.tech" in text:
        score += 10

    if contains_bad_terms(text):
        score -= 40

    return score


def prefilter_results(results, domain="", top_n=5):
    scored = []

    for result in results:
        text = f"{result.get('title', '')} {result.get('content', '')} {result.get('raw_content', '')} {result.get('url', '')}"

        if not contains_opportunity_terms(text):
            continue

        if contains_bad_terms(text):
            continue

        deadline_ok, deadline_guess = is_deadline_not_passed_locally(text)

        if not deadline_ok:
            continue

        score = local_relevance_score(result, domain)

        scored.append({
            **result,
            "local_score": score,
            "local_deadline_guess": deadline_guess
        })

    scored.sort(key=lambda x: x["local_score"], reverse=True)

    return scored[:top_n]
