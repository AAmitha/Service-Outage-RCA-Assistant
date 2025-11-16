from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, asdict
from typing import Any, Dict

from . import prompts

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover - optional dependency during lint runs
    genai = None  # type: ignore


@dataclass
class RCAResult:
    system_type: str
    root_cause: str
    severity_score: float
    summary: str
    actionable_step: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class GeminiRCAAgent:
    """Wrapper around the Gemini API with a deterministic offline fallback."""

    def __init__(self, model: str = "gemini-1.5-pro", temperature: float = 0.2) -> None:
        self.model_name = model
        self.temperature = temperature
        self._client = None
        self._configure_client()

    def _configure_client(self) -> None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key or genai is None:
            return

        genai.configure(api_key=api_key)
        self._client = genai.GenerativeModel(self.model_name)

    def analyze_logs(self, system_type: str, log_text: str) -> RCAResult:
        if not log_text:
            raise ValueError("Log text is empty. Provide meaningful telemetry.")

        system_instruction = prompts.build_system_instruction(system_type)
        user_prompt = prompts.build_user_prompt(log_text)

        if self._client:
            try:
                response = self._client.generate_content(
                    [
                        {"role": "system", "parts": [system_instruction]},
                        {"role": "user", "parts": [user_prompt]},
                    ],
                    generation_config={
                        "temperature": self.temperature,
                        "response_mime_type": "application/json",
                    },
                )
                payload = response.text if hasattr(response, "text") else str(response)
                parsed = self._parse_json(payload)
                return RCAResult(
                    system_type=system_type,
                    root_cause=parsed.get("rootCause", "Unspecified root cause"),
                    severity_score=float(parsed.get("severityScore", 3)),
                    summary=parsed.get("summary", "No summary provided."),
                    actionable_step=parsed.get(
                        "actionableStep", "Collect more telemetry and retry."
                    ),
                )
            except Exception as exc:  # pragma: no cover - network failures
                print(f"[Gemini] Falling back to heuristic mode: {exc}")

        return self._fallback_analysis(system_type, log_text)

    @staticmethod
    def _parse_json(payload: str) -> Dict[str, Any]:
        """Parse JSON even if it contains trailing markdown fences."""
        payload = payload.strip()
        payload = re.sub(r"^```json\s*", "", payload)
        payload = re.sub(r"```$", "", payload)
        return json.loads(payload)

    @staticmethod
    def _fallback_analysis(system_type: str, log_text: str) -> RCAResult:
        """Simple heuristic analyzer to keep the demo usable offline."""
        severity = 2
        root_cause = "Transient anomaly detected"
        actionable = "Escalate to on-call engineer with attached logs."

        if "CRITICAL" in log_text or "PANIC" in log_text:
            severity = 5
            root_cause = "Critical failure signature detected in logs."
            actionable = "Initiate emergency change window and fail over traffic."
        elif "ERROR" in log_text or "FAIL" in log_text:
            severity = 4
            root_cause = "Consistent error state identified."
            actionable = "Restart impacted service and validate dependencies."
        elif "WARN" in log_text:
            severity = 3
            root_cause = "Warning events indicate degraded service."
            actionable = "Investigate upstream dependencies and apply mitigations."

        summary = (
            f"Heuristic RCA for {system_type}: derived severity {severity} from keyword "
            f"frequency across {len(log_text.splitlines())} log lines."
        )

        return RCAResult(
            system_type=system_type,
            root_cause=root_cause,
            severity_score=float(severity),
            summary=summary,
            actionable_step=actionable,
        )

