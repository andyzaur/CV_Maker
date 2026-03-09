# tests/test_cover_letters.py
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app.models import Application, ApplicationStatus, CoverLetter, CVVariant


def test_list_cover_letters(client, db_session):
    cl = CoverLetter(name="Test Letter", content="Dear hiring manager...")
    db_session.add(cl)
    db_session.commit()

    response = client.get("/cover-letters")
    assert response.status_code == 200
    assert "Test Letter" in response.text


def test_list_cover_letters_empty(client):
    response = client.get("/cover-letters")
    assert response.status_code == 200


def test_create_cover_letter_redirects(client, db_session):
    response = client.post(
        "/cover-letters",
        data={"name": "My Cover Letter"},
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)
    assert "/cover-letters/" in response.headers["location"]

    cl = db_session.query(CoverLetter).filter_by(name="My Cover Letter").first()
    assert cl is not None


def test_get_new_cover_letter_form(client):
    response = client.get("/cover-letters/new")
    assert response.status_code == 200
    assert "name" in response.text.lower()


def test_get_cover_letter_edit(client, db_session):
    cl = CoverLetter(name="Edit Me", content="Some content here")
    db_session.add(cl)
    db_session.commit()
    db_session.refresh(cl)

    response = client.get(f"/cover-letters/{cl.id}")
    assert response.status_code == 200
    assert "Edit Me" in response.text
    assert "Some content here" in response.text


def test_update_cover_letter(client, db_session):
    cl = CoverLetter(name="Old Name", content="Old content")
    db_session.add(cl)
    db_session.commit()
    db_session.refresh(cl)

    response = client.post(
        f"/cover-letters/{cl.id}",
        data={"name": "New Name", "content": "New content"},
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)

    db_session.refresh(cl)
    assert cl.name == "New Name"
    assert cl.content == "New content"


def test_draft_cover_letter_with_claude(client, db_session):
    variant = CVVariant(
        name="Draft Variant",
        base_template="1-page",
        summary="Full-stack developer with 5 years experience",
        included_project_ids=[],
        experience_overrides={},
        skills_overrides=None,
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    application = Application(
        company="Draft Corp",
        role="Senior Dev",
        job_description="Looking for a senior full-stack developer with React and Python.",
        status=ApplicationStatus.APPLIED,
        cv_variant_id=variant.id,
    )
    db_session.add(application)
    db_session.commit()
    db_session.refresh(application)

    cl = CoverLetter(name="Draft Letter", content="")
    db_session.add(cl)
    db_session.commit()
    db_session.refresh(cl)

    mock_response = SimpleNamespace(
        content=[SimpleNamespace(text="Dear Hiring Manager,\n\nI am excited to apply for the Senior Dev role at Draft Corp.\n\nSincerely,\nCandidate")]
    )

    with patch("app.routes.cover_letters.anthropic.Anthropic") as MockClient, \
         patch("app.routes.cover_letters.os.getenv", return_value="test-api-key"), \
         patch("app.routes.cover_letters.load_dotenv"):
        mock_instance = MagicMock()
        mock_instance.messages.create.return_value = mock_response
        MockClient.return_value = mock_instance
        response = client.post(
            f"/cover-letters/{cl.id}/draft",
            data={
                "application_id": str(application.id),
                "cv_variant_id": str(variant.id),
            },
        )

    assert response.status_code == 200
    assert "Dear Hiring Manager" in response.text
    assert "Draft Corp" in response.text


def test_get_nonexistent_cover_letter(client):
    response = client.get("/cover-letters/9999")
    assert response.status_code == 404
