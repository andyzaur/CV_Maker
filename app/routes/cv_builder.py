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
        request,
        "cv_builder/list.html",
        {
            "variants": variants,
        },
    )


@router.get("/cv-builder/new", response_class=HTMLResponse)
def new_cv_variant(
    request: Request,
    application_id: Optional[int] = None,
):
    return request.app.state.templates.TemplateResponse(
        request,
        "cv_builder/edit.html",
        {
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
        request,
        "cv_builder/edit.html",
        {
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

    if included_project_ids.strip():
        try:
            ids = [int(x.strip()) for x in included_project_ids.split(",") if x.strip()]
            variant.included_project_ids = json.dumps(ids)
        except ValueError:
            pass

    if experience_overrides.strip():
        try:
            json.loads(experience_overrides.strip())  # validate JSON
            variant.experience_overrides = experience_overrides.strip()
        except json.JSONDecodeError:
            variant.experience_overrides = None

    if skills_overrides.strip():
        try:
            json.loads(skills_overrides.strip())  # validate JSON
            variant.skills_overrides = skills_overrides.strip()
        except json.JSONDecodeError:
            variant.skills_overrides = None

    db.commit()

    return RedirectResponse(
        url=f"/cv-variants/{variant.id}/edit", status_code=303
    )
