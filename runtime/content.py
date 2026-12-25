"""Load editable narrative copy from src/dcce-cri/app/content.md."""
from __future__ import annotations

import re
from pathlib import Path

import streamlit as st

CONTENT_PATH = Path(__file__).resolve().parents[1] / "content.md"
_SECTION_RE = re.compile(r"<!--\s*section:\s*([a-zA-Z0-9_]+)\s*-->")


@st.cache_data(show_spinner=False)
def _parse_content(raw_text: str, _mtime_ns: int) -> dict[str, str]:
    sections: dict[str, str] = {}
    matches = list(_SECTION_RE.finditer(raw_text))
    for i, match in enumerate(matches):
        key = match.group(1)
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(raw_text)
        body = raw_text[start:end].strip()
        body = re.sub(r"\n+---\s*$", "", body).strip()
        sections[key] = body
    return sections


def load_sections() -> dict[str, str]:
    stat = CONTENT_PATH.stat()
    raw_text = CONTENT_PATH.read_text(encoding="utf-8")
    return _parse_content(raw_text, stat.st_mtime_ns)


def get(key: str, default: str = "") -> str:
    """Return the Markdown text for a named section, refreshing automatically when content.md is saved."""
    return load_sections().get(key, default)
