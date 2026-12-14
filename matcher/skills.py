"""
Curated skill dictionary used by the extractor.

The dictionary is intentionally plain Python data (no database, no API key)
so a student can read it, extend it, and explain it in a viva / interview.
Keys are categories; values are the canonical skill names shown in reports.
"""

# Canonical skill names, grouped by category.
SKILL_CATEGORIES = {
    "Programming Languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "dart", "kotlin", "swift", "php", "ruby", "rust", "sql",
        "html", "css", "matlab",
        # Note: "go" and "r" are left out on purpose - as plain English
        # words they would cause false matches in almost every document.
    ],
    "Web Development": [
        "react", "angular", "vue", "next.js", "node.js", "express",
        "flask", "django", "fastapi", "rest api", "graphql", "tailwind css",
        "bootstrap", "jquery", "asp.net", "laravel", "spring boot",
        "responsive design", "webpack", "vite",
    ],
    "Mobile Development": [
        "flutter", "android studio", "react native", "android", "ios",
        "firebase",
    ],
    "AI / Machine Learning": [
        "machine learning", "deep learning", "natural language processing",
        "computer vision", "data science", "tensorflow", "pytorch",
        "scikit-learn", "keras", "opencv", "yolo", "nlp", "transformers",
        "large language models", "generative ai", "prompt engineering",
        "neural networks", "regression", "classification", "clustering",
        "feature engineering", "model evaluation", "tf-idf",
        "cosine similarity", "object detection", "image classification",
        "sentiment analysis", "chatbot", "rag",
    ],
    "Data & Databases": [
        "pandas", "numpy", "matplotlib", "seaborn", "data analysis",
        "data visualization", "power bi", "tableau", "excel",
        "mysql", "postgresql", "sqlite", "mongodb", "redis",
        "database design", "etl", "statistics",
    ],
    "Tools & Platforms": [
        "git", "github", "docker", "kubernetes", "linux", "aws", "azure",
        "google cloud", "vercel", "postman", "vs code", "jupyter",
        "ci/cd", "agile", "scrum", "unit testing", "pytest", "selenium",
        "figma",
    ],
    "Soft Skills": [
        "communication", "teamwork", "problem solving", "leadership",
        "time management", "presentation", "documentation",
        "critical thinking", "collaboration",
    ],
}

# Common spellings / abbreviations mapped to the canonical name above.
# Example: a resume that says "JS" and "ML" should still match a job
# description that asks for "JavaScript" and "Machine Learning".
SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "node": "node.js",
    "nodejs": "node.js",
    "nextjs": "next.js",
    "reactjs": "react",
    "vue.js": "vue",
    "vuejs": "vue",
    "ml": "machine learning",
    "dl": "deep learning",
    # Note: "cv" is left out on purpose - it usually means the resume
    # document itself, not computer vision.
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "tfidf": "tf-idf",
    "llm": "large language models",
    "llms": "large language models",
    "genai": "generative ai",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "restful api": "rest api",
    "restful apis": "rest api",
    "rest apis": "rest api",
    "gcp": "google cloud",
    "amazon web services": "aws",
    "microsoft azure": "azure",
    "visual studio code": "vs code",
    "powerbi": "power bi",
    "tailwind": "tailwind css",
    "problem-solving": "problem solving",
    "data visualisation": "data visualization",
    "object-oriented programming": "oop",
}

# A few skills that only ever appear through an alias / longer phrase.
EXTRA_SKILLS = ["oop"]


def all_skills():
    """Return a flat, sorted list of every canonical skill name."""
    skills = []
    for category_skills in SKILL_CATEGORIES.values():
        skills.extend(category_skills)
    skills.extend(EXTRA_SKILLS)
    return sorted(set(skills))


def category_of(skill):
    """Return the category a canonical skill belongs to (or 'Other')."""
    for category, category_skills in SKILL_CATEGORIES.items():
        if skill in category_skills:
            return category
    return "Other"
