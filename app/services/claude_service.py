"""Claude API integration for job analysis and CV tailoring suggestions."""

from __future__ import annotations

import json
import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

_ANALYSIS_PROMPT = """\
You are helping tailor a CV for a job application. Analyze the fit between the candidate and the job.

JOB DESCRIPTION:
{job_description}

CANDIDATE CV DATA:
Summary: {summary}
Experiences: {experiences}
Projects: {projects}
Skills: {skills}

Return a JSON object with these exact keys:
- match_pct: integer 0-100 representing how well the candidate fits this role
- match_reasoning: 2-3 sentences explaining the match score
- summary_suggestion: a rewritten 3-4 sentence summary optimized for this specific job
- recommended_project_ids: list of project IDs (integers) most relevant to include
- bullet_suggestions: object mapping experience ID strings to lists of improved bullet points

Return ONLY the JSON object, no other text.
"""


def analyze_job(job_description: str, cv_context: dict) -> dict:
    """
    Call Claude API to analyze job fit and suggest CV tailoring.

    Args:
        job_description: Full text of the job posting.
        cv_context: Dict with keys 'summary', 'experiences', 'projects', 'skills'.
            - experiences: list of dicts with 'id', 'role', 'company', 'bullets'
            - projects: list of dicts with 'id', 'name', 'description', 'tech'
            - skills: dict of category -> list of skills

    Returns:
        Dict with keys: match_pct (int), match_reasoning (str),
        summary_suggestion (str), recommended_project_ids (list[int]),
        bullet_suggestions (dict[str, list[str]])

    Raises:
        ValueError: If Claude returns invalid or unparseable JSON.
        anthropic.APIError: If the API call fails.
    """
    api_key = os.getenv("CLAUDE_API_KEY")
    if not api_key:
        raise ValueError("CLAUDE_API_KEY not found in environment. Set it in .env file.")

    client = anthropic.Anthropic(api_key=api_key)

    prompt = _ANALYSIS_PROMPT.format(
        job_description=job_description,
        summary=cv_context.get("summary", ""),
        experiences=json.dumps(cv_context.get("experiences", []), indent=2),
        projects=json.dumps(cv_context.get("projects", []), indent=2),
        skills=json.dumps(cv_context.get("skills", {}), indent=2),
    )

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Claude returned invalid JSON. Response text: {response_text[:500]}. "
            f"Parse error: {e}"
        )

    # Validate required keys
    required_keys = {
        "match_pct",
        "match_reasoning",
        "summary_suggestion",
        "recommended_project_ids",
        "bullet_suggestions",
    }
    missing = required_keys - set(result.keys())
    if missing:
        raise ValueError(
            f"Claude response missing required keys: {missing}. "
            f"Got keys: {list(result.keys())}"
        )

    # Ensure match_pct is an int in range
    result["match_pct"] = int(result["match_pct"])
    if not 0 <= result["match_pct"] <= 100:
        raise ValueError(
            f"match_pct must be 0-100, got {result['match_pct']}"
        )

    return result
