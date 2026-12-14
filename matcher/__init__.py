"""AI Resume Skill Matcher - core package."""

from .extractor import extract_skills, group_by_category
from .parser import UnsupportedFileError, extract_text_from_bytes, read_file
from .report import format_report
from .scorer import analyze, keyword_gap, tfidf_similarity

__all__ = [
    "analyze",
    "extract_skills",
    "extract_text_from_bytes",
    "format_report",
    "group_by_category",
    "keyword_gap",
    "read_file",
    "tfidf_similarity",
    "UnsupportedFileError",
]
