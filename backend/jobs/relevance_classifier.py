import re


def contains_keyword(text, keywords):
    """
    Match keywords using word boundaries.
    """
    for keyword in keywords:
        pattern = r'(?<!\w)' + re.escape(keyword) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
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
        "legal engineer",
        "legal product specialist",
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
            "radar navigation engineer",
            "perception engineer",
            "slam engineer",
            "robotics engineer",
        ],

        "DATA_ANALYTICS": [
    "data analyst",
    "data scientist",
    "business analyst",
    "data analytics",
    "business intelligence",
    "bi analyst",
    "analytics engineer",
    "datenanalyst",
    "datenanalystin",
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
            "embedded software engineer",
            "embedded systems engineer",
            "embedded systems test engineer",
            "firmware engineer",
            "softwareentwickler",
            "softwareentwicklerin",
        ],

                "ENGINEERING": [
            "aerospace engineer",
            "flight test engineer",
            "mechanical engineer",
            "electrical engineer",
            "electronics engineer",
            "hardware engineer",
            "configuration engineer",
            "systems configuration manager",
            "aeronautical engineer",
            "automotive engineer",
            "manufacturing engineer",
            "industrial engineer",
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
            "cloud manager",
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
            "radar odometry",
            "radar-inertial state estimation",
            "simultaneous localization and mapping",
            "factor-graph",
            "probabilistic estimation",
            "3d mapping",
            "perception algorithms",
        ],

        "DATA_ANALYTICS": [
    "data analysis",
    "data visualization",
    "data enrichment",
    "data evaluation",
    "data preparation",
    "data processing",
    "process analysis",
    "process optimization",
    "power bi",
    "tableau",
    "business intelligence",
    "statistical analysis",
    "data reporting",
    "data modelling",
    "datenaufbereitung",
    "datenanreicherung",
    "datenauswertung",
    "datenanalyse",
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
            "embedded software",
            "firmware development",
            "automated test frameworks",
            "robotframework",
            "regression testing",
        ],

                "ENGINEERING": [
            "systems engineering",
            "hardware development",
            "configuration management",
            "configuration baselines",
            "product configuration management",
            "engineering change control",
            "flight testing",
            "flight test operations",
            "aerospace systems",
            "mechanical design",
            "electrical systems",
            "electronic hardware",
            "manufacturing processes",
            "technical engineering",
            "hardware integration",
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
            "hosting architecture",
            "cloud hosting",
            "disaster recovery",
            "patch management",
            "server infrastructure",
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

        if best_score >= 2:

            confidence = "MEDIUM"

            if best_score >= 4:
                confidence = "HIGH"

            return {
                "category": best_category,
                "confidence": confidence,
            }

    # =================================================
    # 4. UNKNOWN / OTHER
    # =================================================

    return {
        "category": "OTHER",
        "confidence": "LOW",
    }