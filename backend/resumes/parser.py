import re


def extract_contact_details(text):

    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
    emails = re.findall(email_pattern, text)

    phone_pattern = r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)'
    phones = re.findall(phone_pattern, text)

    return {
        "email": emails[0] if emails else None,
        "phone": phones[0] if phones else None
    }

def extract_education_details(text):

    education_keywords = [
        "B.Tech", "B.E", "B.Sc",
        "M.Tech", "M.Sc", "BCA",
        "MCA", "Bachelor", "Master"
    ]

    education = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        for keyword in education_keywords:

            if keyword.lower() in line.lower():
                education.append(line)
                break

    # Only extract explicitly stated graduation years
    graduation_pattern = (
        r'(?i)(?:expected graduation|expected to graduate|'
        r'graduation year|year of graduation|graduating in)'
        r'\s*[:\-]?\s*(20[2-3][0-9])'
    )

    graduation_years = re.findall(
        graduation_pattern,
        text
    )

    return {
        "education": list(dict.fromkeys(education)),
        "graduation_years": list(dict.fromkeys(graduation_years))
    }

def extract_technical_skills(text):

    skills_database = [
        # Programming languages
        "Python", "Java", "C", "C++", "JavaScript", "TypeScript",

        # Web development
        "HTML", "CSS", "React", "Node.js", "Express.js",
        "Django", "Flask", "FastAPI", "REST API",

        # Databases
        "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Redis",

        # AI and Machine Learning
        "Machine Learning", "Deep Learning", "Artificial Intelligence",
        "TensorFlow", "PyTorch", "Scikit-learn", "Pandas",
        "NumPy", "OpenCV", "NLP", "Generative AI", "LLM",

        # Data Analytics
        "Power BI", "Tableau", "Excel", "Matplotlib",

        # Developer Tools
        "Git", "GitHub", "Docker", "Linux", "Postman",
        "VS Code", "Jupyter Notebook", "Celery"
    ]

    found_skills = []

    text_lower = text.lower()

    for skill in skills_database:

        pattern = r'(?<![a-z0-9])' + re.escape(skill.lower()) + r'(?![a-z0-9])'

        if re.search(pattern, text_lower):
            found_skills.append(skill)

    return {
        "technical_skills": found_skills,
        "total_skills": len(found_skills)
    }

def parse_resume(text):

    # Extract contact details
    contact = extract_contact_details(text)

    # Extract education details
    education = extract_education_details(text)

    # Extract technical skills
    skills = extract_technical_skills(text)

    # Combine everything
    parsed_data = {
        "contact": {
            "email": contact["email"],
            "phone": contact["phone"]
        },

        "education": {
            "entries": education["education"],
            "graduation_years": education["graduation_years"]
        },

        "skills": {
            "technical_skills": skills["technical_skills"],
            "total_skills": skills["total_skills"]
        }
    }

    return parsed_data

def parse_resume(text):

    contact = extract_contact_details(text)

    education = extract_education_details(text)

    skills = extract_technical_skills(text)

    parsed_data = {
        "contact": {
            "email": contact["email"],
            "phone": contact["phone"]
        },

        "education": {
            "entries": education["education"],
            "graduation_years": education["graduation_years"]
        },

        "skills": {
            "technical_skills": skills["technical_skills"],
            "total_skills": skills["total_skills"]
        }
    }

    return parsed_data