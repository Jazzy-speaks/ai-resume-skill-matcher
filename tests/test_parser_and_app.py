"""Tests for file parsing (matcher/parser.py) and the Flask app (app.py)."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from matcher.parser import (
    UnsupportedFileError,
    extract_text_from_bytes,
    read_file,
)

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "samples")


def test_read_sample_files():
    resume = read_file(os.path.join(SAMPLES, "sample_resume.txt"))
    job = read_file(os.path.join(SAMPLES, "sample_job_description.txt"))
    assert "SAMPLE DATA" in resume
    assert "SAMPLE DATA" in job


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        read_file(os.path.join(SAMPLES, "does_not_exist.txt"))


def test_unsupported_extension_raises():
    with pytest.raises(UnsupportedFileError):
        extract_text_from_bytes("resume.docx", b"not a real docx")


def test_text_bytes_are_decoded():
    assert extract_text_from_bytes("a.txt", b"Python developer") == "Python developer"


def test_pdf_bytes_are_extracted():
    # Build a tiny one-page PDF in memory with pypdf, then read it back.
    import io

    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = io.BytesIO()
    writer.write(buffer)
    # A blank page has no text; the important part is that it parses
    # without raising and returns a string.
    assert isinstance(extract_text_from_bytes("a.pdf", buffer.getvalue()), str)


@pytest.fixture()
def client():
    from app import app

    app.config["TESTING"] = True
    return app.test_client()


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"AI Resume Skill Matcher" in response.data


def test_health_endpoint(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_analyze_form_returns_result(client):
    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python, Flask, React and machine learning.",
            "job_text": "Python, Flask, Docker and PostgreSQL required.",
        },
    )
    assert response.status_code == 200
    assert b"Result:" in response.data
    assert b"docker" in response.data.lower()


def test_analyze_empty_input_shows_error(client):
    response = client.post("/analyze", data={"resume_text": "", "job_text": ""})
    assert response.status_code == 200
    assert b"Please provide both" in response.data


def test_api_analyze_json(client):
    response = client.post(
        "/api/analyze",
        json={
            "resume_text": "Python and Flask developer.",
            "job_text": "Python and Flask required.",
        },
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["skill_coverage"] == 100.0
    assert "python" in data["matched_skills"]


def test_api_analyze_rejects_empty(client):
    response = client.post("/api/analyze", json={})
    assert response.status_code == 400
