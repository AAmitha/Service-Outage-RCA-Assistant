from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from .assistant import GeminiRCAAgent
from .database import fetch_recent, init_db, save_analysis
from .utils import clean_logs, collect_multiline_input, print_banner, wrap_markdown


def main() -> None:
    load_dotenv()
    init_db()
    agent = GeminiRCAAgent()

    menu = (
        "\nChoose an option:\n"
        "  [1] Run new RCA analysis\n"
        "  [2] View RCA history\n"
        "  [3] Exit\n"
    )

    while True:
        print(menu)
        choice = input("Selection: ").strip()

        if choice == "1":
            handle_new_rca(agent)
        elif choice == "2":
            render_history()
        elif choice == "3":
            print("Goodbye.")
            break
        else:
            print("Invalid selection. Please choose 1, 2, or 3.")


def handle_new_rca(agent: GeminiRCAAgent) -> None:
    system_type = input("Enter the primary system type (e.g., Cisco Router): ").strip()
    if not system_type:
        system_type = "Unknown System"

    log_blob = collect_multiline_input(
        "\nPaste the relevant log snippet. Include timestamps for best results."
    )
    cleaned_logs = clean_logs(log_blob)

    if not cleaned_logs:
        print("No log data captured. Aborting analysis.")
        return

    print("\nSubmitting logs to the RCA agent...\n")
    result = agent.analyze_logs(system_type, cleaned_logs)
    save_analysis(result)
    print_report(result, cleaned_logs)


def print_report(result, original_logs: str) -> None:
    print_banner("Service Outage RCA Report")
    markdown = f"""
### System
{result.system_type}

### Root Cause
{result.root_cause}

### Severity Score
{result.severity_score}

### Summary
{result.summary}

### Actionable Step
- {result.actionable_step}

<details>
<summary>Raw Logs</summary>

```
{original_logs}
```

</details>
""".strip()
    print(wrap_markdown(markdown))


def render_history(limit: int = 5) -> None:
    rows = fetch_recent(limit)
    if not rows:
        print("\nNo historical RCAs recorded yet.\n")
        return

    df = pd.DataFrame(
        rows,
        columns=[
            "timestamp",
            "system_type",
            "root_cause",
            "severity",
            "summary",
            "actionable_step",
        ],
    )
    print_banner(f"Last {len(df)} RCA Results")
    print(df.to_markdown(index=False))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
        sys.exit(0)

