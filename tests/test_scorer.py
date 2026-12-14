"""Tests for scoring (matcher/scorer.py)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from matcher.scorer import analyze, keyword_gap, tfidf_similarity

RESUME = (
    "Python developer with Flask, React, machine learning, "
    "scikit-learn, pandas and Git experience."
)
JOB = (
    "We need Python, Flask, machine learning, scikit-learn, "
    "PostgreSQL, Docker and pytest experience."
)


def test_identical_texts_have_high_similarity():
    assert tfidf_similarity(RESUME, RESUME) > 0.99


def test_unrelated_texts_have_low_similarity():
    score = tfidf_similarity(
        "cooking recipes for pasta and salads",
        "quantum physics equations and particles",
    )
    assert score < 0.2


def test_empty_text_similarity_is_zero():
    assert tfidf_similarity("", JOB) == 0.0
    assert tfidf_similarity(RESUME, "   ") == 0.0


def test_analyze_matched_and_missing_skills():
    result = analyze(RESUME, JOB)
    assert "python" in result["matched_skills"]
    assert "flask" in result["matched_skills"]
    assert "postgresql" in result["missing_skills"]
    assert "docker" in result["missing_skills"]
    assert "react" in result["extra_skills"]


def test_analyze_scores_are_percentages_in_range():
    result = analyze(RESUME, JOB)
    for key in ("overall_score", "skill_coverage", "tfidf_similarity"):
        assert 0 <= result[key] <= 100
    # 4 of 7 job skills matched -> coverage must be between 50 and 65%.
    assert 50 < result["skill_coverage"] < 65


def test_perfect_skill_match_gives_full_coverage():
    result = analyze("Python Flask React", "Python Flask React")
    assert result["skill_coverage"] == 100.0
    assert result["missing_skills"] == []


def test_no_job_skills_falls_back_without_crashing():
    result = analyze(RESUME, "We are hiring a friendly person for our office.")
    assert result["job_skill_count"] == 0
    assert 0 <= result["overall_score"] <= 100


def test_keyword_gap_splits_present_and_missing():
    present, missing = keyword_gap(RESUME, JOB)
    assert present or missing  # at least some keywords were ranked
    assert not (set(present) & set(missing))
