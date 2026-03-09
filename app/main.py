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

# Mount uploads for file serving
UPLOADS_DIR = APP_DIR.parent / "data" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Mount generated CV files for serving
GENERATED_DIR = APP_DIR.parent / "data" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/data/generated", StaticFiles(directory=str(GENERATED_DIR)), name="generated")

# Jinja2 templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
app.state.templates = templates

# Register routers
from app.routes.applications import router as applications_router, STATUS_COLORS
app.include_router(applications_router)

from app.routes.cv_builder import router as cv_builder_router
app.include_router(cv_builder_router)

from app.routes.cover_letters import router as cover_letters_router
app.include_router(cover_letters_router)

from app.routes.settings import router as settings_router
app.include_router(settings_router)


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

    recent_apps = (
        db.query(Application)
        .filter(Application.last_activity_date.isnot(None))
        .order_by(Application.last_activity_date.desc())
        .limit(10)
        .all()
    )

    return templates.TemplateResponse(request, "dashboard.html", {"stats": stats, "recent_apps": recent_apps, "status_colors": STATUS_COLORS})
