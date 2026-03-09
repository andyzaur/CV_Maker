"""CV Builder routes — variant editor with project, experience, and skills panels."""

from __future__ import annotations

import json
import os
from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from markupsafe import escape
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CVVariant, Experience, Project, Settings
from app.services.latex_service import DEFAULT_SKILLS, generate_pdf

router = APIRouter()


def _templates(request: Request):
    """Return the Jinja2 templates instance from app state."""
    return request.app.state.templates


# ---- Variant list + create ----

@router.get("/cv-builder", response_class=HTMLResponse)
def list_variants(request: Request, db: Session = Depends(get_db)):
    variants = db.query(CVVariant).order_by(CVVariant.id.desc()).all()
    return _templates(request).TemplateResponse(
        request,
        "cv_builder/list.html",
        {"variants": variants},
    )


@router.get("/cv-builder/new", response_class=HTMLResponse)
def new_variant(request: Request, application_id: Optional[int] = None):
    return _templates(request).TemplateResponse(
        request,
        "cv_builder/new.html",
        {"application_id": application_id},
    )


@router.post("/cv-builder")
def create_variant(
    request: Request,
    name: str = Form(...),
    base_template: str = Form(...),
    summary: str = Form(""),
    db: Session = Depends(get_db),
):
    variant = CVVariant(
        name=name.strip(),
        base_template=base_template,
        summary=summary.strip() or None,
    )
    db.add(variant)
    db.commit()
    db.refresh(variant)
    return RedirectResponse(url=f"/cv-variants/{variant.id}/edit", status_code=303)


@router.get("/cv-variants/{variant_id}/edit", response_class=HTMLResponse)
def edit_variant(variant_id: int, request: Request, db: Session = Depends(get_db)):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")
    return _templates(request).TemplateResponse(
        request,
        "cv_builder/edit.html",
        {"variant": variant},
    )


@router.post("/cv-variants/{variant_id}")
def update_variant(
    variant_id: int,
    request: Request,
    name: str = Form(...),
    base_template: str = Form("1-page"),
    summary: str = Form(""),
    included_project_ids: str = Form(""),
    experience_overrides: str = Form("{}"),
    skills_overrides: str = Form(""),
    db: Session = Depends(get_db),
):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    variant.name = name.strip()
    variant.base_template = base_template
    variant.summary = summary.strip() or None

    if included_project_ids.strip():
        try:
            ids = [int(i.strip()) for i in included_project_ids.split(",") if i.strip()]
            variant.included_project_ids = ids
        except ValueError:
            variant.included_project_ids = []
    else:
        variant.included_project_ids = []

    try:
        variant.experience_overrides = json.loads(experience_overrides)
    except (json.JSONDecodeError, ValueError):
        variant.experience_overrides = {}

    if skills_overrides.strip():
        try:
            variant.skills_overrides = json.loads(skills_overrides)
        except (json.JSONDecodeError, ValueError):
            variant.skills_overrides = None
    else:
        variant.skills_overrides = None

    db.commit()
    return RedirectResponse(url=f"/cv-variants/{variant_id}/edit", status_code=303)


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
        request,
        "cv_builder/_projects.html",
        {
            "variant": variant,
            "highlight_projects": highlight_projects,
            "other_projects": other_projects,
            "included_ids": included_ids,
        },
    )


@router.post("/projects", response_class=HTMLResponse)
def create_project(
    request: Request,
    variant_id: int = Form(...),
    name: str = Form(...),
    tech: str = Form(""),
    description: str = Form(""),
    github_url: str = Form(""),
    is_highlight: bool = Form(False),
    db: Session = Depends(get_db),
):
    project = Project(
        name=name.strip(),
        tech=tech.strip() or None,
        description=description.strip() or None,
        github_url=github_url.strip() or None,
        is_highlight=is_highlight,
        sort_order=db.query(Project).count() + 1,
    )
    db.add(project)
    db.flush()

    # Auto-include in the current variant
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if variant:
        ids = list(variant.included_project_ids or [])
        ids.append(project.id)
        variant.included_project_ids = ids

    db.commit()
    return get_projects(variant_id, request, db)


@router.delete("/projects/{project_id}", response_class=HTMLResponse)
def delete_project(
    project_id: int,
    request: Request,
    variant_id: int = 0,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Remove from all variants' included_project_ids
    for v in db.query(CVVariant).all():
        if v.included_project_ids and project_id in v.included_project_ids:
            v.included_project_ids = [i for i in v.included_project_ids if i != project_id]

    db.delete(project)
    db.commit()
    if variant_id:
        return get_projects(variant_id, request, db)
    return HTMLResponse("")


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
        request,
        "cv_builder/_experiences.html",
        {
            "variant": variant,
            "experiences": all_experiences,
            "overrides": overrides,
        },
    )


@router.post("/experiences", response_class=HTMLResponse)
def create_experience(
    request: Request,
    variant_id: int = Form(...),
    role: str = Form(...),
    company: str = Form(...),
    company_url: str = Form(""),
    start_date: str = Form(""),
    end_date: str = Form(""),
    location: str = Form(""),
    section: str = Form("experience"),
    default_bullets: str = Form(""),
    db: Session = Depends(get_db),
):
    bullets = [b.strip() for b in default_bullets.split("\n") if b.strip()] if default_bullets.strip() else []
    exp = Experience(
        role=role.strip(),
        company=company.strip(),
        company_url=company_url.strip() or None,
        start_date=start_date.strip() or None,
        end_date=end_date.strip() or None,
        location=location.strip() or None,
        section=section,
        default_bullets=bullets,
        sort_order=db.query(Experience).count() + 1,
    )
    db.add(exp)
    db.commit()
    return get_experiences(variant_id, request, db)


@router.delete("/experiences/{exp_id}", response_class=HTMLResponse)
def delete_experience(
    exp_id: int,
    request: Request,
    variant_id: int = 0,
    db: Session = Depends(get_db),
):
    exp = db.query(Experience).filter(Experience.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experience not found")

    # Remove overrides referencing this experience from all variants
    for v in db.query(CVVariant).all():
        if v.experience_overrides and str(exp_id) in v.experience_overrides:
            overrides = dict(v.experience_overrides)
            overrides.pop(str(exp_id), None)
            v.experience_overrides = overrides

    db.delete(exp)
    db.commit()
    if variant_id:
        return get_experiences(variant_id, request, db)
    return HTMLResponse("")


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
        request,
        "cv_builder/_skills.html",
        {
            "variant": variant,
            "skills": skills,
        },
    )


@router.post("/cv-variants/{variant_id}/skills", response_class=HTMLResponse)
async def update_skills(
    variant_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    skills: dict[str, list[str]] = {}
    for key, value in form_data.multi_items():
        if key.startswith("skill__"):
            category = key[len("skill__"):]
            if category not in skills:
                skills[category] = []
            stripped = str(value).strip()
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

    # Read compiler from settings
    compiler_setting = db.query(Settings).filter_by(key="latex_compiler").first()
    compiler = compiler_setting.value if compiler_setting else "tectonic"

    result = generate_pdf(
        variant=variant,
        application_company=company,
        application_role=role,
        all_projects=all_projects,
        all_experiences=all_experiences,
        compiler=compiler,
    )

    if result["success"]:
        variant.tex_path = result["tex_path"]
        variant.pdf_path = result["pdf_path"]
        db.commit()

    tex_filename = os.path.basename(result["tex_path"]) if result["tex_path"] else ""
    pdf_filename = os.path.basename(result["pdf_path"]) if result["pdf_path"] else ""

    return _templates(request).TemplateResponse(
        request,
        "cv_builder/_generate_result.html",
        {
            "success": result["success"],
            "log": result["log"],
            "tex_filename": tex_filename,
            "pdf_filename": pdf_filename,
        },
    )


@router.post("/cv-variants/{variant_id}/summary", response_class=HTMLResponse)
def update_variant_summary(
    variant_id: int,
    request: Request,
    summary: str = Form(...),
    db: Session = Depends(get_db),
):
    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="CV variant not found")

    variant.summary = summary
    db.commit()
    db.refresh(variant)

    return HTMLResponse(
        f'<textarea name="summary" rows="4"'
        f' class="w-full rounded border border-gray-300 text-sm'
        f' focus:ring-blue-500 focus:border-blue-500">'
        f'{escape(variant.summary or "")}</textarea>'
    )


@router.delete("/cv-variants/{variant_id}", response_class=HTMLResponse)
def delete_variant(
    variant_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    from app.models import Application

    variant = db.query(CVVariant).filter(CVVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="CV variant not found")

    # Unlink applications that reference this variant
    db.query(Application).filter(Application.cv_variant_id == variant_id).update(
        {"cv_variant_id": None}
    )
    db.delete(variant)
    db.commit()

    return HTMLResponse(headers={"HX-Redirect": "/cv-builder"}, content="")
