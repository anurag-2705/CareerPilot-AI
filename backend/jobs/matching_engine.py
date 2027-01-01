from .learning_roadmap import generate_learning_roadmap

# =====================================================
# 1. CONFIGURATION
# =====================================================

SCORING_WEIGHTS = {
    "skills": 0.30,
    "education": 0.10,
    "experience": 0.20,
    "role": 0.15,
    "category": 0.05,
    "location": 0.10,
    "salary": 0.10,
}


TECHNICAL_CATEGORIES = {
    "AI_ML",
    "DATA_ANALYTICS",
    "SOFTWARE_DEVELOPMENT",
    "ENGINEERING",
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
    "machine learning engineering": "machine learning",

    # Artificial Intelligence
    "ai": "artificial intelligence",
    "ai engineering": "artificial intelligence",

    # Programming languages
    "js": "javascript",
    "javascript programming": "javascript",
    "ts": "typescript",
    "c sharp": "c#",

    # Python
    "python programming": "python",
    "python development": "python",

    # React
    "react.js": "react",
    "reactjs": "react",

    # Node.js
    "node.js": "nodejs",
    "node js": "nodejs",

    "django rest framework": "django rest framework",
"django rest": "django rest framework",
"drf": "django rest framework",

    # Database
    "postgres": "postgresql",
    "postgres database": "postgresql",
    "postgre sql": "postgresql",

    # Machine Learning libraries
    "scikit-learn": "sklearn",
    "scikit learn": "sklearn",

    # NLP
    "nlp": "natural language processing",

    # Deep Learning
    "dl": "deep learning",

    # TensorFlow
    "tf": "tensorflow",

    # PyTorch
    "pytorch framework": "pytorch",

    # Kubernetes
    "k8s": "kubernetes",

    # AWS
    "aws cloud": "aws",
    "amazon web services": "aws",

    # Excel
    "ms excel": "excel",
    "microsoft excel": "excel",

    # Version control
    "github": "github",
    "git version control": "git",

    # HTML / CSS
    "html5": "html",
    "css3": "css",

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

def calculate_combined_skill_match(
    student_skills,
    required_skills,
    preferred_skills
):
    """
    Calculate skill compatibility.

    Required skills have priority.
    Preferred skills provide an additional signal.

    Contextual skills are excluded.
    """

    student_skills = normalize_skill_set(student_skills)

    required_skills = normalize_skill_set(required_skills)

    preferred_skills = normalize_skill_set(preferred_skills)

    # Case 1: Both lists are empty.
    if not required_skills and not preferred_skills:
        return 0

    # Case 2: Only preferred skills exist.
    if not required_skills:
        return calculate_skill_match(
            student_skills,
            preferred_skills
        )

    # Case 3: Only required skills exist.
    if not preferred_skills:
        return calculate_skill_match(
            student_skills,
            required_skills
        )

    # Case 4: Both required and preferred skills exist.
    required_score = calculate_skill_match(
        student_skills,
        required_skills
    )

    preferred_score = calculate_skill_match(
        student_skills,
        preferred_skills
    )

    return round(
        (required_score * 0.85)
        + (preferred_score * 0.15),
        2
    )

# =====================================================
# SKILL GAP PRIORITY CONFIGURATION
# =====================================================

SKILL_PRIORITY = {

    # High priority skills
    "python": "HIGH",
    "machine learning": "HIGH",
    "deep learning": "HIGH",
    "sql": "HIGH",
    "django": "HIGH",
    "java": "HIGH",
    "javascript": "HIGH",
    "react": "HIGH",

    # Medium priority skills
    "docker": "MEDIUM",
    "kubernetes": "MEDIUM",
    "aws": "MEDIUM",
    "postgresql": "MEDIUM",
    "tensorflow": "MEDIUM",
    "pytorch": "MEDIUM",

    # Low priority skills
    "git": "LOW",
    "github": "LOW",
    "excel": "LOW",
}


def get_skill_priority(skill):
    """
    Return the learning priority of a missing skill.
    """

    normalized_skill = normalize_skill(skill)

    return SKILL_PRIORITY.get(
        normalized_skill,
        "MEDIUM"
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
# ADVANCED SKILL GAP ANALYSIS
# =====================================================

def analyze_skill_gaps(student_skills, required_skills):
    """
    Analyze missing skills and calculate skill gaps.

    Returns:
    - Matched skills
    - Missing skills
    - Skill coverage
    - Skill gap percentage
    - Priority of missing skills
    """

    analysis = get_skill_analysis(
        student_skills,
        required_skills
    )

    matched_skills = analysis["matched_skills"]

    missing_skills = analysis["missing_skills"]

    total_required = analysis["total_required_skills"]

    skill_coverage = analysis["skill_match_percentage"]

    skill_gap_percentage = round(
        100 - skill_coverage,
        2
    )

    prioritized_missing_skills = []

    for skill in missing_skills:

        prioritized_missing_skills.append({
            "skill": skill,
            "priority": get_skill_priority(skill)
        })

    # Sort by learning priority

    priority_order = {
        "HIGH": 1,
        "MEDIUM": 2,
        "LOW": 3
    }

    prioritized_missing_skills.sort(
        key=lambda item: priority_order[
            item["priority"]
        ]
    )

    return {

        "total_required_skills": total_required,

        "total_matched_skills": len(matched_skills),

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "prioritized_missing_skills": prioritized_missing_skills,

        "skill_coverage": skill_coverage,

        "skill_match_percentage": skill_coverage,

        "skill_gap_percentage": skill_gap_percentage,

        "is_skill_gap_present": len(missing_skills) > 0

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

def is_senior_job(job_title):
    """
    Identify senior-level job titles.
    """

    title = normalize_text(job_title)

    senior_keywords = [
    "senior",
    "sr.",
    "sr ",
    "lead",
    "principal",
    "staff",
    "director",
    "head of",
    "senior manager",
    "engineering manager",
    "technical manager",
    "architect",
    "team lead",
    "technical lead",
]

    return any(
        keyword in title
        for keyword in senior_keywords
    )


# =====================================================
# 6. EXPERIENCE MATCHING
# =====================================================

def calculate_experience_match(
    student_experience,
    job_experience,
    job_title=""
):
    student_experience = normalize_text(
        student_experience
    ).upper()

    job_experience = normalize_text(
        job_experience
    ).upper()

    if not student_experience:
        return 0

    # Senior jobs are unsuitable for freshers and interns
    if (
        is_senior_job(job_title)
        and student_experience in ["FRESHER", "INTERN"]
    ):
        return 0

    # Unknown job experience: neutral score
    if not job_experience or job_experience == "UNKNOWN":
        return 70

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
    Supports equivalent and closely related job titles.
    """

    student_roles = normalize_list(student_roles)

    if not student_roles:
        return 100

    if not job_title:
        return 0

    job_title = normalize_text(job_title)

    role_aliases = {
        "software developer": [
            "software developer",
            "software engineer",
            "full stack developer",
            "full-stack developer",
            "fullstack developer",
            "full stack engineer",
            "full-stack engineer",
            "fullstack engineer",
            "frontend developer",
            "front end developer",
            "frontend engineer",
            "backend developer",
            "back end developer",
            "backend engineer",
            "web developer",
            "web application developer",
        ],

        "software engineer": [
            "software engineer",
            "software developer",
            "full stack developer",
            "full-stack developer",
            "full stack engineer",
            "full-stack engineer",
            "frontend developer",
            "backend developer",
            "web developer",
        ],

        "ai/ml engineer": [
            "ai/ml engineer",
            "ai ml engineer",
            "ai engineer",
            "ml engineer",
            "machine learning engineer",
            "artificial intelligence engineer",
            "computer vision engineer",
            "deep learning engineer",
            "nlp engineer",
            "natural language processing engineer",
        ],

        "data analyst": [
            "data analyst",
            "business data analyst",
            "data analytics analyst",
            "business intelligence analyst",
        ],

        "python developer": [
            "python developer",
            "python engineer",
            "python backend developer",
        ],

        "ai engineer": [
            "ai engineer",
            "ai/ml engineer",
            "machine learning engineer",
            "ml engineer",
            "artificial intelligence engineer",
            "computer vision engineer",
            "deep learning engineer",
            "nlp engineer",
        ],

        "ml engineer": [
            "ml engineer",
            "machine learning engineer",
            "ai/ml engineer",
            "ai engineer",
            "computer vision engineer",
            "deep learning engineer",
        ],

        "machine learning engineer": [
            "machine learning engineer",
            "ml engineer",
            "ai/ml engineer",
            "ai engineer",
            "computer vision engineer",
            "deep learning engineer",
        ],

        "python backend developer": [
            "python backend developer",
            "python developer",
            "python engineer",
            "backend developer",
        ],

        "business data analyst": [
            "business data analyst",
            "data analyst",
            "data analytics analyst",
            "business intelligence analyst",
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
    Match preferred student roles with job categories.
    Supports equivalent roles while keeping categories distinct.
    """

    student_roles = normalize_list(student_roles)
    job_category = normalize_text(job_category).upper()

    if not student_roles or not job_category:
        return 0

    role_category_mapping = {

        # AI / Machine Learning
        "ai/ml engineer": ["AI_ML"],
        "ai engineer": ["AI_ML"],
        "ml engineer": ["AI_ML"],
        "machine learning engineer": ["AI_ML"],
        "artificial intelligence engineer": ["AI_ML"],
        "computer vision engineer": ["AI_ML"],
        "deep learning engineer": ["AI_ML"],
        "nlp engineer": ["AI_ML"],
        "data scientist": ["AI_ML", "DATA_ANALYTICS"],

        # Data Analytics
        "data analyst": ["DATA_ANALYTICS"],
        "business analyst": ["DATA_ANALYTICS"],
        "business data analyst": ["DATA_ANALYTICS"],
        "data analytics analyst": ["DATA_ANALYTICS"],
        "business intelligence analyst": ["DATA_ANALYTICS"],

        # Software Development
        "software developer": ["SOFTWARE_DEVELOPMENT"],
        "software engineer": ["SOFTWARE_DEVELOPMENT"],
        "python developer": ["SOFTWARE_DEVELOPMENT"],
        "python backend developer": ["SOFTWARE_DEVELOPMENT"],
        "java developer": ["SOFTWARE_DEVELOPMENT"],
        "java software developer": ["SOFTWARE_DEVELOPMENT"],
        "backend developer": ["SOFTWARE_DEVELOPMENT"],
        "frontend developer": ["SOFTWARE_DEVELOPMENT"],
        "full stack developer": ["SOFTWARE_DEVELOPMENT"],
        "full-stack developer": ["SOFTWARE_DEVELOPMENT"],
        "web developer": ["SOFTWARE_DEVELOPMENT"],
        "react developer": ["SOFTWARE_DEVELOPMENT"],

        # Cybersecurity
        "cybersecurity analyst": ["CYBERSECURITY"],
        "security engineer": ["CYBERSECURITY"],

        # DevOps / Cloud
        "cloud engineer": ["DEVOPS_CLOUD"],
        "devops engineer": ["DEVOPS_CLOUD"],
        "site reliability engineer": ["DEVOPS_CLOUD"],

        # IT Support
        "technical support engineer": ["IT_SUPPORT"],
        "it support engineer": ["IT_SUPPORT"],
    }

    preferred_categories = set()

    for role in student_roles:
        normalized_role = normalize_text(role)

        categories = role_category_mapping.get(
            normalized_role, []
        )

        preferred_categories.update(categories)

    return 100 if job_category in preferred_categories else 0

def calculate_location_match(preferred_locations, job_location):
    if not preferred_locations:
        return 100

    if not job_location:
        return 70

    def normalize_location_name(location):
        normalized = location.strip().lower()

        aliases = {
            "bangalore": "bengaluru",
            "gurgaon": "gurugram",
            "bombay": "mumbai",
            "madras": "chennai",
            "calcutta": "kolkata",
        }

        for alias, canonical in aliases.items():
            normalized = normalized.replace(alias, canonical)

        return normalized

    job_location = normalize_location_name(job_location)

    preferred_locations = [
        normalize_location_name(location)
        for location in preferred_locations
        if location.strip()
    ]

    if not preferred_locations:
        return 100

    remote_keywords = [
        "remote",
        "work from home",
        "work remotely",
        "anywhere",
    ]

    if any(keyword in job_location for keyword in remote_keywords):
        return 100

    for location in preferred_locations:
        if location == "remote":
            continue

        if location in job_location or job_location in location:
            return 80 if location != job_location else 100

    return 0

def calculate_salary_match(profile, job):
    """
    Calculate salary compatibility between student expectations
    and job salary information.
    """

    expected_min = profile.expected_salary_min
    expected_max = profile.expected_salary_max

    job_min = job.salary_min
    job_max = job.salary_max

    # No salary preference specified
    if expected_min is None and expected_max is None:
        return 100

    # Job salary is undisclosed
    if job_min is None and job_max is None:
        return 70

    # Validate currency
    profile_currency = (
        profile.preferred_salary_currency or "INR"
    ).upper()

    job_currency = (
        job.salary_currency or "UNKNOWN"
    ).upper()

    if profile_currency != job_currency:
        return 70

    # Validate salary period
    profile_period = profile.preferred_salary_period
    job_period = job.salary_period

    if (
        not profile_period
        or not job_period
        or profile_period == "UNKNOWN"
        or job_period == "UNKNOWN"
        or profile_period != job_period
    ):
        return 70

    # Invalid candidate salary range
    if (
        expected_min is not None
        and expected_max is not None
        and expected_min > expected_max
    ):
        return 70

    # Invalid job salary range
    if (
        job_min is not None
        and job_max is not None
        and job_min > job_max
    ):
        return 70

    # Candidate specifies only minimum salary
    if expected_min is not None and expected_max is None:

        if job_max is not None and job_max < expected_min:
            return 30

        if job_min is not None and job_min >= expected_min:
            return 100

        return 70

    # Candidate specifies only maximum salary
    if expected_min is None and expected_max is not None:

        if job_min is not None and job_min > expected_max:
            return 90

        if job_max is not None and job_max <= expected_max:
            return 100

        return 70

    # Both salary ranges are available
    if job_min is None or job_max is None:
        return 70

    # Salary ranges overlap
    if job_max >= expected_min and job_min <= expected_max:
        return 100

    # Job salary is below expectations
    if job_max < expected_min:
        return 30

    # Job salary is above expectations
    if job_min > expected_max:
        return 90

    return 70

# =====================================================
# 9. OVERALL MATCH SCORE
# =====================================================

def calculate_overall_match_score(
    skill_score,
    education_score,
    experience_score,
    role_score,
    category_score=100,
    location_score=100,
    salary_score=100,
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
        + location_score * SCORING_WEIGHTS["location"]
        + salary_score * SCORING_WEIGHTS["salary"]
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

    preferred_skills = normalize_list(
    job.preferred_skills
    )

    contextual_skills = normalize_list(
        job.contextual_skills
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

            "location_score": 0,

            "salary_score": 0,

            "match_label": "NOT_RELEVANT",

            "is_relevant": False,

            "matched_skills": [],

            "missing_skills": required_skills,

            "preferred_skills": preferred_skills,

"contextual_skills": contextual_skills,

"matched_preferred_skills": [],

            "total_required_skills": len(required_skills),

            "explanation": [
                "This job is classified as non-technical.",
                "It is excluded from technical job recommendations."
            ],
        }

    # -------------------------------------------------
    # CALCULATE INDIVIDUAL SCORES
    # -------------------------------------------------

    skill_score = calculate_combined_skill_match(
    student_skills,
    required_skills,
    preferred_skills
)

    education_score = calculate_education_match(
        student_degree,
        eligible_degrees
    )

    experience_score = calculate_experience_match(
    student_experience,
    job.experience_level,
    job.title
)

    role_score = calculate_role_match(
        student_roles,
        job.title
    )

    category_score = calculate_category_match(
        student_roles,
        job_category
    )

    location_score = calculate_location_match(
    profile.preferred_locations,
    job.location
)
    salary_score = calculate_salary_match(
    profile,
    job
)

    # -------------------------------------------------
    # CALCULATE FINAL SCORE
    # -------------------------------------------------

    overall_score = calculate_overall_match_score(
    skill_score,
    education_score,
    experience_score,
    role_score,
    category_score,
    location_score,
    salary_score
)

    # -------------------------------------------------
    # SKILL GAP ANALYSIS
    # -------------------------------------------------

    skill_analysis = analyze_skill_gaps(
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
    # GENERATE DETAILED EXPLANATION
    # -------------------------------------------------

    explanation = []

    # 1. Skill compatibility
    if skill_score >= 70:
        explanation.append(
            "Strong technical skill compatibility."
        )

    elif skill_score >= 30:
        explanation.append(
            "Moderate technical skill compatibility."
        )

    elif skill_score > 0:
        explanation.append(
            "Limited technical skill compatibility."
        )

    else:
        explanation.append(
            "No matching required skills identified."
        )


    # 2. Matched skills
    if skill_analysis["matched_skills"]:
        explanation.append(
            "Matched skills: "
            + ", ".join(skill_analysis["matched_skills"])
        )


    # 3. Missing skills
    if skill_analysis["missing_skills"]:
        explanation.append(
            "Skills to improve: "
            + ", ".join(skill_analysis["missing_skills"])
        )


    # 4. Education compatibility
    if education_score == 100:
        explanation.append(
            "Education requirements are compatible."
        )
    else:
        explanation.append(
            "Education eligibility needs verification."
        )


    # 5. Experience compatibility
    if experience_score == 100:
        explanation.append(
            "Experience level is compatible."
        )

    elif experience_score == 70:
        explanation.append(
            "Job experience requirements are unknown; "
            "verify eligibility before applying."
        )

    elif experience_score > 0:
        explanation.append(
            "Experience level is partially compatible."
        )

    else:
        explanation.append(
            "Experience requirements are not suitable "
            "for the current profile."
        )


    # 6. Role compatibility
    if role_score == 100:
        explanation.append(
            "Job title matches preferred career roles."
        )
    else:
        explanation.append(
            "Job title does not directly match preferred roles."
        )


    # 7. Category compatibility
    if category_score == 100:
        explanation.append(
            "Job category matches preferred career interests."
        )
    else:
        explanation.append(
            "Job category does not match preferred career interests."
        )

    # 8. Location compatibility
    if location_score == 100:
        explanation.append(
            "Job location matches your preferred locations."
        )

    elif location_score == 80:
        explanation.append(
            "Job location partially matches your preferred locations."
        )

    elif location_score == 70:
        explanation.append(
            "Job location is not specified; verify before applying."
        )

    else:
        explanation.append(
            "Job location does not match your preferred locations."
        )

        # 9. Salary compatibility

    if (
        profile.expected_salary_min is None
        and profile.expected_salary_max is None
    ):
        explanation.append(
            "No salary preference specified; salary does not affect eligibility."
        )

    elif salary_score == 100:
        explanation.append(
            "Job salary matches your expected salary range."
        )

    elif salary_score == 90:
        explanation.append(
            "Job salary is higher than your expected salary range."
        )

    elif salary_score == 70:
        explanation.append(
            "Salary compatibility could not be fully determined. "
            "Verify salary details before applying."
        )

    elif salary_score == 30:
        explanation.append(
            "Job salary is below your expected salary range."
        )

    else:
        explanation.append(
            "Job salary does not match your expected salary preferences."
        )



    # 8. Final recommendation explanation
    if is_relevant:
        explanation.append(
            "This opportunity meets the current relevance criteria."
        )
    else:
        explanation.append(
            "This opportunity is not recommended because "
            "one or more important compatibility conditions failed."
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

        "location_score": location_score,

        "salary_score": salary_score,

        "match_label": get_match_label(overall_score),

        "is_relevant": is_relevant,

        "matched_skills": skill_analysis["matched_skills"],

        "missing_skills": skill_analysis["missing_skills"],

        "preferred_skills": preferred_skills,

"contextual_skills": contextual_skills,

"matched_preferred_skills": sorted(
    normalize_skill_set(student_skills).intersection(
        normalize_skill_set(preferred_skills)
    )
),

        "total_required_skills": skill_analysis[
            "total_required_skills"
        ],

        "total_matched_skills": skill_analysis[
            "total_matched_skills"
        ],

        "skill_match_percentage": skill_analysis[
            "skill_match_percentage"
        ],

        "prioritized_missing_skills": skill_analysis[
    "prioritized_missing_skills"
],

"skill_coverage": skill_analysis[
    "skill_coverage"
],

"skill_gap_percentage": skill_analysis[
    "skill_gap_percentage"
],

"is_skill_gap_present": skill_analysis[
    "is_skill_gap_present"
],

"learning_roadmap": generate_learning_roadmap(
    skill_analysis["prioritized_missing_skills"]
),

        "explanation": explanation,

    }

def calculate_recommendation_rank(item):
    """
    Rank suitable opportunities using:
    1. Overall match quality
    2. Experience suitability
    3. Role relevance
    4. Skill match
    5. Experience-level priority
    6. Job freshness
    """

    job = item["job"]
    match = item["match"]

    experience_level = (
        job.get("experience_level", "UNKNOWN").upper()
    )

    experience_priority = {
        "INTERN": 3,
        "ENTRY_LEVEL": 3,
        "UNKNOWN": 1,
        "EXPERIENCED": 0,
    }.get(experience_level, 0)

    freshness_priority = {
        "VERY_RECENT": 4,
        "RECENT": 3,
        "ACTIVE": 2,
        "STALE": 0,
        "UNKNOWN": 1,
    }.get(job.get("freshness_status", "UNKNOWN"), 1)

    return (
        match["overall_score"],
        match["experience_score"],
        match["role_score"],
        match["skill_score"],
        experience_priority,
        freshness_priority,
    )