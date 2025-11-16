from __future__ import annotations

SCHEMA_DESCRIPTION = """\
Return a JSON object with the following fields:
- rootCause (string): the single most plausible failure or misconfiguration.
- severityScore (number 1-5): 1 = informational, 5 = critical outage.
- summary (string): 2-3 sentences summarizing the chain of events.
- actionableStep (string): the most urgent next action for the on-call team.
The JSON must be valid and parsable without trailing text.
"""


def build_system_instruction(system_type: str) -> str:
    """Compose the persona-specific system instruction."""
    return f"""
You are an Expert NOC Engineer specializing in {system_type}.
You receive noisy telemetry and must:
1. Identify the most probable root cause.
2. Score severity from 1 (info) to 5 (critical outage).
3. Provide a concise, causal summary.
4. Recommend one immediate remediation step.

Constraints:
- Always think in terms of sequence of events and causality.
- Avoid speculating beyond the provided evidence.
- Output MUST be valid JSON following the required schema.
""".strip()


def build_user_prompt(cleaned_logs: str) -> str:
    """Compose the user content sent to Gemini."""
    return f"""
Analyze the following log window and isolate the most relevant anomalies.
Explain how the symptoms lead to a single failure domain.

Logs:
```
{cleaned_logs}
```

Respond with structured JSON only.
""".strip()

