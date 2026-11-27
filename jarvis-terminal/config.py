"""Runtime configuration for J.A.R.V.I.S.

Everything is resolved relative to the project folder, never the current
working directory, so ``python run.py`` behaves the same from anywhere.
"""

from __future__ import annotations

import logging
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KEY_FILE = PROJECT_ROOT / "api_key.txt"
ERROR_LOG = PROJECT_ROOT / "jarvis_error.log"

# A real key is one unbroken token. This rejects placeholder text such as
# "(Give API of aistudio.google.com)" that the original api_key.txt shipped with.
_KEY_SHAPE = re.compile(r"^[A-Za-z0-9_\-]{20,}$")

DEFAULT_GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]


def looks_like_key(value: Optional[str]) -> bool:
    return bool(value) and bool(_KEY_SHAPE.match(value.strip()))


def classify_key(value: str) -> str:
    """Return which provider a bare key belongs to."""
    v = value.strip()
    if v.startswith("AIza"):
        return "gemini"
    if v.startswith("sk-"):
        return "openai"
    # The project README tells people to use a Google AI Studio key.
    return "gemini"


def _read_key_file(path: Path) -> Optional[str]:
    try:
        if path.is_file():
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if looks_like_key(line):
                    return line
    except OSError:
        pass
    return None


def _env(*names: str) -> Optional[str]:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value and looks_like_key(value):
            return value
    return None


def redact(text: str, *secrets: Optional[str]) -> str:
    """Remove any API key that might have ended up inside an error message."""
    out = str(text)
    for secret in secrets:
        if secret:
            out = out.replace(secret, "[key]")
    out = re.sub(r"AIza[0-9A-Za-z_\-]{20,}", "[key]", out)
    out = re.sub(r"sk-[0-9A-Za-z_\-]{20,}", "[key]", out)
    return out


@dataclass
class Config:
    # --- credentials -------------------------------------------------
    gemini_key: Optional[str] = None
    openai_key: Optional[str] = None

    # --- models ------------------------------------------------------
    gemini_base: str = DEFAULT_GEMINI_BASE
    gemini_models: List[str] = field(default_factory=lambda: list(DEFAULT_GEMINI_MODELS))
    openai_base: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    # --- persona -----------------------------------------------------
    assistant_name: str = "J.A.R.V.I.S."
    user_title: str = "sir"
    location: Optional[str] = None  # default city for "what's the weather"

    # --- web server --------------------------------------------------
    host: str = "127.0.0.1"
