# Project Echo — System Architecture

## 1. High-Level Architecture Diagram

```mermaid
flowchart TD
    User["User / Team Lead / Auditor"] --> UI_ST["Streamlit Dashboard (app.py)"]
    User --> UI_WEB["FastAPI + Tailwind UI (main.py + static/index.html)"]

    UI_ST --> Engine["Core Engine (echo_engine.py)"]
    UI_WEB --> Engine

    subgraph Engine_Workflows["Decoupled AI & Memory Workflows"]
        W1["Workflow 1: Multi-Format Text & Entity Extraction\n(PyMuPDF, CSV, MD/TXT -> JSON)"]
        W2["Workflow 2: Conflict & Supersedes Detection\n(NEW | EXTENDS | SUPERSEDES | CONFLICT)"]
        W3["Workflow 3: Strictly Grounded RAG Q&A\n([Doc Title | Date] + Exact Refusal)"]
        W4["Workflow 4: Forgotten Knowledge Radar\n& Pre-Decision Deja-Vu Simulator"]
        W5["Workflow 5: Onboarding Brief, Mermaid Map\n& 10-Case Evaluation Suite"]
    end

    Engine --> Engine_Workflows

    W1 --> FastModel["Adaption API: deepseek-v4-flash"]
    W3 --> FastModel
    W4 --> FastModel
    W5 --> FastModel

    W2 --> ReasoningModel["Adaption API: qwen3.5-397b"]
    W4 --> ReasoningModel
    W5 --> ReasoningModel

    Engine --> Store[("memory_store.json\n(Active Workspace)")]
    Engine --> Seed[("seed_memory_store.json\n(1-Click Clean Reset)")]
    Engine --> EvalOut[("eval_results.json\n(10-Case Benchmark)")]
```

---

## 2. Decoupled `echo_engine.py` Design

All business logic, LLM orchestration, lifecycle tracking, and persistence are isolated inside `echo_engine.py`, completely decoupled from presentation frameworks:

- **Dual Presentation Compatibility:** Both `app.py` (Streamlit) and `main.py` (FastAPI REST API) import and call the exact same `echo_engine` functions (`ingest_document`, `ask_echo`, `discover_forgotten_knowledge`, `simulate_pre_decision_risk`, `generate_onboarding_brief`, `generate_custom_industry_workspace`, `run_evaluation`, `get_memories`, `get_health`, `reset_memory_store`).
- **Workspace Config Injection:** Every core AI function accepts an optional `workspace_config` dictionary (`industry`, `org_name`, `categories`, `tone`) while falling back cleanly to `DEFAULT_WORKSPACE_CONFIG` and active store metadata so existing REST callers (`main.py`) and benchmark scripts (`run_evaluation()`) remain 100% backwards-compatible.
- **Thread-Safe Persistence:** Reads and writes to `memory_store.json` are guarded by `_STORE_LOCK = threading.Lock()`. `seed_memory_store.json` is treated as immutable backup state (only regenerated when `generate_demo_data.py` is explicitly run), enabling instant, non-destructive 1-click resets even after running the Any-Industry Generator.
- **Lifecycle State Machine:**
  - `NEW` / `EXTENDS` -> stored with `lifecycle_status = "ACTIVE"`.
  - `SUPERSEDES` -> new memory becomes `ACTIVE`; target memory transitions to `SUPERSEDED` with `superseded_by` pointing to the new memory ID.
  - `CONFLICT` -> new memory is flagged `CONFLICTING` and mutual `conflicts_with` edges are recorded on both memories.

---

## 3. Production Scaling Path (FastAPI + `pgvector` / Qdrant)

The current prototype stores organizational memories in `memory_store.json` with lightweight lexical/entity scoring (`_score_memory_relevance`) for zero-infrastructure portability. To scale to enterprise workloads (10,000+ documents, concurrent multi-team ingestion, strict RBAC):

1. **API & Worker Tier (`main.py` + Background Workers)**
   - Deploy `main.py` behind Gunicorn/Uvicorn workers on containerized compute (Cloud Run / ECS / Kubernetes).
   - Offload `POST /api/ingest` and `POST /api/evaluate` to async job queues (e.g., Redis + Celery/ARQ) so large PDF uploads return `202 Accepted` immediately while `qwen3.5-397b` conflict checks run asynchronously.
2. **Vector & Hybrid Retrieval (`pgvector` or Qdrant)**
   - Replace `_score_memory_relevance()` and full-catalog JSON context injection with dense + sparse hybrid retrieval:
     - **Option A (`pgvector` on PostgreSQL):** Single ACID store holding relational metadata (`org_id`, `role_visibility`, `lifecycle_status`, `superseded_by`, `conflicts_with`) alongside `vector(384)` / `vector(1024)` embeddings (`BAAI/bge-small-en-v1.5`, already referenced in `.env.example`). Enforces role-based SQL `WHERE` filters *before* ANN vector similarity search.
     - **Option B (Qdrant Cloud):** Dedicated vector index (`QDRANT_URL`, `QDRANT_API_KEY` in `.env.example`) with payload indexes on `organization`, `project`, `lifecycle_status`, and `role_visibility` for sub-50ms filtered semantic recall across Forgotten Knowledge Radar and Ask Echo.
3. **Enterprise Auth & Governance**
   - Derive `role` and `org_id` from verified OIDC/JWT claims rather than client-side dropdowns.
   - Emit immutable audit logs for every `CONFLICT` detection, override waiver, and grounded refusal event.

---

## 4. Cloud & Inference Cost Table

Project Echo routes high-volume tasks (extraction, RAG Q&A, radar, brief compilation) to **`deepseek-v4-flash`** and reserves **`qwen3.5-397b`** for high-precision governance (`detect_conflict_or_supersedes`, `simulate_pre_decision_risk`, and `run_evaluation`).

| Component | Prototype Stack (Current) | Production Stack (10k Docs / ~50k Queries/Mo) | Estimated Monthly Cost (USD) |
| :--- | :--- | :--- | :--- |
| **App & API Compute** | Local Streamlit (`app.py`) / Uvicorn (`main.py`) | 2x Managed Container Instances (2 vCPU, 2 GB RAM) | \$35 – \$70 |
| **Fast LLM (`deepseek-v4-flash`)** | Adaption API (on-demand) | Extraction + Chat + Radar (~50M input / ~8M output tokens, with prompt caching) | \$3 – \$8 |
| **Reasoning LLM (`qwen3.5-397b`)** | Adaption API (on-demand) | Conflict Detection + Pre-Decision Simulator + Evals (~5M input / ~1.5M output tokens) | \$8 – \$15 |
| **Storage & Vector Search** | Local `memory_store.json` (\$0) | Managed PostgreSQL + `pgvector` OR Qdrant Cloud Starter/Standard | \$0 – \$50 |
| **Embeddings (`BAAI/bge-small-en-v1.5`)** | Lexical + LLM scoring (\$0) | Self-hosted `fastembed` CPU worker or hosted embedding endpoint | \$0 – \$5 |
| **Total Estimated Monthly** | **Pay-per-token API only (~\$0.01/demo run)** | **Full Multi-Team Production** | **~\$46 – \$148 / mo** |
