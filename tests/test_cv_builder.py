# tests/test_cv_builder.py
import pytest
from app.models import CVVariant


def test_get_cv_builder_returns_200(client):
    response = client.get("/cv-builder")
    assert response.status_code == 200
    assert b"CV Variants" in response.content


def test_post_cv_builder_creates_and_redirects(client, db_session):
    response = client.post(
        "/cv-builder",
        data={
            "name": "Backend Focused",
            "base_template": "1-page",
            "summary": "Experienced backend developer...",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    variant = db_session.query(CVVariant).filter_by(name="Backend Focused").first()
    assert variant is not None
    assert variant.base_template == "1-page"
    assert response.headers["location"] == f"/cv-variants/{variant.id}/edit"


def test_get_cv_variant_edit_returns_200(client, db_session):
    variant = CVVariant(
        name="Test Variant",
        base_template="2-page",
        summary="A test summary",
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    response = client.get(f"/cv-variants/{variant.id}/edit")
    assert response.status_code == 200
    assert b"Test Variant" in response.content


def test_get_cv_variant_edit_404_for_missing(client):
    response = client.get("/cv-variants/999/edit")
    assert response.status_code == 404


def test_post_cv_variant_updates(client, db_session):
    variant = CVVariant(
        name="Old Name",
        base_template="1-page",
        summary="Old summary",
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    response = client.post(
        f"/cv-variants/{variant.id}",
        data={
            "name": "New Name",
            "base_template": "2-page",
            "summary": "New summary",
            "included_project_ids": "1,2,3",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    db_session.refresh(variant)
    assert variant.name == "New Name"
    assert variant.base_template == "2-page"
    assert variant.summary == "New summary"


def test_get_cv_builder_new_returns_200(client):
    response = client.get("/cv-builder/new")
    assert response.status_code == 200
    assert b"New CV Variant" in response.content


def test_get_cv_builder_new_with_application_id(client):
    response = client.get("/cv-builder/new?application_id=5")
    assert response.status_code == 200


def test_get_cv_builder_lists_existing(client, db_session):
    v1 = CVVariant(name="Variant A", base_template="1-page", summary="A")
    v2 = CVVariant(name="Variant B", base_template="2-page", summary="B")
    db_session.add_all([v1, v2])
    db_session.commit()

    response = client.get("/cv-builder")
    assert response.status_code == 200
    assert b"Variant A" in response.content
    assert b"Variant B" in response.content
