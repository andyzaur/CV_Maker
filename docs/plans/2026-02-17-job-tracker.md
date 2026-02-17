# CV Maker & Job Application Tracker — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a local FastAPI web app to track job applications, build per-job CV variants with LaTeX PDF generation, and use Claude to analyze job fit and suggest CV tailoring.

**Architecture:** FastAPI + Jinja2 server-rendered HTML with HTMX for dynamic partial updates, SQLite via SQLAlchemy for storage, tectonic for LaTeX compilation, and the Anthropic SDK for Claude integration. All data and generated files live locally under the project root.

**Tech Stack:** Python 3.13, FastAPI, SQLAlchemy (SQLite), Jinja2, HTMX, Tailwind CSS (CDN), tectonic, anthropic SDK, pytest + httpx.

---

### Task 1: Project scaffold

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `app/__init__.py`
- Create: `app/database.py`
- Create: `app/main.py`
- Create: `app/routes/__init__.py`
- Create: `app/services/__init__.py`
- Create: `app/templates/base.html` (placeholder)
- Create: `app/templates/dashboard.html` (placeholder)
- Create: `app/static/app.css`
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`
- Create: `tests/test_scaffold.py`

**Step 1: Create directory structure**

```bash
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/routes
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/services
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/applications
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/cv_builder
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/cover_letters
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/static
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/cv_templates
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/data/uploads
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/data/generated
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/tests
```

**Step 2: Write `requirements.txt`**

```
# /Users/andyg/Facultate/Antigravity/CV_Maker/requirements.txt
fastapi
uvicorn[standard]
sqlalchemy
jinja2
python-multipart
aiofiles
python-dotenv
anthropic
pytest
httpx
```

**Step 3: Write `.env.example`**

```
# /Users/andyg/Facultate/Antigravity/CV_Maker/.env.example
ANTHROPIC_API_KEY=sk-ant-xxxxx
DATABASE_URL=sqlite:///./data/cv_maker.db
TECTONIC_PATH=/opt/homebrew/bin/tectonic
```

**Step 4: Write `app/__init__.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/__init__.py
```

(Empty file — marks the package.)

**Step 5: Write `app/routes/__init__.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/routes/__init__.py
```

**Step 6: Write `app/services/__init__.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/services/__init__.py
```

**Step 7: Write `tests/__init__.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/__init__.py
```

**Step 8: Write `app/database.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/database.py
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/cv_maker.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Step 9: Write `app/static/app.css`**

```css
/* /Users/andyg/Facultate/Antigravity/CV_Maker/app/static/app.css */
/* Custom styles — Tailwind CDN handles utility classes. */
```

**Step 10: Write placeholder `app/templates/base.html`**

```html
<!-- /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/base.html -->
<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>{% block title %}CV Maker{% endblock %}</title></head>
<body>{% block content %}{% endblock %}</body>
</html>
```

**Step 11: Write placeholder `app/templates/dashboard.html`**

```html
<!-- /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/dashboard.html -->
{% extends "base.html" %}
{% block title %}Dashboard - CV Maker{% endblock %}
{% block content %}
<h1>Dashboard</h1>
{% endblock %}
```

**Step 12: Write `app/main.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/main.py
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

load_dotenv()

from app.database import Base, engine, get_db

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CV Maker")

# Paths
APP_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"

# Mount static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    stats = {"total": 0, "active": 0, "ghosted": 0, "interviews": 0}
    return templates.TemplateResponse("dashboard.html", {"request": request, "stats": stats})
```

**Step 13: Write `tests/conftest.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_DATABASE_URL = "sqlite://"  # in-memory

engine_test = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


@pytest.fixture(name="db")
def fixture_db():
    """Create all tables in a fresh in-memory database and yield a session."""
    Base.metadata.create_all(bind=engine_test)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine_test)


@pytest.fixture(name="client")
def fixture_client(db):
    """FastAPI TestClient with the get_db dependency overridden to use the test DB."""

    def _override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

**Step 14: Write `tests/test_scaffold.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/test_scaffold.py


def test_homepage_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard" in response.text
```

**Step 15: Install dependencies and run test**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
pip install -r requirements.txt
```

Expected: all packages install successfully.

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_scaffold.py -v
```

Expected output:

```
tests/test_scaffold.py::test_homepage_returns_200 PASSED
```

**Commit:**

```bash
git init
git add requirements.txt .env.example app/__init__.py app/database.py app/main.py \
  app/routes/__init__.py app/services/__init__.py app/static/app.css \
  app/templates/base.html app/templates/dashboard.html \
  tests/__init__.py tests/conftest.py tests/test_scaffold.py
git commit -m "feat: project scaffold with FastAPI app, database module, and test infrastructure"
```

---

### Task 2: Database models

**Files:**
- Create: `app/models.py`
- Modify: `app/database.py` (no change needed — Base is already exported)
- Modify: `app/main.py` (add models import so `create_all` picks them up)
- Create: `tests/test_models.py`

**Step 1: Write `app/models.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/models.py
import enum
from datetime import datetime, date

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


class ApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    APPLIED = "applied"
    REPLIED = "replied"
    INTERVIEWING = "interviewing"
    OFFER = "offer"
    REJECTED = "rejected"
    GHOSTED = "ghosted"


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    job_url = Column(String)
    job_description = Column(Text)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.DRAFT)
    applied_date = Column(Date)
    last_activity_date = Column(Date)
    match_pct = Column(Integer)
    match_reasoning = Column(Text)
    cv_variant_id = Column(Integer, ForeignKey("cv_variants.id"), nullable=True)
    cover_letter_id = Column(Integer, ForeignKey("cover_letters.id"), nullable=True)
    notes = Column(Text)

    communications = relationship(
        "Communication", back_populates="application", cascade="all, delete-orphan"
    )
    cv_variant = relationship("CVVariant", foreign_keys=[cv_variant_id])
    cover_letter = relationship("CoverLetter", foreign_keys=[cover_letter_id])


class CVVariant(Base):
    __tablename__ = "cv_variants"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    base_template = Column(String, default="one_page")
    summary = Column(Text)
    included_project_ids = Column(JSON)
    experience_overrides = Column(JSON)
    skills_overrides = Column(JSON)
    tex_path = Column(String)
    pdf_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    tech = Column(String)
    github_url = Column(String)
    is_highlight = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True)
    role = Column(String, nullable=False)
    company = Column(String, nullable=False)
    company_url = Column(String)
    start_date = Column(String)
    end_date = Column(String)
    location = Column(String)
    default_bullets = Column(JSON)
    section = Column(String, default="experience")
    sort_order = Column(Integer, default=0)


class Communication(Base):
    __tablename__ = "communications"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    date = Column(Date)
    subject = Column(String)
    file_path = Column(String)
    notes = Column(Text)

    application = relationship("Application", back_populates="communications")


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    content = Column(Text)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(String)
```

**Step 2: Update `app/main.py` to import models before `create_all`**

Replace the existing import/create_all block in `app/main.py`:

```python
# In app/main.py, change:
from app.database import Base, engine, get_db

# Create all tables on startup
Base.metadata.create_all(bind=engine)
```

to:

```python
from app.database import Base, engine, get_db
import app.models  # noqa: F401 — ensure models are registered with Base

# Create all tables on startup
Base.metadata.create_all(bind=engine)
```

**Step 3: Update `tests/conftest.py` to import models**

Add the models import so the test engine's `create_all` picks up all tables. Add this line after the existing imports:

```python
# In tests/conftest.py, after the existing imports add:
import app.models  # noqa: F401 — register models with Base for test DB
```

**Step 4: Write `tests/test_models.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/test_models.py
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
```

**Step 5: Run tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_models.py -v
```

Expected output:

```
tests/test_models.py::test_create_project PASSED
tests/test_models.py::test_create_experience PASSED
tests/test_models.py::test_create_cv_variant PASSED
tests/test_models.py::test_create_application PASSED
tests/test_models.py::test_create_communication PASSED
tests/test_models.py::test_create_cover_letter PASSED
tests/test_models.py::test_create_settings PASSED
tests/test_models.py::test_application_communication_cascade_delete PASSED
```

**Commit:**

```bash
git add app/models.py app/main.py tests/conftest.py tests/test_models.py
git commit -m "feat: add all SQLAlchemy models with enums, relationships, and cascade deletes"
```

---

### Task 3: Seed data

**Files:**
- Create: `seed.py`
- Create: `tests/test_seed.py`

**Step 1: Write `seed.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/seed.py
"""Seed the database with base CV data (projects, experiences, settings, CV variants)."""

from dotenv import load_dotenv

load_dotenv()

from app.database import Base, engine, SessionLocal
import app.models  # noqa: F401
from app.models import Project, Experience, Settings, CVVariant


DEFAULT_SUMMARY = (
    "Systems Engineering student at Politehnica University of Bucharest with a strong "
    "foundation in automation, embedded systems, and data analytics. Hands-on across "
    "digital design (Verilog/Vivado), Embedded C/C++, and Python tooling for automation. "
    "Focused on turning ambiguous requirements into reproducible analyses and lightweight "
    "tools that improve performance."
)

DEFAULT_SKILLS = {
    "Programming": ["C", "C++", "Embedded C", "Python", "JavaScript", "Verilog"],
    "Data/Tools": [
        "MATLAB",
        "Simulink",
        "Xilinx Vivado",
        "CODESYS",
        "Selenium",
        "Git",
    ],
    "Soft Skills": [
        "Systems thinking",
        "Problem solving",
        "Analytical rigour",
        "Clear communication",
        "Collaboration",
    ],
    "Languages": [
        "Romanian (Native)",
        "English (Fluent)",
        "German (C1 L/S/W, B2 R)",
        "French (Beginner)",
    ],
}

PROJECTS = [
    {
        "name": "RISC-V Pipeline Processor",
        "description": (
            "Implemented a 5-stage pipeline CPU (IF, ID, EX, MEM, WB) with hazard "
            "detection and forwarding; designed ALU and control path."
        ),
        "tech": "Verilog, Vivado",
        "github_url": "https://github.com/andyzaur/RISC-V-Pipeline-Processor",
        "is_highlight": True,
        "sort_order": 1,
    },
    {
        "name": "UART Serial Communication",
        "description": (
            "Designed UART TX/RX modules between two FPGA boards with FSM-based "
            "control, baud-rate generation, framing and error handling."
        ),
        "tech": "Verilog, Vivado",
        "github_url": None,
        "is_highlight": True,
        "sort_order": 2,
    },
    {
        "name": "Jeopardy Game — Unreal Engine 5",
        "description": (
            "Playable Jeopardy-style game using UE5 Blueprints and OOP abstractions: "
            "question banks, scoring, timers."
        ),
        "tech": "OOP",
        "github_url": "https://github.com/andyzaur/Jeopardy-Game-C-",
        "is_highlight": False,
        "sort_order": 3,
    },
    {
        "name": "Flow Manager — C++",
        "description": (
            "Productivity application with class hierarchies, polymorphism, templates "
            "and exception safety."
        ),
        "tech": "Advanced OOP",
        "github_url": "https://github.com/andyzaur/OOP-2023-Project",
        "is_highlight": False,
        "sort_order": 4,
    },
    {
        "name": "Solar Panel Sun-Tracking",
        "description": (
            "Prototype tracker using LDR sensors and servo motors to follow peak light."
        ),
        "tech": "Arduino, C++",
        "github_url": "https://github.com/andyzaur/Solar-panel-with-automatic-sunlight-tracking",
        "is_highlight": False,
        "sort_order": 5,
    },
    {
        "name": "Fashion MNIST Data Analysis",
        "description": (
            "End-to-end ML pipeline with preprocessing, PCA, SVM tuning (~89% accuracy)."
        ),
        "tech": "Python",
        "github_url": "https://github.com/andyzaur/Fashion-MNIST-Data-Analysis",
        "is_highlight": False,
        "sort_order": 6,
    },
]

EXPERIENCES = [
    {
        "role": "Data Analyst — Digital Sales",
        "company": "Kanal D Romania",
        "company_url": None,
        "start_date": "Apr 2025",
        "end_date": "Present",
        "location": "Bucharest",
        "default_bullets": [
            "Analyse and optimise digital ad campaigns using Python-based tooling for pacing, delivery and revenue.",
            "Build internal automation tools (Python) for reporting, QA and data collection, reducing manual effort.",
            "Collaborate with Sales to forecast, monitor inventory utilisation, and deliver actionable insights.",
        ],
        "section": "experience",
        "sort_order": 1,
    },
    {
        "role": "DevOps Engineer Apprenticeship",
        "company": "Metaminds",
        "company_url": None,
        "start_date": "Jun 2025",
        "end_date": "Sep 2025",
        "location": "Bucharest",
        "default_bullets": [
            "Contributed to a cloud-native platform for medical institutions with appointment booking and AI-assisted matching.",
            "Authored Docker multi-stage images and Kubernetes deployment manifests (dev/staging); supported rollouts and basic runbooks.",
            "Worked with interns across backend/frontend/data to deliver iterative releases using sprints and code reviews.",
        ],
        "section": "experience",
        "sort_order": 2,
    },
    {
        "role": "IT Technician",
        "company": "Crucial Systems & Services",
        "company_url": None,
        "start_date": "Aug 2024",
        "end_date": "Sep 2024",
        "location": "Râmnicu Sărat & Mangalia",
        "default_bullets": [
            "Supported an EU-funded education modernisation project by deploying and configuring smart classroom equipment.",
            "Installed learning software and provided on-site technical support and staff training.",
        ],
        "section": "extracurricular",
        "sort_order": 3,
    },
    {
        "role": "Hackathon participant",
        "company": "ZebraHack",
        "company_url": None,
        "start_date": "Jan 2023",
        "end_date": None,
        "location": None,
        "default_bullets": [
            "Built a 4-page website in 6 hours with a 4-person team (HTML, CSS, JavaScript); practiced rapid prototyping.",
        ],
        "section": "extracurricular",
        "sort_order": 4,
    },
]

SETTINGS = [
    {"key": "ghosting_threshold_days", "value": "14"},
    {"key": "latex_compiler", "value": "tectonic"},
]


def seed(session):
    """Insert seed data into the given session. Skips if already seeded."""
    if session.query(Project).count() > 0:
        print("Database already seeded — skipping.")
        return

    # Projects
    projects = []
    for p in PROJECTS:
        proj = Project(**p)
        session.add(proj)
        projects.append(proj)
    session.flush()  # assigns IDs

    all_project_ids = [p.id for p in projects]

    # Experiences
    for e in EXPERIENCES:
        session.add(Experience(**e))

    # Settings
    for s in SETTINGS:
        session.add(Settings(**s))

    # CV Variants
    base_one_page = CVVariant(
        name="Base (1-page)",
        base_template="one_page",
        summary=DEFAULT_SUMMARY,
        included_project_ids=all_project_ids,
        skills_overrides=DEFAULT_SKILLS,
    )
    base_two_page = CVVariant(
        name="Base (2-page)",
        base_template="two_page",
        summary=DEFAULT_SUMMARY,
        included_project_ids=all_project_ids,
        skills_overrides=DEFAULT_SKILLS,
    )
    session.add(base_one_page)
    session.add(base_two_page)

    session.commit()
    print(f"Seeded: {len(PROJECTS)} projects, {len(EXPERIENCES)} experiences, "
          f"{len(SETTINGS)} settings, 2 CV variants.")


def main():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        seed(session)
    finally:
        session.close()


if __name__ == "__main__":
    main()
```

**Step 2: Write `tests/test_seed.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/test_seed.py
from app.models import Project, Experience, CVVariant, Settings
from seed import seed


def test_seed_populates_all_tables(db):
    seed(db)

    assert db.query(Project).count() == 6
    assert db.query(Experience).count() == 4
    assert db.query(CVVariant).count() == 2
    assert db.query(Settings).count() == 2


def test_seed_is_idempotent(db):
    seed(db)
    seed(db)  # run again — should skip

    assert db.query(Project).count() == 6


def test_seed_cv_variants_have_all_project_ids(db):
    seed(db)

    all_project_ids = [p.id for p in db.query(Project).order_by(Project.sort_order).all()]
    variants = db.query(CVVariant).all()

    for variant in variants:
        assert variant.included_project_ids == all_project_ids
        assert variant.summary is not None
        assert variant.skills_overrides is not None


def test_seed_experience_sections(db):
    seed(db)

    experience_count = db.query(Experience).filter_by(section="experience").count()
    extracurricular_count = db.query(Experience).filter_by(section="extracurricular").count()

    assert experience_count == 2
    assert extracurricular_count == 2


def test_seed_settings_values(db):
    seed(db)

    ghosting = db.query(Settings).filter_by(key="ghosting_threshold_days").first()
    assert ghosting is not None
    assert ghosting.value == "14"

    latex = db.query(Settings).filter_by(key="latex_compiler").first()
    assert latex is not None
    assert latex.value == "tectonic"
```

**Step 3: Run tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_seed.py -v
```

Expected output:

```
tests/test_seed.py::test_seed_populates_all_tables PASSED
tests/test_seed.py::test_seed_is_idempotent PASSED
tests/test_seed.py::test_seed_cv_variants_have_all_project_ids PASSED
tests/test_seed.py::test_seed_experience_sections PASSED
tests/test_seed.py::test_seed_settings_values PASSED
```

**Commit:**

```bash
git add seed.py tests/test_seed.py
git commit -m "feat: add seed script with projects, experiences, settings, and base CV variants"
```

---

### Task 4: Base HTML template and dashboard

**Files:**
- Modify: `app/templates/base.html`
- Modify: `app/templates/dashboard.html`
- Modify: `app/main.py`
- Create: `tests/test_dashboard.py`

**Step 1: Write `app/templates/base.html`**

```html
<!-- /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/base.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}CV Maker{% endblock %}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/htmx.org@1.9.12"></script>
    <link rel="stylesheet" href="/static/app.css">
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="flex min-h-screen">
        <!-- Sidebar -->
        <aside class="w-64 bg-slate-800 text-white flex-shrink-0 fixed h-full">
            <div class="p-6">
                <h1 class="text-xl font-bold tracking-tight">CV Maker</h1>
                <p class="text-slate-400 text-sm mt-1">Job Application Tracker</p>
            </div>
            <nav class="mt-2">
                {% set nav_items = [
                    ("/", "Dashboard", "M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-4 0h4"),
                    ("/applications", "Applications", "M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"),
                    ("/cv-builder", "CV Builder", "M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2"),
                    ("/cover-letters", "Cover Letters", "M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"),
                    ("/settings", "Settings", "M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"),
                ] %}
                {% for href, label, icon_path in nav_items %}
                <a href="{{ href }}"
                   class="flex items-center px-6 py-3 text-sm font-medium transition-colors
                          {% if request.url.path == href %}
                              bg-slate-700 text-white border-r-2 border-blue-400
                          {% else %}
                              text-slate-300 hover:bg-slate-700 hover:text-white
                          {% endif %}">
                    <svg class="w-5 h-5 mr-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="{{ icon_path }}"/>
                    </svg>
                    {{ label }}
                </a>
                {% endfor %}
            </nav>
        </aside>

        <!-- Main content -->
        <main class="flex-1 ml-64 p-8">
            {% block content %}{% endblock %}
        </main>
    </div>
</body>
</html>
```

**Step 2: Write `app/templates/dashboard.html`**

```html
<!-- /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/dashboard.html -->
{% extends "base.html" %}
{% block title %}Dashboard - CV Maker{% endblock %}
{% block content %}
<div class="max-w-7xl mx-auto">
    <div class="flex items-center justify-between mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Dashboard</h1>
        <a href="/applications/new"
           class="inline-flex items-center px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors">
            <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            New Application
        </a>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <!-- Total Applications -->
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <div class="flex items-center">
                <div class="p-3 bg-blue-50 rounded-lg">
                    <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                              d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                    </svg>
                </div>
                <div class="ml-4">
                    <p class="text-sm font-medium text-gray-500">Total Applications</p>
                    <p class="text-2xl font-bold text-gray-900">{{ stats.total }}</p>
                </div>
            </div>
        </div>

        <!-- Active -->
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <div class="flex items-center">
                <div class="p-3 bg-green-50 rounded-lg">
                    <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                              d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
                    </svg>
                </div>
                <div class="ml-4">
                    <p class="text-sm font-medium text-gray-500">Active</p>
                    <p class="text-2xl font-bold text-gray-900">{{ stats.active }}</p>
                </div>
            </div>
        </div>

        <!-- Ghosted -->
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <div class="flex items-center">
                <div class="p-3 bg-red-50 rounded-lg">
                    <svg class="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                              d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"/>
                    </svg>
                </div>
                <div class="ml-4">
                    <p class="text-sm font-medium text-gray-500">Ghosted</p>
                    <p class="text-2xl font-bold text-gray-900">{{ stats.ghosted }}</p>
                </div>
            </div>
        </div>

        <!-- Interviews Scheduled -->
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <div class="flex items-center">
                <div class="p-3 bg-purple-50 rounded-lg">
                    <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                              d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                    </svg>
                </div>
                <div class="ml-4">
                    <p class="text-sm font-medium text-gray-500">Interviews Scheduled</p>
                    <p class="text-2xl font-bold text-gray-900">{{ stats.interviews }}</p>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

**Step 3: Update `app/main.py` to query stats from the database**

Replace the entire `app/main.py` with:

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/app/main.py
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

load_dotenv()

from app.database import Base, engine, get_db
import app.models  # noqa: F401 — ensure models are registered with Base
from app.models import Application, ApplicationStatus

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CV Maker")

# Paths
APP_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"

# Mount static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    total = db.query(Application).count()

    active = (
        db.query(Application)
        .filter(
            Application.status.in_([
                ApplicationStatus.APPLIED,
                ApplicationStatus.REPLIED,
                ApplicationStatus.INTERVIEWING,
            ])
        )
        .count()
    )

    ghosted = (
        db.query(Application)
        .filter(Application.status == ApplicationStatus.GHOSTED)
        .count()
    )

    interviews = (
        db.query(Application)
        .filter(Application.status == ApplicationStatus.INTERVIEWING)
        .count()
    )

    stats = {
        "total": total,
        "active": active,
        "ghosted": ghosted,
        "interviews": interviews,
    }

    return templates.TemplateResponse("dashboard.html", {"request": request, "stats": stats})
```

**Step 4: Write `tests/test_dashboard.py`**

```python
# /Users/andyg/Facultate/Antigravity/CV_Maker/tests/test_dashboard.py
from datetime import date

from app.models import Application, ApplicationStatus


def test_dashboard_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard" in response.text


def test_dashboard_contains_stat_cards(client):
    response = client.get("/")
    html = response.text
    assert "Total Applications" in html
    assert "Active" in html
    assert "Ghosted" in html
    assert "Interviews Scheduled" in html


def test_dashboard_contains_new_application_button(client):
    response = client.get("/")
    assert "/applications/new" in response.text
    assert "New Application" in response.text


def test_dashboard_stats_reflect_data(client, db):
    # Add some applications with various statuses
    apps = [
        Application(company="A", role="Dev", status=ApplicationStatus.APPLIED),
        Application(company="B", role="Dev", status=ApplicationStatus.INTERVIEWING),
        Application(company="C", role="Dev", status=ApplicationStatus.GHOSTED),
        Application(company="D", role="Dev", status=ApplicationStatus.DRAFT),
        Application(company="E", role="Dev", status=ApplicationStatus.REPLIED),
    ]
    for a in apps:
        db.add(a)
    db.commit()

    response = client.get("/")
    html = response.text

    # Total: 5, Active: 3 (applied + interviewing + replied), Ghosted: 1, Interviews: 1
    # We check that the numbers appear in the HTML.
    # Since the numbers appear inside <p> tags, we look for the values.
    assert ">5<" in html  # total
    assert ">3<" in html  # active
    assert ">1<" in html  # ghosted (and interviews, both are 1)


def test_dashboard_sidebar_links(client):
    response = client.get("/")
    html = response.text
    assert 'href="/"' in html
    assert 'href="/applications"' in html
    assert 'href="/cv-builder"' in html
    assert 'href="/cover-letters"' in html
    assert 'href="/settings"' in html
```

**Step 5: Run all tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/ -v
```

Expected output:

```
tests/test_scaffold.py::test_homepage_returns_200 PASSED
tests/test_models.py::test_create_project PASSED
tests/test_models.py::test_create_experience PASSED
tests/test_models.py::test_create_cv_variant PASSED
tests/test_models.py::test_create_application PASSED
tests/test_models.py::test_create_communication PASSED
tests/test_models.py::test_create_cover_letter PASSED
tests/test_models.py::test_create_settings PASSED
tests/test_models.py::test_application_communication_cascade_delete PASSED
tests/test_seed.py::test_seed_populates_all_tables PASSED
tests/test_seed.py::test_seed_is_idempotent PASSED
tests/test_seed.py::test_seed_cv_variants_have_all_project_ids PASSED
tests/test_seed.py::test_seed_experience_sections PASSED
tests/test_seed.py::test_seed_settings_values PASSED
tests/test_dashboard.py::test_dashboard_returns_200 PASSED
tests/test_dashboard.py::test_dashboard_contains_stat_cards PASSED
tests/test_dashboard.py::test_dashboard_contains_new_application_button PASSED
tests/test_dashboard.py::test_dashboard_stats_reflect_data PASSED
tests/test_dashboard.py::test_dashboard_sidebar_links PASSED
```

**Commit:**

```bash
git add app/templates/base.html app/templates/dashboard.html app/main.py tests/test_dashboard.py
git commit -m "feat: add base HTML template with sidebar nav and dashboard with live stats from DB"
```

### Task 5: Applications list + create

**Files:**
- Create: `app/routes/applications.py`
- Create: `app/templates/applications/list.html`
- Create: `app/templates/applications/form.html`
- Modify: `app/main.py`
- Test: `tests/test_applications.py`

**Step 1: Write tests first in `tests/test_applications.py`**

```python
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
```

**Step 2: Verify the `db_session` fixture exists in `tests/conftest.py`. If not present, add it.**

Check if `conftest.py` already provides a `db_session` fixture. If the existing `client` fixture creates a DB session override, we need to expose it as a separate fixture too.

```python
# Add to tests/conftest.py (only if db_session fixture is missing)

@pytest.fixture
def db_session(client):
    """Return the database session used by the test client."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Step 3: Run tests — expect failures (RED phase)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v
```

Expected output: all tests FAIL (routes and templates don't exist yet).

**Step 4: Create `app/routes/applications.py`**

```python
# app/routes/applications.py
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, ApplicationStatus

router = APIRouter()

GHOSTING_THRESHOLD_DEFAULT = 14  # days


def _get_ghosting_threshold(db: Session) -> int:
    """Read ghosting threshold from Settings table if it exists, else use default."""
    try:
        from app.models import Settings
        setting = db.query(Settings).filter_by(key="ghosting_threshold").first()
        if setting:
            return int(setting.value)
    except Exception:
        pass
    return GHOSTING_THRESHOLD_DEFAULT


def _days_since(d: Optional[date]) -> Optional[int]:
    if d is None:
        return None
    delta = date.today() - d
    return delta.days


STATUS_COLORS = {
    ApplicationStatus.DRAFT: "gray",
    ApplicationStatus.APPLIED: "blue",
    ApplicationStatus.REPLIED: "indigo",
    ApplicationStatus.INTERVIEWING: "yellow",
    ApplicationStatus.OFFER: "green",
    ApplicationStatus.REJECTED: "red",
    ApplicationStatus.GHOSTED: "zinc",
}


@router.get("/applications", response_class=HTMLResponse)
def list_applications(request: Request, db: Session = Depends(get_db)):
    applications = (
        db.query(Application)
        .order_by(Application.applied_date.desc())
        .all()
    )

    ghosting_threshold = _get_ghosting_threshold(db)

    app_data = []
    for app in applications:
        days_since_activity = _days_since(app.last_activity_date)
        is_stale = (
            days_since_activity is not None
            and days_since_activity > ghosting_threshold
            and app.status
            not in (
                ApplicationStatus.OFFER,
                ApplicationStatus.REJECTED,
                ApplicationStatus.GHOSTED,
            )
        )
        app_data.append(
            {
                "app": app,
                "days_since_activity": days_since_activity,
                "is_stale": is_stale,
                "status_color": STATUS_COLORS.get(app.status, "gray"),
            }
        )

    return request.app.state.templates.TemplateResponse(
        "applications/list.html",
        {
            "request": request,
            "applications": app_data,
            "statuses": list(ApplicationStatus),
            "status_colors": STATUS_COLORS,
        },
    )


@router.get("/applications/new", response_class=HTMLResponse)
def new_application(request: Request):
    return request.app.state.templates.TemplateResponse(
        "applications/form.html",
        {
            "request": request,
            "application": None,
            "today": date.today().isoformat(),
        },
    )


@router.post("/applications")
def create_application(
    request: Request,
    company: str = Form(...),
    role: str = Form(...),
    job_url: str = Form(""),
    job_description: str = Form(""),
    applied_date: str = Form(""),
    notes: str = Form(""),
    db: Session = Depends(get_db),
):
    if not company.strip() or not role.strip():
        return RedirectResponse(url="/applications/new", status_code=303)

    parsed_date = None
    if applied_date:
        try:
            parsed_date = date.fromisoformat(applied_date)
        except ValueError:
            parsed_date = None

    application = Application(
        company=company.strip(),
        role=role.strip(),
        job_url=job_url.strip() or None,
        job_description=job_description.strip() or None,
        status=ApplicationStatus.DRAFT,
        applied_date=parsed_date,
        last_activity_date=parsed_date or date.today(),
        notes=notes.strip() or None,
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    return RedirectResponse(
        url=f"/applications/{application.id}", status_code=303
    )
```

**Step 5: Create `app/templates/applications/list.html`**

```html
{# app/templates/applications/list.html #}
{% extends "base.html" %}

{% block title %}Applications{% endblock %}

{% block content %}
<div class="max-w-7xl mx-auto px-4 py-8">
  <div class="flex justify-between items-center mb-6">
    <h1 class="text-2xl font-bold text-gray-900">Applications</h1>
    <a href="/applications/new"
       class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700">
      + New Application
    </a>
  </div>

  {% if applications %}
  <div class="overflow-x-auto bg-white shadow rounded-lg">
    <table class="min-w-full divide-y divide-gray-200">
      <thead class="bg-gray-50">
        <tr>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Company</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Applied</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Last Activity</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Match</th>
          <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Link</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-gray-200">
        {% for item in applications %}
        <tr class="{% if item.is_stale %}bg-red-50{% else %}hover:bg-gray-50{% endif %}">
          <td class="px-4 py-3">
            <a href="/applications/{{ item.app.id }}" class="text-indigo-600 hover:underline font-medium">
              {{ item.app.company }}
            </a>
          </td>
          <td class="px-4 py-3 text-sm text-gray-700">{{ item.app.role }}</td>
          <td class="px-4 py-3" id="status-badge-{{ item.app.id }}">
            <select
              hx-post="/applications/{{ item.app.id }}/status"
              hx-target="#status-badge-{{ item.app.id }}"
              hx-swap="outerHTML"
              name="status"
              class="text-xs font-semibold rounded-full px-2 py-1 border-0 bg-{{ item.status_color }}-100 text-{{ item.status_color }}-800 cursor-pointer">
              {% for s in statuses %}
              <option value="{{ s.value }}" {% if s == item.app.status %}selected{% endif %}>
                {{ s.value | capitalize }}
              </option>
              {% endfor %}
            </select>
          </td>
          <td class="px-4 py-3 text-sm text-gray-600">
            {{ item.app.applied_date.strftime('%Y-%m-%d') if item.app.applied_date else '—' }}
          </td>
          <td class="px-4 py-3 text-sm {% if item.is_stale %}text-red-600 font-semibold{% else %}text-gray-600{% endif %}">
            {% if item.days_since_activity is not none %}
              {{ item.days_since_activity }}d ago
            {% else %}
              —
            {% endif %}
          </td>
          <td class="px-4 py-3 text-sm">
            {% if item.app.match_pct is not none %}
              <span class="{% if item.app.match_pct >= 70 %}text-green-700{% elif item.app.match_pct >= 40 %}text-amber-600{% else %}text-red-600{% endif %} font-semibold">
                {{ item.app.match_pct }}%
              </span>
            {% else %}
              —
            {% endif %}
          </td>
          <td class="px-4 py-3 text-sm">
            {% if item.app.job_url %}
              <a href="{{ item.app.job_url }}" target="_blank" rel="noopener"
                 class="text-indigo-500 hover:underline">View</a>
            {% else %}
              —
            {% endif %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
  {% else %}
  <div class="text-center py-12 bg-white shadow rounded-lg">
    <p class="text-gray-500 mb-4">No applications yet.</p>
    <a href="/applications/new"
       class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700">
      Create your first application
    </a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

**Step 6: Create `app/templates/applications/form.html`**

```html
{# app/templates/applications/form.html #}
{% extends "base.html" %}

{% block title %}New Application{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto px-4 py-8">
  <h1 class="text-2xl font-bold text-gray-900 mb-6">New Application</h1>

  <form action="/applications" method="post" class="space-y-6 bg-white shadow rounded-lg p-6">
    <div>
      <label for="company" class="block text-sm font-medium text-gray-700">Company <span class="text-red-500">*</span></label>
      <input type="text" name="company" id="company" required
             class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
             placeholder="e.g. Acme Corp">
    </div>

    <div>
      <label for="role" class="block text-sm font-medium text-gray-700">Role <span class="text-red-500">*</span></label>
      <input type="text" name="role" id="role" required
             class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
             placeholder="e.g. Backend Developer">
    </div>

    <div>
      <label for="job_url" class="block text-sm font-medium text-gray-700">Job URL</label>
      <input type="url" name="job_url" id="job_url"
             class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
             placeholder="https://...">
    </div>

    <div>
      <label for="job_description" class="block text-sm font-medium text-gray-700">Job Description</label>
      <textarea name="job_description" id="job_description" rows="6"
                class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
                placeholder="Paste the job description here..."></textarea>
    </div>

    <div>
      <label for="applied_date" class="block text-sm font-medium text-gray-700">Applied Date</label>
      <input type="date" name="applied_date" id="applied_date" value="{{ today }}"
             class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm">
    </div>

    <div>
      <label for="notes" class="block text-sm font-medium text-gray-700">Notes</label>
      <textarea name="notes" id="notes" rows="3"
                class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
                placeholder="Any notes about this application..."></textarea>
    </div>

    <div class="flex justify-end space-x-3">
      <a href="/applications"
         class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50">
        Cancel
      </a>
      <button type="submit"
              class="px-4 py-2 text-sm font-medium text-white bg-indigo-600 border border-transparent rounded-md hover:bg-indigo-700">
        Create Application
      </button>
    </div>
  </form>
</div>
{% endblock %}
```

**Step 7: Register the router in `app/main.py`**

Add the following import and include to `app/main.py`:

```python
from app.routes.applications import router as applications_router

app.include_router(applications_router)
```

**Step 8: Run tests — expect all to pass (GREEN phase)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v
```

Expected output:

```
tests/test_applications.py::test_get_applications_returns_200 PASSED
tests/test_applications.py::test_get_applications_new_returns_200 PASSED
tests/test_applications.py::test_post_applications_creates_and_redirects PASSED
tests/test_applications.py::test_post_applications_missing_required_fields PASSED
tests/test_applications.py::test_get_applications_lists_existing PASSED
```

**Commit:**

```bash
git add app/routes/applications.py app/templates/applications/list.html app/templates/applications/form.html app/main.py tests/test_applications.py
git commit -m "feat: applications list and create with TDD tests"
```

---

### Task 6: Application detail page

**Files:**
- Modify: `app/routes/applications.py`
- Create: `app/templates/applications/detail.html`
- Create: `app/templates/applications/_status_badge.html`
- Modify: `tests/test_applications.py`

**Step 1: Add tests to `tests/test_applications.py`**

Append the following tests:

```python
# Append to tests/test_applications.py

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
```

**Step 2: Run tests — expect new tests to fail (RED)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v -k "detail or status or notes or delete"
```

Expected: FAIL for all new tests.

**Step 3: Add detail, status, notes, and delete routes to `app/routes/applications.py`**

Append to `app/routes/applications.py`:

```python
from fastapi import HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse


@router.get("/applications/{application_id}", response_class=HTMLResponse)
def get_application(
    application_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    status_color = STATUS_COLORS.get(application.status, "gray")

    match_color = "gray"
    if application.match_pct is not None:
        if application.match_pct >= 70:
            match_color = "green"
        elif application.match_pct >= 40:
            match_color = "amber"
        else:
            match_color = "red"

    pipeline = ["draft", "applied", "replied", "interviewing"]
    terminal = ["offer", "rejected", "ghosted"]
    current_status = application.status.value

    return request.app.state.templates.TemplateResponse(
        "applications/detail.html",
        {
            "request": request,
            "application": application,
            "statuses": list(ApplicationStatus),
            "status_color": status_color,
            "status_colors": STATUS_COLORS,
            "match_color": match_color,
            "pipeline": pipeline,
            "terminal": terminal,
            "current_status": current_status,
        },
    )


@router.post("/applications/{application_id}/status", response_class=HTMLResponse)
def update_application_status(
    application_id: int,
    request: Request,
    status: str = Form(...),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    try:
        new_status = ApplicationStatus(status)
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid status")

    application.status = new_status
    application.last_activity_date = date.today()
    db.commit()

    status_color = STATUS_COLORS.get(new_status, "gray")

    return request.app.state.templates.TemplateResponse(
        "applications/_status_badge.html",
        {
            "request": request,
            "application": application,
            "statuses": list(ApplicationStatus),
            "status_color": status_color,
        },
    )


@router.post("/applications/{application_id}/notes")
def update_application_notes(
    application_id: int,
    notes: str = Form(""),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    application.notes = notes.strip() or None
    application.last_activity_date = date.today()
    db.commit()

    return HTMLResponse(content="OK", status_code=200)


@router.delete("/applications/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(application)
    db.commit()

    return RedirectResponse(url="/applications", status_code=303)
```

Note: ensure `HTTPException` is imported at the top of the file. Merge the import line:

```python
from fastapi import APIRouter, Depends, Form, HTTPException, Request
```

**Step 4: Create `app/templates/applications/_status_badge.html`**

```html
{# app/templates/applications/_status_badge.html #}
<td class="px-4 py-3" id="status-badge-{{ application.id }}">
  <select
    hx-post="/applications/{{ application.id }}/status"
    hx-target="#status-badge-{{ application.id }}"
    hx-swap="outerHTML"
    name="status"
    class="text-xs font-semibold rounded-full px-2 py-1 border-0 bg-{{ status_color }}-100 text-{{ status_color }}-800 cursor-pointer">
    {% for s in statuses %}
    <option value="{{ s.value }}" {% if s == application.status %}selected{% endif %}>
      {{ s.value | capitalize }}
    </option>
    {% endfor %}
  </select>
</td>
```

**Step 5: Create `app/templates/applications/detail.html`**

```html
{# app/templates/applications/detail.html #}
{% extends "base.html" %}

{% block title %}{{ application.company }} — {{ application.role }}{% endblock %}

{% block content %}
<div class="max-w-5xl mx-auto px-4 py-8">

  {# ── Header ── #}
  <div class="flex items-start justify-between mb-6">
    <div>
      <h1 class="text-2xl font-bold text-gray-900">{{ application.company }}</h1>
      <p class="text-lg text-gray-600">{{ application.role }}</p>
      {% if application.job_url %}
        <a href="{{ application.job_url }}" target="_blank" rel="noopener"
           class="text-indigo-600 hover:underline text-sm">View Job Posting &rarr;</a>
      {% endif %}
    </div>
    <div class="flex items-center space-x-3">
      {% if application.match_pct is not none %}
        <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-{{ match_color }}-100 text-{{ match_color }}-800"
              title="{{ application.match_reasoning or '' }}">
          {{ application.match_pct }}% match
        </span>
      {% endif %}
      <button hx-delete="/applications/{{ application.id }}"
              hx-confirm="Delete this application?"
              hx-target="body"
              class="px-3 py-1 text-sm text-red-600 border border-red-300 rounded-md hover:bg-red-50">
        Delete
      </button>
    </div>
  </div>

  {# ── Status Stepper ── #}
  <div class="mb-8 bg-white shadow rounded-lg p-4">
    <div class="flex items-center space-x-2">
      {% for step in pipeline %}
        <div class="flex items-center">
          <span class="inline-flex items-center justify-center w-8 h-8 rounded-full text-xs font-bold
            {% if current_status == step %}bg-indigo-600 text-white
            {% elif pipeline.index(step) < pipeline.index(current_status) if current_status in pipeline else false %}bg-indigo-200 text-indigo-800
            {% else %}bg-gray-200 text-gray-500{% endif %}">
            {{ loop.index }}
          </span>
          <span class="ml-1 text-xs {% if current_status == step %}font-bold text-indigo-700{% else %}text-gray-500{% endif %}">
            {{ step | capitalize }}
          </span>
        </div>
        {% if not loop.last %}
          <div class="flex-1 h-0.5 bg-gray-300 mx-1"></div>
        {% endif %}
      {% endfor %}

      <div class="flex-1 h-0.5 bg-gray-300 mx-1"></div>

      {% for step in terminal %}
        <span class="inline-flex items-center px-2 py-1 rounded text-xs
          {% if current_status == step %}bg-{{ status_colors[application.status] }}-200 text-{{ status_colors[application.status] }}-800 font-bold
          {% else %}bg-gray-100 text-gray-400{% endif %}">
          {{ step | capitalize }}
        </span>
      {% endfor %}
    </div>

    {# Status dropdown #}
    <div class="mt-4" id="detail-status-badge">
      <label class="text-sm font-medium text-gray-700 mr-2">Status:</label>
      <select
        hx-post="/applications/{{ application.id }}/status"
        hx-target="#detail-status-badge"
        hx-swap="innerHTML"
        name="status"
        class="text-sm rounded-md border-gray-300 px-2 py-1">
        {% for s in statuses %}
        <option value="{{ s.value }}" {% if s == application.status %}selected{% endif %}>
          {{ s.value | capitalize }}
        </option>
        {% endfor %}
      </select>
    </div>
  </div>

  {# ── Two-column layout ── #}
  <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">

    {# Left column (2/3) #}
    <div class="lg:col-span-2 space-y-6">

      {# Job description (collapsible) #}
      <div class="bg-white shadow rounded-lg">
        <button type="button"
                onclick="document.getElementById('jd-body').classList.toggle('hidden')"
                class="w-full px-4 py-3 text-left text-sm font-semibold text-gray-700 flex justify-between items-center">
          Job Description
          <span class="text-gray-400">&#9660;</span>
        </button>
        <div id="jd-body" class="px-4 pb-4 {% if not application.job_description %}hidden{% endif %}">
          <pre class="whitespace-pre-wrap text-sm text-gray-600 max-h-96 overflow-y-auto">{{ application.job_description or 'No description provided.' }}</pre>
        </div>
      </div>

      {# Notes (auto-save) #}
      <div class="bg-white shadow rounded-lg p-4">
        <label for="notes" class="block text-sm font-semibold text-gray-700 mb-2">Notes</label>
        <textarea id="notes" name="notes" rows="4"
                  hx-post="/applications/{{ application.id }}/notes"
                  hx-trigger="blur"
                  hx-swap="none"
                  class="w-full rounded-md border-gray-300 shadow-sm text-sm focus:border-indigo-500 focus:ring-indigo-500">{{ application.notes or '' }}</textarea>
        <p class="text-xs text-gray-400 mt-1">Auto-saves on blur.</p>
      </div>
    </div>

    {# Right column (1/3) #}
    <div class="space-y-6">

      {# CV variant #}
      <div class="bg-white shadow rounded-lg p-4">
        <h3 class="text-sm font-semibold text-gray-700 mb-2">CV Used</h3>
        {% if application.cv_variant %}
          <p class="text-sm text-gray-800">{{ application.cv_variant.name }}</p>
          {% if application.cv_variant.pdf_path %}
            <a href="/uploads/{{ application.cv_variant.pdf_path }}" target="_blank"
               class="text-indigo-600 text-sm hover:underline">Download PDF</a>
          {% endif %}
          <a href="/cv-variants/{{ application.cv_variant.id }}/edit"
             class="block mt-2 text-sm text-indigo-600 hover:underline">Edit CV</a>
        {% else %}
          <p class="text-sm text-gray-400">No CV linked.</p>
          <a href="/cv-builder/new?application_id={{ application.id }}"
             class="block mt-2 text-sm text-indigo-600 hover:underline">Create CV for this job</a>
        {% endif %}
      </div>

      {# Cover letter #}
      <div class="bg-white shadow rounded-lg p-4">
        <h3 class="text-sm font-semibold text-gray-700 mb-2">Cover Letter</h3>
        {% if application.cover_letter %}
          <p class="text-sm text-gray-800">{{ application.cover_letter.name }}</p>
        {% else %}
          <p class="text-sm text-gray-400">No cover letter linked.</p>
        {% endif %}
      </div>

      {# Analyze button (placeholder) #}
      <div class="bg-white shadow rounded-lg p-4">
        <button disabled
                class="w-full px-4 py-2 text-sm font-medium text-white bg-gray-400 rounded-md cursor-not-allowed">
          Analyze with Claude (coming soon)
        </button>
      </div>
    </div>
  </div>

  {# ── Communications ── #}
  <div class="bg-white shadow rounded-lg p-4" id="communications-section"
       hx-get="/applications/{{ application.id }}/communications"
       hx-trigger="load"
       hx-swap="innerHTML">
    <p class="text-sm text-gray-400">Loading communications...</p>
  </div>

  {# ── Back link ── #}
  <div class="mt-6">
    <a href="/applications" class="text-sm text-indigo-600 hover:underline">&larr; Back to Applications</a>
  </div>
</div>
{% endblock %}
```

**Step 6: Run tests — expect all to pass (GREEN)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v
```

Expected output:

```
tests/test_applications.py::test_get_applications_returns_200 PASSED
tests/test_applications.py::test_get_applications_new_returns_200 PASSED
tests/test_applications.py::test_post_applications_creates_and_redirects PASSED
tests/test_applications.py::test_post_applications_missing_required_fields PASSED
tests/test_applications.py::test_get_applications_lists_existing PASSED
tests/test_applications.py::test_get_application_detail_returns_200 PASSED
tests/test_applications.py::test_get_application_detail_404_for_missing PASSED
tests/test_applications.py::test_post_application_status_updates PASSED
tests/test_applications.py::test_post_application_notes_updates PASSED
tests/test_applications.py::test_delete_application_redirects PASSED
```

**Commit:**

```bash
git add app/routes/applications.py app/templates/applications/detail.html app/templates/applications/_status_badge.html tests/test_applications.py
git commit -m "feat: application detail page with status update, notes auto-save, and delete"
```

---

### Task 7: Communications (file attachment)

**Files:**
- Modify: `app/routes/applications.py`
- Create: `app/templates/applications/_communications.html`
- Modify: `app/main.py`
- Test: `tests/test_applications.py`

**Step 1: Add tests to `tests/test_applications.py`**

Append the following:

```python
# Append to tests/test_applications.py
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
```

**Step 2: Run tests — expect new tests to fail (RED)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v -k "communication"
```

Expected: FAIL.

**Step 3: Add communication routes to `app/routes/applications.py`**

Add the following imports at the top of the file:

```python
import os
import shutil
from fastapi import File, UploadFile
from app.models import Communication
```

Append the following routes:

```python
@router.get("/applications/{application_id}/communications", response_class=HTMLResponse)
def get_communications(
    application_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    communications = sorted(
        application.communications, key=lambda c: c.date or date.min, reverse=True
    )

    return request.app.state.templates.TemplateResponse(
        "applications/_communications.html",
        {
            "request": request,
            "application": application,
            "communications": communications,
        },
    )


UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "uploads")


@router.post("/applications/{application_id}/communications", response_class=HTMLResponse)
def create_communication(
    application_id: int,
    request: Request,
    date_field: str = Form("", alias="date"),
    subject: str = Form(""),
    notes: str = Form(""),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    # Handle date field — FastAPI Form alias doesn't always work, so also accept "date"
    comm_date = None
    if date_field:
        try:
            comm_date = date.fromisoformat(date_field)
        except ValueError:
            comm_date = date.today()
    else:
        comm_date = date.today()

    file_path = None
    if file and file.filename:
        app_upload_dir = os.path.join(UPLOAD_DIR, str(application_id))
        os.makedirs(app_upload_dir, exist_ok=True)
        dest = os.path.join(app_upload_dir, file.filename)
        with open(dest, "wb") as f:
            content = file.file.read()
            f.write(content)
        file_path = f"{application_id}/{file.filename}"

    comm = Communication(
        application_id=application_id,
        date=comm_date,
        subject=subject.strip() or None,
        file_path=file_path,
        notes=notes.strip() or None,
    )
    db.add(comm)
    application.last_activity_date = date.today()
    db.commit()

    communications = sorted(
        application.communications, key=lambda c: c.date or date.min, reverse=True
    )

    return request.app.state.templates.TemplateResponse(
        "applications/_communications.html",
        {
            "request": request,
            "application": application,
            "communications": communications,
        },
    )
```

Note: the `date` Form parameter conflicts with the Python `date` import. To fix this, rename the form parameter:

In the `create_communication` function signature, use a different parameter name and extract it manually. Replace the function signature:

```python
@router.post("/applications/{application_id}/communications", response_class=HTMLResponse)
async def create_communication(
    application_id: int,
    request: Request,
    subject: str = Form(""),
    notes: str = Form(""),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    form_data = await request.form()
    date_str = form_data.get("date", "")

    comm_date = None
    if date_str:
        try:
            comm_date = date.fromisoformat(date_str)
        except ValueError:
            comm_date = date.today()
    else:
        comm_date = date.today()

    file_path = None
    if file and file.filename:
        app_upload_dir = os.path.join(UPLOAD_DIR, str(application_id))
        os.makedirs(app_upload_dir, exist_ok=True)
        dest = os.path.join(app_upload_dir, file.filename)
        with open(dest, "wb") as f:
            content = await file.read()
            f.write(content)
        file_path = f"{application_id}/{file.filename}"

    comm = Communication(
        application_id=application_id,
        date=comm_date,
        subject=subject.strip() or None,
        file_path=file_path,
        notes=notes.strip() or None,
    )
    db.add(comm)
    application.last_activity_date = date.today()
    db.commit()

    communications = sorted(
        application.communications, key=lambda c: c.date or date.min, reverse=True
    )

    return request.app.state.templates.TemplateResponse(
        "applications/_communications.html",
        {
            "request": request,
            "application": application,
            "communications": communications,
        },
    )
```

**Step 4: Create `app/templates/applications/_communications.html`**

```html
{# app/templates/applications/_communications.html #}
<h3 class="text-lg font-semibold text-gray-800 mb-4">Communications</h3>

{% if communications %}
<div class="overflow-x-auto mb-6">
  <table class="min-w-full divide-y divide-gray-200">
    <thead class="bg-gray-50">
      <tr>
        <th class="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
        <th class="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Subject</th>
        <th class="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">File</th>
        <th class="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Notes</th>
      </tr>
    </thead>
    <tbody class="divide-y divide-gray-200">
      {% for comm in communications %}
      <tr class="hover:bg-gray-50">
        <td class="px-3 py-2 text-sm text-gray-600">
          {{ comm.date.strftime('%Y-%m-%d') if comm.date else '—' }}
        </td>
        <td class="px-3 py-2 text-sm text-gray-800">{{ comm.subject or '—' }}</td>
        <td class="px-3 py-2 text-sm">
          {% if comm.file_path %}
            <a href="/uploads/{{ comm.file_path }}" target="_blank"
               class="text-indigo-600 hover:underline">Download</a>
          {% else %}
            —
          {% endif %}
        </td>
        <td class="px-3 py-2 text-sm text-gray-600">{{ comm.notes or '—' }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% else %}
<p class="text-sm text-gray-400 mb-6">No communications recorded yet.</p>
{% endif %}

{# Upload form #}
<div class="border-t pt-4">
  <h4 class="text-sm font-semibold text-gray-700 mb-3">Add Communication</h4>
  <form hx-post="/applications/{{ application.id }}/communications"
        hx-target="#communications-section"
        hx-swap="innerHTML"
        hx-encoding="multipart/form-data"
        class="space-y-3">
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
      <div>
        <label for="comm-date" class="block text-xs font-medium text-gray-600">Date</label>
        <input type="date" name="date" id="comm-date"
               value="{{ today if today is defined else '' }}"
               class="mt-1 block w-full rounded-md border-gray-300 shadow-sm text-sm focus:border-indigo-500 focus:ring-indigo-500">
      </div>
      <div>
        <label for="comm-subject" class="block text-xs font-medium text-gray-600">Subject</label>
        <input type="text" name="subject" id="comm-subject"
               class="mt-1 block w-full rounded-md border-gray-300 shadow-sm text-sm focus:border-indigo-500 focus:ring-indigo-500"
               placeholder="e.g. Application Email, Phone Screen">
      </div>
    </div>
    <div>
      <label for="comm-file" class="block text-xs font-medium text-gray-600">Attach File</label>
      <input type="file" name="file" id="comm-file"
             class="mt-1 block w-full text-sm text-gray-500 file:mr-4 file:py-1 file:px-3 file:rounded-md file:border-0 file:text-sm file:font-medium file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100">
    </div>
    <div>
      <label for="comm-notes" class="block text-xs font-medium text-gray-600">Notes</label>
      <textarea name="notes" id="comm-notes" rows="2"
                class="mt-1 block w-full rounded-md border-gray-300 shadow-sm text-sm focus:border-indigo-500 focus:ring-indigo-500"
                placeholder="Any notes about this communication..."></textarea>
    </div>
    <button type="submit"
            class="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700">
      Add Communication
    </button>
  </form>
</div>
```

**Step 5: Mount static uploads directory in `app/main.py`**

Add the following to `app/main.py` after the app is created:

```python
import os
from starlette.staticfiles import StaticFiles

uploads_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
```

**Step 6: Run tests — expect all to pass (GREEN)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_applications.py -v
```

Expected output:

```
tests/test_applications.py::test_get_applications_returns_200 PASSED
tests/test_applications.py::test_get_applications_new_returns_200 PASSED
tests/test_applications.py::test_post_applications_creates_and_redirects PASSED
tests/test_applications.py::test_post_applications_missing_required_fields PASSED
tests/test_applications.py::test_get_applications_lists_existing PASSED
tests/test_applications.py::test_get_application_detail_returns_200 PASSED
tests/test_applications.py::test_get_application_detail_404_for_missing PASSED
tests/test_applications.py::test_post_application_status_updates PASSED
tests/test_applications.py::test_post_application_notes_updates PASSED
tests/test_applications.py::test_delete_application_redirects PASSED
tests/test_applications.py::test_get_communications_returns_200 PASSED
tests/test_applications.py::test_post_communication_with_file PASSED
tests/test_applications.py::test_post_communication_without_file PASSED
```

**Commit:**

```bash
git add app/routes/applications.py app/templates/applications/_communications.html app/main.py tests/test_applications.py
git commit -m "feat: communications with file upload for applications"
```

---

### Task 8: CV Variants list + create

**Files:**
- Create: `app/routes/cv_builder.py`
- Create: `app/templates/cv_builder/list.html`
- Create: `app/templates/cv_builder/edit.html`
- Modify: `app/main.py`
- Test: `tests/test_cv_builder.py`

**Step 1: Write tests in `tests/test_cv_builder.py`**

```python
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
```

**Step 2: Run tests — expect failures (RED)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_cv_builder.py -v
```

Expected: all FAIL.

**Step 3: Create `app/routes/cv_builder.py`**

```python
# app/routes/cv_builder.py
import json
from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CVVariant

router = APIRouter()


@router.get("/cv-builder", response_class=HTMLResponse)
def list_cv_variants(request: Request, db: Session = Depends(get_db)):
    variants = (
        db.query(CVVariant)
        .order_by(CVVariant.created_at.desc())
        .all()
    )
    return request.app.state.templates.TemplateResponse(
        "cv_builder/list.html",
        {
            "request": request,
            "variants": variants,
        },
    )


@router.get("/cv-builder/new", response_class=HTMLResponse)
def new_cv_variant(
    request: Request,
    application_id: Optional[int] = None,
):
    return request.app.state.templates.TemplateResponse(
        "cv_builder/edit.html",
        {
            "request": request,
            "variant": None,
            "application_id": application_id,
            "is_new": True,
        },
    )


@router.post("/cv-builder")
def create_cv_variant(
    name: str = Form(...),
    base_template: str = Form("1-page"),
    summary: str = Form(""),
    db: Session = Depends(get_db),
):
    variant = CVVariant(
        name=name.strip(),
        base_template=base_template.strip(),
        summary=summary.strip() or None,
    )
    db.add(variant)
    db.commit()
    db.refresh(variant)

    return RedirectResponse(
        url=f"/cv-variants/{variant.id}/edit", status_code=303
    )


@router.get("/cv-variants/{variant_id}/edit", response_class=HTMLResponse)
def edit_cv_variant(
    variant_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    variant = db.get(CVVariant, variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail="CV Variant not found")

    return request.app.state.templates.TemplateResponse(
        "cv_builder/edit.html",
        {
            "request": request,
            "variant": variant,
            "application_id": None,
            "is_new": False,
        },
    )


@router.post("/cv-variants/{variant_id}")
def update_cv_variant(
    variant_id: int,
    name: str = Form(...),
    base_template: str = Form("1-page"),
    summary: str = Form(""),
    included_project_ids: str = Form(""),
    experience_overrides: str = Form(""),
    skills_overrides: str = Form(""),
    db: Session = Depends(get_db),
):
    variant = db.get(CVVariant, variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail="CV Variant not found")

    variant.name = name.strip()
    variant.base_template = base_template.strip()
    variant.summary = summary.strip() or None

    # Parse comma-separated project IDs into JSON list
    if included_project_ids.strip():
        try:
            ids = [int(x.strip()) for x in included_project_ids.split(",") if x.strip()]
            variant.included_project_ids = json.dumps(ids)
        except ValueError:
            pass

    # Parse JSON overrides if provided
    if experience_overrides.strip():
        try:
            variant.experience_overrides = experience_overrides.strip()
            json.loads(variant.experience_overrides)  # validate JSON
        except json.JSONDecodeError:
            variant.experience_overrides = None

    if skills_overrides.strip():
        try:
            variant.skills_overrides = skills_overrides.strip()
            json.loads(variant.skills_overrides)  # validate JSON
        except json.JSONDecodeError:
            variant.skills_overrides = None

    db.commit()

    return RedirectResponse(
        url=f"/cv-variants/{variant.id}/edit", status_code=303
    )
```

**Step 4: Create `app/templates/cv_builder/list.html`**

```html
{# app/templates/cv_builder/list.html #}
{% extends "base.html" %}

{% block title %}CV Variants{% endblock %}

{% block content %}
<div class="max-w-6xl mx-auto px-4 py-8">
  <div class="flex justify-between items-center mb-6">
    <h1 class="text-2xl font-bold text-gray-900">CV Variants</h1>
    <a href="/cv-builder/new"
       class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700">
      + New Variant
    </a>
  </div>

  {% if variants %}
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
    {% for variant in variants %}
    <div class="bg-white shadow rounded-lg p-5 flex flex-col justify-between">
      <div>
        <h2 class="text-lg font-semibold text-gray-900 mb-1">{{ variant.name }}</h2>
        <span class="inline-block px-2 py-0.5 text-xs font-medium rounded-full
          {% if variant.base_template == '1-page' %}bg-blue-100 text-blue-800{% else %}bg-purple-100 text-purple-800{% endif %}">
          {{ variant.base_template }}
        </span>
        <p class="text-sm text-gray-500 mt-2">
          Created {{ variant.created_at.strftime('%Y-%m-%d') if variant.created_at else '—' }}
        </p>
      </div>
      <div class="mt-4 flex space-x-3">
        <a href="/cv-variants/{{ variant.id }}/edit"
           class="px-3 py-1.5 text-sm font-medium text-indigo-600 border border-indigo-300 rounded-md hover:bg-indigo-50">
          Edit
        </a>
        {% if variant.pdf_path %}
        <a href="/uploads/{{ variant.pdf_path }}" target="_blank"
           class="px-3 py-1.5 text-sm font-medium text-green-600 border border-green-300 rounded-md hover:bg-green-50">
          Download PDF
        </a>
        {% else %}
        <button disabled
                class="px-3 py-1.5 text-sm font-medium text-gray-400 border border-gray-200 rounded-md cursor-not-allowed">
          No PDF
        </button>
        {% endif %}
      </div>
    </div>
    {% endfor %}
  </div>
  {% else %}
  <div class="text-center py-12 bg-white shadow rounded-lg">
    <p class="text-gray-500 mb-4">No CV variants yet.</p>
    <a href="/cv-builder/new"
       class="inline-flex items-center px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700">
      Create your first variant
    </a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

**Step 5: Create `app/templates/cv_builder/edit.html`**

```html
{# app/templates/cv_builder/edit.html #}
{% extends "base.html" %}

{% block title %}{% if is_new %}New CV Variant{% else %}Edit: {{ variant.name }}{% endif %}{% endblock %}

{% block content %}
<div class="max-w-4xl mx-auto px-4 py-8">
  <div class="flex items-center justify-between mb-6">
    <h1 class="text-2xl font-bold text-gray-900">
      {% if is_new %}New CV Variant{% else %}Edit: {{ variant.name }}{% endif %}
    </h1>
    <a href="/cv-builder" class="text-sm text-indigo-600 hover:underline">&larr; Back to Variants</a>
  </div>

  <form action="{% if is_new %}/cv-builder{% else %}/cv-variants/{{ variant.id }}{% endif %}"
        method="post"
        class="space-y-6 bg-white shadow rounded-lg p-6">

    {% if application_id %}
      <input type="hidden" name="application_id" value="{{ application_id }}">
    {% endif %}

    <div>
      <label for="name" class="block text-sm font-medium text-gray-700">Variant Name <span class="text-red-500">*</span></label>
      <input type="text" name="name" id="name" required
             value="{{ variant.name if variant else '' }}"
             class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
             placeholder="e.g. Backend Focused, Full-Stack General">
    </div>

    <div>
      <label class="block text-sm font-medium text-gray-700 mb-2">Base Template</label>
      <div class="flex space-x-6">
        <label class="inline-flex items-center">
          <input type="radio" name="base_template" value="1-page"
                 {% if not variant or variant.base_template == '1-page' %}checked{% endif %}
                 class="text-indigo-600 border-gray-300 focus:ring-indigo-500">
          <span class="ml-2 text-sm text-gray-700">1-page</span>
        </label>
        <label class="inline-flex items-center">
          <input type="radio" name="base_template" value="2-page"
                 {% if variant and variant.base_template == '2-page' %}checked{% endif %}
                 class="text-indigo-600 border-gray-300 focus:ring-indigo-500">
          <span class="ml-2 text-sm text-gray-700">2-page</span>
        </label>
      </div>
    </div>

    <div>
      <label for="summary" class="block text-sm font-medium text-gray-700">Professional Summary</label>
      <textarea name="summary" id="summary" rows="4"
                class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
                placeholder="A brief professional summary for this CV variant...">{{ variant.summary if variant and variant.summary else '' }}</textarea>
    </div>

    {# Placeholder panels — populated in Task 11 #}
    <div class="border-t pt-6">
      <h2 class="text-lg font-semibold text-gray-800 mb-4">CV Sections</h2>

      <div id="projects-panel" class="mb-4 p-4 bg-gray-50 rounded-md border border-dashed border-gray-300">
        <p class="text-sm text-gray-400">Projects panel — coming soon</p>
      </div>

      <div id="experience-panel" class="mb-4 p-4 bg-gray-50 rounded-md border border-dashed border-gray-300">
        <p class="text-sm text-gray-400">Experience panel — coming soon</p>
      </div>

      <div id="skills-panel" class="mb-4 p-4 bg-gray-50 rounded-md border border-dashed border-gray-300">
        <p class="text-sm text-gray-400">Skills panel — coming soon</p>
      </div>
    </div>

    <div class="flex justify-end space-x-3 border-t pt-4">
      <a href="/cv-builder"
         class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50">
        Cancel
      </a>
      <button type="button" disabled id="generate-btn"
              class="px-4 py-2 text-sm font-medium text-white bg-gray-400 rounded-md cursor-not-allowed">
        Generate PDF
      </button>
      <button type="submit"
              class="px-4 py-2 text-sm font-medium text-white bg-indigo-600 border border-transparent rounded-md hover:bg-indigo-700">
        Save
      </button>
    </div>
  </form>
</div>
{% endblock %}
```

**Step 6: Register the CV builder router in `app/main.py`**

Add the following to `app/main.py`:

```python
from app.routes.cv_builder import router as cv_builder_router

app.include_router(cv_builder_router)
```

**Step 7: Run tests — expect all to pass (GREEN)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_cv_builder.py -v
```

Expected output:

```
tests/test_cv_builder.py::test_get_cv_builder_returns_200 PASSED
tests/test_cv_builder.py::test_post_cv_builder_creates_and_redirects PASSED
tests/test_cv_builder.py::test_get_cv_variant_edit_returns_200 PASSED
tests/test_cv_builder.py::test_get_cv_variant_edit_404_for_missing PASSED
tests/test_cv_builder.py::test_post_cv_variant_updates PASSED
tests/test_cv_builder.py::test_get_cv_builder_new_returns_200 PASSED
tests/test_cv_builder.py::test_get_cv_builder_new_with_application_id PASSED
tests/test_cv_builder.py::test_get_cv_builder_lists_existing PASSED
```

**Step 8: Run full test suite to confirm no regressions**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/ -v
```

All tests across `test_applications.py` and `test_cv_builder.py` should pass.

**Commit:**

```bash
git add app/routes/cv_builder.py app/templates/cv_builder/list.html app/templates/cv_builder/edit.html app/main.py tests/test_cv_builder.py
git commit -m "feat: CV variants list, create, edit with TDD tests"
```

Now I have all the context I need. Let me write the detailed Tasks 9-12.

### Task 9: LaTeX Jinja2 templates

**Files:**
- Create: `app/cv_templates/cv_one_page.tex.j2`
- Create: `app/cv_templates/cv_two_page.tex.j2`

**Step 1: Create the template directory**

```bash
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/cv_templates
```

Expected output: (none, silent success)

**Step 2: Create `app/cv_templates/cv_one_page.tex.j2`**

```latex
\documentclass[a4paper,10pt]{article}

% ---------- Layout & colors ----------
\usepackage[margin=14mm]{geometry}
\usepackage[dvipsnames]{xcolor}
\definecolor{Accent}{RGB}{30,30,30}
\definecolor{SoftLine}{RGB}{210,210,210}

% ---------- Fonts (pdflatex/tectonic safe) ----------
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\renewcommand{\familydefault}{\sfdefault}

% ---------- Unicode helpers for Romanian (pdflatex-safe) ----------
\usepackage{newunicodechar}
\newunicodechar{ă}{\u{a}}
\newunicodechar{Ă}{\u{A}}
\newunicodechar{â}{\^a}
\newunicodechar{Â}{\^A}
\newunicodechar{î}{\^{\i}}
\newunicodechar{Î}{\^I}
\newunicodechar{ș}{\c{s}}
\newunicodechar{Ș}{\c{S}}
\newunicodechar{ţ}{\c{t}}
\newunicodechar{Ţ}{\c{T}}
\newunicodechar{ț}{\c{t}}
\newunicodechar{Ț}{\c{T}}

% ---------- Niceties ----------
\usepackage{microtype}
\usepackage{hyperref}
\hypersetup{colorlinks=true, urlcolor=MidnightBlue, linkcolor=black}
\usepackage{enumitem}
\setlist[itemize]{nosep, topsep=1pt, parsep=0pt, partopsep=0pt, leftmargin=11pt}
\setlength{\parskip}{1pt}
\setlength{\parindent}{0pt}
\renewcommand{\baselinestretch}{1.0}
\pagenumbering{gobble}

% ---------- Section style ----------
\usepackage{titlesec}
\titlespacing*{\section}{0pt}{6pt plus 1pt minus 1pt}{3pt plus 1pt minus 1pt}
\titleformat{\section}{\large\bfseries\color{Accent}}{}{0pt}{}[\color{SoftLine}\titlerule]

\usepackage{tabularx}

\newcommand{\CVEntry}[5]{%
\begin{tabularx}{\linewidth}{@{}X r@{}}
\textbf{#1} --- #2 & {\small\color{gray} #3 \textbullet\ #4}\\
\end{tabularx}
#5
}

\newcommand{\CVEntryShort}[4]{%
\begin{tabularx}{\linewidth}{@{}X r@{}}
\textbf{#1} --- #2 & {\small\color{gray} #3}\\
\end{tabularx}
#4
}

% ---------- Project boxes ----------
\usepackage[most]{tcolorbox}
\newtcolorbox{projectbox}[1][]{colback=black!2, colframe=black!12, boxrule=0.4pt, arc=2mm, left=1.2mm, right=1.2mm, top=1.2mm, bottom=1.2mm, #1}

% ---------- Tiny icons ----------
\usepackage{graphicx}
\newcommand{\icon}[2]{\raisebox{-0.2ex}{\includegraphics[height=#2]{#1}}}

\newcommand{\LinkedInIcon}{%
  \IfFileExists{assets/linkedin.png}{\icon{assets/linkedin.png}{1.8ex}}{LinkedIn:}%
}
\newcommand{\GitHubIcon}{%
  \IfFileExists{assets/github.png}{\icon{assets/github.png}{1.8ex}}{GitHub:}%
}

\newcommand{\Sep}{\vspace{2pt}}

\begin{document}

% ============================ Header ============================
\begin{center}
  {\Huge \textbf{Gherghisan Andrei-Vlad}}\\[4pt]
  Bucharest, Romania \textbullet\ \href{mailto:andygherghisan@gmail.com}{andygherghisan@gmail.com} \textbullet\ +4~0787~898~672 \\[2pt]
  \LinkedInIcon~\href{https://www.linkedin.com/in/andrei-gherghisan}{linkedin.com/in/andrei-gherghisan}
  \quad\quad
  \GitHubIcon~\href{https://github.com/andyzaur}{github.com/andyzaur}
\end{center}

\vspace{4pt}

% ============================ Experience ============================
\section*{Experience}
<% for exp in experiences %>
<% if exp.location %>
\CVEntry{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> -- << exp.end_date >>}{<< exp.location >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% else %>
\CVEntryShort{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> -- << exp.end_date >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% endif %>

<% endfor %>
% ============================ Extracurricular ============================
\section*{Extracurricular}
<% for exp in extracurriculars %>
<% if exp.location %>
\CVEntry{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> -- << exp.end_date >>}{<< exp.location >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% else %>
\CVEntryShort{<< exp.role >>}{\href{<< exp.company_url >>}{<< exp.company >>}}{<< exp.start_date >> -- << exp.end_date >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% endif %>

<% endfor %>
% ============================ Project Highlights ============================
<% if highlight_projects %>
\section*{Project Highlights}

<% for proj in highlight_projects %>
\textbf{\href{<< proj.github_url >>}{<< proj.name >> (<< proj.tech >>)}}\\
<< proj.description >>\Sep

<% endfor %>
<% endif %>
% ============================ Other Projects ============================
<% if other_projects %>
\section*{Other Projects}

<% for proj in other_projects %>
<% if loop.index is odd %>
\begin{minipage}[t]{0.49\textwidth}
\begin{projectbox}[enhanced, valign=top, height=20mm]
\textbf{\href{<< proj.github_url >>}{<< proj.name >> --- << proj.tech >>}}\\[-2pt]
<< proj.description >>
\end{projectbox}
\end{minipage}<% if not loop.last %>\hfill<% endif %>
<% else %>
\begin{minipage}[t]{0.49\textwidth}
\begin{projectbox}[enhanced, valign=top, height=20mm]
\textbf{\href{<< proj.github_url >>}{<< proj.name >> --- << proj.tech >>}}\\[-2pt]
<< proj.description >>
\end{projectbox}
\end{minipage}

\vspace{2mm}

<% endif %>
<% endfor %>
<% endif %>

% ============================ Skills ============================
\section*{Skills}
\noindent
<% set skill_cats = skills.keys() | list %>
<% for cat in skill_cats %>
\begin{minipage}[t]{<< '%.2f' | format(0.96 / skill_cats|length) >>>\textwidth}\raggedright
\textbf{<< cat >>}\\
<% for skill in skills[cat] %>
<< skill >><% if not loop.last %>\\<% endif %>
<% endfor %>
\end{minipage}<% if not loop.last %>\hfill<% endif %>
<% endfor %>

% ============================ Certifications ============================
\section*{Certifications}
\begin{itemize}
  \item German Language Diploma --- DSD II (B2/C1), 2022
  \item NVIDIA Accelerated Computing: CUDA C++ (Scaling Workloads Across Multiple GPUs) --- \textit{Ongoing}
\end{itemize}

% ============================ Education ============================
\section*{Education}
\textbf{B.Sc. Systems Engineering} --- Politehnica University of Bucharest\\
Faculty of Automatic Control and Computer Science \hfill \textit{2022 --- Expected 2026}\\[2pt]
\textbf{National College Mircea cel Batran}, Constanta \hfill \textit{2018 --- 2022}\\
Mathematics --- Computer Science --- German; Baccalaureate Average: 9.60

\end{document}
```

**Step 3: Create `app/cv_templates/cv_two_page.tex.j2`**

```latex
\documentclass[a4paper,11pt]{article}

% ---------- Layout & colors ----------
\usepackage[margin=16mm]{geometry}
\usepackage[dvipsnames]{xcolor}
\definecolor{Accent}{RGB}{30,30,30}
\definecolor{SoftLine}{RGB}{210,210,210}

% ---------- Fonts (pdflatex/tectonic safe) ----------
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\renewcommand{\familydefault}{\sfdefault}

% ---------- Unicode helpers for Romanian (pdflatex-safe) ----------
\usepackage{newunicodechar}
\newunicodechar{ă}{\u{a}}
\newunicodechar{Ă}{\u{A}}
\newunicodechar{â}{\^a}
\newunicodechar{Â}{\^A}
\newunicodechar{î}{\^{\i}}
\newunicodechar{Î}{\^I}
\newunicodechar{ș}{\c{s}}
\newunicodechar{Ș}{\c{S}}
\newunicodechar{ţ}{\c{t}}
\newunicodechar{Ţ}{\c{T}}
\newunicodechar{ț}{\c{t}}
\newunicodechar{Ț}{\c{T}}
\newunicodechar{‑}{-}

% ---------- Niceties ----------
\usepackage{microtype}
\usepackage{hyperref}
\hypersetup{colorlinks=true, urlcolor=MidnightBlue, linkcolor=black}
\usepackage{enumitem}
\setlist[itemize]{nosep, topsep=1pt, parsep=0pt, partopsep=0pt, leftmargin=11pt}
\setlength{\parskip}{2pt}
\setlength{\parindent}{0pt}
\renewcommand{\baselinestretch}{1.02}
\pagenumbering{gobble}

% ---------- Section style ----------
\usepackage{titlesec}
\titlespacing*{\section}{0pt}{8pt plus 2pt minus 1pt}{4pt plus 1pt minus 1pt}
\titleformat{\section}{\LARGE\bfseries\color{Accent}}{}{0pt}{}[\color{SoftLine}\titlerule]

\usepackage{tabularx}

\newcommand{\CVEntry}[5]{%
\begin{tabularx}{\linewidth}{@{}X r@{}}
\textbf{#1} --- #2 & {\small\color{gray} #3 \textbullet\ #4}\\
\end{tabularx}
#5
}

\newcommand{\CVEntryShort}[4]{%
\begin{tabularx}{\linewidth}{@{}X r@{}}
\textbf{#1} --- #2 & {\small\color{gray} #3}\\
\end{tabularx}
#4
}

% ---------- Project boxes ----------
\usepackage[most]{tcolorbox}
\newtcolorbox{projectbox}[1][]{colback=black!2, colframe=black!12, boxrule=0.4pt, arc=2mm, left=1.2mm, right=1.2mm, top=1.2mm, bottom=1.2mm, #1}

% ---------- Tiny icons ----------
\usepackage{graphicx}
\newcommand{\icon}[2]{\raisebox{-0.2ex}{\includegraphics[height=#2]{#1}}}

\newcommand{\LinkedInIcon}{%
  \IfFileExists{assets/linkedin.png}{\icon{assets/linkedin.png}{1.8ex}}{LinkedIn:}%
}
\newcommand{\GitHubIcon}{%
  \IfFileExists{assets/github.png}{\icon{assets/github.png}{1.8ex}}{GitHub:}%
}

\newcommand{\Sep}{\vspace{2pt}}

\begin{document}

% ============================ Header ============================
\begin{center}
  {\Huge \textbf{Gherghisan Andrei-Vlad}}\\[4pt]
  Bucharest, Romania \textbullet\ \href{mailto:andygherghisan@gmail.com}{andygherghisan@gmail.com} \textbullet\ +4~0787~898~672 \\[2pt]
  \LinkedInIcon~\href{https://www.linkedin.com/in/andrei-gherghisan}{linkedin.com/in/andrei-gherghisan}
  \quad\quad
  \GitHubIcon~\href{https://github.com/andyzaur}{github.com/andyzaur}
\end{center}

\vspace{6pt}

% ============================ Summary ============================
\section*{Summary}
<< summary >>

% ============================ Experience ============================
\section*{Experience}
<% for exp in experiences %>
<% if exp.location %>
\CVEntry{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> --- << exp.end_date >>}{<< exp.location >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% else %>
\CVEntryShort{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> --- << exp.end_date >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% endif %>

<% endfor %>
% ============================ Extracurricular ============================
\section*{Extracurricular}
<% for exp in extracurriculars %>
<% if exp.location %>
\CVEntry{<< exp.role >>}{\textit{\href{<< exp.company_url >>}{<< exp.company >>}}}{<< exp.start_date >> --- << exp.end_date >>}{<< exp.location >>}{
\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% else %>
\CVEntryShort{<< exp.role >>}{\href{<< exp.company_url >>}{<< exp.company >>}}{<< exp.start_date >> --- << exp.end_date >>}{\begin{itemize}
<% for bullet in exp.bullets %>
  \item << bullet >>
<% endfor %>
\end{itemize}
}
<% endif %>

<% endfor %>
% ============================ Project Highlights ============================
<% if highlight_projects %>
\section*{Project Highlights}

<% for proj in highlight_projects %>
\textbf{\href{<< proj.github_url >>}{<< proj.name >> (<< proj.tech >>)}}\\
<< proj.description >>\Sep

<% endfor %>
<% endif %>
% ============================ Other Projects ============================
<% if other_projects %>
\newpage
\section*{Other Projects}

<% for proj in other_projects %>
<% if loop.index is odd %>
\begin{minipage}[t]{0.49\textwidth}
\begin{projectbox}[enhanced, valign=top, height=40mm]
\textbf{\href{<< proj.github_url >>}{<< proj.name >> --- << proj.tech >>}}\\[-2pt]
<< proj.description >>
\end{projectbox}
\end{minipage}<% if not loop.last %>\hfill<% endif %>
<% else %>
\begin{minipage}[t]{0.49\textwidth}
\begin{projectbox}[enhanced, valign=top, height=40mm]
\textbf{\href{<< proj.github_url >>}{<< proj.name >> --- << proj.tech >>}}\\[-2pt]
<< proj.description >>
\end{projectbox}
\end{minipage}

\vspace{2mm}

<% endif %>
<% endfor %>
<% endif %>

% ============================ Skills ============================
\section*{Skills}
\noindent
<% set skill_cats = skills.keys() | list %>
<% for cat in skill_cats %>
\begin{minipage}[t]{<< '%.2f' | format(0.96 / skill_cats|length) >>>\textwidth}\raggedright
\textbf{<< cat >>}\\
<% for skill in skills[cat] %>
<< skill >><% if not loop.last %>\\<% endif %>
<% endfor %>
\end{minipage}<% if not loop.last %>\hfill<% endif %>
<% endfor %>

% ============================ Certifications ============================
<% if include_certifications %>
\section*{Certifications}
\begin{itemize}
  \item German Language Diploma --- DSD II (B2/C1), 2022
  \item ECDL BAC Profile, 2021
  \item Oracle Database 19c Administrator --- \textit{Ongoing}
  \item NVIDIA Accelerated Computing: CUDA C++ (Scaling Workloads Across Multiple GPUs) --- \textit{Ongoing}
\end{itemize}
<% endif %>

% ============================ Education ============================
\section*{Education}
\textbf{B.Sc. Systems Engineering} --- Politehnica University of Bucharest\\
Faculty of Automatic Control and Computer Science \hfill \textit{2022 --- Expected 2026}\\[2pt]
\textbf{National College Mircea cel Batran}, Constanta \hfill \textit{2018 --- 2022}\\
Mathematics --- Computer Science --- German; Baccalaureate Average: 9.60

% ============================ References ============================
<% if include_references %>
\section*{References}

\noindent\textbf{Andreea Avrigeanu} --- General Director, Crucial Systems \& Services S.R.L.\\
Phone: +4~0745~042~350 \quad Email: \href{mailto:andreea.avrigeanu@crucial.ro}{andreea.avrigeanu@crucial.ro}

\noindent\textbf{Stefania Mitrache} --- TV and Digital Sales Director, Kanal D Romania\\
Phone: +4~0745~354~379 \quad Email: \href{mailto:stefania.mitrache@kanald.ro}{stefania.mitrache@kanald.ro}
<% endif %>

\end{document}
```

**Commit:**
```bash
git add app/cv_templates/cv_one_page.tex.j2 app/cv_templates/cv_two_page.tex.j2
git commit -m "feat: add Jinja2 LaTeX templates for one-page and two-page CVs"
```

---

### Task 10: LaTeX service

**Files:**
- Create: `app/services/__init__.py`
- Create: `app/services/latex_service.py`
- Test: `tests/test_latex_service.py`

**Step 1: Create the services package**

```bash
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/services
touch /Users/andyg/Facultate/Antigravity/CV_Maker/app/services/__init__.py
```

Expected output: (none, silent success)

**Step 2: Create `app/services/latex_service.py`**

```python
"""LaTeX rendering and PDF generation service."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

import jinja2

from app.models import CVVariant, Experience, Project

# Directory containing .tex.j2 templates
_TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "cv_templates"

# Jinja2 environment with custom delimiters to avoid LaTeX brace conflicts
_env = jinja2.Environment(
    loader=jinja2.FileSystemLoader(str(_TEMPLATE_DIR)),
    block_start_string="<%",
    block_end_string="%>",
    variable_start_string="<<",
    variable_end_string=">>",
    comment_start_string="<#",
    comment_end_string="#>",
    autoescape=False,
)

# Default skills used when a variant has no skills_overrides
DEFAULT_SKILLS: dict[str, list[str]] = {
    "Programming": ["C, C++", "Embedded C", "Python", "JavaScript", "Verilog"],
    "Data/Tools": ["MATLAB, Simulink", "Xilinx Vivado", "CODESYS", "Selenium, Git"],
    "Soft Skills": [
        "Systems thinking",
        "Problem solving",
        "Analytical rigour",
        "Clear communication",
        "Collaboration",
    ],
    "Languages": [
        "Romanian (Native)",
        "English (Fluent)",
        "German (C1 L/S/W, B2 R)",
        "French (Beginner)",
    ],
}

# Map base_template values to template file names
_TEMPLATE_MAP = {
    "one_page": "cv_one_page.tex.j2",
    "two_page": "cv_two_page.tex.j2",
}


def build_context(
    variant: CVVariant,
    all_projects: list[Project],
    all_experiences: list[Experience],
) -> dict[str, Any]:
    """Build the template context dict from a CVVariant + base data."""
    included_ids = set(variant.included_project_ids or [])

    highlight_projects = []
    other_projects = []
    for p in all_projects:
        if p.id not in included_ids:
            continue
        proj_dict = {
            "name": p.name,
            "github_url": p.github_url or "",
            "description": p.description or "",
            "tech": p.tech or "",
        }
        if p.is_highlight:
            highlight_projects.append(proj_dict)
        else:
            other_projects.append(proj_dict)

    overrides = variant.experience_overrides or {}

    experiences = []
    extracurriculars = []
    for exp in sorted(all_experiences, key=lambda e: e.sort_order):
        bullets = overrides.get(str(exp.id), exp.default_bullets or [])
        exp_dict = {
            "role": exp.role,
            "company": exp.company,
            "company_url": exp.company_url or "",
            "start_date": exp.start_date or "",
            "end_date": exp.end_date or "",
            "location": exp.location or "",
            "bullets": bullets,
        }
        if exp.section == "extracurricular":
            extracurriculars.append(exp_dict)
        else:
            experiences.append(exp_dict)

    skills = variant.skills_overrides if variant.skills_overrides else DEFAULT_SKILLS

    return {
        "summary": variant.summary or "",
        "experiences": experiences,
        "extracurriculars": extracurriculars,
        "highlight_projects": highlight_projects,
        "other_projects": other_projects,
        "skills": skills,
        "include_certifications": True,
        "include_references": True,
    }


def render_tex(
    variant: CVVariant,
    all_projects: list[Project],
    all_experiences: list[Experience],
) -> str:
    """Render the .tex.j2 template to a LaTeX string. Does not write files."""
    ctx = build_context(variant, all_projects, all_experiences)
    template_name = _TEMPLATE_MAP.get(variant.base_template, "cv_one_page.tex.j2")
    template = _env.get_template(template_name)
    return template.render(**ctx)


def generate_pdf(
    variant: CVVariant,
    application_company: str,
    application_role: str,
    all_projects: list[Project],
    all_experiences: list[Experience],
    output_dir: str = "data/generated",
) -> dict[str, Any]:
    """
    Render a .tex template, write it to disk, compile with tectonic,
    and return paths + status.

    Returns:
        {"tex_path": str, "pdf_path": str, "log": str, "success": bool}
    """
    os.makedirs(output_dir, exist_ok=True)

    tex_content = render_tex(variant, all_projects, all_experiences)

    # Build a safe filename: company_role_variantId.tex
    safe_company = application_company.replace(" ", "_").replace("/", "_")
    safe_role = application_role.replace(" ", "_").replace("/", "_")
    base_name = f"{safe_company}_{safe_role}_{variant.id}"
    tex_path = os.path.join(output_dir, f"{base_name}.tex")
    pdf_path = os.path.join(output_dir, f"{base_name}.pdf")

    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex_content)

    try:
        result = subprocess.run(
            ["/opt/homebrew/bin/tectonic", "--outdir", output_dir, tex_path],
            capture_output=True,
            text=True,
            timeout=60,
        )
        success = result.returncode == 0
        log = result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        success = False
        log = "ERROR: tectonic compilation timed out after 60 seconds."

    return {
        "tex_path": tex_path,
        "pdf_path": pdf_path if success else "",
        "log": log,
        "success": success,
    }
```

**Step 3: Create `tests/test_latex_service.py`**

```python
"""Tests for the LaTeX rendering and PDF generation service."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, mock_open, patch

import pytest

from app.services.latex_service import build_context, generate_pdf, render_tex


# ---------- helpers: lightweight stand-ins for SQLAlchemy models ----------

def _make_variant(**overrides):
    defaults = {
        "id": 1,
        "name": "Test Variant",
        "base_template": "one_page",
        "summary": "A test summary for the CV.",
        "included_project_ids": [1, 2, 3],
        "experience_overrides": {},
        "skills_overrides": None,
        "tex_path": None,
        "pdf_path": None,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def _make_project(**overrides):
    defaults = {
        "id": 1,
        "name": "RISC-V Pipeline Processor",
        "description": "5-stage pipeline CPU with hazard detection.",
        "tech": "Verilog, Vivado",
        "github_url": "https://github.com/andyzaur/RISC-V-Pipeline-Processor",
        "is_highlight": True,
        "sort_order": 1,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def _make_experience(**overrides):
    defaults = {
        "id": 1,
        "role": "Data Analyst",
        "company": "Kanal D Romania",
        "company_url": "https://www.kanald.ro/despre.html",
        "start_date": "Apr 2025",
        "end_date": "Present",
        "location": "Bucharest",
        "default_bullets": [
            "Analyse digital ad campaigns using Python-based tooling.",
            "Build internal automation tools for reporting and QA.",
        ],
        "section": "experience",
        "sort_order": 1,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


@pytest.fixture()
def sample_data():
    """Return a (variant, projects, experiences) tuple with realistic test data."""
    variant = _make_variant(
        included_project_ids=[1, 2, 3],
        experience_overrides={"2": ["Custom bullet for DevOps."]},
    )
    projects = [
        _make_project(id=1, is_highlight=True),
        _make_project(
            id=2,
            name="Jeopardy Game",
            description="UE5 Jeopardy-style game.",
            tech="Unreal Engine 5",
            github_url="https://github.com/andyzaur/Jeopardy-Game-C-",
            is_highlight=False,
        ),
        _make_project(
            id=3,
            name="Flow Manager",
            description="C++ productivity application.",
            tech="C++",
            github_url="https://github.com/andyzaur/OOP-2023-Project",
            is_highlight=False,
        ),
        _make_project(
            id=99,
            name="Excluded Project",
            description="Should not appear.",
            tech="N/A",
            is_highlight=False,
        ),
    ]
    experiences = [
        _make_experience(id=1, sort_order=1),
        _make_experience(
            id=2,
            role="DevOps Engineer Apprenticeship",
            company="Metaminds",
            company_url="https://www.metaminds.com/",
            start_date="Jun 2025",
            end_date="Sep 2025",
            location="Bucharest",
            default_bullets=[
                "Contributed to a cloud-native platform.",
                "Authored Docker multi-stage images.",
            ],
            section="experience",
            sort_order=2,
        ),
        _make_experience(
            id=3,
            role="IT Technician",
            company="Crucial Systems & Services",
            company_url="https://crucial.ro/",
            start_date="Aug 2024",
            end_date="Sep 2024",
            location="Râmnicu Sărat & Mangalia",
            default_bullets=["Deployed smart classroom equipment."],
            section="extracurricular",
            sort_order=3,
        ),
    ]
    return variant, projects, experiences


# ====================== build_context ======================

class TestBuildContext:
    def test_keys_present(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        assert "summary" in ctx
        assert "experiences" in ctx
        assert "extracurriculars" in ctx
        assert "highlight_projects" in ctx
        assert "other_projects" in ctx
        assert "skills" in ctx

    def test_experience_override_applied(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        devops_exp = [e for e in ctx["experiences"] if e["role"] == "DevOps Engineer Apprenticeship"]
        assert len(devops_exp) == 1
        assert devops_exp[0]["bullets"] == ["Custom bullet for DevOps."]

    def test_default_bullets_when_no_override(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        analyst_exp = [e for e in ctx["experiences"] if e["role"] == "Data Analyst"]
        assert len(analyst_exp) == 1
        assert analyst_exp[0]["bullets"] == [
            "Analyse digital ad campaigns using Python-based tooling.",
            "Build internal automation tools for reporting and QA.",
        ]

    def test_excluded_project_filtered(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        all_names = [p["name"] for p in ctx["highlight_projects"] + ctx["other_projects"]]
        assert "Excluded Project" not in all_names

    def test_projects_split_by_highlight(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        assert len(ctx["highlight_projects"]) == 1
        assert ctx["highlight_projects"][0]["name"] == "RISC-V Pipeline Processor"
        assert len(ctx["other_projects"]) == 2

    def test_extracurriculars_separated(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        assert len(ctx["extracurriculars"]) == 1
        assert ctx["extracurriculars"][0]["role"] == "IT Technician"

    def test_default_skills_used_when_no_override(self, sample_data):
        variant, projects, experiences = sample_data
        ctx = build_context(variant, projects, experiences)

        assert "Programming" in ctx["skills"]
        assert "Python" in ctx["skills"]["Programming"]

    def test_skills_override_applied(self, sample_data):
        variant, projects, experiences = sample_data
        variant.skills_overrides = {"DevOps": ["Docker", "Kubernetes"]}
        ctx = build_context(variant, projects, experiences)

        assert ctx["skills"] == {"DevOps": ["Docker", "Kubernetes"]}


# ====================== render_tex ======================

class TestRenderTex:
    def test_returns_valid_latex(self, sample_data):
        variant, projects, experiences = sample_data
        tex = render_tex(variant, projects, experiences)

        assert "\\documentclass" in tex
        assert "\\begin{document}" in tex
        assert "\\end{document}" in tex

    def test_contains_experience_role(self, sample_data):
        variant, projects, experiences = sample_data
        tex = render_tex(variant, projects, experiences)

        assert "Data Analyst" in tex
        assert "DevOps Engineer Apprenticeship" in tex

    def test_override_bullet_in_output(self, sample_data):
        variant, projects, experiences = sample_data
        tex = render_tex(variant, projects, experiences)

        assert "Custom bullet for DevOps." in tex

    def test_two_page_template(self, sample_data):
        variant, projects, experiences = sample_data
        variant.base_template = "two_page"
        variant.summary = "Two-page summary text."
        tex = render_tex(variant, projects, experiences)

        assert "\\documentclass[a4paper,11pt]" in tex
        assert "Two-page summary text." in tex


# ====================== generate_pdf ======================

class TestGeneratePdf:
    @patch("app.services.latex_service.subprocess.run")
    @patch("builtins.open", new_callable=mock_open)
    @patch("os.makedirs")
    def test_success(self, mock_mkdirs, mock_file, mock_run, sample_data):
        variant, projects, experiences = sample_data
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="Compilation successful.\n",
            stderr="",
        )

        result = generate_pdf(
            variant,
            application_company="Acme Corp",
            application_role="Engineer",
            all_projects=projects,
            all_experiences=experiences,
            output_dir="/tmp/gen",
        )

        assert result["success"] is True
        assert result["tex_path"] == "/tmp/gen/Acme_Corp_Engineer_1.tex"
        assert result["pdf_path"] == "/tmp/gen/Acme_Corp_Engineer_1.pdf"
        assert "Compilation successful." in result["log"]

        mock_run.assert_called_once()
        call_args = mock_run.call_args
        assert call_args[0][0][0] == "/opt/homebrew/bin/tectonic"

    @patch("app.services.latex_service.subprocess.run")
    @patch("builtins.open", new_callable=mock_open)
    @patch("os.makedirs")
    def test_failure(self, mock_mkdirs, mock_file, mock_run, sample_data):
        variant, projects, experiences = sample_data
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="error: undefined control sequence on line 42",
        )

        result = generate_pdf(
            variant,
            application_company="Acme Corp",
            application_role="Engineer",
            all_projects=projects,
            all_experiences=experiences,
            output_dir="/tmp/gen",
        )

        assert result["success"] is False
        assert result["pdf_path"] == ""
        assert "undefined control sequence" in result["log"]

    @patch("app.services.latex_service.subprocess.run")
    @patch("builtins.open", new_callable=mock_open)
    @patch("os.makedirs")
    def test_timeout(self, mock_mkdirs, mock_file, mock_run, sample_data):
        variant, projects, experiences = sample_data
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="tectonic", timeout=60)

        result = generate_pdf(
            variant,
            application_company="Acme Corp",
            application_role="Engineer",
            all_projects=projects,
            all_experiences=experiences,
            output_dir="/tmp/gen",
        )

        assert result["success"] is False
        assert "timed out" in result["log"]
```

**Step 4: Add `subprocess` import in test file header (already included above)**

**Step 5: Run the tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker && python -m pytest tests/test_latex_service.py -v
```

Expected output:
```
tests/test_latex_service.py::TestBuildContext::test_keys_present PASSED
tests/test_latex_service.py::TestBuildContext::test_experience_override_applied PASSED
tests/test_latex_service.py::TestBuildContext::test_default_bullets_when_no_override PASSED
tests/test_latex_service.py::TestBuildContext::test_excluded_project_filtered PASSED
tests/test_latex_service.py::TestBuildContext::test_projects_split_by_highlight PASSED
tests/test_latex_service.py::TestBuildContext::test_extracurriculars_separated PASSED
tests/test_latex_service.py::TestBuildContext::test_default_skills_used_when_no_override PASSED
tests/test_latex_service.py::TestBuildContext::test_skills_override_applied PASSED
tests/test_latex_service.py::TestRenderTex::test_returns_valid_latex PASSED
tests/test_latex_service.py::TestRenderTex::test_contains_experience_role PASSED
tests/test_latex_service.py::TestRenderTex::test_override_bullet_in_output PASSED
tests/test_latex_service.py::TestRenderTex::test_two_page_template PASSED
tests/test_latex_service.py::TestGeneratePdf::test_success PASSED
tests/test_latex_service.py::TestGeneratePdf::test_failure PASSED
tests/test_latex_service.py::TestGeneratePdf::test_timeout PASSED

15 passed
```

**Commit:**
```bash
git add app/services/__init__.py app/services/latex_service.py tests/test_latex_service.py
git commit -m "feat: add LaTeX rendering service with build_context, render_tex, generate_pdf"
```

---

### Task 11: CV Builder UI (full editor)

**Files:**
- Modify: `app/routes/cv_builder.py`
- Create: `app/templates/cv_builder/_projects.html`
- Create: `app/templates/cv_builder/_experiences.html`
- Create: `app/templates/cv_builder/_skills.html`
- Create: `app/templates/cv_builder/_generate_result.html`
- Modify: `app/templates/cv_builder/edit.html`
- Test: `tests/test_cv_builder.py`

**Step 1: Create template partials directory**

```bash
mkdir -p /Users/andyg/Facultate/Antigravity/CV_Maker/app/templates/cv_builder
```

Expected output: (none, silent success)

**Step 2: Create `app/templates/cv_builder/_projects.html`**

```html
<div id="projects-panel">
  <h3 class="text-lg font-semibold mb-3">Projects</h3>

  <h4 class="text-sm font-medium text-gray-500 uppercase tracking-wide mb-2">Highlights</h4>
  {% for project in highlight_projects %}
  <label class="flex items-center gap-2 mb-2 p-2 bg-white rounded border hover:bg-gray-50 cursor-pointer">
    <input type="checkbox" name="project_ids" value="{{ project.id }}"
           {% if project.id in included_ids %}checked{% endif %}
           hx-post="/cv-variants/{{ variant.id }}/projects"
           hx-trigger="change"
           hx-include="#projects-panel [name='project_ids']"
           hx-target="#projects-panel"
           hx-swap="outerHTML"
           class="rounded border-gray-300 text-blue-600 focus:ring-blue-500">
    <span class="font-medium">{{ project.name }}</span>
    <span class="text-xs text-gray-400 ml-auto">{{ project.tech }}</span>
  </label>
  {% endfor %}

  <h4 class="text-sm font-medium text-gray-500 uppercase tracking-wide mb-2 mt-4">Other Projects</h4>
  {% for project in other_projects %}
  <label class="flex items-center gap-2 mb-2 p-2 bg-white rounded border hover:bg-gray-50 cursor-pointer">
    <input type="checkbox" name="project_ids" value="{{ project.id }}"
           {% if project.id in included_ids %}checked{% endif %}
           hx-post="/cv-variants/{{ variant.id }}/projects"
           hx-trigger="change"
           hx-include="#projects-panel [name='project_ids']"
           hx-target="#projects-panel"
           hx-swap="outerHTML"
           class="rounded border-gray-300 text-blue-600 focus:ring-blue-500">
    <span class="font-medium">{{ project.name }}</span>
    <span class="text-xs text-gray-400 ml-auto">{{ project.tech }}</span>
  </label>
  {% endfor %}
</div>
```

**Step 3: Create `app/templates/cv_builder/_experiences.html`**

```html
<div id="experience-panel">
  <h3 class="text-lg font-semibold mb-3">Experiences</h3>

  {% for exp in experiences %}
  <div class="mb-3 border rounded bg-white" id="exp-{{ exp.id }}">
    <button type="button"
            onclick="this.nextElementSibling.classList.toggle('hidden')"
            class="w-full text-left px-4 py-3 font-medium hover:bg-gray-50 flex items-center justify-between">
      <span>{{ exp.role }} @ {{ exp.company }}</span>
      <span class="text-xs px-2 py-0.5 rounded
        {% if exp.id|string in overrides %}bg-blue-100 text-blue-700{% else %}bg-gray-100 text-gray-500{% endif %}">
        {% if exp.id|string in overrides %}customized{% else %}using defaults{% endif %}
      </span>
    </button>
    <div class="hidden px-4 pb-4 pt-2 border-t">
      <form hx-post="/cv-variants/{{ variant.id }}/experiences/{{ exp.id }}/bullets"
            hx-target="#exp-{{ exp.id }}"
            hx-swap="outerHTML"
            hx-select="#exp-{{ exp.id }}">
        <div id="bullets-{{ exp.id }}" class="space-y-2">
          {% set bullets = overrides.get(exp.id|string, exp.default_bullets) %}
          {% for bullet in bullets %}
          <div class="flex items-center gap-2">
            <input type="text" name="bullet" value="{{ bullet }}"
                   class="flex-1 rounded border-gray-300 text-sm px-3 py-1.5 focus:ring-blue-500 focus:border-blue-500">
            <button type="button" onclick="this.parentElement.remove()"
                    class="text-red-400 hover:text-red-600 text-sm">&times;</button>
          </div>
          {% endfor %}
        </div>
        <div class="mt-2 flex items-center gap-3">
          <button type="button"
                  onclick="addBulletInput('bullets-{{ exp.id }}')"
                  class="text-sm text-blue-600 hover:text-blue-800">+ Add bullet</button>
          <button type="submit"
                  class="text-sm bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700">Save bullets</button>
          <button type="button"
                  hx-post="/cv-variants/{{ variant.id }}/experiences/{{ exp.id }}/bullets?reset=1"
                  hx-target="#exp-{{ exp.id }}"
                  hx-swap="outerHTML"
                  hx-select="#exp-{{ exp.id }}"
                  class="text-sm text-gray-500 hover:text-gray-700">Reset to defaults</button>
        </div>
      </form>
    </div>
  </div>
  {% endfor %}

  <script>
    function addBulletInput(containerId) {
      const container = document.getElementById(containerId);
      const div = document.createElement('div');
      div.className = 'flex items-center gap-2';
      div.innerHTML = `
        <input type="text" name="bullet" value=""
               class="flex-1 rounded border-gray-300 text-sm px-3 py-1.5 focus:ring-blue-500 focus:border-blue-500">
        <button type="button" onclick="this.parentElement.remove()"
                class="text-red-400 hover:text-red-600 text-sm">&times;</button>
      `;
      container.appendChild(div);
      div.querySelector('input').focus();
    }
  </script>
</div>
```

**Step 4: Create `app/templates/cv_builder/_skills.html`**

```html
<div id="skills-panel">
  <h3 class="text-lg font-semibold mb-3">Skills</h3>

  <form hx-post="/cv-variants/{{ variant.id }}/skills"
        hx-target="#skills-panel"
        hx-swap="outerHTML">
    {% for category, skill_list in skills.items() %}
    <div class="mb-4 p-3 bg-white rounded border">
      <h4 class="font-medium text-sm text-gray-700 mb-2">{{ category }}</h4>
      <div class="flex flex-wrap gap-1.5 mb-2" id="skills-tags-{{ loop.index }}">
        {% for skill in skill_list %}
        <span class="inline-flex items-center gap-1 bg-gray-100 text-gray-700 text-xs px-2 py-1 rounded-full">
          {{ skill }}
          <input type="hidden" name="skill__{{ category }}" value="{{ skill }}">
          <button type="button" onclick="this.parentElement.remove()"
                  class="text-gray-400 hover:text-red-500">&times;</button>
        </span>
        {% endfor %}
      </div>
      <div class="flex items-center gap-2">
        <input type="text" id="new-skill-{{ loop.index }}" placeholder="New skill..."
               class="text-sm rounded border-gray-300 px-2 py-1 flex-1 focus:ring-blue-500 focus:border-blue-500">
        <button type="button"
                onclick="addSkillTag('skills-tags-{{ loop.index }}', 'new-skill-{{ loop.index }}', '{{ category }}')"
                class="text-sm text-blue-600 hover:text-blue-800">Add</button>
      </div>
    </div>
    {% endfor %}

    <button type="submit"
            class="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 text-sm">Save all skills</button>
  </form>

  <script>
    function addSkillTag(containerId, inputId, category) {
      const input = document.getElementById(inputId);
      const value = input.value.trim();
      if (!value) return;
      const container = document.getElementById(containerId);
      const span = document.createElement('span');
      span.className = 'inline-flex items-center gap-1 bg-gray-100 text-gray-700 text-xs px-2 py-1 rounded-full';
      span.innerHTML = `${value}<input type="hidden" name="skill__${category}" value="${value}"><button type="button" onclick="this.parentElement.remove()" class="text-gray-400 hover:text-red-500">&times;</button>`;
      container.appendChild(span);
      input.value = '';
      input.focus();
    }
  </script>
</div>
```

**Step 5: Create `app/templates/cv_builder/_generate_result.html`**

```html
<div class="mt-4 p-4 rounded border
  {% if success %}bg-green-50 border-green-200{% else %}bg-red-50 border-red-200{% endif %}">
  {% if success %}
  <p class="text-green-800 font-medium mb-2">PDF generated successfully.</p>
  <div class="flex items-center gap-3">
    <a href="/data/generated/{{ pdf_filename }}" target="_blank"
       class="inline-flex items-center gap-1 text-blue-600 hover:text-blue-800 text-sm font-medium">
      View PDF
    </a>
    <a href="/data/generated/{{ tex_filename }}" target="_blank"
       class="text-gray-500 hover:text-gray-700 text-sm">
      View .tex source
    </a>
  </div>
  {% else %}
  <p class="text-red-800 font-medium mb-2">PDF generation failed.</p>
  <pre class="text-xs text-red-700 bg-red-100 p-2 rounded overflow-x-auto mt-1">{{ log }}</pre>
  {% endif %}
</div>
```

**Step 6: Update `app/templates/cv_builder/edit.html`**

Replace the full content of the edit page with this complete template:

```html
{% extends "base.html" %}
{% block title %}Edit CV Variant — {{ variant.name }}{% endblock %}
{% block content %}
<div class="max-w-6xl mx-auto">
  <div class="flex items-center justify-between mb-6">
    <div>
      <h1 class="text-2xl font-bold">{{ variant.name }}</h1>
      <p class="text-sm text-gray-500">Template: {{ variant.base_template | replace("_", " ") | title }}</p>
    </div>
    <a href="/cv-variants" class="text-sm text-gray-500 hover:text-gray-700">&larr; Back to variants</a>
  </div>

  <!-- Summary -->
  <div class="mb-6 bg-white rounded-lg border p-4">
    <h3 class="text-lg font-semibold mb-2">Summary</h3>
    <form hx-post="/cv-variants/{{ variant.id }}" hx-target="this" hx-swap="outerHTML">
      <textarea name="summary" rows="4"
                class="w-full rounded border-gray-300 text-sm focus:ring-blue-500 focus:border-blue-500">{{ variant.summary or "" }}</textarea>
      <button type="submit"
              class="mt-2 bg-blue-600 text-white px-3 py-1.5 rounded text-sm hover:bg-blue-700">Save summary</button>
    </form>
  </div>

  <!-- Three-panel editor -->
  <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
    <div class="bg-gray-50 rounded-lg border p-4">
      <div id="projects-panel"
           hx-get="/cv-variants/{{ variant.id }}/projects"
           hx-trigger="load"
           hx-swap="outerHTML">
        <p class="text-gray-400 text-sm">Loading projects...</p>
      </div>
    </div>
    <div class="bg-gray-50 rounded-lg border p-4">
      <div id="experience-panel"
           hx-get="/cv-variants/{{ variant.id }}/experiences"
           hx-trigger="load"
           hx-swap="outerHTML">
        <p class="text-gray-400 text-sm">Loading experiences...</p>
      </div>
    </div>
    <div class="bg-gray-50 rounded-lg border p-4">
      <div id="skills-panel"
           hx-get="/cv-variants/{{ variant.id }}/skills"
           hx-trigger="load"
           hx-swap="outerHTML">
        <p class="text-gray-400 text-sm">Loading skills...</p>
      </div>
    </div>
  </div>

  <!-- Generate PDF -->
  <div class="bg-white rounded-lg border p-4">
    <div class="flex items-center gap-4">
      <div class="flex-1">
        <label class="block text-sm font-medium text-gray-700 mb-1">Company</label>
        <input type="text" id="gen-company" name="company" placeholder="Company name"
               class="w-full rounded border-gray-300 text-sm focus:ring-blue-500 focus:border-blue-500">
      </div>
      <div class="flex-1">
        <label class="block text-sm font-medium text-gray-700 mb-1">Role</label>
        <input type="text" id="gen-role" name="role" placeholder="Role title"
               class="w-full rounded border-gray-300 text-sm focus:ring-blue-500 focus:border-blue-500">
      </div>
      <div class="self-end">
        <button hx-post="/cv-variants/{{ variant.id }}/generate"
                hx-target="#generate-result"
                hx-swap="innerHTML"
                hx-include="#gen-company, #gen-role"
                hx-indicator="#generate-spinner"
                class="bg-green-600 text-white px-5 py-2 rounded hover:bg-green-700 text-sm font-medium">
          Generate PDF
        </button>
      </div>
    </div>
    <div id="generate-spinner" class="htmx-indicator mt-3">
      <p class="text-sm text-gray-500 animate-pulse">Compiling LaTeX...</p>
    </div>
    <div id="generate-result"></div>
  </div>
</div>
{% endblock %}
```

**Step 7: Update `app/routes/cv_builder.py`**

```python
"""CV Builder routes — variant editor with project, experience, and skills panels."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CVVariant, Experience, Project
from app.services.latex_service import DEFAULT_SKILLS, generate_pdf

router = APIRouter()


def _templates(request: Request):
    """Return the Jinja2 templates instance from app state."""
    return request.app.state.templates


# ---- Projects panel ----

@router.get("/cv-variants/{variant_id}/projects", response_class=HTMLResponse)
def get_projects(variant_id: int, request: Request, db: Session = Depends(get_db)):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    all_projects = db.query(Project).order_by(Project.sort_order).all()
    included_ids = set(variant.included_project_ids or [])

    highlight_projects = [p for p in all_projects if p.is_highlight]
    other_projects = [p for p in all_projects if not p.is_highlight]

    return _templates(request).TemplateResponse(
        "cv_builder/_projects.html",
        {
            "request": request,
            "variant": variant,
            "highlight_projects": highlight_projects,
            "other_projects": other_projects,
            "included_ids": included_ids,
        },
    )


@router.post("/cv-variants/{variant_id}/projects", response_class=HTMLResponse)
def update_projects(
    variant_id: int,
    request: Request,
    project_ids: list[int] = Form(default=[]),
    db: Session = Depends(get_db),
):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    variant.included_project_ids = project_ids
    db.commit()
    db.refresh(variant)

    return get_projects(variant_id, request, db)


# ---- Experiences panel ----

@router.get("/cv-variants/{variant_id}/experiences", response_class=HTMLResponse)
def get_experiences(variant_id: int, request: Request, db: Session = Depends(get_db)):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    all_experiences = db.query(Experience).order_by(Experience.sort_order).all()
    overrides = variant.experience_overrides or {}

    return _templates(request).TemplateResponse(
        "cv_builder/_experiences.html",
        {
            "request": request,
            "variant": variant,
            "experiences": all_experiences,
            "overrides": overrides,
        },
    )


@router.post(
    "/cv-variants/{variant_id}/experiences/{exp_id}/bullets",
    response_class=HTMLResponse,
)
def update_bullets(
    variant_id: int,
    exp_id: int,
    request: Request,
    reset: int = 0,
    bullet: list[str] = Form(default=[]),
    db: Session = Depends(get_db),
):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    overrides = dict(variant.experience_overrides or {})

    if reset:
        overrides.pop(str(exp_id), None)
    else:
        # Filter out empty bullets
        clean_bullets = [b.strip() for b in bullet if b.strip()]
        if clean_bullets:
            overrides[str(exp_id)] = clean_bullets
        else:
            overrides.pop(str(exp_id), None)

    variant.experience_overrides = overrides
    db.commit()
    db.refresh(variant)

    return get_experiences(variant_id, request, db)


# ---- Skills panel ----

@router.get("/cv-variants/{variant_id}/skills", response_class=HTMLResponse)
def get_skills(variant_id: int, request: Request, db: Session = Depends(get_db)):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    skills = variant.skills_overrides if variant.skills_overrides else DEFAULT_SKILLS

    return _templates(request).TemplateResponse(
        "cv_builder/_skills.html",
        {
            "request": request,
            "variant": variant,
            "skills": skills,
        },
    )


@router.post("/cv-variants/{variant_id}/skills", response_class=HTMLResponse)
def update_skills(
    variant_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    import asyncio
    # Parse skill__Category form fields from the raw form data
    # We need to handle this synchronously for the sync SQLAlchemy setup

    # FastAPI with sync endpoints: use request.query_params or parse body manually
    # Since Form() can't dynamically handle skill__* keys, we parse from the body
    from starlette.datastructures import FormData
    import asyncio

    async def _get_form():
        return await request.form()

    form_data: FormData = asyncio.get_event_loop().run_until_complete(_get_form())

    skills: dict[str, list[str]] = {}
    for key, value in form_data.multi_items():
        if key.startswith("skill__"):
            category = key[len("skill__"):]
            if category not in skills:
                skills[category] = []
            stripped = value.strip()
            if stripped:
                skills[category].append(stripped)

    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    variant.skills_overrides = skills if skills else None
    db.commit()
    db.refresh(variant)

    return get_skills(variant_id, request, db)


# ---- Generate PDF ----

@router.post("/cv-variants/{variant_id}/generate", response_class=HTMLResponse)
def generate(
    variant_id: int,
    request: Request,
    company: str = Form(default="Unknown"),
    role: str = Form(default="Unknown"),
    db: Session = Depends(get_db),
):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        return HTMLResponse("<p>Variant not found.</p>", status_code=404)

    all_projects = db.query(Project).order_by(Project.sort_order).all()
    all_experiences = db.query(Experience).order_by(Experience.sort_order).all()

    result = generate_pdf(
        variant=variant,
        application_company=company,
        application_role=role,
        all_projects=all_projects,
        all_experiences=all_experiences,
    )

    if result["success"]:
        variant.tex_path = result["tex_path"]
        variant.pdf_path = result["pdf_path"]
        db.commit()

    import os
    tex_filename = os.path.basename(result["tex_path"]) if result["tex_path"] else ""
    pdf_filename = os.path.basename(result["pdf_path"]) if result["pdf_path"] else ""

    return _templates(request).TemplateResponse(
        "cv_builder/_generate_result.html",
        {
            "request": request,
            "success": result["success"],
            "log": result["log"],
            "tex_filename": tex_filename,
            "pdf_filename": pdf_filename,
        },
    )
```

**Step 8: Create / update `tests/test_cv_builder.py`**

```python
"""Tests for CV builder routes: projects, experiences, skills, PDF generation."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import get_db
from app.main import app
from app.models import Base, CVVariant, Experience, Project

# In-memory SQLite for testing
engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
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
```

**Step 9: Run the tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker && python -m pytest tests/test_cv_builder.py -v
```

Expected output:
```
tests/test_cv_builder.py::TestProjectsEndpoint::test_post_updates_included_project_ids PASSED
tests/test_cv_builder.py::TestProjectsEndpoint::test_post_clears_projects PASSED
tests/test_cv_builder.py::TestExperienceBullets::test_post_updates_experience_overrides PASSED
tests/test_cv_builder.py::TestExperienceBullets::test_reset_removes_override PASSED
tests/test_cv_builder.py::TestGenerateEndpoint::test_generate_returns_success_partial PASSED
tests/test_cv_builder.py::TestGenerateEndpoint::test_generate_returns_failure_partial PASSED

6 passed
```

**Commit:**
```bash
git add app/routes/cv_builder.py app/templates/cv_builder/_projects.html app/templates/cv_builder/_experiences.html app/templates/cv_builder/_skills.html app/templates/cv_builder/_generate_result.html app/templates/cv_builder/edit.html tests/test_cv_builder.py
git commit -m "feat: add CV builder editor UI with projects, experiences, skills panels and PDF generation"
```

---

### Task 12: Claude service

**Files:**
- Create: `app/services/claude_service.py`
- Test: `tests/test_claude_service.py`

**Step 1: Create `app/services/claude_service.py`**

```python
"""Claude API integration for job analysis and CV tailoring suggestions."""

from __future__ import annotations

import json
import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

_ANALYSIS_PROMPT = """\
You are helping tailor a CV for a job application. Analyze the fit between the candidate and the job.

JOB DESCRIPTION:
{job_description}

CANDIDATE CV DATA:
Summary: {summary}
Experiences: {experiences}
Projects: {projects}
Skills: {skills}

Return a JSON object with these exact keys:
- match_pct: integer 0-100 representing how well the candidate fits this role
- match_reasoning: 2-3 sentences explaining the match score
- summary_suggestion: a rewritten 3-4 sentence summary optimized for this specific job
- recommended_project_ids: list of project IDs (integers) most relevant to include
- bullet_suggestions: object mapping experience ID strings to lists of improved bullet points

Return ONLY the JSON object, no other text.
"""


def analyze_job(job_description: str, cv_context: dict) -> dict:
    """
    Call Claude API to analyze job fit and suggest CV tailoring.

    Args:
        job_description: Full text of the job posting.
        cv_context: Dict with keys 'summary', 'experiences', 'projects', 'skills'.
            - experiences: list of dicts with 'id', 'role', 'company', 'bullets'
            - projects: list of dicts with 'id', 'name', 'description', 'tech'
            - skills: dict of category -> list of skills

    Returns:
        Dict with keys: match_pct (int), match_reasoning (str),
        summary_suggestion (str), recommended_project_ids (list[int]),
        bullet_suggestions (dict[str, list[str]])

    Raises:
        ValueError: If Claude returns invalid or unparseable JSON.
        anthropic.APIError: If the API call fails.
    """
    api_key = os.getenv("CLAUDE_API_KEY")
    if not api_key:
        raise ValueError("CLAUDE_API_KEY not found in environment. Set it in .env file.")

    client = anthropic.Anthropic(api_key=api_key)

    prompt = _ANALYSIS_PROMPT.format(
        job_description=job_description,
        summary=cv_context.get("summary", ""),
        experiences=json.dumps(cv_context.get("experiences", []), indent=2),
        projects=json.dumps(cv_context.get("projects", []), indent=2),
        skills=json.dumps(cv_context.get("skills", {}), indent=2),
    )

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Claude returned invalid JSON. Response text: {response_text[:500]}. "
            f"Parse error: {e}"
        )

    # Validate required keys
    required_keys = {
        "match_pct",
        "match_reasoning",
        "summary_suggestion",
        "recommended_project_ids",
        "bullet_suggestions",
    }
    missing = required_keys - set(result.keys())
    if missing:
        raise ValueError(
            f"Claude response missing required keys: {missing}. "
            f"Got keys: {list(result.keys())}"
        )

    # Ensure match_pct is an int in range
    result["match_pct"] = int(result["match_pct"])
    if not 0 <= result["match_pct"] <= 100:
        raise ValueError(
            f"match_pct must be 0-100, got {result['match_pct']}"
        )

    return result
```

**Step 2: Create `tests/test_claude_service.py`**

```python
"""Tests for the Claude API integration service."""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import anthropic
import pytest

from app.services.claude_service import analyze_job

# Sample CV context used across tests
_SAMPLE_CV_CONTEXT = {
    "summary": "Systems Engineering student with strong Python and automation skills.",
    "experiences": [
        {
            "id": 1,
            "role": "Data Analyst",
            "company": "Kanal D",
            "bullets": ["Analyse digital campaigns.", "Build automation tools."],
        },
        {
            "id": 2,
            "role": "DevOps Engineer",
            "company": "Metaminds",
            "bullets": ["Docker multi-stage images.", "Kubernetes deployments."],
        },
    ],
    "projects": [
        {"id": 1, "name": "RISC-V Processor", "description": "Pipeline CPU.", "tech": "Verilog"},
        {"id": 2, "name": "Jeopardy Game", "description": "UE5 game.", "tech": "Unreal Engine"},
    ],
    "skills": {
        "Programming": ["Python", "C++", "Verilog"],
        "Data/Tools": ["MATLAB", "Selenium"],
    },
}

_VALID_RESPONSE = {
    "match_pct": 72,
    "match_reasoning": "The candidate has strong Python and data analysis skills relevant to this role. DevOps experience adds value but is not core to the position.",
    "summary_suggestion": "Data-focused engineer with hands-on Python automation experience and a strong analytical foundation from digital ad campaign optimization.",
    "recommended_project_ids": [1],
    "bullet_suggestions": {
        "1": [
            "Optimized digital ad campaign delivery using Python analytics, improving revenue tracking accuracy.",
            "Developed automated reporting pipelines reducing manual effort by 60%.",
        ],
        "2": [
            "Deployed containerized microservices on Kubernetes with CI/CD pipelines.",
        ],
    },
}


def _mock_claude_response(content_text: str):
    """Build a mock Messages.create return value."""
    block = SimpleNamespace(text=content_text)
    return SimpleNamespace(content=[block])


class TestAnalyzeJobSuccess:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_returns_valid_dict(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(_VALID_RESPONSE)
        )

        result = analyze_job("We need a Python data analyst...", _SAMPLE_CV_CONTEXT)

        assert isinstance(result, dict)
        assert result["match_pct"] == 72
        assert isinstance(result["match_pct"], int)
        assert 0 <= result["match_pct"] <= 100
        assert "match_reasoning" in result
        assert "summary_suggestion" in result
        assert "recommended_project_ids" in result
        assert isinstance(result["recommended_project_ids"], list)
        assert "bullet_suggestions" in result
        assert isinstance(result["bullet_suggestions"], dict)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_calls_claude_with_correct_model(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(_VALID_RESPONSE)
        )

        analyze_job("Job description here.", _SAMPLE_CV_CONTEXT)

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["model"] == "claude-sonnet-4-6"
        assert call_kwargs["max_tokens"] == 2048
        assert len(call_kwargs["messages"]) == 1
        assert call_kwargs["messages"][0]["role"] == "user"


class TestAnalyzeJobInvalidJson:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_malformed_json(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            "Here is the analysis: {invalid json"
        )

        with pytest.raises(ValueError, match="Claude returned invalid JSON"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_missing_keys(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        incomplete = {"match_pct": 50}  # Missing all other keys
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(incomplete)
        )

        with pytest.raises(ValueError, match="missing required keys"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_invalid_match_pct(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        bad_response = dict(_VALID_RESPONSE)
        bad_response["match_pct"] = 150
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(bad_response)
        )

        with pytest.raises(ValueError, match="match_pct must be 0-100"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)


class TestAnalyzeJobApiError:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_propagates_api_error(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.side_effect = anthropic.APIConnectionError(
            request=MagicMock()
        )

        with pytest.raises(anthropic.APIConnectionError):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    def test_raises_valueerror_when_no_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            # Also clear any cached key by reloading
            with patch("app.services.claude_service.os.getenv", return_value=None):
                with pytest.raises(ValueError, match="CLAUDE_API_KEY not found"):
                    analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)
```

**Step 3: Run the tests**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker && python -m pytest tests/test_claude_service.py -v
```

Expected output:
```
tests/test_claude_service.py::TestAnalyzeJobSuccess::test_returns_valid_dict PASSED
tests/test_claude_service.py::TestAnalyzeJobSuccess::test_calls_claude_with_correct_model PASSED
tests/test_claude_service.py::TestAnalyzeJobInvalidJson::test_raises_valueerror_on_malformed_json PASSED
tests/test_claude_service.py::TestAnalyzeJobInvalidJson::test_raises_valueerror_on_missing_keys PASSED
tests/test_claude_service.py::TestAnalyzeJobInvalidJson::test_raises_valueerror_on_invalid_match_pct PASSED
tests/test_claude_service.py::TestAnalyzeJobApiError::test_propagates_api_error PASSED
tests/test_claude_service.py::TestAnalyzeJobApiError::test_raises_valueerror_when_no_api_key PASSED

7 passed
```

**Step 4: Run full test suite**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker && python -m pytest tests/ -v
```

Expected output: all tests from `test_latex_service.py`, `test_cv_builder.py`, and `test_claude_service.py` pass (28 total).

**Commit:**
```bash
git add app/services/claude_service.py tests/test_claude_service.py
git commit -m "feat: add Claude API service for job analysis and CV tailoring suggestions"
```

### Task 13: Claude Analysis UI

**Files:**
- Modify: `app/routes/applications.py`
- Modify: `app/routes/cv_builder.py`
- Create: `app/templates/applications/_claude_suggestions.html`
- Modify: `app/templates/applications/detail.html`
- Create: `tests/test_claude_ui.py`

**Step 1: Write the test file `tests/test_claude_ui.py`**

```python
# tests/test_claude_ui.py
from unittest.mock import patch, MagicMock

from app.models import Application, CVVariant


def test_analyze_returns_partial_with_match_pct(client, db_session):
    """POST /applications/{id}/analyze returns 200 with match_pct in HTML."""
    # Seed an application with a job description and a CV variant
    variant = CVVariant(
        name="Test Variant",
        base_template="basic",
        summary="Experienced developer",
        included_project_ids="[]",
        experience_overrides="{}",
        skills_overrides="{}",
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    app = Application(
        company="Acme Corp",
        role="Backend Engineer",
        job_description="We need a Python developer with FastAPI experience.",
        status="saved",
        cv_variant_id=variant.id,
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    mock_result = {
        "match_pct": 82,
        "match_reasoning": "Strong alignment with Python and FastAPI requirements.",
        "suggested_summary": "Backend engineer with deep FastAPI and Python expertise.",
        "recommended_projects": ["CV Maker", "API Gateway"],
        "experience_suggestions": {
            "1": {
                "company": "Previous Corp",
                "bullets": [
                    "Built high-throughput FastAPI services handling 10k req/s",
                    "Designed SQLAlchemy models for multi-tenant architecture",
                ],
            }
        },
    }

    with patch("app.routes.applications.analyze_job", return_value=mock_result):
        response = client.post(f"/applications/{app.id}/analyze")

    assert response.status_code == 200
    html = response.text
    assert "82" in html
    assert "Strong alignment" in html

    # Verify DB was updated
    db_session.refresh(app)
    assert app.match_pct == 82
    assert "Strong alignment" in app.match_reasoning


def test_analyze_nonexistent_application(client):
    """POST /applications/9999/analyze returns 404."""
    with patch("app.routes.applications.analyze_job", return_value={}):
        response = client.post("/applications/9999/analyze")
    assert response.status_code == 404


def test_analyze_no_job_description(client, db_session):
    """POST /applications/{id}/analyze with empty job_description returns 400."""
    app = Application(
        company="Empty Corp",
        role="Role",
        job_description="",
        status="saved",
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    response = client.post(f"/applications/{app.id}/analyze")
    assert response.status_code == 400


def test_cv_variant_summary_update(client, db_session):
    """POST /cv-variants/{id}/summary updates the variant summary."""
    variant = CVVariant(
        name="Update Test",
        base_template="basic",
        summary="Old summary",
        included_project_ids="[]",
        experience_overrides="{}",
        skills_overrides="{}",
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

    db_session.refresh(variant)
    assert variant.summary == "New AI-suggested summary"
```

**Run tests (expect failures):**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_claude_ui.py -v
# Expected: FAILED (routes not implemented yet)
```

**Step 2: Add the analyze endpoint to `app/routes/applications.py`**

Add these imports at the top of the file:

```python
from app.services.claude_service import analyze_job
from app.models import Application, Project, Experience, CVVariant
```

Add this route to the router in `app/routes/applications.py`:

```python
@router.post("/applications/{id}/analyze")
def analyze_application(id: int, request: Request, db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.id == id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if not application.job_description or not application.job_description.strip():
        raise HTTPException(status_code=400, detail="No job description to analyze")

    # Build CV context from all projects and experiences for broad analysis
    projects = db.query(Project).all()
    experiences = db.query(Experience).all()

    cv_context = {
        "projects": [
            {"name": p.name, "description": p.description, "technologies": p.technologies}
            for p in projects
        ],
        "experiences": [
            {
                "id": e.id,
                "company": e.company,
                "role": e.role,
                "bullets": e.bullets,
            }
            for e in experiences
        ],
    }

    result = analyze_job(application.job_description, cv_context)

    application.match_pct = result.get("match_pct")
    application.match_reasoning = result.get("match_reasoning")
    db.commit()
    db.refresh(application)

    return templates.TemplateResponse(
        "applications/_claude_suggestions.html",
        {
            "request": request,
            "app": application,
            "result": result,
        },
    )
```

**Step 3: Add the summary update endpoint to `app/routes/cv_builder.py`**

Add this route to the router in `app/routes/cv_builder.py`:

```python
@router.post("/cv-variants/{id}/summary")
def update_variant_summary(
    id: int, request: Request, summary: str = Form(...), db: Session = Depends(get_db)
):
    variant = db.query(CVVariant).filter(CVVariant.id == id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="CV variant not found")

    variant.summary = summary
    db.commit()
    db.refresh(variant)

    return HTMLResponse(
        f'<textarea name="summary" rows="4"'
        f' class="w-full border border-gray-300 rounded-lg p-3 font-mono text-sm'
        f' focus:ring-2 focus:ring-blue-500 focus:border-blue-500"'
        f">{variant.summary}</textarea>"
    )
```

Ensure these imports are present at the top of `app/routes/cv_builder.py`:

```python
from fastapi import Form, HTTPException
from fastapi.responses import HTMLResponse
from app.models import CVVariant
```

**Step 4: Create `app/templates/applications/_claude_suggestions.html`**

```html
{# app/templates/applications/_claude_suggestions.html #}
{% set pct = result.get("match_pct", 0) %}
{% if pct >= 70 %}
  {% set badge_color = "bg-green-100 text-green-800 border-green-300" %}
{% elif pct >= 40 %}
  {% set badge_color = "bg-amber-100 text-amber-800 border-amber-300" %}
{% else %}
  {% set badge_color = "bg-red-100 text-red-800 border-red-300" %}
{% endif %}

<div class="space-y-6">
  <!-- Match Percentage Badge -->
  <div class="flex items-center gap-4">
    <span class="inline-flex items-center justify-center w-20 h-20 rounded-full border-2 text-2xl font-bold {{ badge_color }}">
      {{ pct }}%
    </span>
    <div>
      <h3 class="text-lg font-semibold text-gray-900">Job Match Score</h3>
      <p class="text-sm text-gray-500">Based on Claude's analysis of your profile vs. this role</p>
    </div>
  </div>

  <!-- Match Reasoning -->
  <div class="bg-white border border-gray-200 rounded-lg p-4">
    <h4 class="font-semibold text-gray-900 mb-2">Analysis</h4>
    <p class="text-gray-700 leading-relaxed">{{ result.get("match_reasoning", "") }}</p>
  </div>

  <!-- Suggested Summary -->
  {% if result.get("suggested_summary") %}
  <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
    <h4 class="font-semibold text-blue-900 mb-2">Suggested Summary</h4>
    <p class="text-blue-800 mb-3">{{ result["suggested_summary"] }}</p>
    {% if app.cv_variant_id %}
    <form>
      <input type="hidden" name="summary" value="{{ result['suggested_summary'] }}">
      <button type="submit"
              hx-post="/cv-variants/{{ app.cv_variant_id }}/summary"
              hx-target="#summary-field"
              hx-swap="innerHTML"
              hx-include="closest form"
              class="inline-flex items-center px-3 py-1.5 text-sm font-medium text-blue-700 bg-blue-100 border border-blue-300 rounded-md hover:bg-blue-200 transition-colors">
        Apply to CV variant
      </button>
    </form>
    {% endif %}
  </div>
  {% endif %}

  <!-- Recommended Projects -->
  {% if result.get("recommended_projects") %}
  <div class="bg-white border border-gray-200 rounded-lg p-4">
    <h4 class="font-semibold text-gray-900 mb-2">Recommended Projects to Highlight</h4>
    <ul class="space-y-1">
      {% for project_name in result["recommended_projects"] %}
      <li class="flex items-center gap-2">
        <input type="checkbox" checked
               class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
               id="rec-project-{{ loop.index }}">
        <label for="rec-project-{{ loop.index }}" class="text-gray-700">{{ project_name }}</label>
      </li>
      {% endfor %}
    </ul>
  </div>
  {% endif %}

  <!-- Experience Bullet Suggestions -->
  {% if result.get("experience_suggestions") %}
  <div class="bg-white border border-gray-200 rounded-lg p-4">
    <h4 class="font-semibold text-gray-900 mb-3">Bullet Suggestions by Experience</h4>
    <div class="space-y-3">
      {% for exp_id, suggestion in result["experience_suggestions"].items() %}
      <details class="border border-gray-200 rounded-lg">
        <summary class="cursor-pointer px-4 py-2 bg-gray-50 hover:bg-gray-100 rounded-t-lg font-medium text-gray-800">
          {{ suggestion.get("company", "Experience") }} — {{ suggestion.get("role", "") }}
        </summary>
        <div class="px-4 py-3 space-y-2">
          {% for bullet in suggestion.get("bullets", []) %}
          <div class="flex items-start gap-2">
            <span class="text-gray-400 mt-0.5">•</span>
            <p class="text-gray-700 text-sm flex-1">{{ bullet }}</p>
            {% if app.cv_variant_id %}
            <button hx-post="/cv-variants/{{ app.cv_variant_id }}/experiences/{{ exp_id }}/bullets"
                    hx-vals='{"bullet": "{{ bullet | replace("\"", "\\\"") }}"}'
                    hx-swap="none"
                    class="shrink-0 text-xs text-blue-600 hover:text-blue-800 underline">
              Apply
            </button>
            {% endif %}
          </div>
          {% endfor %}
        </div>
      </details>
      {% endfor %}
    </div>
  </div>
  {% endif %}
</div>
```

**Step 5: Update `app/templates/applications/detail.html` to include the Claude analysis panel**

Add this block in the application detail template, after the job description section:

```html
<!-- Claude Analysis Section -->
<div class="mt-8 bg-gray-50 border border-gray-200 rounded-xl p-6">
  <div class="flex items-center justify-between mb-4">
    <h2 class="text-xl font-bold text-gray-900">Claude Analysis</h2>
    <div class="flex items-center gap-3">
      <div id="claude-spinner" class="htmx-indicator text-sm text-gray-500">
        <svg class="animate-spin inline-block w-4 h-4 mr-1" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
        </svg>
        Analyzing...
      </div>
      <button hx-post="/applications/{{ app.id }}/analyze"
              hx-target="#claude-panel"
              hx-swap="innerHTML"
              hx-indicator="#claude-spinner"
              class="inline-flex items-center px-4 py-2 text-sm font-medium text-white bg-purple-600 border border-transparent rounded-lg hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500 transition-colors">
        Analyze with Claude
      </button>
    </div>
  </div>
  <div id="claude-panel">
    {% if app.match_pct is not none %}
      {% set result = {"match_pct": app.match_pct, "match_reasoning": app.match_reasoning or ""} %}
      {% include "applications/_claude_suggestions.html" %}
    {% else %}
      <p class="text-gray-500 text-sm">Click "Analyze with Claude" to get job match analysis and CV suggestions.</p>
    {% endif %}
  </div>
</div>
```

**Step 6: Run tests (expect pass)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_claude_ui.py -v
# Expected:
# tests/test_claude_ui.py::test_analyze_returns_partial_with_match_pct PASSED
# tests/test_claude_ui.py::test_analyze_nonexistent_application PASSED
# tests/test_claude_ui.py::test_analyze_no_job_description PASSED
# tests/test_claude_ui.py::test_cv_variant_summary_update PASSED
```

**Commit:**

```bash
git add app/routes/applications.py app/routes/cv_builder.py \
       app/templates/applications/_claude_suggestions.html \
       app/templates/applications/detail.html \
       tests/test_claude_ui.py
git commit -m "feat: add Claude analysis UI with match scoring and CV suggestions"
```

---

### Task 14: Cover Letters

**Files:**
- Create: `app/routes/cover_letters.py`
- Create: `app/templates/cover_letters/list.html`
- Create: `app/templates/cover_letters/edit.html`
- Create: `app/templates/cover_letters/_draft_result.html`
- Modify: `app/main.py`
- Create: `tests/test_cover_letters.py`

**Step 1: Write the test file `tests/test_cover_letters.py`**

```python
# tests/test_cover_letters.py
from unittest.mock import patch, MagicMock

from app.models import CoverLetter, Application, CVVariant, Experience


def test_list_cover_letters(client, db_session):
    """GET /cover-letters returns 200 and lists cover letters."""
    cl = CoverLetter(name="Test Letter", content="Dear hiring manager...")
    db_session.add(cl)
    db_session.commit()

    response = client.get("/cover-letters")
    assert response.status_code == 200
    assert "Test Letter" in response.text


def test_list_cover_letters_empty(client):
    """GET /cover-letters returns 200 even with no cover letters."""
    response = client.get("/cover-letters")
    assert response.status_code == 200


def test_create_cover_letter_redirects(client, db_session):
    """POST /cover-letters creates a record and redirects to edit."""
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
    """GET /cover-letters/new returns 200 with a blank form."""
    response = client.get("/cover-letters/new")
    assert response.status_code == 200
    assert "name" in response.text.lower()


def test_get_cover_letter_edit(client, db_session):
    """GET /cover-letters/{id} returns 200 with existing content."""
    cl = CoverLetter(name="Edit Me", content="Some content here")
    db_session.add(cl)
    db_session.commit()
    db_session.refresh(cl)

    response = client.get(f"/cover-letters/{cl.id}")
    assert response.status_code == 200
    assert "Edit Me" in response.text
    assert "Some content here" in response.text


def test_update_cover_letter(client, db_session):
    """POST /cover-letters/{id} saves content and redirects."""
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
    """POST /cover-letters/{id}/draft returns partial with drafted text."""
    variant = CVVariant(
        name="Draft Variant",
        base_template="basic",
        summary="Full-stack developer with 5 years experience",
        included_project_ids="[]",
        experience_overrides="{}",
        skills_overrides="{}",
    )
    db_session.add(variant)
    db_session.commit()
    db_session.refresh(variant)

    app = Application(
        company="Draft Corp",
        role="Senior Dev",
        job_description="Looking for a senior full-stack developer with React and Python.",
        status="saved",
        cv_variant_id=variant.id,
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    cl = CoverLetter(name="Draft Letter", content="")
    db_session.add(cl)
    db_session.commit()
    db_session.refresh(cl)

    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Dear Hiring Manager,\n\nI am excited to apply for the Senior Dev role at Draft Corp.\n\nSincerely,\nCandidate")]

    with patch("app.routes.cover_letters.anthropic_client") as mock_client:
        mock_client.messages.create.return_value = mock_response
        response = client.post(
            f"/cover-letters/{cl.id}/draft",
            data={
                "application_id": str(app.id),
                "cv_variant_id": str(variant.id),
            },
        )

    assert response.status_code == 200
    assert "Dear Hiring Manager" in response.text
    assert "Draft Corp" in response.text


def test_get_nonexistent_cover_letter(client):
    """GET /cover-letters/9999 returns 404."""
    response = client.get("/cover-letters/9999")
    assert response.status_code == 404
```

**Run tests (expect failures):**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_cover_letters.py -v
# Expected: FAILED (routes not implemented yet)
```

**Step 2: Create `app/routes/cover_letters.py`**

```python
# app/routes/cover_letters.py
import os

import anthropic
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, CoverLetter, CVVariant, Experience
from app.templates import templates

router = APIRouter()

anthropic_client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY", ""))


@router.get("/cover-letters")
def list_cover_letters(request: Request, db: Session = Depends(get_db)):
    cover_letters = db.query(CoverLetter).order_by(CoverLetter.created_at.desc()).all()
    applications = db.query(Application).all()
    app_map = {a.id: a for a in applications}
    return templates.TemplateResponse(
        "cover_letters/list.html",
        {
            "request": request,
            "cover_letters": cover_letters,
            "app_map": app_map,
        },
    )


@router.get("/cover-letters/new")
def new_cover_letter(request: Request, db: Session = Depends(get_db)):
    applications = db.query(Application).all()
    variants = db.query(CVVariant).all()
    return templates.TemplateResponse(
        "cover_letters/edit.html",
        {
            "request": request,
            "cover_letter": None,
            "applications": applications,
            "variants": variants,
        },
    )


@router.post("/cover-letters")
def create_cover_letter(
    request: Request,
    name: str = Form(...),
    db: Session = Depends(get_db),
):
    cl = CoverLetter(name=name, content="")
    db.add(cl)
    db.commit()
    db.refresh(cl)
    return RedirectResponse(url=f"/cover-letters/{cl.id}", status_code=303)


@router.get("/cover-letters/{id}")
def edit_cover_letter(id: int, request: Request, db: Session = Depends(get_db)):
    cl = db.query(CoverLetter).filter(CoverLetter.id == id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    applications = db.query(Application).all()
    variants = db.query(CVVariant).all()
    return templates.TemplateResponse(
        "cover_letters/edit.html",
        {
            "request": request,
            "cover_letter": cl,
            "applications": applications,
            "variants": variants,
        },
    )


@router.post("/cover-letters/{id}")
def update_cover_letter(
    id: int,
    name: str = Form(...),
    content: str = Form(""),
    db: Session = Depends(get_db),
):
    cl = db.query(CoverLetter).filter(CoverLetter.id == id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    cl.name = name
    cl.content = content
    db.commit()
    return RedirectResponse(url=f"/cover-letters/{cl.id}", status_code=303)


@router.post("/cover-letters/{id}/draft")
def draft_cover_letter(
    id: int,
    request: Request,
    application_id: int = Form(...),
    cv_variant_id: int = Form(...),
    db: Session = Depends(get_db),
):
    cl = db.query(CoverLetter).filter(CoverLetter.id == id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    variant = db.query(CVVariant).filter(CVVariant.id == cv_variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="CV variant not found")

    # Build experience text
    experiences = db.query(Experience).all()
    experiences_text = "\n".join(
        f"- {e.role} at {e.company}: {e.bullets}" for e in experiences
    )

    job_description = application.job_description or ""
    cv_summary = variant.summary or ""

    prompt = f"""Write a professional cover letter for this job application.

JOB DESCRIPTION:
{job_description}

CANDIDATE SUMMARY:
{cv_summary}

CANDIDATE EXPERIENCE:
{experiences_text}

Write a 3-paragraph cover letter: opening (why this role/company), middle (relevant experience and skills), closing (call to action). Be specific to the job description. Do not use generic phrases. Output only the cover letter text."""

    response = anthropic_client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    drafted_text = response.content[0].text

    return templates.TemplateResponse(
        "cover_letters/_draft_result.html",
        {
            "request": request,
            "drafted_text": drafted_text,
            "cover_letter": cl,
        },
    )
```

**Step 3: Create `app/templates/cover_letters/list.html`**

```html
{% extends "base.html" %}

{% block title %}Cover Letters{% endblock %}

{% block content %}
<div class="max-w-5xl mx-auto">
  <div class="flex items-center justify-between mb-8">
    <h1 class="text-3xl font-bold text-gray-900">Cover Letters</h1>
    <a href="/cover-letters/new"
       class="inline-flex items-center px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-lg hover:bg-blue-700 transition-colors">
      + New Cover Letter
    </a>
  </div>

  {% if cover_letters %}
  <div class="bg-white border border-gray-200 rounded-xl overflow-hidden">
    <table class="min-w-full divide-y divide-gray-200">
      <thead class="bg-gray-50">
        <tr>
          <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
          <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Linked Application</th>
          <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
          <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
        </tr>
      </thead>
      <tbody class="bg-white divide-y divide-gray-200">
        {% for cl in cover_letters %}
        <tr class="hover:bg-gray-50">
          <td class="px-6 py-4 whitespace-nowrap">
            <span class="text-sm font-medium text-gray-900">{{ cl.name }}</span>
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
            {% if cl.application_id and cl.application_id in app_map %}
              {{ app_map[cl.application_id].company }} — {{ app_map[cl.application_id].role }}
            {% else %}
              <span class="text-gray-400">None</span>
            {% endif %}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
            {{ cl.created_at.strftime("%Y-%m-%d") if cl.created_at else "—" }}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-right text-sm">
            <a href="/cover-letters/{{ cl.id }}"
               class="text-blue-600 hover:text-blue-800 font-medium">Edit</a>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
  {% else %}
  <div class="text-center py-12 bg-white border border-gray-200 rounded-xl">
    <p class="text-gray-500 mb-4">No cover letters yet.</p>
    <a href="/cover-letters/new"
       class="text-blue-600 hover:text-blue-800 font-medium">Create your first cover letter</a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

**Step 4: Create `app/templates/cover_letters/edit.html`**

```html
{% extends "base.html" %}

{% block title %}{{ "Edit" if cover_letter else "New" }} Cover Letter{% endblock %}

{% block content %}
<div class="max-w-4xl mx-auto">
  <div class="mb-6">
    <a href="/cover-letters" class="text-sm text-blue-600 hover:text-blue-800">&larr; Back to Cover Letters</a>
  </div>

  <h1 class="text-3xl font-bold text-gray-900 mb-8">
    {{ "Edit Cover Letter" if cover_letter else "New Cover Letter" }}
  </h1>

  {% if cover_letter %}
  {# Edit existing cover letter #}
  <form method="post" action="/cover-letters/{{ cover_letter.id }}" class="space-y-6">
    <div>
      <label for="name" class="block text-sm font-medium text-gray-700 mb-1">Name</label>
      <input type="text" id="name" name="name" value="{{ cover_letter.name }}" required
             class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
    </div>

    <div>
      <label for="content" class="block text-sm font-medium text-gray-700 mb-1">Content</label>
      <div id="summary-field">
        <textarea id="content" name="content" rows="16"
                  class="w-full border border-gray-300 rounded-lg p-3 font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500">{{ cover_letter.content or "" }}</textarea>
      </div>
    </div>

    <div class="flex gap-3">
      <button type="submit"
              class="inline-flex items-center px-6 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-lg hover:bg-blue-700 transition-colors">
        Save
      </button>
      <a href="/cover-letters"
         class="inline-flex items-center px-6 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
        Cancel
      </a>
    </div>
  </form>

  {# Draft with Claude section #}
  <div class="mt-10 bg-purple-50 border border-purple-200 rounded-xl p-6">
    <h2 class="text-lg font-bold text-purple-900 mb-4">Draft with Claude</h2>
    <form hx-post="/cover-letters/{{ cover_letter.id }}/draft"
          hx-target="#draft-result"
          hx-swap="innerHTML"
          hx-indicator="#draft-spinner"
          class="space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label for="application_id" class="block text-sm font-medium text-purple-800 mb-1">Application</label>
          <select id="application_id" name="application_id" required
                  class="w-full border border-purple-300 rounded-lg px-3 py-2 text-sm bg-white focus:ring-2 focus:ring-purple-500">
            <option value="">Select an application...</option>
            {% for app in applications %}
            <option value="{{ app.id }}">{{ app.company }} — {{ app.role }}</option>
            {% endfor %}
          </select>
        </div>
        <div>
          <label for="cv_variant_id" class="block text-sm font-medium text-purple-800 mb-1">CV Variant</label>
          <select id="cv_variant_id" name="cv_variant_id" required
                  class="w-full border border-purple-300 rounded-lg px-3 py-2 text-sm bg-white focus:ring-2 focus:ring-purple-500">
            <option value="">Select a CV variant...</option>
            {% for v in variants %}
            <option value="{{ v.id }}">{{ v.name }}</option>
            {% endfor %}
          </select>
        </div>
      </div>
      <div class="flex items-center gap-3">
        <button type="submit"
                class="inline-flex items-center px-4 py-2 text-sm font-medium text-white bg-purple-600 border border-transparent rounded-lg hover:bg-purple-700 transition-colors">
          Generate Draft
        </button>
        <div id="draft-spinner" class="htmx-indicator text-sm text-purple-600">
          <svg class="animate-spin inline-block w-4 h-4 mr-1" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
          </svg>
          Generating...
        </div>
      </div>
    </form>
    <div id="draft-result" class="mt-4"></div>
  </div>

  {% else %}
  {# New cover letter form #}
  <form method="post" action="/cover-letters" class="space-y-6">
    <div>
      <label for="name" class="block text-sm font-medium text-gray-700 mb-1">Name</label>
      <input type="text" id="name" name="name" required placeholder="e.g., Cover Letter — Acme Corp Backend Role"
             class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
    </div>

    <div class="flex gap-3">
      <button type="submit"
              class="inline-flex items-center px-6 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-lg hover:bg-blue-700 transition-colors">
        Create
      </button>
      <a href="/cover-letters"
         class="inline-flex items-center px-6 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
        Cancel
      </a>
    </div>
  </form>
  {% endif %}
</div>
{% endblock %}
```

**Step 5: Create `app/templates/cover_letters/_draft_result.html`**

```html
{# app/templates/cover_letters/_draft_result.html #}
<div class="bg-white border border-purple-200 rounded-lg p-4 space-y-4">
  <h3 class="font-semibold text-purple-900">Generated Draft</h3>
  <div class="bg-gray-50 border border-gray-200 rounded-lg p-4">
    <pre class="whitespace-pre-wrap text-sm text-gray-800 font-mono leading-relaxed" id="drafted-text">{{ drafted_text }}</pre>
  </div>
  <button type="button"
          onclick="document.getElementById('content').value = document.getElementById('drafted-text').textContent;"
          class="inline-flex items-center px-4 py-2 text-sm font-medium text-purple-700 bg-purple-100 border border-purple-300 rounded-lg hover:bg-purple-200 transition-colors">
    Use this draft
  </button>
</div>
```

**Step 6: Register the router in `app/main.py`**

Add to the imports section of `app/main.py`:

```python
from app.routes.cover_letters import router as cover_letters_router
```

Add to the router registration section:

```python
app.include_router(cover_letters_router)
```

**Step 7: Run tests (expect pass)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_cover_letters.py -v
# Expected:
# tests/test_cover_letters.py::test_list_cover_letters PASSED
# tests/test_cover_letters.py::test_list_cover_letters_empty PASSED
# tests/test_cover_letters.py::test_create_cover_letter_redirects PASSED
# tests/test_cover_letters.py::test_get_new_cover_letter_form PASSED
# tests/test_cover_letters.py::test_get_cover_letter_edit PASSED
# tests/test_cover_letters.py::test_update_cover_letter PASSED
# tests/test_cover_letters.py::test_draft_cover_letter_with_claude PASSED
# tests/test_cover_letters.py::test_get_nonexistent_cover_letter PASSED
```

**Commit:**

```bash
git add app/routes/cover_letters.py \
       app/templates/cover_letters/list.html \
       app/templates/cover_letters/edit.html \
       app/templates/cover_letters/_draft_result.html \
       app/main.py \
       tests/test_cover_letters.py
git commit -m "feat: add cover letter CRUD with Claude draft generation"
```

---

### Task 15: Settings Page

**Files:**
- Create: `app/routes/settings.py`
- Create: `app/templates/settings.html`
- Modify: `app/main.py`
- Create: `tests/test_settings.py`

**Step 1: Write the test file `tests/test_settings.py`**

```python
# tests/test_settings.py
from unittest.mock import patch
from pathlib import Path

from app.models import Settings


def test_get_settings_page(client):
    """GET /settings returns 200 and contains expected form fields."""
    response = client.get("/settings")
    assert response.status_code == 200
    assert "Ghosting threshold" in response.text
    assert "LaTeX compiler" in response.text
    assert "Claude API Key" in response.text


def test_post_settings_updates_ghosting_threshold(client, db_session):
    """POST /settings updates the ghosting_threshold_days setting in DB."""
    response = client.post(
        "/settings",
        data={
            "ghosting_threshold_days": "14",
            "latex_compiler": "tectonic",
            "claude_api_key": "",
        },
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)
    assert "saved=1" in response.headers["location"]

    setting = (
        db_session.query(Settings)
        .filter_by(key="ghosting_threshold_days")
        .first()
    )
    assert setting is not None
    assert setting.value == "14"


def test_post_settings_updates_latex_compiler(client, db_session):
    """POST /settings updates the latex_compiler setting in DB."""
    response = client.post(
        "/settings",
        data={
            "ghosting_threshold_days": "7",
            "latex_compiler": "pdflatex",
            "claude_api_key": "",
        },
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)

    setting = (
        db_session.query(Settings)
        .filter_by(key="latex_compiler")
        .first()
    )
    assert setting is not None
    assert setting.value == "pdflatex"


def test_post_settings_writes_claude_api_key_to_env(client, tmp_path):
    """POST /settings with claude_api_key writes it to .env file."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("EXISTING_VAR=hello\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.post(
            "/settings",
            data={
                "ghosting_threshold_days": "7",
                "latex_compiler": "tectonic",
                "claude_api_key": "sk-ant-test-key-12345",
            },
            follow_redirects=False,
        )

    assert response.status_code in (302, 303)
    env_content = fake_env.read_text()
    assert "CLAUDE_API_KEY=sk-ant-test-key-12345" in env_content
    assert "EXISTING_VAR=hello" in env_content


def test_post_settings_does_not_write_empty_key(client, tmp_path):
    """POST /settings with empty claude_api_key does not modify .env."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("EXISTING_VAR=hello\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.post(
            "/settings",
            data={
                "ghosting_threshold_days": "7",
                "latex_compiler": "tectonic",
                "claude_api_key": "",
            },
            follow_redirects=False,
        )

    assert response.status_code in (302, 303)
    env_content = fake_env.read_text()
    assert "CLAUDE_API_KEY" not in env_content


def test_get_settings_shows_key_configured(client, tmp_path):
    """GET /settings shows key configured status when CLAUDE_API_KEY is in .env."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("CLAUDE_API_KEY=sk-ant-some-key\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.get("/settings")

    assert response.status_code == 200
    assert "Key configured" in response.text


def test_get_settings_shows_no_key(client, tmp_path):
    """GET /settings shows no key status when CLAUDE_API_KEY is absent."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("OTHER_VAR=something\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.get("/settings")

    assert response.status_code == 200
    assert "No key set" in response.text


def test_get_settings_with_saved_flash(client):
    """GET /settings?saved=1 shows flash message."""
    response = client.get("/settings?saved=1")
    assert response.status_code == 200
    assert "Settings saved" in response.text
```

**Run tests (expect failures):**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_settings.py -v
# Expected: FAILED (routes not implemented yet)
```

**Step 2: Create `app/routes/settings.py`**

```python
# app/routes/settings.py
from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Settings
from app.templates import templates

router = APIRouter()

ENV_PATH = Path(__file__).parent.parent.parent / ".env"


def read_env_key(key: str) -> str | None:
    """Read a key from the .env file. Returns the value or None."""
    if not ENV_PATH.exists():
        return None
    for line in ENV_PATH.read_text().splitlines():
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    return None


def write_env_key(key: str, value: str):
    """Write or update a key in the .env file."""
    lines = ENV_PATH.read_text().splitlines() if ENV_PATH.exists() else []
    new_lines = [l for l in lines if not l.startswith(f"{key}=")]
    new_lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n")


def get_setting(db: Session, key: str, default: str = "") -> str:
    """Get a setting value from the database."""
    setting = db.query(Settings).filter_by(key=key).first()
    return setting.value if setting else default


def set_setting(db: Session, key: str, value: str):
    """Set a setting value in the database (upsert)."""
    setting = db.query(Settings).filter_by(key=key).first()
    if setting:
        setting.value = value
    else:
        setting = Settings(key=key, value=value)
        db.add(setting)
    db.commit()


@router.get("/settings")
def settings_page(request: Request, saved: str = "", db: Session = Depends(get_db)):
    ghosting_threshold = get_setting(db, "ghosting_threshold_days", "7")
    latex_compiler = get_setting(db, "latex_compiler", "tectonic")
    claude_key_set = read_env_key("CLAUDE_API_KEY") is not None

    return templates.TemplateResponse(
        "settings.html",
        {
            "request": request,
            "ghosting_threshold": ghosting_threshold,
            "latex_compiler": latex_compiler,
            "claude_key_set": claude_key_set,
            "saved": saved == "1",
        },
    )


@router.post("/settings")
def update_settings(
    ghosting_threshold_days: str = Form("7"),
    latex_compiler: str = Form("tectonic"),
    claude_api_key: str = Form(""),
    db: Session = Depends(get_db),
):
    set_setting(db, "ghosting_threshold_days", ghosting_threshold_days)
    set_setting(db, "latex_compiler", latex_compiler)

    if claude_api_key.strip():
        write_env_key("CLAUDE_API_KEY", claude_api_key.strip())

    return RedirectResponse(url="/settings?saved=1", status_code=303)
```

**Step 3: Create `app/templates/settings.html`**

```html
{% extends "base.html" %}

{% block title %}Settings{% endblock %}

{% block content %}
<div class="max-w-2xl mx-auto">
  <h1 class="text-3xl font-bold text-gray-900 mb-8">Settings</h1>

  {% if saved %}
  <div class="mb-6 bg-green-50 border border-green-200 text-green-800 rounded-lg px-4 py-3 text-sm font-medium">
    Settings saved.
  </div>
  {% endif %}

  <form method="post" action="/settings" class="space-y-8">
    <!-- Application Settings -->
    <div class="bg-white border border-gray-200 rounded-xl p-6 space-y-6">
      <h2 class="text-lg font-semibold text-gray-900">Application Settings</h2>

      <div>
        <label for="ghosting_threshold_days" class="block text-sm font-medium text-gray-700 mb-1">
          Ghosting threshold (days)
        </label>
        <p class="text-xs text-gray-500 mb-2">
          Number of days without activity before an application is flagged as potentially ghosted.
        </p>
        <input type="number"
               id="ghosting_threshold_days"
               name="ghosting_threshold_days"
               value="{{ ghosting_threshold }}"
               min="1"
               max="365"
               class="w-32 border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
      </div>

      <div>
        <label for="latex_compiler" class="block text-sm font-medium text-gray-700 mb-1">
          LaTeX compiler command
        </label>
        <p class="text-xs text-gray-500 mb-2">
          The command used to compile LaTeX documents (e.g., tectonic, pdflatex, xelatex).
        </p>
        <input type="text"
               id="latex_compiler"
               name="latex_compiler"
               value="{{ latex_compiler }}"
               class="w-64 border border-gray-300 rounded-lg px-3 py-2 text-sm font-mono focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
      </div>
    </div>

    <!-- Claude Integration -->
    <div class="bg-white border border-gray-200 rounded-xl p-6 space-y-4">
      <h2 class="text-lg font-semibold text-gray-900">Claude Integration</h2>

      <div>
        <label for="claude_api_key" class="block text-sm font-medium text-gray-700 mb-1">
          Claude API Key
        </label>
        <div class="flex items-center gap-3 mb-2">
          {% if claude_key_set %}
          <span class="inline-flex items-center text-sm text-green-700 bg-green-50 border border-green-200 rounded-full px-3 py-0.5">
            &#10003; Key configured
          </span>
          {% else %}
          <span class="inline-flex items-center text-sm text-red-700 bg-red-50 border border-red-200 rounded-full px-3 py-0.5">
            &#10007; No key set
          </span>
          {% endif %}
        </div>
        <input type="password"
               id="claude_api_key"
               name="claude_api_key"
               placeholder="Enter new key to update (current key hidden)"
               class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
        <p class="text-xs text-gray-500 mt-1">
          Leave blank to keep the current key. The key is stored in the .env file and never displayed.
        </p>
      </div>
    </div>

    <!-- Save Button -->
    <div>
      <button type="submit"
              class="inline-flex items-center px-6 py-2.5 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors">
        Save Settings
      </button>
    </div>
  </form>
</div>
{% endblock %}
```

**Step 4: Register the router in `app/main.py`**

Add to the imports section of `app/main.py`:

```python
from app.routes.settings import router as settings_router
```

Add to the router registration section:

```python
app.include_router(settings_router)
```

**Step 5: Run tests (expect pass)**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest tests/test_settings.py -v
# Expected:
# tests/test_settings.py::test_get_settings_page PASSED
# tests/test_settings.py::test_post_settings_updates_ghosting_threshold PASSED
# tests/test_settings.py::test_post_settings_updates_latex_compiler PASSED
# tests/test_settings.py::test_post_settings_writes_claude_api_key_to_env PASSED
# tests/test_settings.py::test_post_settings_does_not_write_empty_key PASSED
# tests/test_settings.py::test_get_settings_shows_key_configured PASSED
# tests/test_settings.py::test_get_settings_shows_no_key PASSED
# tests/test_settings.py::test_get_settings_with_saved_flash PASSED
```

**Step 6: Run full test suite**

```bash
cd /Users/andyg/Facultate/Antigravity/CV_Maker
python -m pytest -v
# Expected: All tests pass
```

**Commit:**

```bash
git add app/routes/settings.py \
       app/templates/settings.html \
       app/main.py \
       tests/test_settings.py
git commit -m "feat: add settings page with ghosting threshold, LaTeX compiler, and API key management"
```

---

## Running the App

```bash
# Install dependencies
pip install -r requirements.txt

# Seed the database
python seed.py

# Start the server
uvicorn app.main:app --reload --port 8000
```

Then open http://localhost:8000 in your browser.

---

**Plan saved to `docs/plans/2026-02-17-job-tracker.md`.**

**Two execution options:**

**1. Subagent-Driven (this session)** -- I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** -- Open a new session with `executing-plans`, batch execution with checkpoints

**Which approach?**