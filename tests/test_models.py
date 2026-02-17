from datetime import date, datetime

from app.models import (
    Application,
    ApplicationStatus,
    CVVariant,
    Project,
    Experience,
    Communication,
    CoverLetter,
    Settings,
)


def test_create_project(db):
    project = Project(
        name="Test Project",
        description="A test project",
        tech="Python",
        github_url="https://github.com/test/test",
        is_highlight=True,
        sort_order=1,
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    fetched = db.query(Project).filter_by(id=project.id).first()
    assert fetched is not None
    assert fetched.name == "Test Project"
    assert fetched.is_highlight is True


def test_create_experience(db):
    exp = Experience(
        role="Developer",
        company="Acme Corp",
        start_date="Jan 2024",
        end_date="Present",
        location="Remote",
        default_bullets=["Did stuff", "Built things"],
        section="experience",
        sort_order=0,
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)

    fetched = db.query(Experience).filter_by(id=exp.id).first()
    assert fetched is not None
    assert fetched.role == "Developer"
    assert fetched.default_bullets == ["Did stuff", "Built things"]


def test_create_cv_variant(db):
    variant = CVVariant(
        name="Test Variant",
        base_template="one_page",
        summary="A summary",
        included_project_ids=[1, 2, 3],
        skills_overrides={"Programming": ["Python"]},
    )
    db.add(variant)
    db.commit()
    db.refresh(variant)

    fetched = db.query(CVVariant).filter_by(id=variant.id).first()
    assert fetched is not None
    assert fetched.name == "Test Variant"
    assert fetched.included_project_ids == [1, 2, 3]
    assert fetched.created_at is not None


def test_create_application(db):
    app_record = Application(
        company="TestCo",
        role="Engineer",
        status=ApplicationStatus.DRAFT,
        applied_date=date(2025, 6, 1),
    )
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    fetched = db.query(Application).filter_by(id=app_record.id).first()
    assert fetched is not None
    assert fetched.company == "TestCo"
    assert fetched.status == ApplicationStatus.DRAFT


def test_create_communication(db):
    app_record = Application(company="CommCo", role="Analyst")
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    comm = Communication(
        application_id=app_record.id,
        date=date(2025, 7, 1),
        subject="Follow-up",
        notes="Sent email",
    )
    db.add(comm)
    db.commit()
    db.refresh(comm)

    fetched = db.query(Communication).filter_by(id=comm.id).first()
    assert fetched is not None
    assert fetched.subject == "Follow-up"
    assert fetched.application_id == app_record.id


def test_create_cover_letter(db):
    cl = CoverLetter(name="Test Letter", content="Dear Hiring Manager...")
    db.add(cl)
    db.commit()
    db.refresh(cl)

    fetched = db.query(CoverLetter).filter_by(id=cl.id).first()
    assert fetched is not None
    assert fetched.name == "Test Letter"
    assert fetched.created_at is not None


def test_create_settings(db):
    setting = Settings(key="test_key", value="test_value")
    db.add(setting)
    db.commit()
    db.refresh(setting)

    fetched = db.query(Settings).filter_by(key="test_key").first()
    assert fetched is not None
    assert fetched.value == "test_value"


def test_application_communication_cascade_delete(db):
    app_record = Application(company="CascadeCo", role="Dev")
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    comm = Communication(application_id=app_record.id, subject="Test")
    db.add(comm)
    db.commit()

    db.delete(app_record)
    db.commit()

    assert db.query(Communication).count() == 0
