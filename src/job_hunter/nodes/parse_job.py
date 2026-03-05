from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_gigachat.chat_models import GigaChat

from job_hunter.config import get_settings
from job_hunter.state import JobHunterState


SYSTEM_PROMPT = (
    "You are a strict vacancy parser. "
    "Return JSON only with keys: must_have, nice_to_have, responsibilities. "
    "Each value must be a list of short strings."
)


def _fallback_requirements(job_text: str) -> dict[str, Any]:
    lines = [line.strip("- *\t") for line in job_text.splitlines() if line.strip()]
    # Minimal safe fallback when LLM is unavailable or response is invalid JSON.
    return {
        "must_have": lines[:6],
        "nice_to_have": [],
        "responsibilities": lines[6:12],
    }


def parse_job_node(state: JobHunterState) -> JobHunterState:
    settings = get_settings()
    job_text = state.get("job_text", "")

    if not job_text.strip():
        return {
            "job_requirements": {"must_have": [], "nice_to_have": [], "responsibilities": []},
            "errors": [*(state.get("errors", [])), "Empty job_text"],
        }

    if not settings.gigachat_credentials:
        return {
            "job_requirements": _fallback_requirements(job_text),
            "errors": [
                *(state.get("errors", [])),
                "GIGACHAT_CREDENTIALS is empty; fallback parser was used",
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
                HumanMessage(content=job_text),
            ]
        )
        parsed = json.loads(response.content)
        return {
            "job_requirements": {
                "must_have": parsed.get("must_have", []),
                "nice_to_have": parsed.get("nice_to_have", []),
                "responsibilities": parsed.get("responsibilities", []),
            }
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "job_requirements": _fallback_requirements(job_text),
            "errors": [*(state.get("errors", [])), f"parse_job failed: {exc}"],
        }
