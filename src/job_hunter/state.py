from __future__ import annotations

from typing import Any
from typing import TypedDict


class JobHunterState(TypedDict, total=False):
    
    job_text: str
    cv_text: str

    
    job_requirements: dict[str, Any]
    cv_profile: dict[str, Any]

   
    match_score: int
    gaps: list[str]

    
    tailored_summary: str
    cover_letter: str

    critic_score: int
    critic_feedback: str
    iteration: int
    max_iterations: int

    
    errors: list[str]
