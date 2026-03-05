from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_gigachat.chat_models import GigaChat

from job_hunter.config import get_settings
from job_hunter.state import JobHunterState


SYSTEM_PROMPT = (
    "You are a strict CV parser. "
    "Return JSON only with keys: skills, experience_summary, projects. "
    "skills and projects must be lists of strings. "
    "experience_summary must be a short string."
)


def _fallback_cv(cv_text: str) -> dict[str, Any]:
    lines = [line.strip("- *\t") for line in cv_text.splitlines() if line.strip()]
    return {
        "skills": lines[:8],
        "experience_summary": " ".join(lines[:3])[:280],
        "projects": lines[8:12],
    }


def parse_cv_node(state: JobHunterState) -> JobHunterState:
    settings = get_settings()
    cv_text = state.get("cv_text", "")

    if not cv_text.strip():
        return {
            "cv_profile": {"skills": [], "experience_summary": "", "projects": []},
            "errors": [*(state.get("errors", [])), "Empty cv_text"],
        }

    if not settings.gigachat_credentials:
        return {
            "cv_profile": _fallback_cv(cv_text),
            "errors": [
                *(state.get("errors", [])),
                "GIGACHAT_CREDENTIALS is empty; fallback CV parser was used",
            ],
        }

    llm = GigaChat(
        credentials=settings.gigachat_credentials,
        scope=settings.gigachat_scope,
        model=settings.model_name,
        verify_ssl_certs=settings.gigachat_verify_ssl_certs,
        temperature=0,
    )

    try:
        response = llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=cv_text),
            ]
        )
        parsed = json.loads(response.content)
        return {
            "cv_profile": {
                "skills": parsed.get("skills", []),
                "experience_summary": parsed.get("experience_summary", ""),
                "projects": parsed.get("projects", []),
            }
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "cv_profile": _fallback_cv(cv_text),
            "errors": [*(state.get("errors", [])), f"parse_cv failed: {exc}"],
        }
