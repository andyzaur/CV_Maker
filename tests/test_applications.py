# tests/test_applications.py
import pytest
from app.models import Application, ApplicationStatus


def test_get_applications_returns_200(client):
    response = client.get("/applications")
    assert response.status_code == 200
    assert b"Applications" in response.content


def test_get_applications_new_returns_200(client):
    response = client.get("/applications/new")
    assert response.status_code == 200
    assert b"New Application" in response.content


def test_post_applications_creates_and_redirects(client, db_session):
    response = client.post(
        "/applications",
        data={
            "company": "Acme Corp",
            "role": "Backend Developer",
            "job_url": "https://acme.com/jobs/1",
            "job_description": "Build APIs",
            "applied_date": "2026-02-15",
            "notes": "Found on LinkedIn",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    app = db_session.query(Application).filter_by(company="Acme Corp").first()
    assert app is not None
    assert app.role == "Backend Developer"
    assert app.status == ApplicationStatus.DRAFT
    assert response.headers["location"] == f"/applications/{app.id}"


def test_post_applications_missing_required_fields(client):
    response = client.post(
        "/applications",
        data={"company": "", "role": ""},
        follow_redirects=False,
    )
    # Should redirect back to form or return 422
    assert response.status_code in (303, 422)


def test_get_applications_lists_existing(client, db_session):
    from datetime import date

    app1 = Application(
        company="AlphaCo",
        role="Engineer",
        status=ApplicationStatus.APPLIED,
        applied_date=date(2026, 2, 10),
    )
    app2 = Application(
        company="BetaCo",
        role="Designer",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 15),
    )
    db_session.add_all([app1, app2])
    db_session.commit()

    response = client.get("/applications")
    assert response.status_code == 200
    assert b"AlphaCo" in response.content
    assert b"BetaCo" in response.content


def test_get_application_detail_returns_200(client, db_session):
    from datetime import date

    app = Application(
        company="DetailCo",
        role="Tester",
        status=ApplicationStatus.APPLIED,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.get(f"/applications/{app.id}")
    assert response.status_code == 200
    assert b"DetailCo" in response.content
    assert b"Tester" in response.content


def test_get_application_detail_404_for_missing(client):
    response = client.get("/applications/999")
    assert response.status_code == 404


def test_post_application_status_updates(client, db_session):
    from datetime import date

    app = Application(
        company="StatusCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.post(
        f"/applications/{app.id}/status",
        data={"status": "applied"},
    )
    assert response.status_code == 200

    db_session.refresh(app)
    assert app.status == ApplicationStatus.APPLIED


def test_post_application_notes_updates(client, db_session):
    from datetime import date

    app = Application(
        company="NotesCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
        notes="old notes",
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.post(
        f"/applications/{app.id}/notes",
        data={"notes": "updated notes"},
    )
    assert response.status_code == 200

    db_session.refresh(app)
    assert app.notes == "updated notes"


def test_delete_application_redirects(client, db_session):
    from datetime import date

    app = Application(
        company="DeleteCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)
    app_id = app.id

    response = client.request("DELETE", f"/applications/{app_id}", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/applications"

    deleted = db_session.get(Application, app_id)
    assert deleted is None


import io
from app.models import Communication


def test_get_communications_returns_200(client, db_session):
    from datetime import date

    app = Application(
        company="CommCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.get(f"/applications/{app.id}/communications")
    assert response.status_code == 200


def test_post_communication_with_file(client, db_session, tmp_path):
    from datetime import date

    app = Application(
        company="UploadCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    file_content = b"Dear Hiring Manager, I am applying..."
    response = client.post(
        f"/applications/{app.id}/communications",
        data={
            "date": "2026-02-16",
            "subject": "Application Email",
            "notes": "Sent initial email",
        },
        files={
            "file": ("cover_letter.pdf", io.BytesIO(file_content), "application/pdf"),
        },
    )
    assert response.status_code == 200

    comm = db_session.query(Communication).filter_by(application_id=app.id).first()
    assert comm is not None
    assert comm.subject == "Application Email"
    assert comm.file_path is not None
    assert "cover_letter.pdf" in comm.file_path


def test_post_communication_without_file(client, db_session):
    from datetime import date

    app = Application(
        company="NoFileCo",
        role="Dev",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2026, 2, 10),
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.post(
        f"/applications/{app.id}/communications",
        data={
            "date": "2026-02-16",
            "subject": "Phone Screen",
            "notes": "30 min call with recruiter",
        },
    )
    assert response.status_code == 200

    comm = db_session.query(Communication).filter_by(application_id=app.id).first()
    assert comm is not None
    assert comm.subject == "Phone Screen"
    assert comm.file_path is None
