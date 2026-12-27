# =====================================================
# CAREERPILOT AI - JOB MATCHING ENGINE
# Production-oriented matching engine
# =====================================================


# =====================================================
# 1. CONFIGURATION
# =====================================================

SCORING_WEIGHTS = {
    "skills": 0.40,
    "education": 0.20,
    "experience": 0.15,
    "role": 0.15,
    "category": 0.10,
}


TECHNICAL_CATEGORIES = {
    "AI_ML",
    "DATA_ANALYTICS",
    "SOFTWARE_DEVELOPMENT",
    "CYBERSECURITY",
    "DEVOPS_CLOUD",
    "IT_SUPPORT",
}


# =====================================================
# 2. HELPER FUNCTIONS
# =====================================================

def normalize_list(value):
    """
    Convert supported values into a list.
    Supports lists, tuples, sets and comma-separated strings.
    """

    if value is None:
        return []

    if isinstance(value, str):
        value = value.split(",")

    if not isinstance(value, (list, tuple, set)):
        return []

    return [
        str(item).strip()
        for item in value
        if item and str(item).strip()
    ]


def normalize_text(value):
    """
    Normalize text.
    """

    if not value:
        return ""

    return str(value).strip().lower()


# =====================================================
# 3. SKILL NORMALIZATION AND SYNONYM DETECTION
# =====================================================

SKILL_SYNONYMS = {

    # Machine Learning
    "ml": "machine learning",
    "machine-learning": "machine learning",
    "ml engineering": "machine learning",

    # Artificial Intelligence
    "ai": "artificial intelligence",
    "ai engineering": "artificial intelligence",

    # Programming languages
    "js": "javascript",
    "javascript programming": "javascript",

    "ts": "typescript",

    # Python
    "python programming": "python",
    "python development": "python",

    # React
    "react.js": "react",
    "reactjs": "react",

    # Node
    "node.js": "nodejs",

    # Django
    "django rest framework": "django",
    "django rest": "django",
    "drf": "django",

    # Database
    "postgres": "postgresql",
    "postgres database": "postgresql",

    # Machine Learning libraries
    "scikit-learn": "sklearn",
    "scikit learn": "sklearn",

    # NLP
    "nlp": "natural language processing",

    # Deep Learning
    "dl": "deep learning",

    # TensorFlow
    "tf": "tensorflow",

    # Kubernetes
    "k8s": "kubernetes",

    # AWS
    "aws cloud": "aws",

    # Excel
    "ms excel": "excel",
    "microsoft excel": "excel",
}


def normalize_skill(skill):
    """
    Convert skill variations into canonical skill names.

    Examples:
    ML -> machine learning
    JS -> javascript
    React.js -> react
    Postgres -> postgresql
    """

    skill = normalize_text(skill)

    return SKILL_SYNONYMS.get(skill, skill)


def normalize_skill_set(skills):
    """
    Normalize skills and remove duplicates.
    """

    return {
        normalize_skill(skill)
        for skill in normalize_list(skills)
        if normalize_skill(skill)
    }


# =====================================================
# 4. SKILL MATCHING
# =====================================================

def calculate_skill_match(student_skills, required_skills):
    """
    Calculate the percentage of required skills
    matched by the student.

    Both student and required skills are normalized
    before comparison.
    """

    student_skills = normalize_skill_set(student_skills)

    required_skills = normalize_skill_set(required_skills)

    if not required_skills:
        return 0

    matched = student_skills.intersection(required_skills)

    return round(
        (len(matched) / len(required_skills)) * 100,
        2
    )


def get_skill_analysis(student_skills, required_skills):
    """
    Identify matched and missing skills.
    """

    student_skills = normalize_skill_set(student_skills)

    required_skills = normalize_skill_set(required_skills)

    matched = student_skills.intersection(required_skills)

    missing = required_skills - student_skills

    percentage = (
        (len(matched) / len(required_skills)) * 100
        if required_skills else 0
    )

    return {
        "matched_skills": sorted(matched),

        "missing_skills": sorted(missing),

        "total_required_skills": len(required_skills),

        "total_matched_skills": len(matched),

        "skill_match_percentage": round(percentage, 2)
    }


# =====================================================
# 5. EDUCATION MATCHING
# =====================================================

def calculate_education_match(student_degree, eligible_degrees):
    """
    Compare student degree with job eligibility.
    """

    eligible_degrees = [
        degree.upper()
        for degree in normalize_list(eligible_degrees)
    ]

    if not eligible_degrees:
        return 100

    if not student_degree:
        return 0

    student_degree = normalize_text(student_degree).upper()

    if student_degree in eligible_degrees:
        return 100

    return 0


# =====================================================
# 6. EXPERIENCE MATCHING
# =====================================================

def calculate_experience_match(student_experience, job_experience):

    student_experience = normalize_text(
        student_experience
    ).upper()

    job_experience = normalize_text(
        job_experience
    ).upper()

    # Unknown job experience: neutral score
    if not job_experience or job_experience == "UNKNOWN":
        return 70

    if not student_experience:
        return 0

    # Exact match
    if student_experience == job_experience:
        return 100

    experience_rules = {

        "FRESHER": {
            "INTERN": 100,
            "ENTRY_LEVEL": 100,
            "EXPERIENCED": 0,
        },

        "INTERN": {
            "FRESHER": 80,
            "ENTRY_LEVEL": 100,
            "EXPERIENCED": 0,
        },

        "EXPERIENCED": {
            "FRESHER": 80,
            "INTERN": 80,
            "ENTRY_LEVEL": 80,
        },
    }

    return experience_rules.get(
        student_experience, {}
    ).get(job_experience, 0)


# =====================================================
# 7. ROLE MATCHING
# =====================================================

def calculate_role_match(student_roles, job_title):
    """
    Match preferred student roles with related job titles.
    Supports role aliases and equivalent job titles.
    """

    student_roles = normalize_list(student_roles)

    if not student_roles:
        return 100

    if not job_title:
        return 0

    job_title = normalize_text(job_title)

    # Related job title aliases
    role_aliases = {
        "software developer": [
            "software developer",
            "software engineer",
            "full stack developer",
            "full-stack developer",
            "fullstack developer",
            "frontend developer",
            "front end developer",
            "backend developer",
            "back end developer",
            "web developer",
        ],

        "ai/ml engineer": [
            "ai/ml engineer",
            "ai ml engineer",
            "ai engineer",
            "ml engineer",
            "machine learning engineer",
            "artificial intelligence engineer",
        ],

        "data analyst": [
            "data analyst",
            "business data analyst",
            "business analyst",
        ],

        "python developer": [
            "python developer",
            "python engineer",
        ],

        "software engineer": [
            "software engineer",
            "software developer",
            "full stack developer",
            "full-stack developer",
        ],
    }

    for role in student_roles:

        normalized_role = normalize_text(role)

        aliases = role_aliases.get(
            normalized_role,
            [normalized_role]
        )

        for alias in aliases:

            if alias in job_title:
                return 100

    return 0


# =====================================================
# 8. CATEGORY MATCHING
# =====================================================

def calculate_category_match(student_roles, job_category):
    """
    Match preferred roles with job categories.
    """

    student_roles = normalize_list(student_roles)

    job_category = normalize_text(job_category).upper()

    if not student_roles or not job_category:
        return 0

    role_category_mapping = {

        "ai/ml engineer": ["AI_ML"],

        "ai engineer": ["AI_ML"],

        "machine learning engineer": ["AI_ML"],

        "data analyst": ["DATA_ANALYTICS"],

        "business analyst": ["DATA_ANALYTICS"],

        "data scientist": [
            "DATA_ANALYTICS",
            "AI_ML"
        ],

        "python developer": ["SOFTWARE_DEVELOPMENT"],

        "software developer": ["SOFTWARE_DEVELOPMENT"],

        "java developer": ["SOFTWARE_DEVELOPMENT"],

        "backend developer": ["SOFTWARE_DEVELOPMENT"],

        "frontend developer": ["SOFTWARE_DEVELOPMENT"],

        "full stack developer": ["SOFTWARE_DEVELOPMENT"],

        "cybersecurity analyst": ["CYBERSECURITY"],

        "cloud engineer": ["DEVOPS_CLOUD"],

        "devops engineer": ["DEVOPS_CLOUD"],

        "technical support engineer": ["IT_SUPPORT"],
    }

    preferred_categories = set()

    for role in student_roles:

        normalized_role = normalize_text(role)

        categories = role_category_mapping.get(
            normalized_role, []
        )

        preferred_categories.update(categories)

    if job_category in preferred_categories:
        return 100

    return 0


# =====================================================
# 9. OVERALL MATCH SCORE
# =====================================================

def calculate_overall_match_score(
    skill_score,
    education_score,
    experience_score,
    role_score,
    category_score=100
):
    """
    Calculate weighted overall matching score.
    """

    overall_score = (

        skill_score * SCORING_WEIGHTS["skills"]

        + education_score * SCORING_WEIGHTS["education"]

        + experience_score * SCORING_WEIGHTS["experience"]

        + role_score * SCORING_WEIGHTS["role"]

        + category_score * SCORING_WEIGHTS["category"]

    )

    return round(overall_score, 2)


# =====================================================
# 10. MATCH LABEL
# =====================================================

def get_match_label(score):
    """
    Convert numerical score into match category.
    """

    if score >= 85:
        return "EXCELLENT_MATCH"

    elif score >= 70:
        return "STRONG_MATCH"

    elif score >= 50:
        return "MODERATE_MATCH"

    return "LOW_MATCH"


# =====================================================
# 11. MAIN JOB MATCHING ENGINE
# =====================================================

def calculate_job_match(profile, job):
    """
    Calculate complete job matching results
    between a student profile and a job.
    """

    # -------------------------------------------------
    # STUDENT INFORMATION
    # -------------------------------------------------

    student_skills = normalize_list(
        profile.technical_skills
    )

    student_roles = normalize_list(
        profile.preferred_roles
    )

    student_degree = profile.degree

    student_experience = profile.experience_level

    # -------------------------------------------------
    # JOB INFORMATION
    # -------------------------------------------------

    required_skills = normalize_list(
        job.required_skills
    )

    eligibility = job.eligibility or {}

    eligible_degrees = (
        eligibility.get("degrees", [])
        if isinstance(eligibility, dict)
        else []
    )

    job_category = normalize_text(
        job.category
    ).upper()

    # -------------------------------------------------
    # NON-TECHNICAL JOB FILTER
    # -------------------------------------------------

    if job_category == "NON_TECHNICAL":

        return {
            "overall_score": 0,

            "skill_score": 0,

            "education_score": 0,

            "experience_score": 0,

            "role_score": 0,

            "category_score": 0,

            "match_label": "NOT_RELEVANT",

            "is_relevant": False,

            "matched_skills": [],

            "missing_skills": required_skills,

            "total_required_skills": len(required_skills),

            "explanation": [
                "This job is classified as non-technical.",
                "It is excluded from technical job recommendations."
            ],
        }

    # -------------------------------------------------
    # CALCULATE INDIVIDUAL SCORES
    # -------------------------------------------------

    skill_score = calculate_skill_match(
        student_skills,
        required_skills
    )

    education_score = calculate_education_match(
        student_degree,
        eligible_degrees
    )

    experience_score = calculate_experience_match(
        student_experience,
        job.experience_level
    )

    role_score = calculate_role_match(
        student_roles,
        job.title
    )

    category_score = calculate_category_match(
        student_roles,
        job_category
    )

    # -------------------------------------------------
    # CALCULATE FINAL SCORE
    # -------------------------------------------------

    overall_score = calculate_overall_match_score(
        skill_score,
        education_score,
        experience_score,
        role_score,
        category_score
    )

    # -------------------------------------------------
    # SKILL GAP ANALYSIS
    # -------------------------------------------------

    skill_analysis = get_skill_analysis(
        student_skills,
        required_skills
    )



        # -------------------------------------------------
    # RELEVANCE CHECK
    # -------------------------------------------------

    is_relevant = (
        category_score > 0
        and experience_score > 0
        and (
            role_score > 0
            or skill_score >= 30
        )
    )

    # -------------------------------------------------
    # GENERATE EXPLANATION
    # -------------------------------------------------

    explanation = []

    if skill_score >= 70:

        explanation.append(
            "Good technical skill compatibility."
        )

    elif skill_score > 0:

        explanation.append(
            "Partial technical skill compatibility."
        )

    else:

        explanation.append(
            "No matching required skills identified."
        )

    if education_score == 100:

        explanation.append(
            "Education requirements are compatible."
        )

    else:

        explanation.append(
            "Education eligibility needs verification."
        )

    if experience_score == 100:

        explanation.append(
            "Experience level is compatible."
        )

    elif experience_score == 0:

        explanation.append(
            "Experience requirements may not be suitable."
        )

    if role_score == 100:

        explanation.append(
            "Job title matches preferred roles."
        )

    if category_score == 100:

        explanation.append(
            "Job category matches preferred career interests."
        )

    # -------------------------------------------------
    # FINAL RESPONSE
    # -------------------------------------------------

    return {

        "overall_score": overall_score,

        "skill_score": skill_score,

        "education_score": education_score,

        "experience_score": experience_score,

        "role_score": role_score,

        "category_score": category_score,

        "match_label": get_match_label(overall_score),

        "is_relevant": is_relevant,

        "matched_skills": skill_analysis["matched_skills"],

        "missing_skills": skill_analysis["missing_skills"],

        "total_required_skills": skill_analysis[
            "total_required_skills"
        ],

        "total_matched_skills": skill_analysis[
            "total_matched_skills"
        ],

        "skill_match_percentage": skill_analysis[
            "skill_match_percentage"
        ],

        "explanation": explanation,

    }