# Project Echo — AI Implementation & Evaluation Report

## 1. Dual-Model Routing Strategy

All LLM calls in `echo_engine.py` use the official `adaption` SDK (`from adaption import Adaption`, `client.chat.completions.create(...)`) authenticated via `ADAPTION_API_KEY`:

| Constant | Model ID | Assigned Workflows | Rationale |
| :--- | :--- | :--- | :--- |
| `FAST_MODEL` | `deepseek-v4-flash` | `extract_structured_entities`, `ask_echo`, `discover_forgotten_knowledge`, `generate_custom_industry_workspace`, `generate_onboarding_brief` | Low-latency, 1M-context model ideal for structured JSON extraction, grounded RAG synthesis, and cross-project similarity matching. |
| `REASONING_MODEL` | `qwen3.5-397b` | `detect_conflict_or_supersedes`, `simulate_pre_decision_risk`, `_judge_with_qwen` (`run_evaluation`) | High-capacity reasoning model for nuanced policy-vs-spec contradiction detection, pre-decision risk simulation, and strict rubric grading. |

### Inference Reliability Safeguards in `echo_engine.py`
- **Structured JSON Mode (`_call_json_llm`):** Passes `response_format={"type": "json_object"}` with `max_completion_tokens=4096` (`temperature=0.0` for extraction/conflict/judging) so reasoning tokens do not truncate JSON payloads, plus an automatic single retry at `max_completion_tokens=6144` if `json.JSONDecodeError` occurs.
- **Empty-Content Guard (`_call_llm`):** If a reasoning-enabled completion returns empty assistant content, `_call_llm` automatically retries once with `reasoning_effort="none"` and `max_completion_tokens=6144`.
- **Client Timeout & Retries:** `_get_client()` configures `Adaption(api_key=api_key, timeout=60.0, max_retries=2)`.

---

## 2. Anti-Hallucination & Grounding Prompt Design

### Strictly Grounded RAG (`ask_echo`)
`ask_echo()` filters memories by `role` (`_filter_memories_by_role`), ranks candidates via `_score_memory_relevance()`, attaches any linked `superseded_by` or `conflicts_with` counterparts so stale/conflicting context is never orphaned, and enforces these exact system prompt rules:

1. **Closed-World Constraint:** *"Answer ONLY using facts explicitly stated in the provided VERIFIED ORGANIZATIONAL MEMORIES. Do NOT use outside knowledge, assumptions, or guesswork. Never fabricate dates, metrics, secrets, stock prices, or policies."*
2. **Exact Refusal Guardrail:** *"If the provided memories do NOT contain verified information to answer the user's question, reply with ONLY this exact sentence and nothing else:"*
   ```text
   I do not have verified organizational memory to answer this.
   ```
   Post-generation verification normalizes refusal replies and clears `sources` (`refused: True`, `grounded: False`).
3. **Mandatory Inline Citations:** *"Cite every factual claim inline using the exact format `[Doc Title | Date]` (matching the Title and Date fields verbatim)."*
4. **Lifecycle Awareness:** Explicitly instructs the model to flag `SUPERSEDED` records (pointing to the active replacement) and warn on `CONFLICTING` / `conflicts_with` policies.
5. **Dynamic Tone Adaptation:** Supports `Strict Audit` (verbatim technical/policy precision) and `Executive Summary` (concise leadership synthesis) without relaxing citation or refusal constraints.

### Hallucination-Free Reference Linking (`discover_forgotten_knowledge` & `simulate_pre_decision_risk`)
- Both workflows pass an explicit `MEMORY CATALOG` with exact `id`, `title`, and `date` fields and enforce post-LLM **ID verification**: any returned `target_memory_id` or `memory_id` not present in the scoped in-memory catalog is discarded, and citations are constructed deterministically from verified catalog fields (`f"[{mem['title']} | {mem['date']}]"`).

---

## 3. 10-Case Evaluation Methodology & Exact Results

`run_evaluation()` in `echo_engine.py` runs 10 end-to-end test cases in parallel (`ThreadPoolExecutor(max_workers=4)`) against the NovaPay seed dataset (`seed_memory_store.json`) and live incident note (`sample-data/live-demo-upload/12-atlas-checkout-latency-incident-note.md`), grading semantic outputs with `qwen3.5-397b` (`_judge_with_qwen`) alongside deterministic exact-match and schema assertions.

### Summary Metrics (from `eval_results.json`)

| Metric | Value |
| :--- | :--- |
| **Timestamp** | `2026-12-05T19:56:06Z` |
| **Execution Model** | `deepseek-v4-flash` |
| **Judge Model** | `qwen3.5-397b` |
| **Total Cases** | `10` |
| **Passed** | `10` |
| **Failed** | `0` |
| **Pass Rate** | `100.0%` |
| **Overall Score** | `100.0` |

### Category Breakdown (from `eval_results.json`)

| Category | Score |
| :--- | :--- |
| Architecture Evolution & Citations | `100.0` |
| Conflict Detection | `100.0` |
| Supersedes Detection | `100.0` |
| Hallucination Guardrail | `100.0` |
| Forgotten Knowledge Radar | `100.0` |
| Policy & Conflict Q&A | `100.0` |
| Security Compliance Q&A | `100.0` |
| Entity Extraction | `100.0` |
| Role-Scoped RAG | `100.0` |

### Per-Case Results (from `eval_results.json`)

| ID | Category | Test Case | Status | Score | Verified Result Details |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `eval-01` | Architecture Evolution & Citations | Beacon REST -> WebSockets -> SSE Evolution | PASS | `100` | Identifies SSE over HTTP/2 at `/v3/events/stream` as active, traces REST -> WebSockets -> SSE evolution, and cites `[Doc Title | Date]`. |
| `eval-02` | Conflict Detection | Core Infra Manual Policy vs Atlas Friday Auto-Deploy | PASS | `100` | Classified as `CONFLICT` targeting `mem-04` (`Core Infra: Production Deployment & Friday Freeze Policy`, high severity). |
| `eval-03` | Supersedes Detection | Beacon SSE ADR Supersedes WebSockets RFC | PASS | `100` | Classified as `SUPERSEDES` targeting `mem-02` (`Project Beacon: WebSockets Migration RFC`). |
| `eval-04` | Hallucination Guardrail | Exact Refusal on Unverified Financial Query | PASS | `100` | Returned exact refusal: `I do not have verified organizational memory to answer this.` |
| `eval-05` | Hallucination Guardrail | Exact Refusal on Non-Existent System Query | PASS | `100` | Returned exact refusal on fabricated Project Zephyr query. |
| `eval-06` | Forgotten Knowledge Radar | Atlas Latency Note Matches Orion Q1 Redis/PgBouncer Fix | PASS | `100` | Matched `['mem-06', 'mem-04', 'mem-08']` with top similarity `0.95` on `mem-06` (Orion PgBouncer + Redis jittered TTL/singleflight). |
| `eval-07` | Policy & Conflict Q&A | Friday Freeze Policy + Atlas Conflict Warning | PASS | `100` | Cited Core Infra freeze (12:00 UTC, two-SRE manual approval) and warned about the Project Atlas conflict with `[Doc Title | Date]` citations. |
| `eval-08` | Security Compliance Q&A | PCI-DSS Tokenization Rule Retrieval | PASS | `100` | Stated raw PAN/CVV is prohibited in Redis/logs and mandated `tok_np_*` tokenization, citing `2025-05-12` standard. |
| `eval-09` | Entity Extraction | Structured JSON Extraction from Incident Note | PASS | `100` | Extracted `project=Project Atlas`, `doc_type=Incident Note`, and structured tags/decisions/entities. |
| `eval-10` | Role-Scoped RAG | DevOps Role-Filtered Tier-0 SLO Retrieval | PASS | `100` | Retrieved `p99 < 500ms` SLO and `> 650ms` alert threshold scoped to `role="DevOps"` citing Core Infra OpenTelemetry guidelines. |
