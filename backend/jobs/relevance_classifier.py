import re


def contains_keyword(text, keywords):
    """
    Check keywords using word boundaries where appropriate.
    """

    for keyword in keywords:
        pattern = r'(?<!\w)' + re.escape(keyword) + r'(?!\w)'

        if re.search(pattern, text):
            return True

    return False


def classify_job(title, description=""):

    title = title.lower().strip()
    description = description.lower()

    # =================================================
    # 1. NON-TECHNICAL JOBS
    # =================================================

    non_technical_keywords = [
        "customer service",
        "customer support",
        "sales representative",
        "copywriter",
        "freelance writer",
        "content writer",
        "office assistant",
        "patient care",
        "recruiter",
        "human resources",
        "accountant",
        "sales executive",
        "inside sales",
    ]

    if contains_keyword(title, non_technical_keywords):

        return {
            "category": "NON_TECHNICAL",
            "confidence": "HIGH",
        }

    # =================================================
    # 2. TITLE-BASED CLASSIFICATION
    # =================================================

    title_categories = {

        "AI_ML": [
            "machine learning",
            "artificial intelligence",
            "ai engineer",
            "ml engineer",
            "deep learning",
            "computer vision",
            "nlp engineer",
            "generative ai",
            "llm engineer",
            "research scientist",
        ],

        "DATA_ANALYTICS": [
            "data analyst",
            "data scientist",
            "business analyst",
            "data analytics",
            "business intelligence",
            "bi analyst",
            "analytics engineer",
        ],

        "SOFTWARE_DEVELOPMENT": [
            "software developer",
            "software engineer",
            "python developer",
            "java developer",
            "backend developer",
            "frontend developer",
            "full-stack developer",
            "full stack developer",
            "web developer",
            "react developer",
            "rails engineer",
            "ruby developer",
            "application developer",
            "mobile developer",
            "android developer",
            "ios developer",
            "technical lead",
            "tech lead",
        ],

        "CYBERSECURITY": [
            "cybersecurity",
            "security engineer",
            "penetration tester",
            "security analyst",
            "information security",
            "application security",
            "soc analyst",
        ],

        "DEVOPS_CLOUD": [
            "devops",
            "cloud engineer",
            "site reliability engineer",
            "platform engineer",
            "infrastructure engineer",
            "cloud architect",
            "sre engineer",
        ],

        "IT_SUPPORT": [
            "system administrator",
            "service desk",
            "technical support",
            "network engineer",
            "it support",
            "help desk",
            "desktop support",
        ],
    }

    for category, keywords in title_categories.items():

        if contains_keyword(title, keywords):

            return {
                "category": category,
                "confidence": "HIGH",
            }

    # Additional full-stack recognition

    if (
        contains_keyword(title, ["full-stack", "full stack"])
        and contains_keyword(title, ["engineer", "developer"])
    ):

        return {
            "category": "SOFTWARE_DEVELOPMENT",
            "confidence": "HIGH",
        }

    # =================================================
    # 3. DESCRIPTION-BASED CLASSIFICATION
    # =================================================

    description_categories = {

        "AI_ML": [
            "machine learning",
            "deep learning",
            "pytorch",
            "tensorflow",
            "scikit-learn",
            "neural networks",
            "natural language processing",
            "generative ai",
        ],

        "DATA_ANALYTICS": [
            "data analysis",
            "data visualization",
            "power bi",
            "tableau",
            "business intelligence",
            "statistical analysis",
            "data reporting",
            "data modelling",
        ],

        "SOFTWARE_DEVELOPMENT": [
            "software development",
            "application development",
            "django framework",
            "spring boot",
            "react framework",
            "rest api development",
            "backend development",
            "frontend development",
            "ruby on rails",
            "web application development",
        ],

        "CYBERSECURITY": [
            "penetration testing",
            "vulnerability assessment",
            "security auditing",
            "threat detection",
            "incident response",
        ],

        "DEVOPS_CLOUD": [
            "continuous integration",
            "continuous deployment",
            "kubernetes",
            "infrastructure as code",
            "cloud infrastructure",
            "container orchestration",
        ],

        "IT_SUPPORT": [
            "system administration",
            "network administration",
            "technical troubleshooting",
            "desktop support",
            "it infrastructure support",
        ],
    }

    category_scores = {}

    for category, keywords in description_categories.items():

        matches = [
            keyword
            for keyword in keywords
            if contains_keyword(description, [keyword])
        ]

        if matches:
            category_scores[category] = len(matches)

    if category_scores:

        best_category = max(
            category_scores,
            key=category_scores.get
        )

        best_score = category_scores[best_category]

        # Require at least two independent signals.
        # A single generic keyword is insufficient.

        if best_score >= 2:

            return {
                "category": best_category,
                "confidence": "LOW",
            }

    # =================================================
    # 4. UNKNOWN / OTHER
    # =================================================

    return {
        "category": "OTHER",
        "confidence": "LOW",
    }