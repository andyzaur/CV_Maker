"""Tests for the LaTeX rendering and PDF generation service."""

from __future__ import annotations

import subprocess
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
    @patch("app.services.latex_service.shutil.which", return_value="/usr/local/bin/tectonic")
    @patch("app.services.latex_service.subprocess.run")
    @patch("builtins.open", new_callable=mock_open)
    @patch("os.makedirs")
    def test_success(self, mock_mkdirs, mock_file, mock_run, mock_which, sample_data):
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
        assert call_args[0][0][0] == "/usr/local/bin/tectonic"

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
