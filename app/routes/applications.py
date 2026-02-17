# app/routes/applications.py
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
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
