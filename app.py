"""
Flask web UI for the AI Resume Skill Matcher.

Run it with:  python app.py
Then open:    http://127.0.0.1:5000

Users can paste resume / job-description text, or upload .txt / .md / .pdf
files. Uploaded files are read in memory only - nothing is saved to disk.
No API key or external service is used.
"""

import os

from flask import Flask, jsonify, render_template, request

from matcher import analyze, extract_text_from_bytes
from matcher.parser import UnsupportedFileError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB upload limit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _read_input(text_field, file_field):
    """Prefer an uploaded file; fall back to the pasted text."""
    uploaded = request.files.get(file_field)
    if uploaded and uploaded.filename:
        return extract_text_from_bytes(uploaded.filename, uploaded.read())
    return (request.form.get(text_field) or "").strip()


def _sample_text(filename):
    path = os.path.join(BASE_DIR, "samples", filename)
    with open(path, encoding="utf-8") as handle:
        return handle.read()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", result=None, error=None,
                           resume_text="", job_text="")


@app.route("/sample", methods=["GET"])
def sample():
    """Pre-fill the form with the bundled sample data (clearly labelled)."""
    return render_template(
        "index.html", result=None, error=None,
        resume_text=_sample_text("sample_resume.txt"),
        job_text=_sample_text("sample_job_description.txt"),
    )


@app.route("/analyze", methods=["POST"])
def analyze_route():
    resume_text = job_text = ""
    try:
        resume_text = _read_input("resume_text", "resume_file")
        job_text = _read_input("job_text", "job_file")
    except UnsupportedFileError as error:
        return render_template("index.html", result=None, error=str(error),
                               resume_text="", job_text="")

    if not resume_text.strip() or not job_text.strip():
        return render_template(
            "index.html", result=None,
            error="Please provide both a resume and a job description "
                  "(paste the text or upload a .txt / .md / .pdf file).",
            resume_text=resume_text, job_text=job_text,
        )

    result = analyze(resume_text, job_text)
    return render_template("index.html", result=result, error=None,
                           resume_text=resume_text, job_text=job_text)


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """JSON API version of the same analysis (useful for testing / demos)."""
    payload = request.get_json(silent=True) or {}
    resume_text = (payload.get("resume_text") or "").strip()
    job_text = (payload.get("job_text") or "").strip()
    if not resume_text or not job_text:
        return jsonify({"error": "resume_text and job_text are required"}), 400
    return jsonify(analyze(resume_text, job_text))


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True)
