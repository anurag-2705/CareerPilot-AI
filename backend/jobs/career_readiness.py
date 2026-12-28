from .matching_engine import (
    normalize_skill_set,
    calculate_role_match
)

# =====================================================
# ROLE-SPECIFIC SKILL REQUIREMENTS
# =====================================================

ROLE_SKILLS = {

    "ai/ml engineer": {
        "python",
        "machine learning",
        "deep learning",
        "artificial intelligence",
        "llm",
        "natural language processing",
        "tensorflow",
        "pytorch",
        "langchain",
        "sql",
        "docker",
        "aws"
    },

    "data analyst": {
        "python",
        "sql",
        "excel",
        "power bi",
        "tableau",
        "statistics",
        "machine learning",
        "pandas",
        "numpy",
        "postgresql",
        "mysql"
    },

    "python developer": {
        "python",
        "django",
        "flask",
        "fastapi",
        "rest api",
        "sql",
        "postgresql",
        "mysql",
        "redis",
        "docker",
        "git",
        "aws"
    },

    "software developer": {
        "python",
        "java",
        "javascript",
        "react",
        "typescript",
        "nodejs",
        "c++",
        "git",
        "sql",
        "docker",
        "aws",
        "postgresql"
    }
}

# =====================================================
# CAREER RECOMMENDATION SCORING WEIGHTS
# =====================================================

CAREER_SCORING_WEIGHTS = {

    "skills": 0.40,

    "market_demand": 0.20,

    "job_compatibility": 0.20,

    "role_alignment": 0.20

}



# =====================================================
# CALCULATE ROLE READINESS
# =====================================================

def calculate_role_readiness(
    role,
    student_skills,
    skill_demand_analysis,
    job_matches
):

    role = role.strip().lower()

    required_skills = ROLE_SKILLS.get(role, set())

    student_skills = normalize_skill_set(
        student_skills
    )

    # -------------------------------------------------
    # HANDLE UNKNOWN ROLES
    # -------------------------------------------------

    if not required_skills:

        return {
            "role": role,
            "readiness_score": 0,
            "status": "UNKNOWN_ROLE",
            "reason": "No skill requirements defined for this role."
        }

    # -------------------------------------------------
    # SKILL COVERAGE
    # -------------------------------------------------

    matched_skills = (
        required_skills.intersection(student_skills)
    )

    missing_skills = (
        required_skills - student_skills
    )

    skill_coverage = (
        len(matched_skills) / len(required_skills)
    ) * 100

        # -------------------------------------------------
    # CAREER ROLE ALIGNMENT
    # -------------------------------------------------

    role_alignment_score = skill_coverage

    if role in ("ai/ml engineer", "data analyst"):
        core_skills = {
            "python",
            "machine learning",
            "sql"
        }

    elif role == "python developer":
        core_skills = {
            "python",
            "django",
            "flask",
            "fastapi",
            "rest api"
        }

    elif role == "software developer":
        core_skills = {
            "java",
            "python",
            "javascript",
            "react"
        }

    else:
        core_skills = set()

    if core_skills:

        matched_core_skills = (
            core_skills.intersection(student_skills)
        )

        role_alignment_score = (
            len(matched_core_skills) / len(core_skills)
        ) * 100

    # -------------------------------------------------
    # MARKET DEMAND SCORE
    # -------------------------------------------------

    demand_lookup = {
        item["skill"]: item
        for item in skill_demand_analysis
    }

    demand_scores = []

    for skill in required_skills:

        skill_data = demand_lookup.get(skill)

        if skill_data:

            demand_scores.append(
                skill_data["demand_percentage"]
            )

        else:

            demand_scores.append(0)

    market_demand_score = (
        sum(demand_scores) / len(demand_scores)
        if demand_scores else 0
    )

    # -------------------------------------------------
    # SKILL GAP SCORE
    # -------------------------------------------------

    skill_gap_score = (
        len(matched_skills) / len(required_skills)
    ) * 100

        # -------------------------------------------------
    # ROLE-SPECIFIC JOB MATCH SCORE
    # -------------------------------------------------

    role_matches = []

    for item in job_matches:

        job_data = item.get("job", {})
        match_data = item.get("match", {})

        job_title = job_data.get("title", "")

        # Check whether this job matches the current role.

        role_match = calculate_role_match(
            [role],
            job_title
        )

        if role_match > 0:

            overall_score = match_data.get(
                "overall_score", 0
            )

            role_matches.append(overall_score)

    job_match_score = (
        sum(role_matches) / len(role_matches)
        if role_matches else 0
    )

        # -------------------------------------------------
    # FINAL READINESS SCORE
    # -------------------------------------------------

    readiness_score = (

        skill_coverage
        * CAREER_SCORING_WEIGHTS["skills"]

        + market_demand_score
        * CAREER_SCORING_WEIGHTS["market_demand"]

        + job_match_score
        * CAREER_SCORING_WEIGHTS["job_compatibility"]

        + role_alignment_score
        * CAREER_SCORING_WEIGHTS["role_alignment"]

    )

    readiness_score = round(
        min(max(readiness_score, 0), 100),
        2
    )

    # -------------------------------------------------
    # READINESS STATUS
    # -------------------------------------------------

    if readiness_score >= 80:

        status = "JOB_READY"

    elif readiness_score >= 60:

        status = "NEARLY_READY"

    elif readiness_score >= 40:

        status = "DEVELOPING"

    else:

        status = "BEGINNER"


        # -------------------------------------------------
    # CAREER RECOMMENDATION EXPLANATION
    # -------------------------------------------------

    recommendation_reasons = []

    if skill_coverage >= 60:
        recommendation_reasons.append(
            "Your existing technical skills cover a strong portion of this career's requirements."
        )
    elif skill_coverage >= 30:
        recommendation_reasons.append(
            "You already have some relevant technical skills for this career."
        )
    else:
        recommendation_reasons.append(
            "You need to develop more technical skills for this career."
        )

    if role_alignment_score >= 60:
        recommendation_reasons.append(
            "Your core skills align well with this career path."
        )

    if market_demand_score >= 30:
        recommendation_reasons.append(
            "Skills associated with this career have good demand in the analyzed job dataset."
        )

    if job_match_score >= 50:
        recommendation_reasons.append(
            "Your profile has good compatibility with jobs matching this career."
        )

    if missing_skills:
        recommendation_reasons.append(
            f"You should focus on developing {len(missing_skills)} missing skills."
        )

    # -------------------------------------------------
    # RETURN RESULTS
    # -------------------------------------------------

    return {

        "role": role,

        "readiness_score": readiness_score,

        "status": status,

        "recommendation_reasons": recommendation_reasons,

        "skill_coverage": round(
            skill_coverage, 2
        ),

        "market_demand_score": round(
            market_demand_score, 2
        ),

        "role_alignment_score": round(
    role_alignment_score, 2
),
        "job_match_score": round(
            job_match_score, 2
        ),

        "matched_skills": sorted(
            matched_skills
        ),

        "missing_skills": sorted(
            missing_skills
        ),

        "total_required_skills": len(
            required_skills
        ),

        "total_matched_skills": len(
            matched_skills
        )

    }