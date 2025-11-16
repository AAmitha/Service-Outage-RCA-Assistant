from __future__ import annotations

import os
from unittest import mock

import pytest

from src.assistant import GeminiRCAAgent
from src.utils import clean_logs


@pytest.fixture(autouse=True)
def clear_gemini_key(monkeypatch):
    """Ensure tests never hit the real Gemini API."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def test_clean_logs_strips_excessive_whitespace():
    raw = "line1   \n\nline2\n\n\nline3"
    assert clean_logs(raw) == "line1\n\nline2\n\nline3"


def test_fallback_analysis_critical_severity():
    agent = GeminiRCAAgent()
    result = agent.analyze_logs(
        "Cisco Router",
        "CRITICAL 00:01 interface down\nERROR adjacency",
    )
    assert result.severity_score == 5.0
    assert "Critical failure" in result.root_cause


def test_agent_raises_on_empty_logs():
    agent = GeminiRCAAgent()
    with pytest.raises(ValueError):
        agent.analyze_logs("Juniper", "")

