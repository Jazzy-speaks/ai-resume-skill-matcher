"""
Skill extraction from free text.

Approach: normalise the text to lower case, then search for every known
skill (and its aliases) with a word-boundary style regular expression.
Longer phrases are checked first so "machine learning" is preferred over
any shorter overlapping term, and special names such as "c++", "c#" and
"node.js" are escaped correctly instead of being treated as regex syntax.
"""

import re

from .skills import SKILL_ALIASES, all_skills, category_of


def _pattern_for(term):
    """Build a regex that matches `term` as a standalone phrase."""
    escaped = re.escape(term.lower())
    # Allow flexible spacing / hyphens inside multi-word skills,
    # e.g. "problem solving", "problem-solving", "problem  solving".
    escaped = escaped.replace(r"\ ", r"[\s\-]+")
    # Lookarounds instead of \b, because \b behaves oddly next to
    # characters like '+' and '#' in "c++" / "c#".
    return re.compile(r"(?<![a-z0-9+#.])" + escaped + r"(?![a-z0-9+#])")


def extract_skills(text):
    """
    Return the set of canonical skills found in `text`.

    >>> sorted(extract_skills("I use Python, JS and machine learning."))
    ['javascript', 'machine learning', 'python']
    """
    if not text:
        return set()

    lowered = text.lower()
    found = set()

    # Canonical names first, longest first (phrases before single words).
    for skill in sorted(all_skills(), key=len, reverse=True):
        if _pattern_for(skill).search(lowered):
            found.add(skill)

    # Then aliases, mapped back to their canonical name.
    for alias, canonical in SKILL_ALIASES.items():
        if canonical in found:
            continue
        if _pattern_for(alias).search(lowered):
            found.add(canonical)

    return found


def group_by_category(skills):
    """Group a collection of skills into {category: [sorted skills]}."""
    grouped = {}
    for skill in sorted(skills):
        grouped.setdefault(category_of(skill), []).append(skill)
    return grouped
