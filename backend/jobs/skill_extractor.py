import re


# =====================================================
# TECHNICAL SKILL ALIASES
# =====================================================

SKILL_ALIASES = {
    "python": ["python", "python programming"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "typescript": ["typescript", "ts"],
    "c++": ["c++"],
    "c#": ["c#", "c sharp"],
    ".net": [".net", "dotnet"],
    "golang": ["golang", "go language"],
    "php": ["php"],
    "ruby": ["ruby"],
    "rust": ["rust"],
    "scala": ["scala"],

    "react": ["react", "react.js", "reactjs", "react js"],
    "next.js": ["next.js", "nextjs", "next js"],
    "angular": ["angular"],
    "vue.js": ["vue", "vue.js", "vuejs"],
    "node.js": ["node.js", "nodejs", "node js"],
    "express.js": ["express", "express.js"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "tailwind css": ["tailwind", "tailwind css"],
    "bootstrap": ["bootstrap"],

    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "spring boot": ["spring boot"],
    "laravel": ["laravel"],

    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "natural language processing": ["natural language processing", "nlp"],
    "computer vision": ["computer vision"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "opencv": ["opencv"],
    "langchain": ["langchain"],
    "llm": ["llm", "large language model"],
    "generative ai": ["generative ai", "genai"],

    "sql": ["sql"],
    "mysql": ["mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis"],
    "oracle": ["oracle database"],
    "sqlite": ["sqlite"],

    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "google cloud": ["google cloud", "gcp"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "terraform": ["terraform"],
    "jenkins": ["jenkins"],
    "git": ["git"],
    "github": ["github"],
    "linux": ["linux"],

    "android": ["android"],
    "ios": ["ios"],
    "react native": ["react native"],
    "flutter": ["flutter"],

    "blockchain": ["blockchain"],
    "solidity": ["solidity"],
    "cybersecurity": ["cybersecurity"],
    "penetration testing": ["penetration testing"],
    "network security": ["network security"],

    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "excel": ["microsoft excel", "ms excel", "excel"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "matplotlib": ["matplotlib"],
}


# =====================================================
# TEXT NORMALIZATION
# =====================================================

def normalize_skill_text(value):

    return re.sub(
        r"\s+",
        " ",
        str(value).lower().strip()
    )


# =====================================================
# TECHNICAL SKILL EXTRACTION
# =====================================================

def extract_technical_skills(tags=None, description=""):

    tags = tags or []

    if not isinstance(tags, list):
        tags = []

    text = normalize_skill_text(description)

    extracted = set()

    # Combine tags and description
    for tag in tags:

        tag = normalize_skill_text(tag)

        for canonical, aliases in SKILL_ALIASES.items():

            if tag == canonical or tag in aliases:
                extracted.add(canonical)

    # Extract skills from description
    for canonical, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = (
                r"(?<![a-z0-9+#.])"
                + re.escape(alias)
                + r"(?![a-z0-9+#.])"
            )

            if re.search(pattern, text):
                extracted.add(canonical)
                break

    return sorted(extracted)