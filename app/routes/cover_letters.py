"""Cover letter CRUD and Claude-powered drafting."""

from __future__ import annotations

import os

import anthropic
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, CoverLetter, CVVariant, Experience

router = APIRouter()


def _templates(request: Request):
    return request.app.state.templates


@router.get("/cover-letters", response_class=HTMLResponse)
def list_cover_letters(request: Request, db: Session = Depends(get_db)):
    cover_letters = db.query(CoverLetter).order_by(CoverLetter.created_at.desc()).all()
    applications = db.query(Application).all()
    app_map = {a.id: a for a in applications}
    return _templates(request).TemplateResponse(
        request,
        "cover_letters/list.html",
        {
            "cover_letters": cover_letters,
            "app_map": app_map,
        },
    )


@router.get("/cover-letters/new", response_class=HTMLResponse)
def new_cover_letter(request: Request, db: Session = Depends(get_db)):
    applications = db.query(Application).all()
    variants = db.query(CVVariant).all()
    return _templates(request).TemplateResponse(
        request,
        "cover_letters/edit.html",
        {
            "cover_letter": None,
            "applications": applications,
            "variants": variants,
        },
    )


@router.post("/cover-letters")
def create_cover_letter(
    name: str = Form(...),
    db: Session = Depends(get_db),
):
    cl = CoverLetter(name=name.strip(), content="")
    db.add(cl)
    db.commit()
    db.refresh(cl)
    return RedirectResponse(url=f"/cover-letters/{cl.id}", status_code=303)


@router.get("/cover-letters/{cover_letter_id}", response_class=HTMLResponse)
def edit_cover_letter(cover_letter_id: int, request: Request, db: Session = Depends(get_db)):
    cl = db.query(CoverLetter).filter(CoverLetter.id == cover_letter_id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    applications = db.query(Application).all()
    variants = db.query(CVVariant).all()
    return _templates(request).TemplateResponse(
        request,
        "cover_letters/edit.html",
        {
            "cover_letter": cl,
            "applications": applications,
            "variants": variants,
        },
    )


@router.post("/cover-letters/{cover_letter_id}")
def update_cover_letter(
    cover_letter_id: int,
    name: str = Form(...),
    content: str = Form(""),
    db: Session = Depends(get_db),
):
    cl = db.query(CoverLetter).filter(CoverLetter.id == cover_letter_id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    cl.name = name.strip()
    cl.content = content
    db.commit()
    return RedirectResponse(url=f"/cover-letters/{cl.id}", status_code=303)


@router.post("/cover-letters/{cover_letter_id}/draft", response_class=HTMLResponse)
def draft_cover_letter(
    cover_letter_id: int,
    request: Request,
    application_id: int = Form(...),
    cv_variant_id: int = Form(...),
    db: Session = Depends(get_db),
):
    cl = db.query(CoverLetter).filter(CoverLetter.id == cover_letter_id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    variant = db.query(CVVariant).filter(CVVariant.id == cv_variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="CV variant not found")

    experiences = db.query(Experience).all()
    experiences_text = "\n".join(
        f"- {e.role} at {e.company}: {', '.join(e.default_bullets or [])}"
        for e in experiences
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

    load_dotenv()  # Re-read .env in case key was updated via Settings
    api_key = os.getenv("CLAUDE_API_KEY", "")
    if not api_key:
        raise HTTPException(status_code=400, detail="Claude API key not configured. Set it in Settings.")

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    drafted_text = response.content[0].text

    return _templates(request).TemplateResponse(
        request,
        "cover_letters/_draft_result.html",
        {
            "drafted_text": drafted_text,
            "cover_letter": cl,
        },
    )


@router.delete("/cover-letters/{cover_letter_id}", response_class=HTMLResponse)
def delete_cover_letter(
    cover_letter_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    cl = db.query(CoverLetter).filter(CoverLetter.id == cover_letter_id).first()
    if not cl:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    # Unlink applications that reference this cover letter
    db.query(Application).filter(Application.cover_letter_id == cover_letter_id).update(
        {"cover_letter_id": None}
    )
    db.delete(cl)
    db.commit()

    return HTMLResponse(headers={"HX-Redirect": "/cover-letters"}, content="")
