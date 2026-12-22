"""Deterministic mocked pytest suite covering all FastAPI AI, auth, and DB endpoints for CI."""

import json
import os
from types import SimpleNamespace
from unittest.mock import patch

import fitz
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("GROQ_API_KEY", "test-ci-dummy-key")
os.environ.setdefault("JWT_SECRET_KEY", "ci-test-jwt-secret-key-32-characters-min")

import models
from database import Base, get_db
from main import app
from services import llm_client


def _create_sample_pdf_bytes() -> bytes:
    """Generate a valid single-page PDF resume in memory for upload tests."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(
        fitz.Rect(40, 40, 550, 300),
        "Vansh Gour\nvanshgour52@gmail.com | +91 9575251165\n"
        "SKILLS\nJava, Python, FastAPI, Spring Boot, Redis, PostgreSQL, React, Docker\n"
        "PROJECTS\nSpeedLink URL Shortener, CareerPilot AI",
        fontsize=11,
    )
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes


def _mock_groq_response(payload: dict):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
    )


@pytest.fixture()
def isolated_client():
    """Provide a TestClient backed by an isolated in-memory SQLite database."""
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, TestingSessionLocal
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def _signup_and_headers(client: TestClient, email: str = "ci@example.com") -> dict:
    res = client.post(
        "/auth/signup",
        json={"email": email, "password": "StrongPassword123!", "full_name": "CI User"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_analyze_resume_persists_report_with_mocked_groq(isolated_client):
    """Verify /analyze-resume validates PDF, calls Groq JSON mode, and saves AnalysisReport."""
    client, SessionLocal = isolated_client
    headers = _signup_and_headers(client)
    mock_payload = {
        "match_score": 89,
        "score_explanation": "Strong alignment with FastAPI and Redis.",
        "matching_skills": ["Python", "FastAPI", "Redis"],
        "missing_skills": ["Kubernetes"],
        "strengths": ["Distributed caching experience"],
        "improvement_suggestions": ["Add cloud deployment metrics"],
        "keyword_suggestions": ["CI/CD"],
    }

    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_groq_response(mock_payload),
    ):
        res = client.post(
            "/analyze-resume",
            files={"resume": ("resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
            data={"job_description": "Seeking FastAPI & Redis backend intern."},
            headers=headers,
        )

    assert res.status_code == 200
    assert res.json()["success"] is True
    assert res.json()["analysis"]["match_score"] == 89

    with SessionLocal() as db:
        reports = db.query(models.AnalysisReport).all()
        assert len(reports) == 1
        assert reports[0].report_type == "resume_analysis"
        assert reports[0].match_score == 89


def test_match_jobs_rejects_non_pdf_and_ranks_matches(isolated_client):
    """Verify /match-jobs enforces PDF upload and returns ranked job matches."""
    client, _ = isolated_client

    bad = client.post(
        "/match-jobs",
        files={"resume": ("resume.txt", b"plain text", "text/plain")},
        data={"job_descriptions": "Backend Engineer"},
    )
    assert bad.status_code == 400

    mock_payload = {
        "matches": [
            {
                "job_title": "Backend Intern",
                "match_score": 92,
                "matching_skills": ["Python", "FastAPI"],
                "missing_skills": [],
                "why_suitable": ["Built FastAPI APIs"],
                "skills_to_improve": [],
            }
        ]
    }
    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_groq_response(mock_payload),
    ):
        res = client.post(
            "/match-jobs",
            files={"resume": ("resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
            data={"job_descriptions": "Backend Intern: FastAPI"},
        )

    assert res.status_code == 200
    assert res.json()["analysis"]["matches"][0]["match_score"] == 92


def test_generate_interview_and_evaluate_answer_mocked(isolated_client):
    """Verify /generate-interview validation and /evaluate-interview-answer DB persistence."""
    client, SessionLocal = isolated_client
    headers = _signup_and_headers(client, "interview@example.com")

    valid_interview = {
        "technical_questions": [
            {
                "question": f"Tech Q{i}",
                "topic": "Redis",
                "sample_answer": "Cache-aside stores hot reads in RAM.",
                "follow_up_questions": ["What is TTL?", "How do you prevent cache penetration?"],
            }
            for i in range(5)
        ],
        "resume_questions": [{"question": f"Resume Q{i}", "sample_answer": "Built SpeedLink."} for i in range(5)],
        "hr_questions": [{"question": f"HR Q{i}", "sample_answer": "Team collaboration."} for i in range(5)],
    }

    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_groq_response(valid_interview),
    ):
        gen_res = client.post(
            "/generate-interview",
            files={"resume": ("resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
            data={"job_description": "Java & Redis Backend Engineer"},
        )

    assert gen_res.status_code == 200
    assert len(gen_res.json()["interview"]["technical_questions"]) == 5

    eval_payload = {
        "score": 8.5,
        "verdict": "Strong Answer",
        "feedback": "Clear explanation of Redis Cache-Aside and sentinel caching.",
        "strengths": ["Concrete latency metrics"],
        "improvements": ["Mention eviction policies"],
        "star_breakdown": {
            "situation": "High redirect load",
            "task": "Reduce p95 latency",
            "action": "Added Redis Cache-Aside",
            "result": "Reduced p95 to 20ms",
        },
        "model_answer": "Ideal answer.",
    }

    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_groq_response(eval_payload),
    ):
        eval_res = client.post(
            "/evaluate-interview-answer",
            json={
                "question": "How does Cache-Aside work?",
                "user_answer": "Check Redis first; on miss read DB and populate Redis.",
                "topic": "Redis",
            },
            headers=headers,
        )

    assert eval_res.status_code == 200
    assert eval_res.json()["score"] == 8.5

    with SessionLocal() as db:
        sessions = db.query(models.InterviewSession).all()
        assert len(sessions) == 1
        assert sessions[0].overall_score == 8.5


def test_coach_bullet_ats_checker_and_skill_gap_mocked(isolated_client):
    """Verify /coach-bullet, /ats-checker, and /analyze-skill-gap return typed schemas."""
    client, SessionLocal = isolated_client
    headers = _signup_and_headers(client, "tools@example.com")

    coach_payload = {
        "original": "Built backend API.",
        "suggestions": [
            {
                "version_name": "Metrics & Impact Focused",
                "text": "Engineered FastAPI REST endpoints reducing p95 latency by 40%.",
                "power_verb": "Engineered",
                "metrics_added": "40% latency reduction",
                "why_better": "Adds measurable performance impact.",
            }
        ],
        "general_tips": ["Lead with past-tense action verbs."],
    }
    with patch.object(llm_client.client.chat.completions, "create", return_value=_mock_groq_response(coach_payload)):
        coach_res = client.post("/coach-bullet", json={"bullet_text": "Built backend API."})
    assert coach_res.status_code == 200
    assert coach_res.json()["suggestions"][0]["power_verb"] == "Engineered"

    ats_payload = {
        "ats_score": 90,
        "grade": "A",
        "formatting_score": 95,
        "keyword_score": 88,
        "content_score": 87,
        "detected_sections": ["Skills", "Projects"],
        "missing_sections": [],
        "formatting_issues": [],
        "missing_critical_keywords": [],
        "matching_keywords": ["Python", "FastAPI", "Redis"],
        "missing_job_requirements": [],
        "action_checklist": [{"priority": "Low", "item": "Ready to submit."}],
    }
    with patch.object(llm_client.client.chat.completions, "create", return_value=_mock_groq_response(ats_payload)):
        ats_res = client.post(
            "/ats-checker",
            files={"resume": ("resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
            data={"job_description": "Python FastAPI Redis"},
            headers=headers,
        )
    assert ats_res.status_code == 200
    assert ats_res.json()["ats_score"] == 90

    gap_payload = {
        "match_percentage": 80,
        "matching_skills": ["Python", "FastAPI"],
        "critical_missing_skills": ["Kubernetes"],
        "secondary_missing_skills": [],
        "tools_and_frameworks_missing": ["Helm"],
        "soft_skills_missing": [],
        "estimated_weeks_to_ready": 4,
        "executive_summary": "Strong backend match.",
        "roadmap": [
            {
                "week_number": w,
                "theme": f"Week {w} Theme",
                "topics": ["Containers"],
                "recommended_project": "Deploy microservice",
                "learning_resources": ["Official docs"],
            }
            for w in range(1, 5)
        ],
    }
    with patch.object(llm_client.client.chat.completions, "create", return_value=_mock_groq_response(gap_payload)):
        gap_res = client.post(
            "/analyze-skill-gap",
            files={"resume": ("resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
            data={"job_description": "Python FastAPI Kubernetes"},
            headers=headers,
        )
    assert gap_res.status_code == 200
    assert len(gap_res.json()["roadmap"]) == 4

    with SessionLocal() as db:
        assert db.query(models.AnalysisReport).count() == 2


def test_auth_and_resource_isolation(isolated_client):
    """Verify unauthenticated access fails with 401 and users cannot delete others' records."""
    client, _ = isolated_client

    assert client.get("/resumes").status_code == 401
    assert client.get("/applications").status_code == 401

    user_a_headers = _signup_and_headers(client, "usera@example.com")
    user_b_headers = _signup_and_headers(client, "userb@example.com")

    created = client.post(
        "/applications",
        json={"company": "Acme", "role": "SWE Intern"},
        headers=user_a_headers,
    )
    assert created.status_code == 201
    app_id = created.json()["id"]

    forbidden_del = client.delete(f"/applications/{app_id}", headers=user_b_headers)
    assert forbidden_del.status_code == 404
