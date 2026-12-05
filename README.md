# Project Echo — Organizational Memory OS

**Live Demo:** `[LIVE_APP_URL]`

Project Echo is an industry-agnostic **Organizational Memory Platform** that ingests decisions, postmortems, policies, SOPs, and data exports (`.pdf`, `.md`, `.txt`, `.csv`), detects policy conflicts and decision supersessions in real time, prevents teams from repeating solved mistakes via a **Forgotten Knowledge Radar**, and answers questions strictly from verified organizational memory with `[Doc Title | Date]` citations.

---

## Key Capabilities

1. **Workspace Studio & Any-Industry Customization** ([app.py](app.py), [echo_engine.py](echo_engine.py))
   - Switch between 6 industry presets (`Software & Fintech`, `Healthcare & Clinical`, `Manufacturing & Supply Chain`, `Legal & Compliance`, `Education & Research`, `Custom`), customize Organization Name, select extraction categories, toggle Answer Tone (`Strict Audit` vs. `Executive Summary`), and filter by Role/Access scope.
   - **Live Any-Industry Generator:** Synthesize and ingest 3 interconnected documents (historical fix, evolving policy, conflicting update) for any industry on demand, or reset to the 11-document NovaPay baseline in 1 click.
2. **Ingest & Conflict Hub**
   - Extracts text from `.pdf` (PyMuPDF), `.csv`, `.md`, `.txt`, or pasted notes and extracts structured JSON entities (`deepseek-v4-flash`).
   - Classifies relationships (`NEW`, `EXTENDS`, `SUPERSEDES`, `CONFLICT`) against existing organizational memory (`qwen3.5-397b`) and automatically triggers cross-project Forgotten Knowledge matches.
3. **Ask Echo — Strictly Grounded RAG Chat**
   - Answers solely from verified memories with inline `[Doc Title | Date]` citations, warns on `SUPERSEDED` or `CONFLICTING` records, and refuses unverified queries with the exact guardrail:
     `I do not have verified organizational memory to answer this.`
4. **Dual-Mode Radar & Pre-Decision 'Deja-Vu' Simulator**
   - **Troubleshoot Current Issue:** Matches active incidents to proven historical fixes across sibling departments.
   - **Pre-Decision Risk Check:** Evaluates unapproved proposals/SOPs (`qwen3.5-397b`) and returns a `LOW` / `MEDIUM` / `HIGH` risk badge, policy conflicts, historical lessons, and approval conditions.
5. **1-Click Onboarding & Executive Brief Generator**
   - Compiles Active Decisions, Superseded History + Reasoning, Unresolved Conflicts, and Lessons Learned into downloadable `.md` briefs.
6. **Visual Memory Map, Timeline & 10-Case AI Evaluation**
   - Interactive Mermaid.js flowchart showing projects, lifecycle states, and color-coded `EXTENDS`, `SUPERSEDED BY`, and `CONFLICT` edges alongside the 10-case evaluation suite (`eval_results.json`).

---

## Local Setup & Running the App

### Prerequisites
- Python 3.10+ (verified on Python 3.14)
- An Adaption API key (`ADAPTION_API_KEY`)

### 1. Clone & Create Virtual Environment (Windows PowerShell)
```powershell
Set-Location C:\Users\gdhar\Project_Echo-1
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and set your `ADAPTION_API_KEY`:
```env
ADAPTION_API_KEY=pt_live_your_key_here
```

### 3. Generate & Seed NovaPay Demo Data (Optional — already pre-seeded)
Generates all 12 NovaPay markdown documents (`01`–`11` in `sample-data/pre-seeded/` and `12-atlas-checkout-latency-incident-note.md` in `sample-data/live-demo-upload/`) and writes `seed_memory_store.json` + `memory_store.json`:
```powershell
.\.venv\Scripts\python.exe generate_demo_data.py
```

### 4. Run the Streamlit Dashboard (Primary Platform UI)
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Open **http://localhost:8501** in your browser.

### 5. (Optional) Run the FastAPI REST Backend & Tailwind UI
```powershell
.\.venv\Scripts\uvicorn.exe main:app --host 127.0.0.1 --port 8000
```
Open **http://127.0.0.1:8000** in your browser.

---

## Repository Structure

| File / Folder | Purpose |
| :--- | :--- |
| `app.py` | Streamlit dark-mode Organizational Memory dashboard (Workspace Studio + 5 tabs) |
| `echo_engine.py` | Decoupled core AI & memory engine (extraction, conflict detection, grounded Q&A, radar, simulator, brief generator, evaluation) |
| `main.py` | FastAPI REST backend serving endpoints (`/api/health`, `/api/memories`, `/api/ingest`, `/api/chat`, `/api/discover`, `/api/evaluate`, `/api/reset`) and `static/index.html` |
| `static/index.html` | Zero-Node Tailwind CSS CDN dark-mode frontend for FastAPI |
| `generate_demo_data.py` | Generates the 12 NovaPay documents and seeds `seed_memory_store.json` & `memory_store.json` |
| `memory_store.json` | Active local organizational memory store |
| `seed_memory_store.json` | Clean 11-document NovaPay backup for 1-click reset |
| `eval_results.json` | Persisted 10-case AI evaluation benchmark report |
| `sample-data/` | Pre-seeded NovaPay docs (`01`–`11`) and live demo upload note (`12`) |
| `requirements.txt` | Python dependencies |

---

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — System architecture, decoupled engine design, Mermaid diagram, production FastAPI + `pgvector`/Qdrant scaling path, and cloud cost breakdown.
- [AI_IMPLEMENTATION.md](AI_IMPLEMENTATION.md) — Model routing (`deepseek-v4-flash` & `qwen3.5-397b`), anti-hallucination prompts, JSON guardrails, and exact `eval_results.json` metrics.

---

## §7 Third-Party Disclosures

Project Echo relies on the following third-party libraries, services, and tools:

- **Streamlit** (`streamlit`) — Interactive Python web application framework powering `app.py`, sidebar Workspace Studio controls, chat UI, file uploaders, `.md` download buttons, and HTML component embedding (`streamlit.components.v1.html`).
- **Adaption** (`adaption` Python SDK) — Unified LLM inference client used in `echo_engine.py` for `deepseek-v4-flash` and `qwen3.5-397b` via `ADAPTION_API_KEY`.
- **PyMuPDF** (`pymupdf`) — High-speed PDF text extraction library used in `extract_raw_text()` to parse uploaded PDF documents.
- **Pydantic** (`pydantic`) — Request/response schema validation used by the FastAPI service layer (`main.py`) and Adaption SDK types.
- **Mermaid.js** (`mermaid@11` loaded via jsDelivr CDN) — Client-side diagramming library rendering the live color-coded Visual Memory Map (`flowchart LR`) inside Tab 5 of `app.py`.
- **Google Antigravity** — Agentic AI development environment used to scaffold, refactor, test, and document the codebase.
- *(Additional runtime/backend libraries in `requirements.txt`: `fastapi`, `uvicorn`, `python-multipart`, `python-dotenv`, plus Tailwind CSS CDN in `static/index.html`.)*
