# Project Echo — Organizational Memory OS

**Live Demo:** `https://project-echo-ai.streamlit.app/`

Project Echo is a customizable, industry-agnostic **Organizational Memory Platform** built for **TRIVORA 2026**. It transforms scattered reports, policies, postmortems, SOPs, and spreadsheets (`.pdf`, `.md`, `.txt`, `.csv`) into a living, searchable organizational memory that detects rule conflicts, prevents teams from repeating solved mistakes via **Forgotten Knowledge Discovery**, traces decision reasoning, and visualizes knowledge graphs and analytics.

---

## Key Capabilities

1. **Always-Visible Top Navigation & `⚙️ Settings` Customization Studio** ([app.py](app.py))
   - **4 Themes & 6 Accents:** Switch between **Daylight Executive**, **Warm Editorial**, **Midnight Slate**, and **Emerald Calm** with customizable accent colors and layout density.
   - **Modular Service Toggles:** Any organization can turn individual services on or off (`Ask Echo`, `Add & Check Docs`, `Automatic Conflict Alerts`, `Past Lesson Finder`, `Pre-Approval Risk Check`, `Team Onboarding Briefs`, `Visual Knowledge Map`, `Quality Benchmark`).
   - **Industry Tuning & RBAC:** 8 industry presets (`Software & Fintech`, `Healthcare & Clinical`, `Manufacturing & Supply Chain`, `Legal & Compliance`, `Retail & Operations`, `Finance & Banking`, `Education & Research`, `Custom`), custom unit labels (`Project`, `Department`, `Plant`, `Practice`), custom tracked keywords, and **View As Role** filtering.
   - **Live Any-Industry Generator:** Generate 3 interconnected demo documents for any industry on demand, or reset to the 11-document NovaPay seed in 1 click.
2. **Batch Knowledge Ingestion & Conflict Hub (`Add & Check Docs`)**
   - Upload single or multiple `.pdf` (PyMuPDF), `.csv`, `.md`, `.txt` files or paste meeting notes.
   - Extracts structured JSON entities (`deepseek-v4-flash`), detects `NEW`, `EXTENDS`, `SUPERSEDES`, and `CONFLICT` relationships (`qwen3.5-397b`), and automatically surfaces cross-team **Forgotten Knowledge Matches**.
3. **Ask Echo — Strictly Grounded Conversational Q&A (`Ask Echo`)**
   - Natural-language Q&A with multi-turn follow-up context, inline `[Doc Title | Date]` source attribution, `SUPERSEDED` / `CONFLICTING` warnings, and exact refusal on unverified queries:
     `I do not have verified organizational memory to answer this.`
4. **Dedicated Document Library & Decision Intelligence (`Document Library`)**
   - **Hybrid Keyword + Related-Concept Search** (`search_memories`) combining weighted stem/phrase scoring with `deepseek-v4-flash` semantic matching and match explanations.
   - **1-Click "Why Was This Decided?" Explorer** (`explain_decision_reasoning`): Traces the full context, triggering problem, superseded alternatives, and tradeoffs behind any decision.
5. **Dual-Mode Radar & Pre-Approval Risk Check (`Lessons & Risk Check`)**
   - **Past Lesson Finder:** Matches active symptoms to proven cross-team fixes.
   - **Pre-Approval Risk Check:** Evaluates unapproved proposals/SOPs (`qwen3.5-397b`) and returns a `LOW` / `MEDIUM` / `HIGH` risk badge, policy conflicts, historical lessons, and an approval checklist.
6. **Team Onboarding Briefs (`Team Briefs`)**
   - Generates grounded Markdown onboarding & executive briefs covering Active Rules, Replaced Decisions, Open Conflicts, and Lessons Learned with 1-click `.md` download.
7. **Entity Knowledge Graph, Analytics, Information Gaps & 10-Case Eval (`Knowledge Map & Quality`)**
   - Switch between **Document Relationships** and the **Full Entity Knowledge Graph** (**Employees ↔ Projects ↔ Decisions ↔ Systems/Tech**).
   - **Knowledge Analytics & Gaps:** Team and monthly trend charts, top contributors/technologies, bus-factor silo alerts, and AI-powered **Recurring Problems & Unused Valuable Knowledge** discovery.
   - **10-Case Automated Evaluation:** `qwen3.5-397b` benchmark persisted in `eval_results.json` (`10/10` passing, `100.0%` score).

---

## 5-Minute Reproducible Demo Walkthrough

1. **Start Clean (`NovaPay`, 11 Pre-Seeded Docs):** Open **Home** and observe `11` saved docs, `1` active conflict (`Project Atlas Friday Auto-Deploy Spec` vs. `Core Infra Friday Freeze Policy`), and recent knowledge.
2. **Ask Echo & Follow-Up (`Ask Echo`):**
   - Click *"How do real-time merchant alerts work today, and what older methods were replaced?"* → Echo traces `REST Polling → WebSockets → SSE` with `[Doc Title | Date]` citations.
   - Ask a follow-up: *"Why did they replace WebSockets?"* → Echo uses conversation context and cites ALB idle timeouts & proxy drops.
   - Click *"Guardrail Test: Ask Unverified Fact"* → Echo refuses with `I do not have verified organizational memory to answer this.`
3. **Live Forgotten Knowledge Discovery (`Add & Check Docs`):**
   - Click **Sample: Incident Note** (loads `sample-data/live-demo-upload/12-atlas-checkout-latency-incident-note.md`) → Click **Analyze & Save Document(s)**.
   - Observe Echo automatically discovering `mem-06` (`Project Orion: Q1 Checkout Latency Postmortem — PgBouncer & Redis Singleflight Fix`) as a high-confidence cross-team match!
4. **Pre-Approval Risk Check (`Lessons & Risk Check`):**
   - Switch to **Check a Plan Before Approving**, click **Load Example Risky Proposal**, and run → Echo flags `HIGH RISK` with policy conflicts and past lessons.
5. **Hybrid Search & Decision Reasoning (`Document Library`):**
   - Search `"website slowdown"` with **Related Concepts (AI)** ON → finds `Project Orion Q1 Checkout Latency Postmortem` conceptually.
   - Click **Why Was This Decided? (Trace Reasoning)** on `Project Beacon: Server-Sent Events (SSE) Architecture Decision` to view its full evolution chain.
6. **Knowledge Graph, Analytics & Any-Industry Switch (`Knowledge Map & Quality` + `⚙️ Settings`):**
   - Toggle the **Full Knowledge Graph** (Employees, Projects, Decisions, Systems), review **Information Gaps** (e.g. single-contributor silos), and click **Scan for Recurring Problems & Unused Valuable Knowledge**.
   - Open **`⚙️ Settings` → Sample Data** to generate a live 3-doc workspace for any industry (e.g. Healthcare or Manufacturing), or click **Restore NovaPay Demo (11 Docs)** anytime.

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
Copy `.env.example` to `.env` and set your `ADAPTION_API_KEY` (on Streamlit Cloud, set `ADAPTION_API_KEY = "..."` in **Settings → Secrets**):
```env
ADAPTION_API_KEY=pt_live_your_key_here
```

### 3. Generate & Seed NovaPay Demo Data (Optional — already pre-seeded)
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
| `app.py` | Customizable Streamlit Organizational Memory platform (Top-Nav UI, `⚙️ Settings` studio, 7 pages) |
| `echo_engine.py` | Decoupled core AI & memory engine (extraction, conflict detection, grounded Q&A, hybrid search, radar, simulator, decision reasoning, analytics, graphs, evaluation) |
| `main.py` | FastAPI REST backend serving `/api/*` endpoints and `static/index.html` |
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

- **Streamlit** (`streamlit`) — Interactive Python web application framework powering `app.py`, top navigation, `⚙️ Settings` dialog, chat UI, batch file uploaders, `.md` download buttons, analytics charts, and HTML component embedding (`streamlit.components.v1.html`).
- **Adaption** (`adaption` Python SDK) — Unified LLM inference client used in `echo_engine.py` for `deepseek-v4-flash` and `qwen3.5-397b` via `ADAPTION_API_KEY`.
- **PyMuPDF** (`pymupdf`) — High-speed PDF text extraction library used in `extract_raw_text()` to parse uploaded PDF documents.
- **Pydantic** (`pydantic`) — Request/response schema validation used by the FastAPI service layer (`main.py`) and Adaption SDK types.
- **Mermaid.js** (`mermaid@11` loaded via jsDelivr CDN) — Client-side diagramming library rendering both the Document Relationship Map and Full Entity Knowledge Graph inside `app.py`.
- **Google Antigravity** — Agentic AI development environment used to scaffold, refactor, test, and document the codebase.
- *(Additional runtime/backend libraries in `requirements.txt`: `fastapi`, `uvicorn`, `python-multipart`, `python-dotenv`, plus Tailwind CSS CDN in `static/index.html`.)*
