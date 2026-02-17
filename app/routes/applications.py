# app/routes/applications.py
import os
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.claude_service import analyze_job
from app.models import Application, ApplicationStatus, Communication, Experience, Project

router = APIRouter()

GHOSTING_THRESHOLD_DEFAULT = 14  # days


def _get_ghosting_threshold(db: Session) -> int:
    """Read ghosting threshold from Settings table if it exists, else use default."""
    try:
        from app.models import Settings
        setting = db.query(Settings).filter_by(key="ghosting_threshold_days").first()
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
        request,
        "applications/list.html",
        {
            "applications": app_data,
            "statuses": list(ApplicationStatus),
            "status_colors": STATUS_COLORS,
        },
    )


@router.get("/applications/new", response_class=HTMLResponse)
def new_application(request: Request):
    return request.app.state.templates.TemplateResponse(
        request,
        "applications/form.html",
        {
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
        request,
        "applications/detail.html",
        {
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
        request,
        "applications/_status_badge.html",
        {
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


UPLOAD_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "data", "uploads"
)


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
        request,
        "applications/_communications.html",
        {
            "application": application,
            "communications": communications,
        },
    )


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
        safe_filename = os.path.basename(file.filename)
        dest = os.path.join(app_upload_dir, safe_filename)
        with open(dest, "wb") as f:
            content = await file.read()
            f.write(content)
        file_path = f"{application_id}/{safe_filename}"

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
        request,
        "applications/_communications.html",
        {
            "application": application,
            "communications": communications,
        },
    )


@router.post("/applications/{application_id}/analyze", response_class=HTMLResponse)
def analyze_application(application_id: int, request: Request, db: Session = Depends(get_db)):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if not application.job_description or not application.job_description.strip():
        raise HTTPException(status_code=400, detail="No job description to analyze")

    projects = db.query(Project).all()
    experiences = db.query(Experience).all()

    cv_context = {
        "summary": application.cv_variant.summary if application.cv_variant else "",
        "projects": [
            {"id": p.id, "name": p.name, "description": p.description, "tech": p.tech}
            for p in projects
        ],
        "experiences": [
            {
                "id": e.id,
                "company": e.company,
                "role": e.role,
                "bullets": e.default_bullets or [],
            }
            for e in experiences
        ],
        "skills": {},
    }

    result = analyze_job(application.job_description, cv_context)

    application.match_pct = result.get("match_pct")
    application.match_reasoning = result.get("match_reasoning")
    db.commit()
    db.refresh(application)

    return request.app.state.templates.TemplateResponse(
        request,
        "applications/_claude_suggestions.html",
        {
            "application": application,
            "result": result,
        },
    )
