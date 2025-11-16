# Service Outage Root Cause Analysis (RCA) Assistant

An interactive Python assistant that behaves like an expert NOC engineer. It ingests raw, multi-source network logs, dynamically adjusts its persona to the specified system type, calls the Gemini API for intelligent RCA, persists the structured output in SQLite, and renders a concise Markdown report.

## Features

- **Dynamic persona & prompt engineering** – system type drives the agent's role and tone.
- **Multi-line log ingestion** – paste raw dumps directly into the CLI, terminated by `END`.
- **Agentic AI workflow** – structured JSON response with `rootCause`, `severityScore`, `summary`, `actionableStep`.
- **Persistence layer** – every analysis is stored in `data/rca_history.db`.
- **History view** – quickly inspect the last five RCAs via Pandas formatting.

## Project Structure

```
Service Outage RCA Assistant/
├── data/
│   └── rca_history.db          # Auto-created SQLite database
├── src/
│   ├── assistant.py            # Gemini client + fallback analyzer
│   ├── database.py             # SQLite helpers
│   ├── main.py                 # CLI entry point
│   ├── prompts.py              # Persona + prompt builders
│   └── utils.py                # Log cleaning helpers
├── README.md
└── requirements.txt
```

## Prerequisites

- Python 3.11+
- Google Gemini API key with access to `gemini-1.5-pro` (stored in `.env` as `GEMINI_API_KEY`)

## Setup

```bash
cd "Service Outage RCA Assistant"
python -m venv .venv
.venv\Scripts\activate        # PowerShell/CMD on Windows
pip install -r requirements.txt
cp env.example .env           # create and populate if needed
```

Populate `.env` with:

```
GEMINI_API_KEY=your_key_here
```

## Usage

```
python -m src.main
```

1. Choose between running a **new RCA** or **viewing history**.
2. For a new RCA:
   - Enter the primary system type (e.g., `Cisco IOS Router`, `MySQL Database`).
   - Paste the raw logs – finish input by typing `END` on a new line.
3. The assistant will:
   - Clean and package the logs.
   - Build a persona-specific system instruction.
   - Call Gemini and enforce JSON output.
   - Persist and display the Markdown-formatted RCA summary.

### Viewing History

Selecting the history option prints the five most recent analyses, including timestamp, severity, and actionable guidance.

## Testing

```bash
.venv\Scripts\activate
pytest
```

The suite covers:
- log cleaning utilities
- RCA agent fallbacks (ensuring severity and validation logic)

## Notes

- If the Gemini API key is missing or the call fails, the assistant falls back to a deterministic heuristic analyzer so the CLI remains demonstrable offline.
- The Markdown report is printed to stdout, making it easy to copy into incident tickets.
- Extend the project by adding additional persona templates, exporting results to CSV, or triggering automated remediation scripts.

## Next Steps

- Containerize via Docker for consistent deployment.
- Build a Streamlit or FastAPI front end for richer interactions.
- Add automated tests that mock the Gemini client for deterministic CI. 

