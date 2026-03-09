# app/routes/applications.py
import os
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.claude_service import analyze_job
from app.models import Application, ApplicationStatus, Communication, CoverLetter, CVVariant, Experience, Project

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
def list_applications(
    request: Request,
    status: str = "",
    sort: str = "date",
    q: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(Application)

    # Filter by status
    if status:
        try:
            status_enum = ApplicationStatus(status)
            query = query.filter(Application.status == status_enum)
        except ValueError:
            pass

    # Search by company or role
    if q.strip():
        search_term = f"%{q.strip()}%"
        query = query.filter(
            (Application.company.ilike(search_term))
            | (Application.role.ilike(search_term))
        )

    # Sort
    if sort == "match":
        query = query.order_by(Application.match_pct.desc().nullslast())
    elif sort == "company":
        query = query.order_by(Application.company.asc())
    else:
        query = query.order_by(Application.applied_date.desc())

    applications = query.all()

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
            "current_status": status,
            "current_sort": sort,
            "current_q": q,
        },
    )


@router.get("/applications/new", response_class=HTMLResponse)
def new_application(request: Request, db: Session = Depends(get_db)):
    all_cv_variants = db.query(CVVariant).all()
    all_cover_letters = db.query(CoverLetter).all()
    return request.app.state.templates.TemplateResponse(
        request,
        "applications/form.html",
        {
            "application": None,
            "today": date.today().isoformat(),
            "all_cv_variants": all_cv_variants,
            "all_cover_letters": all_cover_letters,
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
    cv_variant_id: int = Form(0),
    cover_letter_id: int = Form(0),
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
        cv_variant_id=cv_variant_id if cv_variant_id else None,
        cover_letter_id=cover_letter_id if cover_letter_id else None,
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

    # Fetch all variants and cover letters for the linking dropdowns
    all_cv_variants = db.query(CVVariant).all()
    all_cover_letters = db.query(CoverLetter).all()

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
            "all_cv_variants": all_cv_variants,
            "all_cover_letters": all_cover_letters,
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
        return HTMLResponse(
            '<div class="bg-amber-50 border border-amber-200 text-amber-800 rounded-lg p-4 text-sm">'
            '<strong>No job description.</strong> Paste the job description in the detail above, then try again.'
            '</div>'
        )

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

    try:
        result = analyze_job(application.job_description, cv_context)
    except ValueError as e:
        return HTMLResponse(
            f'<div class="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 text-sm">'
            f'<strong>Analysis failed:</strong> {e}'
            f'</div>'
        )
    except Exception as e:
        return HTMLResponse(
            f'<div class="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 text-sm">'
            f'<strong>API error:</strong> {type(e).__name__}: {e}'
            f'</div>'
        )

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


@router.post("/applications/{application_id}/link-cv", response_class=HTMLResponse)
def link_cv(
    application_id: int,
    request: Request,
    cv_variant_id: int = Form(...),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if cv_variant_id == 0:
        application.cv_variant_id = None
    else:
        variant = db.query(CVVariant).filter(CVVariant.id == cv_variant_id).first()
        if not variant:
            raise HTTPException(status_code=404, detail="CV Variant not found")
        application.cv_variant_id = variant.id

    application.last_activity_date = date.today()
    db.commit()

    return RedirectResponse(url=f"/applications/{application_id}", status_code=303)


@router.post("/applications/{application_id}/link-cover-letter", response_class=HTMLResponse)
def link_cover_letter(
    application_id: int,
    request: Request,
    cover_letter_id: int = Form(...),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if cover_letter_id == 0:
        application.cover_letter_id = None
    else:
        cl = db.query(CoverLetter).filter(CoverLetter.id == cover_letter_id).first()
        if not cl:
            raise HTTPException(status_code=404, detail="Cover letter not found")
        application.cover_letter_id = cl.id

    application.last_activity_date = date.today()
    db.commit()

    return RedirectResponse(url=f"/applications/{application_id}", status_code=303)

