# tests/test_claude_ui.py
from unittest.mock import patch

from app.models import Application, ApplicationStatus, CVVariant


def test_analyze_returns_partial_with_match_pct(client, db_session):
    """POST /applications/{id}/analyze returns 200 with match_pct in HTML."""
    variant = CVVariant(
        name="Test Variant",
        base_template="1-page",
        summary="Experienced developer",
        included_project_ids=[],
        experience_overrides={},
        skills_overrides=None,
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    application = Application(
        company="Acme Corp",
        role="Backend Engineer",
        job_description="We need a Python developer with FastAPI experience.",
        status=ApplicationStatus.APPLIED,
        cv_variant_id=variant.id,
    )
    db_session.add(application)
    db_session.commit()
    db_session.refresh(application)

    mock_result = {
        "match_pct": 82,
        "match_reasoning": "Strong alignment with Python and FastAPI requirements.",
        "summary_suggestion": "Backend engineer with deep FastAPI and Python expertise.",
        "recommended_project_ids": [1],
        "bullet_suggestions": {
            "1": [
                "Built high-throughput FastAPI services handling 10k req/s",
            ],
        },
    }

    with patch("app.routes.applications.analyze_job", return_value=mock_result):
        response = client.post(f"/applications/{application.id}/analyze")

    assert response.status_code == 200
    html = response.text
    assert "82" in html
    assert "Strong alignment" in html

    db_session.expire_all()
    db_session.refresh(application)
    assert application.match_pct == 82
    assert "Strong alignment" in application.match_reasoning


def test_analyze_nonexistent_application(client):
    """POST /applications/9999/analyze returns 404."""
    response = client.post("/applications/9999/analyze")
    assert response.status_code == 404


def test_analyze_no_job_description(client, db_session):
    """POST /applications/{id}/analyze with empty job_description returns friendly HTML."""
    application = Application(
        company="Empty Corp",
        role="Role",
        job_description="",
        status=ApplicationStatus.DRAFT,
    )
    db_session.add(application)
    db_session.commit()
    db_session.refresh(application)

    response = client.post(f"/applications/{application.id}/analyze")
    assert response.status_code == 200
    assert "No job description" in response.text


def test_cv_variant_summary_update(client, db_session):
    """POST /cv-variants/{id}/summary updates the variant summary."""
    variant = CVVariant(
        name="Update Test",
        base_template="1-page",
        summary="Old summary",
        included_project_ids=[],
        experience_overrides={},
        skills_overrides=None,
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    response = client.post(
        f"/cv-variants/{variant.id}/summary",
        data={"summary": "New AI-suggested summary"},
    )
    assert response.status_code == 200
    assert "New AI-suggested summary" in response.text

    db_session.expire_all()
    db_session.refresh(variant)
    assert variant.summary == "New AI-suggested summary"
