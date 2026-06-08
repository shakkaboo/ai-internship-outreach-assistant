import json
import sqlite3
import os

DB_PATH = "data/internship_app.db"


def get_connection():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_profile (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        college TEXT,
        degree TEXT,
        cgpa TEXT,
        skills TEXT,
        projects TEXT,
        internships TEXT,
        certifications TEXT,
        languages TEXT,
        github TEXT,
        linkedin TEXT,
        career_goal TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS professor_leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        professor_json TEXT,
        email_draft TEXT,
        source_url TEXT,
        raw_source_text TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS opportunities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opportunity_json TEXT,
        source_url TEXT,
        raw_source_text TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contact_registry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        name TEXT,
        organization TEXT,
        contact_type TEXT,
        source_url TEXT,
        first_contacted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_contacted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        contact_count INTEGER DEFAULT 1,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS eligibility_criteria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_type TEXT,
        source_name TEXT,
        source_url TEXT,
        criterion TEXT,
        category TEXT,
        importance TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS application_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contact_email TEXT,
        contact_name TEXT,
        organization TEXT,
        source_type TEXT,
        source_url TEXT,
        resume_text TEXT,
        email_text TEXT,
        status TEXT,
        followup_date TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analysed_sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_url TEXT UNIQUE,
        source_type TEXT,
        title TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS targets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        professor_name TEXT,
        university TEXT,
        country TEXT,
        department TEXT,
        research_area TEXT,
        lab_website TEXT,
        email TEXT,
        location TEXT,
        stipend_required TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS skill_enhancements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT,
        reason TEXT,
        suggested_action TEXT,
        source_type TEXT,
        source_name TEXT,
        source_url TEXT,
        status TEXT DEFAULT 'To Learn',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        target_id INTEGER,
        resume_text TEXT,
        email_text TEXT,
        status TEXT,
        followup_date TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(target_id) REFERENCES targets(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS structured_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        profile_json TEXT,
        raw_resume_text TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# OLD MANUAL STUDENT PROFILE
# -----------------------------

def insert_student_profile(data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO student_profile
    (
        name,
        college,
        degree,
        cgpa,
        skills,
        projects,
        internships,
        certifications,
        languages,
        github,
        linkedin,
        career_goal
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


def get_latest_student_profile():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM student_profile
    ORDER BY id DESC
    LIMIT 1
    """)

    profile = cursor.fetchone()

    conn.close()
    return profile


# -----------------------------
# STRUCTURED GEN AI PROFILE
# -----------------------------

def insert_structured_profile(profile_json, raw_resume_text):
    """
    Stores the Gen AI extracted structured resume profile as JSON.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO structured_profiles
    (
        profile_json,
        raw_resume_text
    )
    VALUES (?, ?)
    """, (
        json.dumps(profile_json, ensure_ascii=False),
        raw_resume_text
    ))

    conn.commit()
    conn.close()


def get_latest_structured_profile():
    """
    Gets the latest Gen AI structured profile.
    Converts JSON string back into Python dictionary.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, profile_json, raw_resume_text, created_at
    FROM structured_profiles
    ORDER BY id DESC
    LIMIT 1
    """)

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "profile_json": json.loads(result[1]),
            "raw_resume_text": result[2],
            "created_at": result[3]
        }

    return None


def get_all_structured_profiles():
    """
    Gets all saved structured profiles.
    Useful later if you want version history.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, profile_json, created_at
    FROM structured_profiles
    ORDER BY id DESC
    """)

    results = cursor.fetchall()
    conn.close()

    profiles = []

    for result in results:
        profiles.append({
            "id": result[0],
            "profile_json": json.loads(result[1]),
            "created_at": result[2]
        })

    return profiles


def delete_structured_profile(profile_id):
    """
    Deletes a structured profile by ID.
    Useful if AI extraction goes wrong.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM structured_profiles
    WHERE id = ?
    """, (profile_id,))

    conn.commit()
    conn.close()


# -----------------------------
# TARGETS
# -----------------------------

def insert_target(data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO targets
    (
        professor_name,
        university,
        country,
        department,
        research_area,
        lab_website,
        email,
        location,
        stipend_required,
        notes
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


def get_all_targets():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM targets
    ORDER BY id DESC
    """)

    targets = cursor.fetchall()

    conn.close()
    return targets


def get_target_by_id(target_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM targets
    WHERE id = ?
    """, (target_id,))

    target = cursor.fetchone()

    conn.close()
    return target


# -----------------------------
# APPLICATIONS
# -----------------------------

def insert_application(data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO applications
    (
        target_id,
        resume_text,
        email_text,
        status,
        followup_date
    )
    VALUES (?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


def get_all_applications():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT 
        applications.id,
        targets.professor_name,
        targets.university,
        targets.country,
        applications.status,
        applications.followup_date,
        applications.created_at
    FROM applications
    JOIN targets ON applications.target_id = targets.id
    ORDER BY applications.created_at DESC
    """)

    applications = cursor.fetchall()

    conn.close()
    return applications


def update_application_status(application_id, status, followup_date):
    """
    Updates application status and follow-up date.
    Useful for tracker page later.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE applications
    SET status = ?, followup_date = ?
    WHERE id = ?
    """, (status, followup_date, application_id))

    conn.commit()
    conn.close()


def get_application_by_id(application_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM applications
    WHERE id = ?
    """, (application_id,))

    application = cursor.fetchone()

    conn.close()
    return application


def insert_opportunity(opportunity_json, source_url, raw_source_text):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO opportunities
    (
        opportunity_json,
        source_url,
        raw_source_text
    )
    VALUES (?, ?, ?)
    """, (
        json.dumps(opportunity_json, ensure_ascii=False),
        source_url,
        raw_source_text
    ))

    conn.commit()
    conn.close()


def get_all_opportunities():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, opportunity_json, source_url, created_at
    FROM opportunities
    ORDER BY id DESC
    """)

    results = cursor.fetchall()
    conn.close()

    opportunities = []

    for result in results:
        opportunities.append({
            "id": result[0],
            "opportunity_json": json.loads(result[1]),
            "source_url": result[2],
            "created_at": result[3]
        })

    return opportunities

def insert_professor_lead(professor_json, email_draft, source_url, raw_source_text, status="Drafted"):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO professor_leads
    (
        professor_json,
        email_draft,
        source_url,
        raw_source_text,
        status
    )
    VALUES (?, ?, ?, ?, ?)
    """, (
        json.dumps(professor_json, ensure_ascii=False),
        email_draft,
        source_url,
        raw_source_text,
        status
    ))

    conn.commit()
    conn.close()


def get_all_professor_leads():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, professor_json, email_draft, source_url, status, created_at
    FROM professor_leads
    ORDER BY id DESC
    """)

    results = cursor.fetchall()
    conn.close()

    leads = []

    for result in results:
        leads.append({
            "id": result[0],
            "professor_json": json.loads(result[1]),
            "email_draft": result[2],
            "source_url": result[3],
            "status": result[4],
            "created_at": result[5]
        })

    return leads


def normalize_email(email):
    if not email:
        return ""
    return email.strip().lower()


def email_exists(email):
    email = normalize_email(email)

    if not email:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id
    FROM contact_registry
    WHERE email = ?
    """, (email,))

    result = cursor.fetchone()
    conn.close()

    return result is not None


def get_contact_by_email(email):
    email = normalize_email(email)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, email, name, organization, contact_type, source_url,
           first_contacted_at, last_contacted_at, contact_count, notes
    FROM contact_registry
    WHERE email = ?
    """, (email,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "email": result[1],
            "name": result[2],
            "organization": result[3],
            "contact_type": result[4],
            "source_url": result[5],
            "first_contacted_at": result[6],
            "last_contacted_at": result[7],
            "contact_count": result[8],
            "notes": result[9]
        }

    return None


def register_contact(email, name="", organization="", contact_type="", source_url="", notes=""):
    email = normalize_email(email)

    if not email:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, contact_count
    FROM contact_registry
    WHERE email = ?
    """, (email,))

    existing = cursor.fetchone()

    if existing:
        contact_id = existing[0]
        contact_count = existing[1] + 1

        cursor.execute("""
        UPDATE contact_registry
        SET last_contacted_at = CURRENT_TIMESTAMP,
            contact_count = ?,
            notes = ?
        WHERE id = ?
        """, (contact_count, notes, contact_id))

    else:
        cursor.execute("""
        INSERT INTO contact_registry
        (
            email,
            name,
            organization,
            contact_type,
            source_url,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            email,
            name,
            organization,
            contact_type,
            source_url,
            notes
        ))

    conn.commit()
    conn.close()

    return True


def save_application_record(
    contact_email,
    contact_name,
    organization,
    source_type,
    source_url,
    resume_text,
    email_text,
    status="Drafted",
    followup_date=""
):
    contact_email = normalize_email(contact_email)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO application_records
    (
        contact_email,
        contact_name,
        organization,
        source_type,
        source_url,
        resume_text,
        email_text,
        status,
        followup_date
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        contact_email,
        contact_name,
        organization,
        source_type,
        source_url,
        resume_text,
        email_text,
        status,
        followup_date
    ))

    conn.commit()
    conn.close()


def get_all_application_records():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, contact_email, contact_name, organization, source_type,
           status, followup_date, created_at, source_url
    FROM application_records
    ORDER BY created_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    records = []

    for result in results:
        records.append({
            "id": result[0],
            "contact_email": result[1],
            "contact_name": result[2],
            "organization": result[3],
            "source_type": result[4],
            "status": result[5],
            "followup_date": result[6],
            "created_at": result[7],
            "source_url": result[8]
        })

    return records


def get_all_registered_contacts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, email, name, organization, contact_type,
           source_url, first_contacted_at, last_contacted_at, contact_count
    FROM contact_registry
    ORDER BY last_contacted_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    contacts = []

    for result in results:
        contacts.append({
            "id": result[0],
            "email": result[1],
            "name": result[2],
            "organization": result[3],
            "contact_type": result[4],
            "source_url": result[5],
            "first_contacted_at": result[6],
            "last_contacted_at": result[7],
            "contact_count": result[8]
        })

    return contacts

def get_opportunity_by_id(opportunity_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, opportunity_json, source_url, raw_source_text, created_at
    FROM opportunities
    WHERE id = ?
    """, (opportunity_id,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "opportunity_json": json.loads(result[1]),
            "source_url": result[2],
            "raw_source_text": result[3],
            "created_at": result[4]
        }

    return None


def get_professor_lead_by_id(lead_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, professor_json, email_draft, source_url, raw_source_text, status, created_at
    FROM professor_leads
    WHERE id = ?
    """, (lead_id,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "professor_json": json.loads(result[1]),
            "email_draft": result[2],
            "source_url": result[3],
            "raw_source_text": result[4],
            "status": result[5],
            "created_at": result[6]
        }

    return None

def insert_skill_enhancement(topic, reason, suggested_action, source_type="", source_name="", source_url=""):
    if not topic:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO skill_enhancements
    (
        topic,
        reason,
        suggested_action,
        source_type,
        source_name,
        source_url
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        topic,
        reason,
        suggested_action,
        source_type,
        source_name,
        source_url
    ))

    conn.commit()
    conn.close()
    return True


def get_all_skill_enhancements():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, topic, reason, suggested_action, source_type, source_name, source_url, status, created_at
    FROM skill_enhancements
    ORDER BY created_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    skills = []

    for result in results:
        skills.append({
            "id": result[0],
            "topic": result[1],
            "reason": result[2],
            "suggested_action": result[3],
            "source_type": result[4],
            "source_name": result[5],
            "source_url": result[6],
            "status": result[7],
            "created_at": result[8]
        })

    return skills


def update_skill_status(skill_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE skill_enhancements
    SET status = ?
    WHERE id = ?
    """, (status, skill_id))

    conn.commit()
    conn.close()

def insert_eligibility_criterion(source_type, source_name, source_url, criterion, category="", importance="medium"):
    if not criterion:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO eligibility_criteria
    (
        source_type,
        source_name,
        source_url,
        criterion,
        category,
        importance
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        source_type,
        source_name,
        source_url,
        criterion,
        category,
        importance
    ))

    conn.commit()
    conn.close()
    return True


def get_all_eligibility_criteria():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, source_type, source_name, source_url, criterion, category, importance, created_at
    FROM eligibility_criteria
    ORDER BY created_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    criteria = []

    for result in results:
        criteria.append({
            "id": result[0],
            "source_type": result[1],
            "source_name": result[2],
            "source_url": result[3],
            "criterion": result[4],
            "category": result[5],
            "importance": result[6],
            "created_at": result[7]
        })

    return criteria


def get_common_skill_priorities():
    """
    Counts repeated skill enhancement topics.
    The most repeated skill/topic becomes higher priority.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT topic, COUNT(*) as frequency
    FROM skill_enhancements
    WHERE topic IS NOT NULL AND topic != ''
    GROUP BY LOWER(topic)
    ORDER BY frequency DESC
    """)

    results = cursor.fetchall()
    conn.close()

    priorities = []

    for result in results:
        priorities.append({
            "topic": result[0],
            "frequency": result[1],
            "priority": "high" if result[1] >= 3 else "medium" if result[1] == 2 else "low"
        })

    return priorities

def normalize_url(url):
    if not url:
        return ""

    url = url.strip()

    # Remove trailing slash to avoid duplicate variants
    while url.endswith("/"):
        url = url[:-1]

    return url


def source_already_analysed(source_url):
    source_url = normalize_url(source_url)

    if not source_url:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id
    FROM analysed_sources
    WHERE source_url = ?
    """, (source_url,))

    result = cursor.fetchone()
    conn.close()

    return result is not None


def mark_source_as_analysed(source_url, source_type="", title="", status="analysed"):
    source_url = normalize_url(source_url)

    if not source_url:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
        INSERT INTO analysed_sources
        (
            source_url,
            source_type,
            title,
            status
        )
        VALUES (?, ?, ?, ?)
        """, (
            source_url,
            source_type,
            title,
            status
        ))

        conn.commit()

    except Exception:
        # Already exists, ignore
        pass

    conn.close()
    return True


def get_all_analysed_sources():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, source_url, source_type, title, status, created_at
    FROM analysed_sources
    ORDER BY created_at DESC
    """)

    results = cursor.fetchall()
    conn.close()

    sources = []

    for result in results:
        sources.append({
            "id": result[0],
            "source_url": result[1],
            "source_type": result[2],
            "title": result[3],
            "status": result[4],
            "created_at": result[5]
        })

    return sources

def normalize_text(value):
    if not value:
        return ""
    return value.strip().lower()


def professor_lead_exists(professor_name="", university="", email="", source_url=""):
    """
    Prevents repeated professor leads.
    Checks by:
    1. email
    2. professor name + university
    3. source URL
    """

    professor_name = normalize_text(professor_name)
    university = normalize_text(university)
    email = normalize_email(email) if "normalize_email" in globals() else normalize_text(email)
    source_url = normalize_url(source_url) if "normalize_url" in globals() else normalize_text(source_url)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT professor_json, source_url
    FROM professor_leads
    """)

    results = cursor.fetchall()
    conn.close()

    for result in results:
        try:
            professor_json = json.loads(result[0])
            saved_url = normalize_url(result[1]) if "normalize_url" in globals() else normalize_text(result[1])

            saved_name = normalize_text(professor_json.get("professor_name", ""))
            saved_university = normalize_text(professor_json.get("university", ""))
            saved_email = normalize_email(professor_json.get("email", "")) if "normalize_email" in globals() else normalize_text(professor_json.get("email", ""))

            if email and saved_email and email == saved_email:
                return True

            if professor_name and university and saved_name and saved_university:
                if professor_name == saved_name and university == saved_university:
                    return True

            if source_url and saved_url and source_url == saved_url:
                return True

        except Exception:
            continue

    return False


def get_existing_professor_leads_identity():
    """
    Returns saved professor identity strings for debugging/display.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, professor_json, source_url
    FROM professor_leads
    ORDER BY id DESC
    """)

    results = cursor.fetchall()
    conn.close()

    leads = []

    for result in results:
        try:
            professor_json = json.loads(result[1])

            leads.append({
                "id": result[0],
                "professor_name": professor_json.get("professor_name", ""),
                "university": professor_json.get("university", ""),
                "email": professor_json.get("email", ""),
                "source_url": result[2]
            })

        except Exception:
            continue

    return leads