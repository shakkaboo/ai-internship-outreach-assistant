def opportunity_to_target(opportunity):
    """
    Converts saved opportunity JSON into common target format.
    """

    return {
        "target_type": "opportunity",
        "title": opportunity.get("opportunity_title", ""),
        "contact_name": opportunity.get("contact_person", ""),
        "contact_email": opportunity.get("contact_email", ""),
        "organization": opportunity.get("university_or_organization", ""),
        "department": opportunity.get("department_or_lab", ""),
        "country": opportunity.get("country", ""),
        "location": opportunity.get("location", ""),
        "research_areas": opportunity.get("research_areas", []),
        "position_type": opportunity.get("position_type", ""),
        "deadline": opportunity.get("deadline", ""),
        "stipend": opportunity.get("stipend", ""),
        "funding_available": opportunity.get("funding_available", ""),
        "application_link": opportunity.get("application_link", ""),
        "source_url": opportunity.get("source_url", ""),
        "raw_data": opportunity
    }


def professor_to_target(professor):
    """
    Converts professor lead JSON into common target format.
    """

    return {
        "target_type": "professor",
        "title": professor.get("title", ""),
        "contact_name": professor.get("professor_name", ""),
        "contact_email": professor.get("email", ""),
        "organization": professor.get("university", ""),
        "department": professor.get("department", ""),
        "country": professor.get("country", ""),
        "location": professor.get("country", ""),
        "research_areas": professor.get("research_areas", []),
        "position_type": "Research Internship Inquiry",
        "deadline": "",
        "stipend": "",
        "funding_available": "unknown",
        "application_link": "",
        "source_url": professor.get("profile_url", ""),
        "intern_need_status": professor.get("intern_need_status", ""),
        "fit_score": professor.get("fit_score", 0),
        "raw_data": professor
    }

