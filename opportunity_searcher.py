import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


TRUSTED_DOMAINS = [
    "nus.edu.sg",
    "ntu.edu.sg",
    "smu.edu.sg",

    "u-tokyo.ac.jp",
    "kyoto-u.ac.jp",
    "osaka-u.ac.jp",
    "tohoku.ac.jp",
    "nagoya-u.ac.jp",
    "tsukuba.ac.jp",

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
    "cmu.edu",

    "ox.ac.uk",
    "cam.ac.uk",

    "edu.sg",
    "ac.jp",
    "ac.in",
    "ac.uk",
    ".edu"
]


DEFAULT_DOMAINS = [
    "Artificial Intelligence",
    "Machine Learning",
    "Data Science",
    "Computer Vision",
    "Natural Language Processing",
    "Robotics",
    "Automation",
    "Software Engineering",
    "Human Computer Interaction",
    "AR VR",
    "Data Engineering",
    "Deep Learning",
    "AI Research",
    "Research Internship"
]


def get_tavily_client():
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing in .env")

    return TavilyClient(api_key=api_key)


def is_trusted_source(url):
    url = url.lower()
    return any(domain in url for domain in TRUSTED_DOMAINS)


def build_opportunity_queries(domain="", country="", university="", all_domains=False):
    queries = []

    domains_to_search = DEFAULT_DOMAINS if all_domains else [domain]

    base_templates = [
        '"{domain}" "research internship" "stipend" "deadline"',
        '"{domain}" "summer research internship" "stipend"',
        '"{domain}" "funded internship" "undergraduate"',
        '"{domain}" "fellowship" "undergraduate research"',
        '"{domain}" "internship" "scholarship" "deadline"',
        '"{domain}" "visiting student" "funding"',
        '"{domain}" "research assistant" "stipend"',
        '"{domain}" "undergraduate research" "apply"',
        '"{domain}" "summer internship" "application deadline"',
        '"{domain}" "internship" "PDF" "deadline"',
        '"{domain}" "student internship" "contact email"',
        '"{domain}" "lab internship" "apply"'
    ]

    for search_domain in domains_to_search:
        for template in base_templates:
            query = template.format(domain=search_domain)

            parts = [query]

            if university:
                parts.append(f'"{university}"')

            if country:
                parts.append(f'"{country}"')

            parts.append("official")

            queries.append(" ".join(parts))

    return queries


def search_verified_opportunities(
    domain="",
    country="",
    university="",
    max_results=30,
    all_domains=False
):
    client = get_tavily_client()

    queries = build_opportunity_queries(
        domain=domain,
        country=country,
        university=university,
        all_domains=all_domains
    )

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

            trusted = is_trusted_source(url)

            if trusted:
                seen_urls.add(url)

                all_results.append({
                    "title": result.get("title", ""),
                    "url": url,
                    "content": result.get("content", ""),
                    "raw_content": result.get("raw_content", ""),
                    "trusted": trusted,
                    "query_used": query
                })

            if len(all_results) >= max_results:
                return all_results

    return all_results[:max_results]