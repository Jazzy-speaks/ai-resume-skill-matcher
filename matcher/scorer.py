"""
Scoring: how well does a resume match a job description?

Two independent, explainable signals are combined:

1. Skill coverage  - of the skills the job asks for, how many appear in
   the resume?  (matched job skills / all job skills)
2. TF-IDF cosine similarity - how similar is the overall wording of the
   two documents? TF-IDF weights rare, meaningful words more heavily
   than common ones; cosine similarity compares the two word vectors.

Overall score = 60% skill coverage + 40% TF-IDF similarity.
Skills carry more weight because a job description is mainly a list of
required skills. If the job description contains no recognised skills,
the overall score falls back to the TF-IDF similarity alone.

This is a similarity heuristic for learning / self-review. It is NOT a
hiring decision and does not measure candidate quality.
"""

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Extra stop words for the keyword-gap report: job-posting boilerplate and
# sample-file labels that are never useful keywords for a candidate.
KEYWORD_STOP_WORDS = list(ENGLISH_STOP_WORDS) + [
    "sample", "fictional", "demo", "job", "role", "required", "plus",
    "experience", "looking", "hiring", "candidate", "work", "working",
    "description", "created", "posting", "real",
]

from .extractor import extract_skills, group_by_category

SKILL_WEIGHT = 0.6
TFIDF_WEIGHT = 0.4


def tfidf_similarity(resume_text, job_text):
    """Return TF-IDF cosine similarity between two texts, in [0, 1]."""
    if not resume_text.strip() or not job_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([resume_text, job_text])
    except ValueError:
        # Happens when both texts contain only stop words / punctuation.
        return 0.0
    score = cosine_similarity(matrix[0], matrix[1])[0][0]
    # Clamp tiny floating-point overshoot (e.g. 1.0000000002).
    return max(0.0, min(1.0, float(score)))


def keyword_gap(resume_text, job_text, top_n=20):
    """
    Find the job description's most important keywords (highest TF-IDF
    weight) and split them into those present / missing in the resume.
    This catches useful words that are not in the skill dictionary.
    """
    if not job_text.strip():
        return [], []
    # Unigrams only here: single keywords read much better in a gap
    # report than overlapping bigrams like "agile experience".
    vectorizer = TfidfVectorizer(stop_words=KEYWORD_STOP_WORDS)
    try:
        matrix = vectorizer.fit_transform([job_text, resume_text or " "])
    except ValueError:
        return [], []

    feature_names = vectorizer.get_feature_names_out()
    job_weights = matrix[0].toarray()[0]
    ranked = sorted(
        zip(feature_names, job_weights), key=lambda pair: pair[1], reverse=True
    )
    top_keywords = [term for term, weight in ranked[:top_n] if weight > 0]

    resume_lower = (resume_text or "").lower()
    present, missing = [], []
    for keyword in top_keywords:
        # Word-boundary check so "data" is not "found" inside "database"
        # unless the keyword itself is the longer phrase.
        pattern = r"(?<![a-z0-9])" + re.escape(keyword) + r"(?![a-z0-9])"
        if re.search(pattern, resume_lower):
            present.append(keyword)
        else:
            missing.append(keyword)
    return present, missing


def _rating(overall_percent):
    if overall_percent >= 75:
        return "Strong match"
    if overall_percent >= 55:
        return "Good match"
    if overall_percent >= 35:
        return "Fair match"
    return "Low match"


def _suggestions(missing_skills):
    """Simple, honest next-step suggestions based on the missing skills."""
    if not missing_skills:
        return [
            "No missing skills from the dictionary were found. "
            "Tailor your project bullet points to the job wording."
        ]
    shown = ", ".join(sorted(missing_skills)[:6])
    return [
        f"If you genuinely have experience with {shown}, add it to your "
        "skills section and show it in a project bullet point.",
        "For skills you do not have yet, build one small project that "
        "uses the most important missing skill, then add it honestly.",
        "Mirror the job description's exact wording where it truthfully "
        "describes your experience (helps both ATS filters and readers).",
    ]


def analyze(resume_text, job_text):
    """
    Run the full analysis and return a plain dict (easy to print as JSON,
    render in Flask, or assert on in tests). All scores are percentages.
    """
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_text)
    matched = resume_skills & job_skills
    missing = job_skills - resume_skills
    extra = resume_skills - job_skills

    similarity = tfidf_similarity(resume_text, job_text)
    coverage = (len(matched) / len(job_skills)) if job_skills else 0.0

    if job_skills:
        overall = SKILL_WEIGHT * coverage + TFIDF_WEIGHT * similarity
    else:
        overall = similarity

    present_keywords, missing_keywords = keyword_gap(resume_text, job_text)

    return {
        "overall_score": round(overall * 100, 1),
        "rating": _rating(overall * 100),
        "skill_coverage": round(coverage * 100, 1),
        "tfidf_similarity": round(similarity * 100, 1),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
        "matched_by_category": group_by_category(matched),
        "missing_by_category": group_by_category(missing),
        "job_skill_count": len(job_skills),
        "resume_skill_count": len(resume_skills),
        "keywords_present": present_keywords,
        "keywords_missing": missing_keywords,
        "suggestions": _suggestions(missing),
    }
