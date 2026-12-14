# AI Resume Skill Matcher

An NLP tool that compares a resume against a job description and explains
the match: an overall score, matched and missing skills grouped by
category, and a keyword gap report. It runs completely locally — **no API
key and no external service required**.

Built by M. Talha Tariq (BSCS, Minhaj University Lahore) as an AI/ML +
full-stack portfolio project.

## Overview

Job seekers often do not know why their resume does not match a job
posting. This tool makes the comparison transparent:

1. It **extracts skills** from both documents using a curated skill
   dictionary (100+ skills across 7 categories, with aliases such as
   `JS` → JavaScript and `ML` → Machine Learning).
2. It measures **TF-IDF cosine similarity** between the two documents
   with scikit-learn, so the overall wording is compared, not just the
   skill list.
3. It combines both signals into one explainable score and lists exactly
   which skills and keywords are missing, with honest next-step
   suggestions.

> **Honest note:** the score is a text-similarity heuristic for
> self-review and learning. It is not a hiring decision, it does not
> measure candidate quality, and no accuracy claims are made for it.
> The files in `samples/` are fictional sample data, clearly labelled
> as such, created only to demo the project.

## Features

- **Resume parsing** — paste text, or upload `.txt` / `.md` / `.pdf`
  (PDF text extraction via `pypdf`; plain-text input always works).
- **Skill extraction** — curated dictionary with categories (Programming
  Languages, Web Development, AI / Machine Learning, Data & Databases,
  Tools & Platforms, Mobile Development, Soft Skills) and alias handling.
  Special names like `C++`, `C#` and `Node.js` are matched correctly,
  and false matches inside other words (e.g. "pythonic", "reaction")
  are avoided.
- **Explainable scoring** — overall score = 60% skill coverage +
  40% TF-IDF cosine similarity, with both parts shown separately.
- **Keyword gap report** — the job description's highest TF-IDF keywords,
  split into present vs. missing in the resume, catching useful terms
  that are not in the skill dictionary.
- **Two interfaces** — a command-line tool (`cli.py`, with `--json` and
  `--output` options) and a Flask web UI (`app.py`) with a small JSON API
  (`POST /api/analyze`). Uploaded files are read in memory only and are
  never saved to disk.
- **Unit tests** — 26 pytest tests covering skill extraction, scoring,
  file parsing and the Flask routes.

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3 |
| NLP / ML | scikit-learn (TF-IDF vectorizer, cosine similarity) |
| Web UI | Flask + HTML/CSS (no external CDN, works offline) |
| PDF parsing | pypdf |
| Testing | pytest |

## Architecture / How It Works

```
Resume (.txt/.md/.pdf or pasted text) ──┐
                                        ├─► matcher/parser.py     read text
Job description (same options) ─────────┘            │
                                                     ▼
                              matcher/extractor.py  extract skills
                              (matcher/skills.py    dictionary + aliases)
                                                     │
                                                     ▼
                              matcher/scorer.py     skill coverage,
                                                    TF-IDF cosine similarity,
                                                    keyword gap, suggestions
                                                     │
                              ┌──────────────────────┴──────────────────┐
                              ▼                                         ▼
                        cli.py (terminal / JSON)              app.py (Flask web UI)
```

- `matcher/skills.py` — the skill dictionary as plain Python data, so it
  is easy to read and extend.
- `matcher/extractor.py` — regex-based extraction with word-boundary
  lookarounds, longest-phrase-first matching and alias mapping.
- `matcher/scorer.py` — coverage, TF-IDF similarity, keyword gap and the
  combined score. If a job description contains no recognised skills,
  the score falls back to TF-IDF similarity alone instead of crashing.
- `matcher/parser.py` — `.txt` / `.md` / `.pdf` reading with clear error
  messages for unsupported files.
- `matcher/report.py` — plain-text report formatting for the CLI.

## Setup (Windows, VS Code terminal)

Open the project folder in VS Code, then run these commands in the
VS Code terminal (PowerShell):

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

On macOS / Linux the activation step is `source .venv/bin/activate`;
everything else is the same.

## Usage

### Command line

```powershell
# Demo with the bundled sample data
python cli.py --resume samples/sample_resume.txt --job samples/sample_job_description.txt

# Your own files (PDF resumes are supported)
python cli.py --resume my_resume.pdf --job job_description.txt

# Machine-readable output, or save the report to a file
python cli.py --resume my_resume.txt --job job_description.txt --json
python cli.py --resume my_resume.txt --job job_description.txt --output report.txt
```

### Web UI

```powershell
python app.py
```

Then open <http://127.0.0.1:5000> in your browser. Use the
"Load the sample resume + job description" link for a quick demo, or
paste / upload your own documents.

### Tests

```powershell
python -m pytest -q
```

## Example Usage

Running the CLI demo on the bundled sample files produces (actual output,
abbreviated):

```text
============================================================
AI RESUME SKILL MATCHER - MATCH REPORT
============================================================
Overall match score : 49.6%  (Fair match)
Skill coverage      : 64.3% (18 of 28 job skills found)
TF-IDF similarity   : 27.4%
Skills in resume    : 28

Matched skills (18):
  communication, data analysis, database design, flask, git, github,
  javascript, machine learning, natural language processing, numpy,
  pandas, problem solving, python, react, rest api, scikit-learn,
  sql, teamwork

Missing skills (in job, not in resume) (10):
  agile, aws, ci/cd, docker, fastapi, postgresql, pytest, tensorflow,
  typescript, unit testing
...
```

The sample resume deliberately misses some sample job skills (Docker,
PostgreSQL, TypeScript, …) so the gap report has something to show.

## Project Structure

```
ai-resume-skill-matcher/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── app.py                  # Flask web UI + JSON API
├── cli.py                  # Command-line interface
├── matcher/
│   ├── __init__.py
│   ├── skills.py           # Curated skill dictionary + aliases
│   ├── extractor.py        # Skill extraction from text
│   ├── scorer.py           # Coverage, TF-IDF similarity, keyword gap
│   ├── parser.py           # .txt / .md / .pdf reading
│   └── report.py           # Text report formatting
├── templates/
│   └── index.html          # Web UI page
├── static/
│   └── style.css
├── samples/
│   ├── sample_resume.txt            # Fictional sample data
│   └── sample_job_description.txt   # Fictional sample data
└── tests/
    ├── test_extractor.py
    ├── test_scorer.py
    └── test_parser_and_app.py
```

## Future Improvements

- Expand the skill dictionary and load it from a JSON file so users can
  add skills without editing code.
- Section-aware parsing (skills vs. experience vs. education) and
  experience-years extraction.
- Compare one resume against several job descriptions and rank them.
- Optional semantic similarity with sentence embeddings, compared
  honestly against the TF-IDF baseline.
- Export the report as a PDF and add a Docker setup for deployment.

## License

MIT — see [LICENSE](LICENSE).
