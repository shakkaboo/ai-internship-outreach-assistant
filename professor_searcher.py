import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


TRUSTED_ACADEMIC_DOMAINS = [
    "edu",
    "ac.in",
    "edu.sg",
    "ac.jp",
    "ac.uk",

    "nus.edu.sg",
    "ntu.edu.sg",

    "u-tokyo.ac.jp",
    "kyoto-u.ac.jp",
    "osaka-u.ac.jp",
    "tohoku.ac.jp",

    "iitm.ac.in",
    "iitb.ac.in",
    "iitd.ac.in",
    "iitk.ac.in",
    "iitkgp.ac.in",
    "iith.ac.in",
    "iisc.ac.in",

    "iiit.ac.in",
    "iiitd.ac.in",
    "iiitb.ac.in",
    "iiith.ac.in",

    "harvard.edu",
    "mit.edu",
    "stanford.edu",
    "cmu.edu"
]


DEFAULT_RESEARCH_AREAS = [
    "Artificial Intelligence",
    "Machine Learning",
    "Data Science",
    "Computer Vision",
    "Natural Language Processing",
    "Robotics",
    "Automation",
    "Deep Learning",
    "Software Engineering",
    "Human Computer Interaction",
    "Data Engineering",
    "AR VR"
]


def get_tavily_client():
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing in .env")

    return TavilyClient(api_key=api_key)


def is_trusted_academic_source(url):
    url = url.lower()
    return any(domain in url for domain in TRUSTED_ACADEMIC_DOMAINS)


def build_professor_queries(country="", university="", research_area=""):
    areas = [research_area] if research_area else DEFAULT_RESEARCH_AREAS

    queries = []

    for area in areas:
        base_queries = [
            f'"{area}" professor email official faculty profile',
            f'"{area}" lab professor "prospective students"',
            f'"{area}" research group professor email',
            f'"{area}" faculty "student opportunities"',
            f'"{area}" professor "research interests"',
            f'"{area}" lab "open positions" internship',
            f'"{area}" professor "funded internship"',
            f'"{area}" lab "stipend" "student"',
            f'"{area}" "prospective students" "funding"',
            f'"{area}" "research assistant" "stipend" professor'
        ]

        for query in base_queries:
            parts = [query]

            if university:
                parts.append(f'"{university}"')

            if country:
                parts.append(f'"{country}"')

            parts.append("official")

            queries.append(" ".join(parts))

    return queries


def search_professors(country="", university="", research_area="", max_results=30):
    client = get_tavily_client()
    queries = build_professor_queries(country, university, research_area)

    all_results = []
    seen_urls = set()

    for query in queries:
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=5,
            include_answer=False,
            include_raw_content=True
        )

        results = response.get("results", [])

        for result in results:
            url = result.get("url", "")

            if not url or url in seen_urls:
                continue

            if not is_trusted_academic_source(url):
                continue

            seen_urls.add(url)

            all_results.append({
                "title": result.get("title", ""),
                "url": url,
                "content": result.get("content", ""),
                "raw_content": result.get("raw_content", ""),
                "query_used": query,
                "trusted": True
            })

            if len(all_results) >= max_results:
                return all_results

    return all_results[:max_results]