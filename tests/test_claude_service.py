"""Tests for the Claude API integration service."""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import anthropic
import pytest

from app.services.claude_service import analyze_job

# Sample CV context used across tests
_SAMPLE_CV_CONTEXT = {
    "summary": "Systems Engineering student with strong Python and automation skills.",
    "experiences": [
        {
            "id": 1,
            "role": "Data Analyst",
            "company": "Kanal D",
            "bullets": ["Analyse digital campaigns.", "Build automation tools."],
        },
        {
            "id": 2,
            "role": "DevOps Engineer",
            "company": "Metaminds",
            "bullets": ["Docker multi-stage images.", "Kubernetes deployments."],
        },
    ],
    "projects": [
        {"id": 1, "name": "RISC-V Processor", "description": "Pipeline CPU.", "tech": "Verilog"},
        {"id": 2, "name": "Jeopardy Game", "description": "UE5 game.", "tech": "Unreal Engine"},
    ],
    "skills": {
        "Programming": ["Python", "C++", "Verilog"],
        "Data/Tools": ["MATLAB", "Selenium"],
    },
}

_VALID_RESPONSE = {
    "match_pct": 72,
    "match_reasoning": "The candidate has strong Python and data analysis skills relevant to this role. DevOps experience adds value but is not core to the position.",
    "summary_suggestion": "Data-focused engineer with hands-on Python automation experience and a strong analytical foundation from digital ad campaign optimization.",
    "recommended_project_ids": [1],
    "bullet_suggestions": {
        "1": [
            "Optimized digital ad campaign delivery using Python analytics, improving revenue tracking accuracy.",
            "Developed automated reporting pipelines reducing manual effort by 60%.",
        ],
        "2": [
            "Deployed containerized microservices on Kubernetes with CI/CD pipelines.",
        ],
    },
}


def _mock_claude_response(content_text: str):
    """Build a mock Messages.create return value."""
    block = SimpleNamespace(text=content_text)
    return SimpleNamespace(content=[block])


class TestAnalyzeJobSuccess:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_returns_valid_dict(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(_VALID_RESPONSE)
        )

        result = analyze_job("We need a Python data analyst...", _SAMPLE_CV_CONTEXT)

        assert isinstance(result, dict)
        assert result["match_pct"] == 72
        assert isinstance(result["match_pct"], int)
        assert 0 <= result["match_pct"] <= 100
        assert "match_reasoning" in result
        assert "summary_suggestion" in result
        assert "recommended_project_ids" in result
        assert isinstance(result["recommended_project_ids"], list)
        assert "bullet_suggestions" in result
        assert isinstance(result["bullet_suggestions"], dict)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_calls_claude_with_correct_model(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(_VALID_RESPONSE)
        )

        analyze_job("Job description here.", _SAMPLE_CV_CONTEXT)

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["model"] == "claude-sonnet-4-6"
        assert call_kwargs["max_tokens"] == 2048
        assert len(call_kwargs["messages"]) == 1
        assert call_kwargs["messages"][0]["role"] == "user"


class TestAnalyzeJobInvalidJson:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_malformed_json(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            "Here is the analysis: {invalid json"
        )

        with pytest.raises(ValueError, match="Claude returned invalid JSON"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_missing_keys(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        incomplete = {"match_pct": 50}  # Missing all other keys
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(incomplete)
        )

        with pytest.raises(ValueError, match="missing required keys"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_raises_valueerror_on_invalid_match_pct(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        bad_response = dict(_VALID_RESPONSE)
        bad_response["match_pct"] = 150
        mock_client.messages.create.return_value = _mock_claude_response(
            json.dumps(bad_response)
        )

        with pytest.raises(ValueError, match="match_pct must be 0-100"):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)


class TestAnalyzeJobApiError:
    @patch.dict("os.environ", {"CLAUDE_API_KEY": "test-key-123"})
    @patch("app.services.claude_service.anthropic.Anthropic")
    def test_propagates_api_error(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.side_effect = anthropic.APIConnectionError(
            request=MagicMock()
        )

        with pytest.raises(anthropic.APIConnectionError):
            analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)

    def test_raises_valueerror_when_no_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with patch("app.services.claude_service.os.getenv", return_value=None):
                with pytest.raises(ValueError, match="CLAUDE_API_KEY not found"):
                    analyze_job("Some job description.", _SAMPLE_CV_CONTEXT)
