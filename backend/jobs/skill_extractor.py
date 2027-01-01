
import re
from html.parser import HTMLParser


# =====================================================
# SKILL ALIASES
# =====================================================

SKILL_ALIASES = {
    # Programming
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

    # Web development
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
    "ruby on rails": ["ruby on rails", "rails"],
"stimulusjs": ["stimulusjs", "stimulus js"],
"hotwire": ["hotwire"],


    # AI / ML
    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence"],
    "natural language processing": ["natural language processing", "nlp"],
    "computer vision": ["computer vision"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "opencv": ["opencv"],
    "langchain": ["langchain"],
    "llm": ["llm", "large language model"],
    "generative ai": ["generative ai", "genai"],
    "hugging face": ["hugging face"],
"natural language processing": ["natural language processing", "nlp"],
    "keras": ["keras"],
    "tensorboard": ["tensorboard"],
    "aws sagemaker": ["aws sagemaker", "sagemaker"],
    "statistical analysis": ["statistical analysis"],
    "forecasting": ["forecasting"],
    "data engineering": ["data engineering"],
    "hyperparameter tuning": ["hyperparameter tuning"],
    "model evaluation": ["model evaluation"],
    "predictive analytics": ["predictive analytics"],

    # Databases
    "sql": ["sql"],
    "mysql": ["mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb"],
    "redis": ["redis"],
    "oracle": ["oracle database"],
    "sqlite": ["sqlite"],
    "elasticsearch": ["elasticsearch", "elastic search"],

    # Cloud / DevOps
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

    # Mobile
    "android": ["android"],
    "ios": ["ios"],
    "react native": ["react native"],
    "flutter": ["flutter"],

    # Cybersecurity
    "blockchain": ["blockchain"],
    "solidity": ["solidity"],
    "cybersecurity": ["cybersecurity"],
    "penetration testing": ["penetration testing"],
    "network security": ["network security"],

    # Data analytics
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "excel": ["microsoft excel", "ms excel", "excel"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "matplotlib": ["matplotlib"],

    # Engineering / Aviation
    "configuration management": ["configuration management"],
    "product lifecycle management": ["product lifecycle management", "plm"],
    "change control": ["change control"],
    "engineering change control": ["engineering change control"],
    "systems engineering": ["systems engineering"],
    "document management": ["document management"],
    "configuration auditing": ["configuration audit", "configuration auditing"],
    "baseline management": ["baseline management"],
    "teamcenter": ["teamcenter"],
    "windchill": ["windchill"],
    "3dexperience": ["3dexperience", "3d experience"],
    "sap": ["sap"],
    "iso 10007": ["iso 10007"],
    "sae eia-649c": ["sae eia-649c", "eia-649c"],
    "stanag 4427": ["stanag 4427"],
    "technical documentation": ["technical documentation"],
    "s1000d": ["s1000d"],
    "aerospace engineering": ["aerospace engineering"],
    "mechanical engineering": ["mechanical engineering"],
    "flight testing": ["flight testing", "flight test"],
    "data acquisition": ["data acquisition"],
    "flight test instrumentation": ["flight test instrumentation"],
    "ardupilot": ["ardupilot"],
    "px4": ["px4"],
    "uav": ["uav", "unmanned aerial vehicle"],
    "telemetry systems": ["telemetry systems"],
    "ground control stations": ["ground control stations", "ground control station"],
    "flight planning tools": ["flight planning tools"],
    "aviation regulations": ["aviation regulations"],
    "easa sora": ["easa sora"],
    "ros": ["ros"],
"ros 2": ["ros 2", "ros2"],
}


# =====================================================
# HTML TO TEXT
# =====================================================

class JobHTMLParser(HTMLParser):

    BLOCK_TAGS = {
        "p", "li", "div", "h1", "h2",
        "h3", "h4", "br", "tr"
    }

    def __init__(self):
        super().__init__()
        self.lines = []
        self.current = []

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCK_TAGS:
            self._finish_line()

    def handle_endtag(self, tag):
        if tag in self.BLOCK_TAGS:
            self._finish_line()

    def handle_data(self, data):

        for part in data.splitlines():

            cleaned = part.strip()

            if cleaned:
                self.current.append(cleaned)
                self._finish_line()

    def _finish_line(self):
        if self.current:
            line = " ".join(self.current)
            self.lines.append(line)
            self.current = []

    def get_lines(self):
        self._finish_line()
        return self.lines


def extract_text_lines(description):

    parser = JobHTMLParser()

    try:
        parser.feed(str(description or ""))
        return parser.get_lines()

    except Exception:
        return [
            line.strip()
            for line in str(description or "").splitlines()
            if line.strip()
        ]


# =====================================================
# SECTION DETECTION
# =====================================================

REQUIRED_HEADINGS = [
    "what you bring",
    "requirements",
    "other requirements",
    "qualifications",
    "your profile",
    "required skills",
    "required technical skills",
    "must have",
    "what we're looking for",
    "what we are looking for",
    "who we're looking for",
    "who we are looking for",
    "your skills",
]

PREFERRED_HEADINGS = [
    "nice to have",
    "nice-to-have",
    "nice-to-have technical skills",
    "nice to have technical skills",
    "preferred qualifications",
    "preferred skills",
    "preferred technical skills",
    "bonus points",
    "good to have",
    "ideally",
]


CONTEXTUAL_HEADINGS = [
    "responsibilities",
    "what you will do",
    "what you will do at",
    "what you will do in",
    "your mission",
    "the role",
    "about the role",
    "key responsibilities",
    "what you'll do",
    "your responsibilities",
]

EXCLUDED_HEADINGS = [
    "not your tech stack",
    "required soft skills",
    "soft skills",
    "why join us",
    "what you get",
    "benefits",
    "about the company",
    "about us",
    "about mitre media",
    "about mitre media's ai-driven platform",
    "how to apply",
    "application process",
    "how to apply for this position",
]

def detect_section(line):

    text = re.sub(r"[^a-z0-9 ]", " ", line.lower())
    text = re.sub(r"\s+", " ", text).strip()

    # Ignore alternative technology catalogues.
    for heading in EXCLUDED_HEADINGS:
        if heading in text:
            return "excluded"

    for heading in PREFERRED_HEADINGS:
        if heading in text:
            return "preferred"

    for heading in REQUIRED_HEADINGS:
        if heading in text:
            return "required"

    for heading in CONTEXTUAL_HEADINGS:
        if heading in text:
            return "contextual"

    return None


# =====================================================
# SKILL MATCHING
# =====================================================

def normalize_skill_text(value):

    return re.sub(
        r"\s+",
        " ",
        str(value).lower().strip()
    )



def find_skills(text):

    text = normalize_skill_text(text)

    matches = []

    for canonical, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = (
                r"(?<![a-z0-9+#.])"
                + re.escape(alias)
                + r"(?![a-z0-9+#])"
            )

            for match in re.finditer(pattern, text):

                matches.append({
                    "canonical": canonical,
                    "start": match.start(),
                    "end": match.end(),
                })

    extracted = set()

    for match in matches:

        start = match["start"]
        end = match["end"]

        # Check whether this match is contained
        # inside a longer recognized skill.
        contained = any(
            other["start"] <= start
            and other["end"] >= end
            and (
                other["end"] - other["start"]
                > end - start
            )
            for other in matches
        )

        if not contained:
            extracted.add(match["canonical"])

    return extracted

# =====================================================
# MAIN SECTION-AWARE EXTRACTOR
# =====================================================


def extract_job_skills(tags=None, description=""):

    if isinstance(tags, str):
        tags = [tags]

    if not isinstance(tags, list):
        tags = []

    required = set()
    preferred = set()
    contextual = set()

    # Source tags are treated as required skills.
    for tag in tags:
        required.update(find_skills(tag))

    lines = extract_text_lines(description)

    current_section = None
    recognized_sections = False

    for line in lines:

        detected = detect_section(line)

        # Only treat short, standalone headings as section headings.
        # Long paragraphs may contain heading phrases within their text.
        if detected and len(line.split()) <= 8:
            current_section = detected
            recognized_sections = True
            continue

        # Stop extracting after excluded sections.
        if current_section == "excluded":
            continue

        if current_section == "required":
            required.update(find_skills(line))

        elif current_section == "preferred":
            preferred.update(find_skills(line))

        elif current_section == "contextual":
            contextual.update(find_skills(line))

    # Fallback for descriptions without recognized headings.
    if not recognized_sections:
        required.update(find_skills(" ".join(lines)))

    # Remove duplicate classifications.
    preferred -= required
    contextual -= required
    contextual -= preferred

    return {
        "required_skills": sorted(required),
        "preferred_skills": sorted(preferred),
        "contextual_skills": sorted(contextual),
    }



# =====================================================
# BACKWARD-COMPATIBLE FUNCTION
# =====================================================

def extract_technical_skills(tags=None, description=""):

    result = extract_job_skills(
        tags=tags,
        description=description
    )

    return result["required_skills"]
