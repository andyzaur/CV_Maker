"""LaTeX rendering and PDF generation service."""

from __future__ import annotations

import os
import shutil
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


def _sanitize_latex(text: str) -> str:
    """Escape LaTeX special characters to prevent injection and compilation errors."""
    if not isinstance(text, str):
        return str(text)
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for char, escaped in replacements:
        text = text.replace(char, escaped)
    return text


_env.filters["latex_escape"] = _sanitize_latex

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

# Map base_template values to template file names (handles both naming conventions)
_TEMPLATE_MAP = {
    "one_page": "cv_one_page.tex.j2",
    "two_page": "cv_two_page.tex.j2",
    "1-page": "cv_one_page.tex.j2",
    "2-page": "cv_two_page.tex.j2",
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
    compiler: str = "tectonic",
) -> dict[str, Any]:
    """
    Render a .tex template, write it to disk, compile with tectonic,
    and return paths + status.

    Returns:
        {"tex_path": str, "pdf_path": str, "log": str, "success": bool}
    """
    os.makedirs(output_dir, exist_ok=True)

    tex_content = render_tex(variant, all_projects, all_experiences)

    safe_company = application_company.replace(" ", "_").replace("/", "_")
    safe_role = application_role.replace(" ", "_").replace("/", "_")
    base_name = f"{safe_company}_{safe_role}_{variant.id}"
    tex_path = os.path.join(output_dir, f"{base_name}.tex")
    pdf_path = os.path.join(output_dir, f"{base_name}.pdf")

    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex_content)

    try:
        compiler_path = shutil.which(compiler) or compiler
        result = subprocess.run(
            [compiler_path, "--outdir", output_dir, tex_path],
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
