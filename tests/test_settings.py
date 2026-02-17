# tests/test_settings.py
from pathlib import Path
from unittest.mock import patch

from app.models import Settings


def test_get_settings_page(client):
    """GET /settings returns 200 and contains expected form fields."""
    response = client.get("/settings")
    assert response.status_code == 200
    assert "Ghosting threshold" in response.text
    assert "LaTeX compiler" in response.text
    assert "Claude API Key" in response.text


def test_post_settings_updates_ghosting_threshold(client, db_session):
    """POST /settings updates the ghosting_threshold_days setting in DB."""
    response = client.post(
        "/settings",
        data={
            "ghosting_threshold_days": "14",
            "latex_compiler": "tectonic",
            "claude_api_key": "",
        },
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)
    assert "saved=1" in response.headers["location"]

    db_session.expire_all()
    setting = db_session.query(Settings).filter_by(key="ghosting_threshold_days").first()
    assert setting is not None
    assert setting.value == "14"


def test_post_settings_updates_latex_compiler(client, db_session):
    """POST /settings updates the latex_compiler setting in DB."""
    response = client.post(
        "/settings",
        data={
            "ghosting_threshold_days": "7",
            "latex_compiler": "pdflatex",
            "claude_api_key": "",
        },
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)

    db_session.expire_all()
    setting = db_session.query(Settings).filter_by(key="latex_compiler").first()
    assert setting is not None
    assert setting.value == "pdflatex"


def test_post_settings_writes_claude_api_key_to_env(client, tmp_path):
    """POST /settings with claude_api_key writes it to .env file."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("EXISTING_VAR=hello\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.post(
            "/settings",
            data={
                "ghosting_threshold_days": "7",
                "latex_compiler": "tectonic",
                "claude_api_key": "sk-ant-test-key-12345",
            },
            follow_redirects=False,
        )

    assert response.status_code in (302, 303)
    env_content = fake_env.read_text()
    assert "CLAUDE_API_KEY=sk-ant-test-key-12345" in env_content
    assert "EXISTING_VAR=hello" in env_content


def test_post_settings_does_not_write_empty_key(client, tmp_path):
    """POST /settings with empty claude_api_key does not modify .env."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("EXISTING_VAR=hello\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.post(
            "/settings",
            data={
                "ghosting_threshold_days": "7",
                "latex_compiler": "tectonic",
                "claude_api_key": "",
            },
            follow_redirects=False,
        )

    assert response.status_code in (302, 303)
    env_content = fake_env.read_text()
    assert "CLAUDE_API_KEY" not in env_content


def test_get_settings_shows_key_configured(client, tmp_path):
    """GET /settings shows key configured status when CLAUDE_API_KEY is in .env."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("CLAUDE_API_KEY=sk-ant-some-key\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.get("/settings")

    assert response.status_code == 200
    assert "Key configured" in response.text


def test_get_settings_shows_no_key(client, tmp_path):
    """GET /settings shows no key status when CLAUDE_API_KEY is absent."""
    fake_env = tmp_path / ".env"
    fake_env.write_text("OTHER_VAR=something\n")

    with patch("app.routes.settings.ENV_PATH", fake_env):
        response = client.get("/settings")

    assert response.status_code == 200
    assert "No key set" in response.text


def test_get_settings_with_saved_flash(client):
    """GET /settings?saved=1 shows flash message."""
    response = client.get("/settings?saved=1")
    assert response.status_code == 200
    assert "Settings saved" in response.text
