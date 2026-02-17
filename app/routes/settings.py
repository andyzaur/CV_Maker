"""Settings page — ghosting threshold, LaTeX compiler, and API key management."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Settings

router = APIRouter()

# Path to .env file in project root
ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"


def _read_env_key(key: str) -> str | None:
    """Read a key from the .env file. Returns the value or None if not found."""
    if not ENV_PATH.exists():
        return None
    for line in ENV_PATH.read_text().splitlines():
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    return None


def _write_env_key(key: str, value: str) -> None:
    """Write or update a key in the .env file."""
    lines = ENV_PATH.read_text().splitlines() if ENV_PATH.exists() else []
    new_lines = [ln for ln in lines if not ln.startswith(f"{key}=")]
    new_lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n")


def _get_setting(db: Session, key: str, default: str = "") -> str:
    setting = db.query(Settings).filter_by(key=key).first()
    return setting.value if setting else default


def _set_setting(db: Session, key: str, value: str) -> None:
    setting = db.query(Settings).filter_by(key=key).first()
    if setting:
        setting.value = value
    else:
        db.add(Settings(key=key, value=value))
    db.commit()


@router.get("/settings")
def settings_page(request: Request, saved: str = "", db: Session = Depends(get_db)):
    ghosting_threshold = _get_setting(db, "ghosting_threshold_days", "14")
    latex_compiler = _get_setting(db, "latex_compiler", "tectonic")
    claude_key_set = _read_env_key("CLAUDE_API_KEY") is not None

    return request.app.state.templates.TemplateResponse(
        request,
        "settings.html",
        {
            "ghosting_threshold": ghosting_threshold,
            "latex_compiler": latex_compiler,
            "claude_key_set": claude_key_set,
            "saved": saved == "1",
        },
    )


@router.post("/settings")
def update_settings(
    ghosting_threshold_days: str = Form("14"),
    latex_compiler: str = Form("tectonic"),
    claude_api_key: str = Form(""),
    db: Session = Depends(get_db),
):
    _set_setting(db, "ghosting_threshold_days", ghosting_threshold_days.strip())
    _set_setting(db, "latex_compiler", latex_compiler.strip())

    if claude_api_key.strip():
        _write_env_key("CLAUDE_API_KEY", claude_api_key.strip())

    return RedirectResponse(url="/settings?saved=1", status_code=303)
