"""Tests for skill extraction (matcher/extractor.py)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from matcher.extractor import extract_skills, group_by_category


def test_extracts_basic_skills():
    skills = extract_skills("I write Python and JavaScript with React.")
    assert {"python", "javascript", "react"} <= skills


def test_aliases_map_to_canonical_names():
    skills = extract_skills("Experience with JS, ML and sklearn.")
    assert "javascript" in skills
    assert "machine learning" in skills
    assert "scikit-learn" in skills


def test_multiword_and_hyphenated_skills():
    skills = extract_skills(
        "Natural language processing and problem-solving are my strengths."
    )
    assert "natural language processing" in skills
    assert "problem solving" in skills


def test_special_names_cpp_csharp_nodejs():
    skills = extract_skills("Built services in C++, C# and Node.js.")
    assert "c++" in skills
    assert "c#" in skills
    assert "node.js" in skills


def test_no_false_match_inside_other_words():
    # "pythonic" and "reaction" must not count as python / react.
    skills = extract_skills("A pythonic reaction happened yesterday.")
    assert "python" not in skills
    assert "react" not in skills


def test_case_insensitive_and_empty_input():
    assert "python" in extract_skills("PYTHON")
    assert extract_skills("") == set()
    assert extract_skills(None) == set()


def test_group_by_category():
    grouped = group_by_category({"python", "react"})
    assert grouped["Programming Languages"] == ["python"]
    assert grouped["Web Development"] == ["react"]
