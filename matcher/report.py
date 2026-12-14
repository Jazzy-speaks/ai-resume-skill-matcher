"""Plain-text report formatting for the command-line interface."""


def _skill_lines(title, skills):
    lines = [f"{title} ({len(skills)}):"]
    if skills:
        lines.append("  " + ", ".join(skills))
    else:
        lines.append("  (none)")
    return lines


def format_report(result):
    """Turn the dict from scorer.analyze() into a readable text report."""
    lines = [
        "=" * 60,
        "AI RESUME SKILL MATCHER - MATCH REPORT",
        "=" * 60,
        f"Overall match score : {result['overall_score']}%  ({result['rating']})",
        f"Skill coverage      : {result['skill_coverage']}% "
        f"({len(result['matched_skills'])} of {result['job_skill_count']} job skills found)",
        f"TF-IDF similarity   : {result['tfidf_similarity']}%",
        f"Skills in resume    : {result['resume_skill_count']}",
        "",
    ]
    lines += _skill_lines("Matched skills", result["matched_skills"])
    lines.append("")
    lines += _skill_lines("Missing skills (in job, not in resume)",
                            result["missing_skills"])
    lines.append("")
    lines += _skill_lines("Extra skills (in resume, not asked for)",
                            result["extra_skills"])
    lines.append("")
    lines += _skill_lines("Top job keywords missing from resume",
                            result["keywords_missing"])
    lines.append("")
    lines.append("Suggestions:")
    for suggestion in result["suggestions"]:
        lines.append(f"  - {suggestion}")
    lines.append("")
    lines.append(
        "Note: this score is a text-similarity heuristic for self-review, "
        "not a hiring decision."
    )
    return "\n".join(lines)
