# =====================================================
# CAREERPILOT AI
# INTERVIEW PREPARATION ENGINE
# =====================================================

from .learning_roadmap import generate_learning_roadmap

ROLE_INTERVIEW_TOPICS = {

    "ai/ml engineer": {

        "technical": [
            "Python Programming",
            "Object-Oriented Programming",
            "Data Structures and Algorithms",
            "Machine Learning Fundamentals",
            "Supervised Learning",
            "Unsupervised Learning",
            "Regression Algorithms",
            "Classification Algorithms",
            "Decision Trees and Random Forest",
            "Model Evaluation Metrics",
            "Feature Engineering",
            "Deep Learning",
            "Neural Networks",
            "Natural Language Processing",
            "Large Language Models",
            "SQL and Databases",
        ],

        "coding": [
            "Python Problem Solving",
            "Array and String Problems",
            "Hash Maps and Sets",
            "Sorting and Searching",
            "Data Manipulation using Pandas",
            "NumPy Operations",
        ],

        "projects": [
            "Explain your Machine Learning project",
            "Explain your model architecture",
            "How did you preprocess your dataset?",
            "How did you handle missing values?",
            "How did you evaluate your model?",
            "How would you deploy an ML model?",
        ],

        "hr": [
            "Tell me about yourself",
            "Why do you want to become an AI/ML Engineer?",
            "Explain your strongest technical project",
            "What are your strengths and weaknesses?",
            "Where do you see yourself in five years?",
        ],
    },


    "data analyst": {

        "technical": [
            "SQL Fundamentals",
            "Advanced SQL Queries",
            "Joins and Subqueries",
            "Window Functions",
            "Python Programming",
            "Pandas and NumPy",
            "Statistics and Probability",
            "Data Cleaning",
            "Exploratory Data Analysis",
            "Data Visualization",
            "Power BI",
            "Tableau",
            "Excel",
            "Business Intelligence",
        ],

        "coding": [
            "SQL Query Writing",
            "Python Data Manipulation",
            "Pandas DataFrame Operations",
            "Data Cleaning Problems",
            "Statistical Problem Solving",
        ],

        "projects": [
            "Explain your data analytics project",
            "How do you clean raw datasets?",
            "How do you identify outliers?",
            "How do you handle missing data?",
            "How do you communicate insights to stakeholders?",
        ],

        "hr": [
            "Tell me about yourself",
            "Why do you want to become a Data Analyst?",
            "How do you approach a new dataset?",
            "How do you handle tight deadlines?",
            "Why should we hire you?",
        ],
    },


    "python developer": {

        "technical": [
            "Python Fundamentals",
            "Object-Oriented Programming",
            "Exception Handling",
            "File Handling",
            "Decorators and Generators",
            "Python Data Structures",
            "Django Framework",
            "Flask and FastAPI",
            "REST API Development",
            "Authentication and Authorization",
            "SQL and PostgreSQL",
            "Database Optimization",
            "Git and GitHub",
            "Docker Fundamentals",
        ],

        "coding": [
            "Python String Problems",
            "List and Dictionary Problems",
            "Array Manipulation",
            "Searching and Sorting",
            "Recursion",
            "Basic Dynamic Programming",
        ],

        "projects": [
            "Explain your Django project architecture",
            "How does Django ORM work?",
            "How do REST APIs work?",
            "How do you implement JWT authentication?",
            "How do you optimize database queries?",
        ],

        "hr": [
            "Tell me about yourself",
            "Why did you choose Python development?",
            "Describe your most challenging project",
            "How do you debug errors?",
            "What are your career goals?",
        ],
    },


    "software developer": {

        "technical": [
            "Programming Fundamentals",
            "Object-Oriented Programming",
            "Data Structures and Algorithms",
            "Arrays and Strings",
            "Linked Lists",
            "Stacks and Queues",
            "Trees and Graphs",
            "Searching and Sorting",
            "Time and Space Complexity",
            "Database Management Systems",
            "SQL",
            "Operating Systems",
            "Computer Networks",
            "Software Development Life Cycle",
            "Git and GitHub",
        ],

        "coding": [
            "Array Problems",
            "String Manipulation",
            "Hash Maps",
            "Two Pointer Technique",
            "Sliding Window",
            "Binary Search",
            "Recursion",
            "Tree Traversal",
        ],

        "projects": [
            "Explain your project architecture",
            "What challenges did you face?",
            "How did you design your database?",
            "How do you optimize application performance?",
            "How do you test your code?",
        ],

        "hr": [
            "Tell me about yourself",
            "Why do you want to become a Software Developer?",
            "Explain your strongest project",
            "How do you handle difficult problems?",
            "Why should we hire you?",
        ],
    },

}

# =====================================================
# ROLE-SPECIFIC INTERVIEW QUESTION BANK
# =====================================================

ROLE_INTERVIEW_QUESTIONS = {

    "ai/ml engineer": {

        "technical": [
            "What is Machine Learning?",
            "Explain supervised and unsupervised learning.",
            "What is the difference between classification and regression?",
            "Explain overfitting and underfitting.",
            "What is cross-validation?",
            "Explain precision, recall and F1-score.",
            "What is a confusion matrix?",
            "Explain Random Forest.",
            "What is feature engineering?",
            "What is gradient descent?",
            "What are neural networks?",
            "What is the difference between CNN and RNN?",
            "What are Large Language Models?",
            "What is NLP?",
            "How do you handle missing values in a dataset?",
        ],

        "coding": [
            "Write a Python program to reverse a string.",
            "Find duplicate elements in an array.",
            "Find the second-largest number in a list.",
            "Write a program to count word frequencies.",
            "Use Pandas to remove duplicate rows.",
            "Calculate the mean and median of a dataset using NumPy.",
        ],

        "projects": [
            "Explain your FloodWatch-AI project.",
            "Explain your CNN image classification project.",
            "How did you select your ML algorithm?",
            "How did you evaluate model performance?",
            "How would you deploy your machine learning model?",
        ],

        "hr": [
            "Tell me about yourself.",
            "Why are you interested in AI and Machine Learning?",
            "What is your strongest technical skill?",
            "Describe a technical challenge you solved.",
            "Why should we hire you?",
        ],

    },

}

# =====================================================
# ADDITIONAL ROLE-SPECIFIC INTERVIEW QUESTIONS
# =====================================================

ROLE_INTERVIEW_QUESTIONS.update({

    # ==========================================
    # DATA ANALYST
    # ==========================================

    "data analyst": {

        "technical": [
            "What is SQL?",
            "Explain different types of SQL joins.",
            "What is the difference between WHERE and HAVING?",
            "What are SQL window functions?",
            "What is normalization?",
            "What is the difference between primary and foreign keys?",
            "What is Exploratory Data Analysis?",
            "How do you handle missing values?",
            "What is the difference between mean, median and mode?",
            "What is correlation?",
            "What is data visualization?",
            "Explain Power BI and its applications.",
            "What is the difference between a measure and a calculated column in Power BI?",
        ],

        "coding": [
            "Write an SQL query to find the second-highest salary.",
            "Write an SQL query to find duplicate records.",
            "Write an SQL query using GROUP BY.",
            "Write a Python program to remove duplicates from a list.",
            "Use Pandas to find missing values.",
            "Calculate average sales using SQL.",
        ],

        "projects": [
            "Explain your data analysis project.",
            "How did you clean your dataset?",
            "How did you identify trends?",
            "How did you handle outliers?",
            "How would you present business insights?",
        ],

        "hr": [
            "Tell me about yourself.",
            "Why do you want to become a Data Analyst?",
            "Why is data important for businesses?",
            "How do you handle deadlines?",
            "Why should we hire you?",
        ],

    },


    # ==========================================
    # PYTHON DEVELOPER
    # ==========================================

    "python developer": {

        "technical": [
            "What are Python's key features?",
            "What is the difference between a list and a tuple?",
            "Explain Python dictionaries and sets.",
            "What is object-oriented programming?",
            "Explain inheritance and polymorphism.",
            "What are decorators in Python?",
            "What are generators?",
            "What is exception handling?",
            "What is Django?",
            "Explain Django's MVT architecture.",
            "What is Django ORM?",
            "What is REST API?",
            "What is JWT authentication?",
            "What is middleware in Django?",
            "How does database indexing work?",
        ],

        "coding": [
            "Reverse a string using Python.",
            "Find the frequency of elements in a list.",
            "Check whether a string is a palindrome.",
            "Find the factorial of a number.",
            "Find duplicate elements in a list.",
            "Write a Python function using recursion.",
        ],

        "projects": [
            "Explain your CareerPilot AI backend architecture.",
            "How does Django ORM work in your project?",
            "How did you implement authentication?",
            "How do you handle API errors?",
            "How did you optimize database queries?",
        ],

        "hr": [
            "Tell me about yourself.",
            "Why did you choose Python?",
            "What makes you interested in backend development?",
            "Describe a difficult bug you fixed.",
            "What are your career goals?",
        ],

    },


    # ==========================================
    # SOFTWARE DEVELOPER
    # ==========================================

    "software developer": {

        "technical": [
            "What is object-oriented programming?",
            "Explain the four pillars of OOP.",
            "What is the difference between an array and a linked list?",
            "What is a stack and a queue?",
            "Explain binary search.",
            "What is time complexity?",
            "Explain Big O notation.",
            "What is recursion?",
            "What is the difference between SQL and NoSQL?",
            "What is database normalization?",
            "What are operating systems?",
            "Explain process and thread.",
            "What is deadlock?",
            "Explain HTTP and HTTPS.",
            "What is the software development life cycle?",
        ],

        "coding": [
            "Find the largest element in an array.",
            "Reverse an array.",
            "Find the missing number in an array.",
            "Check whether a string is a palindrome.",
            "Implement binary search.",
            "Find two numbers whose sum equals a target.",
            "Find the maximum subarray sum.",
            "Implement stack operations.",
        ],

        "projects": [
            "Explain your project's architecture.",
            "What problem does your project solve?",
            "How did you design the database?",
            "How did you test your application?",
            "What challenges did you face during development?",
        ],

        "hr": [
            "Tell me about yourself.",
            "Why do you want to become a Software Developer?",
            "What are your strongest programming skills?",
            "How do you approach problem-solving?",
            "Why should we hire you?",
        ],

    },

})

# =====================================================
# INTERVIEW PREPARATION GENERATOR
# =====================================================

def generate_interview_preparation(role):

    """
    Generate a role-specific interview preparation plan.
    """

    role = role.strip().lower()

    # Validate career role
    if role not in ROLE_INTERVIEW_TOPICS:

        return {
            "success": False,
            "error": "Unsupported career role.",
            "supported_roles": list(ROLE_INTERVIEW_TOPICS.keys())
        }

    topics = ROLE_INTERVIEW_TOPICS[role]

    questions = ROLE_INTERVIEW_QUESTIONS.get(role, {})

    # Prepare interview categories
    preparation_plan = {

        "career_role": role,

        "interview_topics": {
            "technical": topics["technical"],
            "coding": topics["coding"],
            "projects": topics["projects"],
            "hr": topics["hr"],
        },

        "interview_questions": {
            "technical": questions.get("technical", []),
            "coding": questions.get("coding", []),
            "projects": questions.get("projects", []),
            "hr": questions.get("hr", []),
        },

        "statistics": {
            "total_topics": sum(
                len(items) for items in topics.values()
            ),

            "total_questions": sum(
                len(items) for items in questions.values()
            ),

            "technical_questions": len(
                questions.get("technical", [])
            ),

            "coding_questions": len(
                questions.get("coding", [])
            ),

            "project_questions": len(
                questions.get("projects", [])
            ),

            "hr_questions": len(
                questions.get("hr", [])
            ),
        },

    }

    return {
        "success": True,
        "preparation_plan": preparation_plan
    }

# =====================================================
# PERSONALIZED INTERVIEW SKILL ANALYSIS
# =====================================================

def analyze_interview_skill_gaps(role, student_skills):

    from .matching_engine import normalize_skill_set
    from .career_readiness import ROLE_SKILLS

    role = role.strip().lower()

    if role not in ROLE_SKILLS:

        return {
            "success": False,
            "error": "Unsupported career role."
        }

    # Normalize student skills
    student_skills = normalize_skill_set(student_skills)

    # Get skills required for the career
    required_skills = normalize_skill_set(
        ROLE_SKILLS[role]
    )

    # Identify matched and missing skills
    matched_skills = sorted(
        student_skills.intersection(required_skills)
    )

    missing_skills = sorted(
        required_skills - student_skills
    )

    total_required = len(required_skills)

    skill_coverage = (
        len(matched_skills) / total_required * 100
        if total_required else 0
    )

    return {

        "success": True,

        "career_role": role,

        "skill_analysis": {

            "total_required_skills": total_required,

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "matched_skill_count": len(matched_skills),

            "missing_skill_count": len(missing_skills),

            "skill_coverage": round(skill_coverage, 2),

        }

    }

# =====================================================
# PERSONALIZED INTERVIEW PREPARATION PLAN
# =====================================================

def generate_personalized_interview_plan(
    role,
    student_skills,
    skill_demand=None
):
    """
    Generate an intelligent, personalized interview
    preparation plan using skill demand analysis.
    """

    # Generate role-specific interview preparation
    interview_data = generate_interview_preparation(role)

    if not interview_data["success"]:
        return interview_data

    # Analyze student skill gaps
    skill_data = analyze_interview_skill_gaps(
        role,
        student_skills
    )

    if not skill_data["success"]:
        return skill_data

    skill_analysis = skill_data["skill_analysis"]

    # Create skill demand lookup
    demand_lookup = {
        item["skill"]: item
        for item in (skill_demand or [])
    }

    # Identify intelligent preparation priorities
    preparation_priorities = []

    for skill in skill_analysis["missing_skills"]:

        demand_data = demand_lookup.get(skill, {})

        priority = demand_data.get(
            "learning_priority",
            "MEDIUM"
        )

        if priority == "ALREADY_LEARNED":
            continue

        demand_percentage = demand_data.get(
            "demand_percentage",
            0
        )

        career_relevance = demand_data.get(
            "career_relevance",
            "HIGH"
        )

        preparation_priorities.append({

            "skill": skill,

            "priority": priority,

            "demand_percentage": demand_percentage,

            "career_relevance": career_relevance,

            "jobs_requiring_skill": demand_data.get(
                "jobs_requiring_skill",
                0
            ),

            "reason": (
                f"{priority} priority based on "
                f"job demand and career relevance."
            )

        })

    # Sort preparation priorities
    priority_order = {
        "HIGH": 1,
        "MEDIUM": 2,
        "LOW": 3
    }

    preparation_priorities.sort(
        key=lambda item: (
            priority_order.get(item["priority"], 2),
            -item["demand_percentage"]
        )
    )

        # Generate personalized interview learning roadmap
    interview_learning_roadmap = generate_learning_roadmap(
        preparation_priorities
    )


    # Combine all preparation information
    return {

        "success": True,

        "career_role": role.strip().lower(),

        "skill_analysis": skill_analysis,

        "interview_topics": interview_data["preparation_plan"]["interview_topics"],

        "interview_questions": interview_data["preparation_plan"]["interview_questions"],

        "interview_statistics": interview_data["preparation_plan"]["statistics"],

        "preparation_priorities": preparation_priorities,

        "interview_learning_roadmap": interview_learning_roadmap,

        "total_learning_days": interview_learning_roadmap[
            "total_estimated_days"
        ],

        "recommended_action": (
            "Focus on high-demand missing skills, "
            "follow the personalized learning roadmap, "
            "and practice role-specific interview questions."
        )
    }