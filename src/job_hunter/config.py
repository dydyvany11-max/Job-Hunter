from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    model_provider: str
    model_name: str
    max_iterations: int
    gigachat_credentials: str
    gigachat_scope: str
    gigachat_verify_ssl_certs: bool
    input_dir: Path
    output_dir: Path


def _as_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def get_settings() -> Settings:
    load_dotenv(ROOT_DIR / ".env")

    input_dir = ROOT_DIR / os.getenv("INPUT_DIR", "data/input")
    output_dir = ROOT_DIR / os.getenv("OUTPUT_DIR", "data/output")

    return Settings(
        model_provider=os.getenv("MODEL_PROVIDER", "gigachat"),
        model_name=os.getenv("MODEL_NAME", "GigaChat-2-Max"),
        max_iterations=int(os.getenv("MAX_ITERATIONS", "3")),
        gigachat_credentials=os.getenv("GIGACHAT_CREDENTIALS", ""),
        gigachat_scope=os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS"),
        gigachat_verify_ssl_certs=_as_bool(
            os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "false"),
            default=False,
        ),
        input_dir=input_dir,
        output_dir=output_dir,
    )
