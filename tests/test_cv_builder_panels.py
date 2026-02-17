"""Tests for CV builder panel routes: projects, experiences, skills, PDF generation."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base, CVVariant, Experience, Project

# In-memory SQLite for testing with StaticPool to share connection across threads
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    session = TestSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def seed_data(db):
    """Seed the test DB with a variant, projects, and experiences."""
    p1 = Project(
        id=1, name="RISC-V Processor", description="Pipeline CPU.",
        tech="Verilog", github_url="https://github.com/test/riscv",
        is_highlight=True, sort_order=1,
    )
    p2 = Project(
        id=2, name="Jeopardy Game", description="UE5 game.",
        tech="Unreal Engine", github_url="https://github.com/test/jeopardy",
        is_highlight=False, sort_order=2,
    )
    e1 = Experience(
        id=1, role="Data Analyst", company="Kanal D",
        company_url="https://kanald.ro", start_date="Apr 2025",
        end_date="Present", location="Bucharest",
        default_bullets=["Bullet A.", "Bullet B."],
        section="experience", sort_order=1,
    )
    e2 = Experience(
        id=2, role="IT Technician", company="Crucial",
        company_url="https://crucial.ro", start_date="Aug 2024",
        end_date="Sep 2024", location="Mangalia",
        default_bullets=["Deployed equipment."],
        section="extracurricular", sort_order=2,
    )
    v = CVVariant(
        id=1, name="Test Variant", base_template="one_page",
        summary="Test summary.", included_project_ids=[1],
        experience_overrides={}, skills_overrides=None,
    )
    db.add_all([p1, p2, e1, e2, v])
    db.commit()
    return v, [p1, p2], [e1, e2]


class TestProjectsEndpoint:
    def test_get_projects_returns_200(self, client, seed_data):
        response = client.get("/cv-variants/1/projects")
        assert response.status_code == 200
        assert "RISC-V Processor" in response.text
        assert "Jeopardy Game" in response.text

    def test_get_projects_404_for_missing_variant(self, client, seed_data):
        response = client.get("/cv-variants/999/projects")
        assert response.status_code == 404

    def test_post_updates_included_project_ids(self, client, seed_data, db):
        response = client.post(
            "/cv-variants/1/projects",
            data={"project_ids": [1, 2]},
        )
        assert response.status_code == 200

        db.expire_all()
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        assert set(variant.included_project_ids) == {1, 2}

    def test_post_clears_projects(self, client, seed_data, db):
        response = client.post(
            "/cv-variants/1/projects",
            data={},
        )
        assert response.status_code == 200

        db.expire_all()
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        assert variant.included_project_ids == []


class TestExperiencesEndpoint:
    def test_get_experiences_returns_200(self, client, seed_data):
        response = client.get("/cv-variants/1/experiences")
        assert response.status_code == 200
        assert "Data Analyst" in response.text
        assert "Kanal D" in response.text

    def test_get_experiences_404_for_missing_variant(self, client, seed_data):
        response = client.get("/cv-variants/999/experiences")
        assert response.status_code == 404


class TestExperienceBullets:
    def test_post_updates_experience_overrides(self, client, seed_data, db):
        response = client.post(
            "/cv-variants/1/experiences/1/bullets",
            data={"bullet": ["Custom bullet 1.", "Custom bullet 2."]},
        )
        assert response.status_code == 200

        db.expire_all()
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        assert variant.experience_overrides["1"] == ["Custom bullet 1.", "Custom bullet 2."]

    def test_reset_removes_override(self, client, seed_data, db):
        # First set an override
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        variant.experience_overrides = {"1": ["Override."]}
        db.commit()

        response = client.post(
            "/cv-variants/1/experiences/1/bullets?reset=1",
            data={"bullet": []},
        )
        assert response.status_code == 200

        db.expire_all()
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        assert "1" not in (variant.experience_overrides or {})


class TestSkillsEndpoint:
    def test_get_skills_returns_200_with_defaults(self, client, seed_data):
        response = client.get("/cv-variants/1/skills")
        assert response.status_code == 200
        assert "Programming" in response.text

    def test_get_skills_404_for_missing_variant(self, client, seed_data):
        response = client.get("/cv-variants/999/skills")
        assert response.status_code == 404

    def test_post_skills_updates_overrides(self, client, seed_data, db):
        response = client.post(
            "/cv-variants/1/skills",
            data={"skill__Programming": ["Python", "Rust"]},
        )
        assert response.status_code == 200

        db.expire_all()
        variant = db.query(CVVariant).filter(CVVariant.id == 1).first()
        assert "Programming" in variant.skills_overrides
        assert "Python" in variant.skills_overrides["Programming"]


class TestGenerateEndpoint:
    @patch("app.routes.cv_builder.generate_pdf")
    def test_generate_returns_success_partial(self, mock_gen, client, seed_data):
        mock_gen.return_value = {
            "tex_path": "data/generated/Acme_Engineer_1.tex",
            "pdf_path": "data/generated/Acme_Engineer_1.pdf",
            "log": "OK",
            "success": True,
        }

        response = client.post(
            "/cv-variants/1/generate",
            data={"company": "Acme", "role": "Engineer"},
        )
        assert response.status_code == 200
        assert "PDF generated successfully" in response.text
        assert "Acme_Engineer_1.pdf" in response.text

    @patch("app.routes.cv_builder.generate_pdf")
    def test_generate_returns_failure_partial(self, mock_gen, client, seed_data):
        mock_gen.return_value = {
            "tex_path": "data/generated/Acme_Engineer_1.tex",
            "pdf_path": "",
            "log": "error: undefined control sequence",
            "success": False,
        }

        response = client.post(
            "/cv-variants/1/generate",
            data={"company": "Acme", "role": "Engineer"},
        )
        assert response.status_code == 200
        assert "PDF generation failed" in response.text
        assert "undefined control sequence" in response.text
