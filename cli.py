"""
Command-line interface for the AI Resume Skill Matcher.

Examples (run from the project folder):
    python cli.py --resume samples/sample_resume.txt --job samples/sample_job_description.txt
    python cli.py --resume my_resume.pdf --job job.txt --json
    python cli.py --resume my_resume.txt --job job.txt --output report.txt
"""

import argparse
import json
import sys

from matcher import analyze, format_report, read_file
from matcher.parser import UnsupportedFileError


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare a resume against a job description "
                    "(skill extraction + TF-IDF cosine similarity)."
    )
    parser.add_argument("--resume", required=True,
                        help="Path to the resume file (.txt, .md or .pdf)")
    parser.add_argument("--job", required=True,
                        help="Path to the job description file (.txt, .md or .pdf)")
    parser.add_argument("--json", action="store_true",
                        help="Print the result as JSON instead of a text report")
    parser.add_argument("--output",
                        help="Also save the text report to this file path")
    args = parser.parse_args(argv)

    try:
        resume_text = read_file(args.resume)
        job_text = read_file(args.job)
    except (FileNotFoundError, UnsupportedFileError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not resume_text.strip() or not job_text.strip():
        print("Error: resume and job description must both contain text.",
              file=sys.stderr)
        return 1

    result = analyze(resume_text, job_text)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(format_report(result) + "\n")
        print(f"\nReport saved to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
