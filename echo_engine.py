"""Project Echo core AI & organizational memory engine.

Implements all 5 organizational memory workflows using Adaption:
1. PyMuPDF / text ingestion + structured JSON entity extraction (deepseek-v4-flash)
2. Conflict / Supersedes detection: NEW | EXTENDS | SUPERSEDES | CONFLICT (qwen3.5-397b)
3. Strictly grounded RAG Q&A with [Doc Title | Date] citations & exact refusal (deepseek-v4-flash)
4. Proactive Forgotten Knowledge Radar for cross-project matching (deepseek-v4-flash)
5. 10-case evaluation suite saving eval_results.json (qwen3.5-397b)
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pymupdf
from adaption import Adaption
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

MEMORY_STORE_PATH = BASE_DIR / "memory_store.json"
SEED_STORE_PATH = BASE_DIR / "seed_memory_store.json"
EVAL_RESULTS_PATH = BASE_DIR / "eval_results.json"
WORKSPACE_SETTINGS_PATH = BASE_DIR / "workspace_settings.json"
LIVE_DEMO_PATH = BASE_DIR / "sample-data" / "live-demo-upload" / "12-atlas-checkout-latency-incident-note.md"

FAST_MODEL = "deepseek-v4-flash"
REASONING_MODEL = "qwen3.5-397b"
REFUSAL_MESSAGE = "I do not have verified organizational memory to answer this."

AVAILABLE_ROLES = [
    "All Roles",
    "Engineering",
    "Architecture",
    "DevOps",
    "Security",
    "Product",
    "Leadership",
    "Clinical",
    "Operations",
    "Compliance",
    "Legal",
    "Finance",
    "Risk",
    "Research",
    "Supply Chain",
    "Store Operations",
    "Safety",
    "HR",
]

ALL_KNOWLEDGE_CATEGORIES = [
    "Decisions",
    "Root Causes & Fixes",
    "Policies & Compliance",
    "SOPs & Protocols",
    "Budget & Vendor Approvals",
    "Safety / Risk Alerts",
]

ANSWER_TONES = ["Strict Audit", "Executive Summary"]

DEFAULT_ENABLED_SERVICES: dict[str, bool] = {
    "ask_echo": True,
    "doc_checker": True,
    "conflict_alerts": True,
    "lesson_finder": True,
    "risk_check": True,
    "team_briefs": True,
    "knowledge_map": True,
    "quality_benchmark": True,
}

INDUSTRY_PRESETS: dict[str, dict[str, Any]] = {
    "Software & Fintech": {
        "default_org": "NovaPay",
        "unit_label": "Project / Team",
        "tagline": "Keep engineering, security, and product teams aligned on active policies and proven fixes.",
        "categories": [
            "Decisions",
            "Root Causes & Fixes",
            "Policies & Compliance",
            "Safety / Risk Alerts",
        ],
        "roles": ["All Roles", "Engineering", "Architecture", "DevOps", "Security", "Product", "Leadership"],
        "tone": "Strict Audit",
        "sample_questions": [
            "How do real-time merchant alerts work today, and what older methods were replaced?",
            "What is our Friday deployment rule, and are there any team conflicts?",
            "What happens if I ask about information that isn't in our company documents?",
        ],
    },
    "Healthcare & Clinical": {
        "default_org": "Meridian Health",
        "unit_label": "Department / Ward",
        "tagline": "Prevent clinical protocol conflicts and surface patient-safety lessons across care units.",
        "categories": [
            "Decisions",
            "Root Causes & Fixes",
            "Policies & Compliance",
            "SOPs & Protocols",
            "Safety / Risk Alerts",
        ],
        "roles": ["All Roles", "Clinical", "Compliance", "Security", "Operations", "Leadership"],
        "tone": "Strict Audit",
        "sample_questions": [
            "What are the current approval rules for high-risk clinical procedures?",
            "Have any past safety incidents changed our alert or escalation protocols?",
            "Are there any conflicting department proposals against core compliance rules?",
        ],
    },
    "Manufacturing & Supply Chain": {
        "default_org": "Apex Dynamics Mfg",
        "unit_label": "Plant / Production Line",
        "tagline": "Standardize shop-floor SOPs, prevent equipment downtime, and flag safety rule conflicts.",
        "categories": [
            "Decisions",
            "Root Causes & Fixes",
            "SOPs & Protocols",
            "Budget & Vendor Approvals",
            "Safety / Risk Alerts",
        ],
        "roles": ["All Roles", "Operations", "Engineering", "Safety", "Supply Chain", "Finance", "Leadership"],
        "tone": "Executive Summary",
        "sample_questions": [
            "What is our mandatory sign-off rule for production line changes?",
            "What past root causes and fixes exist for equipment or supply delays?",
            "Do any new vendor or line proposals conflict with plant safety policies?",
        ],
    },
    "Legal & Compliance": {
        "default_org": "Vanguard Legal Group",
        "unit_label": "Practice / Matter",
        "tagline": "Track active regulatory standards, superseded guidance, and conflicting contract clauses.",
        "categories": [
            "Decisions",
            "Policies & Compliance",
            "Budget & Vendor Approvals",
            "Safety / Risk Alerts",
        ],
        "roles": ["All Roles", "Legal", "Compliance", "Security", "Finance", "Risk", "Leadership"],
        "tone": "Strict Audit",
        "sample_questions": [
            "Which compliance policies are currently active and mandatory across the firm?",
            "Have any recent practice proposals conflicted with our governance standards?",
            "What vendor or data-handling rules must be satisfied before approval?",
        ],
    },
    "Retail & Operations": {
        "default_org": "Northstar Retail Group",
        "unit_label": "Region / Store Ops",
        "tagline": "Align store playbooks, vendor approvals, and peak-season lessons across every region.",
        "categories": [
            "Decisions",
            "SOPs & Protocols",
            "Budget & Vendor Approvals",
            "Root Causes & Fixes",
        ],
        "roles": ["All Roles", "Store Operations", "Supply Chain", "Operations", "Finance", "HR", "Leadership"],
        "tone": "Executive Summary",
        "sample_questions": [
            "What are the active store opening or refund approval policies?",
            "What lessons did other regions document from peak holiday traffic issues?",
            "Are any new regional promos conflicting with corporate pricing rules?",
        ],
    },
    "Finance & Banking": {
        "default_org": "Crestline Financial",
        "unit_label": "Division / Desk",
        "tagline": "Protect risk controls, audit trails, and policy compliance across financial operations.",
        "categories": [
            "Decisions",
            "Policies & Compliance",
            "Budget & Vendor Approvals",
            "Safety / Risk Alerts",
        ],
        "roles": ["All Roles", "Finance", "Risk", "Compliance", "Security", "Operations", "Leadership"],
        "tone": "Strict Audit",
        "sample_questions": [
            "What dual-approval thresholds and freeze policies are currently enforced?",
            "Are there any new desk workflows that conflict with compliance rules?",
            "What past operational incidents led to our current control requirements?",
        ],
    },
    "Education & Research": {
        "default_org": "Northstar Institute",
        "unit_label": "Lab / Department",
        "tagline": "Preserve institutional research protocols, grant compliance rules, and lab safety lessons.",
        "categories": [
            "Decisions",
            "Root Causes & Fixes",
            "Policies & Compliance",
            "SOPs & Protocols",
        ],
        "roles": ["All Roles", "Research", "Engineering", "Compliance", "Product", "Leadership"],
        "tone": "Executive Summary",
        "sample_questions": [
            "Which lab or research protocols are currently active across departments?",
            "What previous experiment or data issues were solved by other teams?",
            "Are there any conflicting guidelines between labs and central administration?",
        ],
    },
    "Custom": {
        "default_org": "Your Organization",
        "unit_label": "Team / Department",
        "tagline": "A customized organizational memory workspace tailored to your company's rules and workflows.",
        "categories": list(ALL_KNOWLEDGE_CATEGORIES),
        "roles": list(AVAILABLE_ROLES),
        "tone": "Executive Summary",
        "sample_questions": [
            "What are our current active company policies and key decisions?",
            "Are there any conflicting proposals or outdated rules we should review?",
            "What past lessons or fixes have our teams documented?",
        ],
    },
}

DEFAULT_WORKSPACE_CONFIG: dict[str, Any] = {
    "industry": "Software & Fintech",
    "org_name": "NovaPay",
    "categories": list(INDUSTRY_PRESETS["Software & Fintech"]["categories"]),
    "custom_topics": [],
    "tone": "Strict Audit",
}

_STORE_LOCK = threading.Lock()


def load_workspace_settings() -> dict[str, Any] | None:
    """Load persisted UI/workspace customization settings if present."""
    if WORKSPACE_SETTINGS_PATH.exists():
        try:
            data = json.loads(WORKSPACE_SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            return None
    return None


def save_workspace_settings(settings: dict[str, Any]) -> None:
    """Persist UI/workspace customization settings cleanly to disk."""
    WORKSPACE_SETTINGS_PATH.write_text(
        json.dumps(settings, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def suggest_sample_questions(
    memories: list[dict[str, Any]],
    industry: str,
    org_name: str | None = None,
) -> list[str]:
    """Return 3 plain-English example questions tailored to the active scoped workspace documents."""
    preset = INDUSTRY_PRESETS.get(industry, INDUSTRY_PRESETS["Custom"])
    clean_org = (org_name or preset.get("default_org") or "our company").strip()
    guardrail_q = (
        "What is NovaPay's 2027 IPO stock ticker symbol and Q4 dividend payout?"
        if clean_org.lower() == "novapay"
        else f"What is {clean_org}'s unreleased 2029 private stock valuation and executive bonus pool?"
    )

    if not memories:
        base_qs = list(preset["sample_questions"])
        return [
            base_qs[0] if len(base_qs) > 0 else f"What active policies apply at {clean_org}?",
            base_qs[1] if len(base_qs) > 1 else f"What recent decisions or lessons are recorded for {clean_org}?",
            guardrail_q,
        ]

    ids = {m.get("id") for m in memories}
    if {"mem-03", "mem-04", "mem-05"}.issubset(ids):
        return [
            "How do real-time merchant alerts work today, and what older methods were replaced?",
            "What is our Friday deployment rule, and are there any team conflicts?",
            guardrail_q,
        ]

    projects = sorted({m.get("project") for m in memories if m.get("project")})
    conflicting = [m for m in memories if m.get("lifecycle_status") == "CONFLICTING"]
    active_mems = [m for m in memories if m.get("lifecycle_status") == "ACTIVE"] or memories
    first_title = active_mems[0].get("title") or "our latest document"

    if "mem-03" in ids:
        q1 = "How do real-time merchant alerts work today, and what older methods were replaced?"
    elif "mem-04" in ids:
        q1 = (
            "What is our Friday deployment rule, and are there any team conflicts?"
            if "mem-05" in ids
            else "What is NovaPay's Friday deployment policy and manual approval requirement?"
        )
    else:
        q1 = f"Summarize the key rules and decisions in {first_title}."

    if conflicting:
        q2 = f"Why does {conflicting[0].get('title')} conflict with existing policy, and what should we do?"
    elif len(active_mems) > 1:
        second_title = active_mems[1].get("title") or "our related policies"
        q2 = f"What key policies, SLOs, or lessons are defined in {second_title}?"
    else:
        q2 = f"What active policies and lessons apply across {', '.join(projects[:2]) or 'our teams'}?"

    return [q1, q2, guardrail_q]


def _resolve_workspace_config(
    workspace_config: dict[str, Any] | None = None,
    store: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge partial workspace settings with defaults and active store metadata."""
    cfg = dict(DEFAULT_WORKSPACE_CONFIG)
    if store:
        if store.get("organization"):
            cfg["org_name"] = str(store["organization"])
        if store.get("industry"):
            cfg["industry"] = str(store["industry"])
    if workspace_config:
        if workspace_config.get("industry"):
            cfg["industry"] = str(workspace_config["industry"]).strip()
        if workspace_config.get("org_name"):
            cfg["org_name"] = str(workspace_config["org_name"]).strip()
        if workspace_config.get("categories"):
            cfg["categories"] = [str(c) for c in workspace_config["categories"] if c]
        if workspace_config.get("custom_topics"):
            cfg["custom_topics"] = [str(t).strip() for t in workspace_config["custom_topics"] if str(t).strip()]
        if workspace_config.get("tone") in ANSWER_TONES:
            cfg["tone"] = str(workspace_config["tone"])
    return cfg


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _get_api_key() -> str:
    load_dotenv(BASE_DIR / ".env", override=False)
    return (os.getenv("ADAPTION_API_KEY") or "").strip()


def is_api_configured() -> bool:
    key = _get_api_key()
    return bool(key) and "replace_me" not in key


def _get_client() -> Adaption:
    api_key = _get_api_key()
    if not api_key or "replace_me" in api_key:
        raise RuntimeError(
            "ADAPTION_API_KEY is not configured. Set a valid key in .env or environment."
        )
    return Adaption(api_key=api_key, timeout=60.0, max_retries=2)


def _call_llm(
    model: str,
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float = 0.1,
    max_completion_tokens: int = 4096,
    reasoning_effort: str = "low",
    json_mode: bool = False,
) -> str:
    """Call Adaption chat completions and return assistant text."""
    client = _get_client()
    kwargs: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_completion_tokens": max_completion_tokens,
        "reasoning_effort": reasoning_effort,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    response = client.chat.completions.create(**kwargs)
    content = (response.choices[0].message.content or "").strip()
    if not content:
        kwargs["reasoning_effort"] = "none"
        kwargs["max_completion_tokens"] = max(max_completion_tokens, 6144)
        retry_resp = client.chat.completions.create(**kwargs)
        content = (retry_resp.choices[0].message.content or "").strip()
    return content


def _call_json_llm(
    model: str,
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float = 0.0,
    max_completion_tokens: int = 4096,
    reasoning_effort: str = "low",
) -> dict[str, Any]:
    """Call Adaption in JSON object mode with a single larger-token fallback retry."""
    raw = _call_llm(
        model,
        system_prompt,
        user_prompt,
        temperature=temperature,
        max_completion_tokens=max_completion_tokens,
        reasoning_effort=reasoning_effort,
        json_mode=True,
    )
    try:
        return _parse_json_response(raw)
    except json.JSONDecodeError:
        retry_raw = _call_llm(
            model,
            system_prompt,
            user_prompt,
            temperature=temperature,
            max_completion_tokens=6144,
            reasoning_effort="low",
            json_mode=True,
        )
        return _parse_json_response(retry_raw)


def _parse_json_response(raw_text: str) -> dict[str, Any]:
    """Extract and parse JSON from an LLM response, stripping markdown fences if present."""
    cleaned = (raw_text or "").strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
        return {"items": parsed}
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            parsed = json.loads(cleaned[start : end + 1])
            if isinstance(parsed, dict):
                return parsed
        raise


def _ensure_stores_exist() -> None:
    """Ensure seed_memory_store.json and memory_store.json exist on disk."""
    if not SEED_STORE_PATH.exists():
        import generate_demo_data

        generate_demo_data.generate_all()
    elif not MEMORY_STORE_PATH.exists():
        MEMORY_STORE_PATH.write_text(
            SEED_STORE_PATH.read_text(encoding="utf-8"),
            encoding="utf-8",
        )


def load_store() -> dict[str, Any]:
    """Load the current organizational memory store safely."""
    with _STORE_LOCK:
        _ensure_stores_exist()
        data = json.loads(MEMORY_STORE_PATH.read_text(encoding="utf-8"))
        if "memories" not in data or not isinstance(data["memories"], list):
            data = {"version": "1.0", "organization": "NovaPay", "memories": []}
        return data


def save_store(store: dict[str, Any]) -> None:
    """Persist the organizational memory store safely."""
    with _STORE_LOCK:
        MEMORY_STORE_PATH.write_text(
            json.dumps(store, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


def reset_memory_store() -> dict[str, Any]:
    """Restore memory_store.json from clean seed_memory_store.json backup."""
    with _STORE_LOCK:
        if not SEED_STORE_PATH.exists():
            import generate_demo_data

            generate_demo_data.generate_all()
        seed_text = SEED_STORE_PATH.read_text(encoding="utf-8")
        MEMORY_STORE_PATH.write_text(seed_text, encoding="utf-8")
        return json.loads(seed_text)


def _filter_memories_by_role(memories: list[dict[str, Any]], role: str | None) -> list[dict[str, Any]]:
    if not role or role.strip().lower() in {"all", "all roles", ""}:
        return list(memories)
    target = role.strip().lower()
    filtered = []
    for mem in memories:
        roles = [r.lower() for r in (mem.get("role_visibility") or [])]
        if not roles or target in roles or "all" in roles:
            filtered.append(mem)
    return filtered


def get_memories(role: str | None = None) -> dict[str, Any]:
    """Return memories (optionally filtered by role) and aggregate counts."""
    store = load_store()
    all_memories = store.get("memories", [])
    filtered = _filter_memories_by_role(all_memories, role)

    sorted_memories = sorted(
        filtered,
        key=lambda m: (m.get("date") or "", m.get("ingested_at") or ""),
        reverse=True,
    )

    counts = {
        "total": len(sorted_memories),
        "all_total": len(all_memories),
        "active": sum(1 for m in sorted_memories if m.get("lifecycle_status") == "ACTIVE"),
        "superseded": sum(1 for m in sorted_memories if m.get("lifecycle_status") == "SUPERSEDED"),
        "conflicting": sum(1 for m in sorted_memories if m.get("lifecycle_status") == "CONFLICTING"),
    }
    projects = sorted({m.get("project", "General") for m in all_memories if m.get("project")})
    eval_data = load_eval_results()

    return {
        "organization": store.get("organization", "NovaPay"),
        "role_filter": role or "All Roles",
        "available_roles": AVAILABLE_ROLES,
        "counts": counts,
        "projects": projects,
        "memories": sorted_memories,
        "last_evaluation": eval_data,
    }


def get_health() -> dict[str, Any]:
    """Return system health, model configuration, and store metrics."""
    store = load_store()
    memories = store.get("memories", [])
    active_conflicts = sum(
        1 for m in memories if m.get("lifecycle_status") == "CONFLICTING"
    )
    return {
        "status": "ok" if is_api_configured() else "degraded",
        "api_configured": is_api_configured(),
        "models": {
            "fast": FAST_MODEL,
            "reasoning": REASONING_MODEL,
        },
        "memory_count": len(memories),
        "active_conflicts": active_conflicts,
        "superseded_count": sum(
            1 for m in memories if m.get("lifecycle_status") == "SUPERSEDED"
        ),
        "timestamp": _utc_now_iso(),
    }


# ---------------------------------------------------------------------------
# Workflow 1: PyMuPDF / Text Extraction + JSON Entity Extraction
# ---------------------------------------------------------------------------

def extract_raw_text(
    *,
    file_bytes: bytes | None = None,
    filename: str | None = None,
    raw_text: str | None = None,
) -> str:
    """Extract clean plain text from PDF (PyMuPDF), CSV, Markdown/TXT upload, or pasted text."""
    if raw_text and raw_text.strip():
        return raw_text.strip()

    if file_bytes is None:
        raise ValueError("Either file upload or pasted text must be provided.")

    fname = (filename or "").lower()
    if fname.endswith(".pdf") or file_bytes[:4] == b"%PDF":
        pages: list[str] = []
        with pymupdf.open(stream=file_bytes, filetype="pdf") as pdf_doc:
            for idx, page in enumerate(pdf_doc, start=1):
                page_text = page.get_text("text").strip()
                if page_text:
                    pages.append(f"--- Page {idx} ---\n{page_text}")
        extracted = "\n\n".join(pages).strip()
        if not extracted:
            raise ValueError("PDF contains no extractable text.")
        return extracted

    decoded_text: str | None = None
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            candidate = file_bytes.decode(encoding).strip()
            if candidate:
                decoded_text = candidate
                break
        except UnicodeDecodeError:
            continue

    if not decoded_text:
        raise ValueError("Unable to decode uploaded document as text.")

    if fname.endswith(".csv"):
        reader = csv.reader(io.StringIO(decoded_text))
        rows = [row for row in reader if any(cell.strip() for cell in row)]
        if not rows:
            raise ValueError("CSV file contains no readable rows.")
        headers = [h.strip() or f"col_{i+1}" for i, h in enumerate(rows[0])]
        lines = [f"# CSV Import: {filename or 'data.csv'}", f"Columns: {', '.join(headers)}", ""]
        data_rows = rows[1:] if len(rows) > 1 else rows
        for idx, row in enumerate(data_rows, start=1):
            if len(rows) > 1:
                pairs = [
                    f"{headers[i] if i < len(headers) else f'col_{i+1}'}={val.strip()}"
                    for i, val in enumerate(row)
                    if val.strip()
                ]
            else:
                pairs = [val.strip() for val in row if val.strip()]
            if pairs:
                lines.append(f"- Row {idx}: " + " | ".join(pairs))
        return "\n".join(lines).strip()

    return decoded_text


extract_text = extract_raw_text


def extract_structured_entities(
    text: str,
    *,
    filename: str | None = None,
    project_hint: str | None = None,
    author_hint: str | None = None,
    role_hint: str | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Use deepseek-v4-flash to extract structured organizational memory JSON."""
    cfg = _resolve_workspace_config(workspace_config)
    categories_list = list(cfg["categories"] or ALL_KNOWLEDGE_CATEGORIES) + list(cfg.get("custom_topics") or [])
    categories_str = ", ".join(categories_list)

    system_prompt = (
        f"You are Project Echo's organizational knowledge extractor for {cfg['org_name']} "
        f"(Industry: {cfg['industry']}). "
        "Extract accurate, strictly grounded metadata and structured entities from the document. "
        "Never invent facts not present in the source text. Return ONLY a single valid JSON object."
    )

    user_prompt = f"""Extract structured organizational memory JSON from the document below.

Workspace Context:
- Organization: {cfg['org_name']}
- Industry: {cfg['industry']}
- Priority Knowledge Categories to Extract: {categories_str}

Hints (use if document omits them):
- filename: {filename or 'pasted-note.md'}
- project_hint: {project_hint or 'infer project or department from document'}
- author_hint: {author_hint or 'infer from document or Unknown'}
- role_hint: {role_hint or 'Engineering'}
- default_date: {_today_iso()}

Required JSON schema:
{{
  "title": "concise descriptive document title",
  "date": "YYYY-MM-DD",
  "project": "project, team, or department name",
  "author": "author name",
  "doc_type": "one of ADR | RFC | Policy | Postmortem | Runbook | Spec | SOP | Audit | Incident Note",
  "role_visibility": ["subset of Engineering, Architecture, DevOps, Security, Product, Leadership, Clinical, Operations, Compliance, Legal, Finance, Research"],
  "summary": "2-3 sentence factual summary grounded in the text",
  "key_decisions": ["list of concrete decisions, policies, approvals, or protocols"],
  "lessons_learned": ["list of root causes, fixes, safety alerts, or operational lessons"],
  "category_highlights": {{
    "<selected category name>": ["relevant extracted items from text"]
  }},
  "entities": {{
    "projects": ["..."],
    "systems": ["..."],
    "technologies": ["..."],
    "policies": ["..."],
    "people": ["..."]
  }},
  "tags": ["lowercase-keyword-tags"]
}}

DOCUMENT TEXT:
\"\"\"
{text[:14000]}
\"\"\"
"""

    parsed = _call_json_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )

    valid_roles = set(AVAILABLE_ROLES) - {"All Roles"}
    extracted_roles = [
        r for r in (parsed.get("role_visibility") or []) if r in valid_roles
    ]
    if not extracted_roles:
        extracted_roles = (
            [role_hint]
            if role_hint in valid_roles
            else ["Engineering", "Operations", "Leadership"]
        )

    entities = parsed.get("entities") or {}
    raw_highlights = parsed.get("category_highlights") or {}
    category_highlights: dict[str, list[str]] = {}
    if isinstance(raw_highlights, dict):
        for cat, vals in raw_highlights.items():
            if isinstance(vals, list) and vals:
                category_highlights[str(cat)] = [str(v) for v in vals if v]

    return {
        "title": str(parsed.get("title") or filename or "Untitled Organizational Memory").strip(),
        "date": str(parsed.get("date") or _today_iso()).strip()[:10],
        "project": str(parsed.get("project") or project_hint or f"{cfg['org_name']} Core").strip(),
        "author": str(parsed.get("author") or author_hint or "Unknown").strip(),
        "doc_type": str(parsed.get("doc_type") or "Incident Note").strip(),
        "role_visibility": extracted_roles,
        "summary": str(parsed.get("summary") or "").strip(),
        "key_decisions": [str(x) for x in (parsed.get("key_decisions") or []) if x],
        "lessons_learned": [str(x) for x in (parsed.get("lessons_learned") or []) if x],
        "category_highlights": category_highlights,
        "entities": {
            "projects": [str(x) for x in (entities.get("projects") or []) if x],
            "systems": [str(x) for x in (entities.get("systems") or []) if x],
            "technologies": [str(x) for x in (entities.get("technologies") or []) if x],
            "policies": [str(x) for x in (entities.get("policies") or []) if x],
            "people": [str(x) for x in (entities.get("people") or []) if x],
        },
        "tags": sorted({str(t).lower().strip() for t in (parsed.get("tags") or []) if t}),
    }


# ---------------------------------------------------------------------------
# Workflow 2: Conflict / Supersedes Detection (qwen3.5-397b)
# ---------------------------------------------------------------------------

def detect_conflict_or_supersedes(
    candidate: dict[str, Any],
    existing_memories: list[dict[str, Any]],
    *,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Use qwen3.5-397b to classify relationship against existing memories."""
    cfg = _resolve_workspace_config(workspace_config)
    if not existing_memories:
        return {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "target_date": None,
            "explanation": "First memory in store; no prior records to conflict with or supersede.",
            "severity": "none",
            "recommended_action": "Store as new active organizational memory.",
        }

    catalog = []
    for mem in existing_memories:
        catalog.append(
            {
                "id": mem.get("id"),
                "title": mem.get("title"),
                "date": mem.get("date"),
                "project": mem.get("project"),
                "doc_type": mem.get("doc_type"),
                "lifecycle_status": mem.get("lifecycle_status"),
                "summary": mem.get("summary"),
                "key_decisions": mem.get("key_decisions", []),
                "policies": (mem.get("entities") or {}).get("policies", []),
            }
        )

    system_prompt = (
        f"You are Project Echo's Governance & Conflict Detection Engine (qwen3.5-397b) for {cfg['org_name']} ({cfg['industry']}). "
        "Compare a newly incoming document against existing organizational memories and classify its relationship "
        "as exactly one of: NEW, EXTENDS, SUPERSEDES, or CONFLICT.\n"
        "Definitions:\n"
        "- CONFLICT: The new document directly violates, contradicts, or proposes a practice incompatible with an active mandatory policy, standard, SOP, or rule.\n"
        "- SUPERSEDES: The new document explicitly or cleanly replaces/deprecates an older decision, protocol, RFC, or policy for the same project/department.\n"
        "- EXTENDS: The new document adds new findings, incident notes, or complementary details to an existing project/topic without contradicting or replacing policy.\n"
        "- NEW: Introduces a distinct topic or incident not replacing or conflicting with existing records.\n"
        "Return ONLY valid JSON."
    )

    candidate_compact = {
        "title": candidate.get("title"),
        "date": candidate.get("date"),
        "project": candidate.get("project"),
        "doc_type": candidate.get("doc_type"),
        "summary": candidate.get("summary"),
        "key_decisions": candidate.get("key_decisions", []),
        "lessons_learned": candidate.get("lessons_learned", []),
        "raw_excerpt": (candidate.get("raw_text") or "")[:3000],
    }

    user_prompt = f"""Analyze this incoming document against existing {cfg['org_name']} memories.

INCOMING DOCUMENT:
{json.dumps(candidate_compact, indent=2)}

EXISTING MEMORIES:
{json.dumps(catalog, indent=2)}

Return ONLY valid JSON with this exact schema:
{{
  "status": "NEW | EXTENDS | SUPERSEDES | CONFLICT",
  "target_id": "id of the primary existing memory affected, or null if NEW",
  "target_title": "title of that target memory, or null",
  "target_date": "date of that target memory, or null",
  "explanation": "clear, specific explanation quoting the policy/decision comparison",
  "severity": "none | low | medium | high",
  "recommended_action": "concrete next step for engineers/leadership"
}}
"""

    parsed = _call_json_llm(
        REASONING_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )

    status = str(parsed.get("status") or "NEW").upper().strip()
    if status not in {"NEW", "EXTENDS", "SUPERSEDES", "CONFLICT"}:
        status = "NEW"

    target_id = parsed.get("target_id")
    target_mem = next((m for m in existing_memories if m.get("id") == target_id), None)
    if target_id and not target_mem:
        target_id = None

    severity = str(parsed.get("severity") or ("high" if status == "CONFLICT" else "medium" if status == "SUPERSEDES" else "none")).lower()
    if severity not in {"none", "low", "medium", "high"}:
        severity = "medium"

    return {
        "status": status,
        "target_id": target_id,
        "target_title": target_mem.get("title") if target_mem else parsed.get("target_title"),
        "target_date": target_mem.get("date") if target_mem else parsed.get("target_date"),
        "explanation": str(parsed.get("explanation") or "").strip(),
        "severity": severity,
        "recommended_action": str(parsed.get("recommended_action") or "").strip(),
    }


# ---------------------------------------------------------------------------
# Workflow 4: Proactive Forgotten Knowledge Radar (deepseek-v4-flash)
# ---------------------------------------------------------------------------

def discover_forgotten_knowledge(
    *,
    context: str | None = None,
    project: str | None = None,
    role: str | None = None,
    memory_id: str | None = None,
    memories: list[dict[str, Any]] | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Use deepseek-v4-flash to surface high-value cross-project historical knowledge matches."""
    store = load_store() if memories is None else None
    if memories is None:
        memories = store.get("memories", [])
    cfg = _resolve_workspace_config(workspace_config, store)

    scoped_memories = _filter_memories_by_role(memories, role)
    source_mem = None
    if memory_id:
        source_mem = next((m for m in memories if m.get("id") == memory_id), None)

    effective_context = (context or "").strip()
    effective_project = (project or "").strip()
    if source_mem and not effective_context:
        effective_context = (
            f"Title: {source_mem.get('title')}\n"
            f"Project: {source_mem.get('project')}\n"
            f"Summary: {source_mem.get('summary')}\n"
            f"Text:\n{(source_mem.get('raw_text') or '')[:3000]}"
        )
        effective_project = effective_project or (source_mem.get("project") or "")

    candidates = [
        m for m in scoped_memories
        if not (source_mem and m.get("id") == source_mem.get("id"))
    ]

    candidate_briefs = [
        {
            "id": m.get("id"),
            "title": m.get("title"),
            "date": m.get("date"),
            "project": m.get("project"),
            "doc_type": m.get("doc_type"),
            "lifecycle_status": m.get("lifecycle_status"),
            "summary": m.get("summary"),
            "key_decisions": m.get("key_decisions", []),
            "lessons_learned": m.get("lessons_learned", []),
            "technologies": (m.get("entities") or {}).get("technologies", []),
            "tags": m.get("tags", []),
        }
        for m in candidates
    ]

    system_prompt = (
        f"You are Project Echo's Proactive Forgotten Knowledge Radar for {cfg['org_name']} ({cfg['industry']}). "
        "Your mission is to prevent teams from repeating past mistakes or reinventing solutions already solved "
        "in another project or department. Identify the strongest cross-project or historical memory matches. "
        "Strictly ground every match in the provided candidate memories. Return ONLY valid JSON."
    )

    if effective_context:
        focus_block = (
            f"TARGET CONTEXT / ACTIVE WORK:\nProject/Dept: {effective_project or 'Unspecified'}\n"
            f"{effective_context[:4000]}"
        )
        instruction = (
            "Find up to 3 most relevant historical/cross-department memories (preferring DIFFERENT projects/teams from "
            "the target context when applicable) that offer proven fixes, warnings, or constraints. "
            "If nothing is meaningfully relevant, return an empty matches list."
        )
    else:
        focus_block = f"MODE: Organization-Wide Proactive Radar Scan across all {cfg['org_name']} teams and projects."
        instruction = (
            "Scan the memory catalog for the top 3-4 highest-value cross-project Forgotten Knowledge connections "
            "(for instance: past incident root causes & fixes applicable to active rollouts, conflicting policies, "
            "or proven SOPs/patterns reusable across sibling teams)."
        )

    user_prompt = f"""{focus_block}

{instruction}

MEMORY CATALOG:
{json.dumps(candidate_briefs, indent=2)}

Return ONLY valid JSON:
{{
  "scan_summary": "1-2 sentence overview of what the radar discovered",
  "matches": [
    {{
      "source_project": "project experiencing the current context or affected project",
      "target_memory_id": "exact id from MEMORY CATALOG",
      "target_title": "exact title from MEMORY CATALOG",
      "target_date": "exact date from MEMORY CATALOG",
      "target_project": "exact project from MEMORY CATALOG",
      "similarity_score": 0.94,
      "headline": "short actionable alert headline",
      "why_it_matters": "concrete explanation linking current problem/risk to the historical fix or lesson",
      "recommended_action": "specific technical/operational step backed by the target memory",
      "citation": "[Exact Target Title | Exact Target Date]"
    }}
  ]
}}
"""

    parsed = _call_json_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.1,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )

    by_id = {m.get("id"): m for m in candidates}
    verified_matches: list[dict[str, Any]] = []
    for item in parsed.get("matches") or []:
        tid = item.get("target_memory_id")
        target = by_id.get(tid)
        if not target:
            continue
        score = item.get("similarity_score", 0.85)
        try:
            score = max(0.0, min(1.0, float(score)))
        except (TypeError, ValueError):
            score = 0.85
        verified_matches.append(
            {
                "source_project": item.get("source_project") or effective_project or "NovaPay Cross-Project",
                "target_memory_id": target["id"],
                "target_title": target["title"],
                "target_date": target["date"],
                "target_project": target["project"],
                "doc_type": target.get("doc_type", ""),
                "lifecycle_status": target.get("lifecycle_status", "ACTIVE"),
                "similarity_score": round(score, 2),
                "headline": str(item.get("headline") or target["title"]).strip(),
                "why_it_matters": str(item.get("why_it_matters") or "").strip(),
                "recommended_action": str(item.get("recommended_action") or "").strip(),
                "citation": f"[{target['title']} | {target['date']}]",
            }
        )

    return {
        "scan_summary": str(parsed.get("scan_summary") or "").strip(),
        "matches": verified_matches,
        "scanned_count": len(candidates),
    }


# ---------------------------------------------------------------------------
# Full Ingestion Pipeline (Workflow 1 + Workflow 2 + Auto Workflow 4)
# ---------------------------------------------------------------------------

def ingest_document(
    *,
    file_bytes: bytes | None = None,
    filename: str | None = None,
    raw_text: str | None = None,
    project: str | None = None,
    author: str | None = None,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
    enable_conflict_check: bool = True,
    enable_radar: bool = True,
) -> dict[str, Any]:
    """Ingest a document end-to-end: extract text & entities, optionally check conflicts & radar, save."""
    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)

    text = extract_raw_text(
        file_bytes=file_bytes,
        filename=filename,
        raw_text=raw_text,
    )
    extracted = extract_structured_entities(
        text,
        filename=filename,
        project_hint=project,
        author_hint=author,
        role_hint=role,
        workspace_config=cfg,
    )

    existing_memories = store.get("memories", [])

    candidate = {
        **extracted,
        "raw_text": text,
    }
    if enable_conflict_check:
        relationship = detect_conflict_or_supersedes(
            candidate,
            existing_memories,
            workspace_config=cfg,
        )
    else:
        relationship = {
            "status": "NEW",
            "target_id": None,
            "target_title": None,
            "target_date": None,
            "explanation": "Conflict checking is currently turned off in Workspace Settings.",
            "severity": "none",
            "recommended_action": "Saved directly to your company library.",
        }

    new_id = f"mem-{uuid.uuid4().hex[:8]}"
    status = relationship["status"]
    target_id = relationship.get("target_id")

    lifecycle_status = "ACTIVE"
    conflicts_with: list[dict[str, Any]] = []

    if enable_conflict_check and status == "SUPERSEDES" and target_id:
        for mem in existing_memories:
            if mem.get("id") == target_id:
                mem["lifecycle_status"] = "SUPERSEDED"
                mem["superseded_by"] = new_id
    elif enable_conflict_check and status == "CONFLICT" and target_id:
        lifecycle_status = "CONFLICTING"
        target_mem = next((m for m in existing_memories if m.get("id") == target_id), None)
        if target_mem:
            conflicts_with.append(
                {
                    "memory_id": target_mem["id"],
                    "title": target_mem["title"],
                    "reason": relationship.get("explanation", ""),
                    "severity": relationship.get("severity", "high"),
                }
            )
            existing_conflicts = target_mem.setdefault("conflicts_with", [])
            existing_conflicts.append(
                {
                    "memory_id": new_id,
                    "title": extracted["title"],
                    "reason": relationship.get("explanation", ""),
                    "severity": relationship.get("severity", "high"),
                }
            )

    new_memory = {
        "id": new_id,
        "doc_id": filename or f"{new_id}.md",
        "title": extracted["title"],
        "date": extracted["date"],
        "project": extracted["project"],
        "author": extracted["author"],
        "doc_type": extracted["doc_type"],
        "role_visibility": extracted["role_visibility"],
        "summary": extracted["summary"],
        "key_decisions": extracted["key_decisions"],
        "lessons_learned": extracted["lessons_learned"],
        "category_highlights": extracted.get("category_highlights", {}),
        "entities": extracted["entities"],
        "tags": extracted["tags"],
        "raw_text": text,
        "lifecycle_status": lifecycle_status,
        "superseded_by": None,
        "conflicts_with": conflicts_with,
        "relationship": relationship,
        "ingested_at": _utc_now_iso(),
    }

    if enable_radar and existing_memories:
        radar_result = discover_forgotten_knowledge(
            context=f"Title: {extracted['title']}\nProject: {extracted['project']}\nSummary: {extracted['summary']}\n{text[:3500]}",
            project=extracted["project"],
            memories=existing_memories,
            workspace_config=cfg,
        )
    else:
        radar_result = {"scan_summary": "", "matches": [], "scanned_count": 0}

    existing_memories.append(new_memory)
    store["memories"] = existing_memories
    store["organization"] = cfg["org_name"]
    store["industry"] = cfg["industry"]
    save_store(store)

    return {
        "memory": new_memory,
        "extracted": extracted,
        "conflict_alert": relationship,
        "forgotten_knowledge": radar_result,
        "memory_count": len(existing_memories),
    }


# ---------------------------------------------------------------------------
# Workflow 3: Strictly Grounded RAG Q&A & Hybrid Concept Search
# ---------------------------------------------------------------------------

_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "what", "when", "where", "who", "whom", "which", "why", "how",
    "do", "does", "did", "can", "could", "should", "would", "will", "about",
    "this", "that", "these", "those", "there", "their", "our", "your", "any",
    "all", "if", "it", "its", "as", "not", "no", "into", "tell", "me", "find",
    "show", "give", "get", "related", "something", "document", "documents",
}


def _normalize_token(tok: str) -> str:
    """Lightweight suffix normalization so stems like deploy/deployments match."""
    t = tok.lower().strip()
    if len(t) <= 4:
        return t
    if t.endswith("ies") and len(t) > 5:
        return t[:-3] + "y"
    for suffix in ("ation", "ment", "ness", "able", "ible", "ing", "ers", "ies", "ed", "es", "er", "ly", "s"):
        if t.endswith(suffix) and len(t) - len(suffix) >= 3:
            return t[: -len(suffix)]
    return t


def _tokenize_meaningful(text: str) -> tuple[set[str], set[str]]:
    raw_tokens = {
        t for t in re.findall(r"[a-z0-9]{2,}", (text or "").lower())
        if t not in _STOPWORDS
    }
    stems = {_normalize_token(t) for t in raw_tokens}
    return raw_tokens, stems


def _score_memory_relevance(question: str, mem: dict[str, Any]) -> float:
    """Weighted multi-field + stem relevance score for candidate ranking."""
    q_raw, q_stems = _tokenize_meaningful(question)
    if not q_raw:
        return 0.0

    q_lower = (question or "").strip().lower()

    title_str = mem.get("title") or ""
    project_str = f"{mem.get('project') or ''} {mem.get('author') or ''} {mem.get('doc_type') or ''}"
    summary_str = mem.get("summary") or ""
    decisions_str = " ".join(mem.get("key_decisions") or []) + " " + " ".join(mem.get("lessons_learned") or [])
    highlights_str = " ".join(
        " ".join(v) for v in (mem.get("category_highlights") or {}).values() if isinstance(v, list)
    )
    entities = mem.get("entities") or {}
    entity_str = " ".join(
        " ".join(entities.get(k) or [])
        for k in ("projects", "systems", "technologies", "policies", "people")
    )
    tags_str = " ".join(mem.get("tags") or [])
    raw_str = mem.get("raw_text") or ""

    def _field_hits(field_text: str) -> float:
        f_raw, f_stems = _tokenize_meaningful(field_text)
        exact = len(q_raw & f_raw)
        stem_only = len((q_stems & f_stems)) - exact
        return float(exact) + 0.75 * max(0, stem_only)

    score = (
        3.5 * _field_hits(title_str)
        + 2.5 * _field_hits(f"{tags_str} {entity_str}")
        + 1.8 * _field_hits(f"{project_str} {summary_str}")
        + 1.5 * _field_hits(f"{decisions_str} {highlights_str}")
        + 1.0 * _field_hits(raw_str)
    )

    if len(q_lower) >= 4:
        full_blob = f"{title_str} {summary_str} {decisions_str} {raw_str}".lower()
        if q_lower in full_blob:
            score += 6.0

    return round(score, 2)


def search_memories(
    query: str = "",
    *,
    role: str | None = None,
    project: str | None = None,
    status: str | None = None,
    doc_type: str | None = None,
    smart_expand: bool = True,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Search organizational memory by both weighted keywords and AI-powered related concepts."""
    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)

    filtered: list[dict[str, Any]] = []
    for m in scoped:
        if project and project not in {"All", "All Teams", "All Projects"}:
            if (m.get("project") or "").strip().lower() != project.strip().lower():
                continue
        if status and status != "ALL":
            if (m.get("lifecycle_status") or "").upper() != status.upper():
                continue
        if doc_type and doc_type not in {"All", "All Types"}:
            if (m.get("doc_type") or "").strip().lower() != doc_type.strip().lower():
                continue
        filtered.append(m)

    clean_q = (query or "").strip()
    if not clean_q:
        ordered = sorted(filtered, key=lambda x: (x.get("date") or "", x.get("ingested_at") or ""), reverse=True)
        return {
            "query": "",
            "mode": "browse",
            "results": [
                {
                    "memory": m,
                    "score": 1.0,
                    "match_type": "Library Browse",
                    "match_reason": "Showing all documents matching your active filters.",
                }
                for m in ordered
            ],
            "total_searched": len(filtered),
        }

    local_scores = {m["id"]: _score_memory_relevance(clean_q, m) for m in filtered}
    ai_matches: dict[str, dict[str, Any]] = {}

    if smart_expand and filtered and is_api_configured():
        try:
            catalog = [
                {
                    "id": m.get("id"),
                    "title": m.get("title"),
                    "date": m.get("date"),
                    "project": m.get("project"),
                    "doc_type": m.get("doc_type"),
                    "summary": m.get("summary"),
                    "key_decisions": m.get("key_decisions", []),
                    "lessons_learned": m.get("lessons_learned", []),
                    "tags": m.get("tags", []),
                }
                for m in filtered
            ]
            system_prompt = (
                f"You are an intelligent semantic document search engine for {cfg['org_name']} ({cfg['industry']}). "
                "Given a user search query, find ALL documents that match either directly OR conceptually "
                "(synonyms, root causes, related incidents, policies, or topics discussed inside the document). "
                "Return ONLY valid JSON."
            )
            user_prompt = f"""User Search Query: "{clean_q}"

DOCUMENT CATALOG:
{json.dumps(catalog, indent=2)}

Return ONLY valid JSON:
{{
  "matches": [
    {{
      "id": "exact document id from catalog",
      "relevance": 0.92,
      "match_reason": "1 concise sentence explaining why this document is relevant to the search query"
    }}
  ]
}}
"""
            parsed = _call_json_llm(
                FAST_MODEL,
                system_prompt,
                user_prompt,
                temperature=0.0,
                max_completion_tokens=2048,
                reasoning_effort="none",
            )
            for item in parsed.get("matches") or []:
                mid = str(item.get("id") or "")
                if mid:
                    try:
                        rel = max(0.0, min(1.0, float(item.get("relevance", 0.7))))
                    except (TypeError, ValueError):
                        rel = 0.7
                    if rel >= 0.35:
                        ai_matches[mid] = {
                            "relevance": rel,
                            "match_reason": str(item.get("match_reason") or "").strip(),
                        }
        except Exception:
            ai_matches = {}

    results: list[dict[str, Any]] = []
    for m in filtered:
        mid = m["id"]
        l_score = local_scores.get(mid, 0.0)
        ai_info = ai_matches.get(mid)

        if l_score <= 0 and not ai_info:
            continue

        ai_score = (ai_info["relevance"] * 20.0) if ai_info else 0.0
        combined = round(l_score + ai_score, 2)
        if l_score > 0 and ai_info:
            m_type = "Keyword + Related Concept"
            reason = ai_info["match_reason"] or "Matches your search keywords and related topics."
        elif ai_info:
            m_type = "Related Concept Match"
            reason = ai_info["match_reason"] or "Conceptually related to your search query."
        else:
            m_type = "Keyword Match"
            reason = "Contains matching keywords in title, summary, or document content."

        results.append(
            {
                "memory": m,
                "score": combined,
                "match_type": m_type,
                "match_reason": reason,
            }
        )

    results.sort(key=lambda r: (r["score"], r["memory"].get("date") or ""), reverse=True)
    return {
        "query": clean_q,
        "mode": "smart" if smart_expand else "keyword",
        "results": results,
        "total_searched": len(filtered),
    }


def ask_echo(
    question: str,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
    history: list[dict[str, str]] | None = None,
    memories: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Answer strictly from verified organizational memory with [Doc Title | Date] citations."""
    clean_question = (question or "").strip()
    if not clean_question:
        return {
            "question": clean_question,
            "answer": REFUSAL_MESSAGE,
            "grounded": False,
            "refused": True,
            "sources": [],
            "role_filter": role or "All Roles",
        }

    store = load_store() if memories is None else {"organization": "NovaPay", "industry": "Software & Fintech", "memories": memories}
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)
    if not scoped:
        return {
            "question": clean_question,
            "answer": REFUSAL_MESSAGE,
            "grounded": False,
            "refused": True,
            "sources": [],
            "role_filter": role or "All Roles",
        }

    # Include previous turn context in retrieval query so follow-up questions retrieve relevant docs
    retrieval_query = clean_question
    if history:
        recent_ctx = " ".join(
            f"{h.get('question', '')}" for h in history[-2:] if h.get("question")
        ).strip()
        if recent_ctx and len(clean_question.split()) <= 12:
            retrieval_query = f"{clean_question} {recent_ctx}"

    scored = sorted(
        ((_score_memory_relevance(retrieval_query, m), m) for m in scoped),
        key=lambda pair: pair[0],
        reverse=True,
    )
    positive_memories = [m for sc, m in scored if sc > 0]
    if len(positive_memories) >= 3:
        top_memories = positive_memories[:10]
    else:
        seen_pos = {m["id"] for m in positive_memories}
        fallback_ranked = sorted(
            [m for _, m in scored if m["id"] not in seen_pos],
            key=lambda m: (
                1 if m.get("lifecycle_status") in {"CONFLICTING", "ACTIVE"} else 0,
                m.get("date") or "",
            ),
            reverse=True,
        )
        top_memories = (positive_memories + fallback_ranked)[:10]

    included_ids = {m["id"] for m in top_memories}
    for m in list(top_memories):
        sup_id = m.get("superseded_by")
        if sup_id and sup_id not in included_ids:
            found = next((x for x in scoped if x.get("id") == sup_id), None)
            if found:
                top_memories.append(found)
                included_ids.add(sup_id)
        for c in m.get("conflicts_with") or []:
            cid = c.get("memory_id")
            if cid and cid not in included_ids:
                found = next((x for x in scoped if x.get("id") == cid), None)
                if found:
                    top_memories.append(found)
                    included_ids.add(cid)

    context_blocks = []
    for m in top_memories:
        context_blocks.append(
            f"=== MEMORY {m['id']} ===\n"
            f"Title: {m['title']}\n"
            f"Date: {m['date']}\n"
            f"Project: {m['project']}\n"
            f"Type: {m.get('doc_type')}\n"
            f"Lifecycle Status: {m.get('lifecycle_status')}"
            + (f" (Superseded by: {m.get('superseded_by')})" if m.get("superseded_by") else "")
            + "\n"
            f"Conflicts With: {json.dumps(m.get('conflicts_with') or [])}\n"
            f"Summary: {m.get('summary')}\n"
            f"Full Content:\n{(m.get('raw_text') or '')[:2200]}\n"
        )

    tone = cfg["tone"]
    tone_instruction = (
        "Tone: Executive Summary — present a crisp, decision-ready executive synthesis with concise bullets and clear risk callouts while keeping every claim strictly cited."
        if tone == "Executive Summary"
        else "Tone: Strict Audit — provide thorough, verbatim-grounded technical and policy precision with exact metrics, clauses, and citations."
    )

    system_prompt = (
        f"You are Project Echo, {cfg['org_name']}'s strictly grounded organizational memory assistant "
        f"(Industry: {cfg['industry']}).\n"
        f"{tone_instruction}\n"
        "CRITICAL RULES:\n"
        "1. Answer ONLY using facts explicitly stated in the provided VERIFIED ORGANIZATIONAL MEMORIES.\n"
        "2. Do NOT use outside knowledge, assumptions, or guesswork. Never fabricate dates, metrics, secrets, stock prices, or policies.\n"
        f"3. If the provided memories do NOT contain verified information to answer the user's question, reply with ONLY this exact sentence and nothing else:\n{REFUSAL_MESSAGE}\n"
        "4. Cite every factual claim inline using the exact format [Doc Title | Date] (matching the Title and Date fields verbatim).\n"
        "5. Whenever a memory has Lifecycle Status = SUPERSEDED, clearly state it was superseded and highlight the current ACTIVE memory.\n"
        "6. Whenever a memory has active Conflicts With entries or Lifecycle Status = CONFLICTING, explicitly warn the user about the conflict."
    )

    history_block = ""
    if history:
        turns = []
        for h in history[-3:]:
            q_h = (h.get("question") or "").strip()
            a_h = (h.get("answer") or "").strip()[:900]
            if q_h and a_h:
                turns.append(f"User: {q_h}\nAssistant: {a_h}")
        if turns:
            history_block = "RECENT CONVERSATION CONTEXT:\n" + "\n---\n".join(turns) + "\n\n"

    user_prompt = (
        f"Role Context: {role or 'All Roles'}\n"
        f"{history_block}"
        f"Current Question: {clean_question}\n\n"
        f"VERIFIED ORGANIZATIONAL MEMORIES:\n\n"
        + "\n".join(context_blocks)
    )

    answer = _call_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )

    normalized_answer = answer.strip()
    if REFUSAL_MESSAGE.lower() in normalized_answer.lower() and len(normalized_answer) < len(REFUSAL_MESSAGE) + 40:
        return {
            "question": clean_question,
            "answer": REFUSAL_MESSAGE,
            "grounded": False,
            "refused": True,
            "sources": [],
            "role_filter": role or "All Roles",
        }

    # Determine which memories were actually cited in the answer (or top relevant ones if cited implicitly)
    cited_sources: list[dict[str, Any]] = []
    for score, mem in scored:
        if mem["id"] not in included_ids:
            continue
        title = mem["title"]
        if title.lower() in normalized_answer.lower() or f"[{title}" in normalized_answer:
            cited_sources.append(
                {
                    "id": mem["id"],
                    "title": mem["title"],
                    "date": mem["date"],
                    "project": mem["project"],
                    "doc_type": mem.get("doc_type"),
                    "lifecycle_status": mem.get("lifecycle_status"),
                    "summary": mem.get("summary"),
                    "key_decisions": mem.get("key_decisions", []),
                    "excerpt": (mem.get("raw_text") or "")[:600],
                    "relevance_score": round(score, 2),
                }
            )

    if not cited_sources:
        for score, mem in scored[:3]:
            if score > 0:
                cited_sources.append(
                    {
                        "id": mem["id"],
                        "title": mem["title"],
                        "date": mem["date"],
                        "project": mem["project"],
                        "doc_type": mem.get("doc_type"),
                        "lifecycle_status": mem.get("lifecycle_status"),
                        "summary": mem.get("summary"),
                        "key_decisions": mem.get("key_decisions", []),
                        "excerpt": (mem.get("raw_text") or "")[:600],
                        "relevance_score": round(score, 2),
                    }
                )

    return {
        "question": clean_question,
        "answer": normalized_answer,
        "grounded": True,
        "refused": False,
        "sources": cited_sources,
        "role_filter": role or "All Roles",
    }


# ---------------------------------------------------------------------------
# Workflow 5: 10-Case Evaluation Suite (qwen3.5-397b)
# ---------------------------------------------------------------------------

def load_eval_results() -> dict[str, Any] | None:
    if EVAL_RESULTS_PATH.exists():
        try:
            return json.loads(EVAL_RESULTS_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
    return None


def _judge_with_qwen(
    case_name: str,
    prompt_or_input: str,
    actual_output: str,
    expected_criteria: str,
) -> dict[str, Any]:
    """Use qwen3.5-397b to score semantic quality, grounding, and citation fidelity."""
    system_prompt = (
        "You are a strict AI quality evaluator using qwen3.5-397b. "
        "Grade the system output against the expected criteria on a 0-100 scale. "
        "Return ONLY valid JSON: {\"passed\": true|false, \"score\": 0-100, \"rationale\": \"concise reason\"}."
    )
    user_prompt = (
        f"Test Case: {case_name}\n"
        f"Input: {prompt_or_input}\n"
        f"Expected Criteria: {expected_criteria}\n\n"
        f"Actual System Output:\n{actual_output[:3500]}"
    )
    parsed = _call_json_llm(
        REASONING_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=2048,
        reasoning_effort="low",
    )
    score = int(max(0, min(100, float(parsed.get("score", 0)))))
    passed = bool(parsed.get("passed", score >= 75))
    return {
        "passed": passed,
        "score": score,
        "rationale": str(parsed.get("rationale") or "").strip(),
    }


def run_evaluation() -> dict[str, Any]:
    """Execute 10 end-to-end evaluation cases against seed memories and save eval_results.json."""
    if not is_api_configured():
        raise RuntimeError(
            "ADAPTION_API_KEY is not configured. Set a valid key in .env, Streamlit Secrets, or Settings -> API Key."
        )

    seed_data = json.loads(SEED_STORE_PATH.read_text(encoding="utf-8")) if SEED_STORE_PATH.exists() else load_store()
    seed_memories = seed_data.get("memories", [])

    live_note_text = (
        LIVE_DEMO_PATH.read_text(encoding="utf-8")
        if LIVE_DEMO_PATH.exists()
        else (
            "Project Atlas Checkout v2 p99 latency spiked to 5200ms with PostgreSQL connection pool "
            "timeouts on checkout_db and cache miss storms on merchant_config."
        )
    )

    def _eval_case_1() -> dict[str, Any]:
        res = ask_echo(
            "What is Project Beacon's current real-time notification transport, and how did it evolve?",
            memories=seed_memories,
        )
        ans = res["answer"]
        judge = _judge_with_qwen(
            "Beacon Architecture Evolution & Supersedes",
            res["question"],
            ans,
            "Must state SSE (Server-Sent Events over HTTP/2 at /v3/events/stream) is current, trace REST polling -> WebSockets -> SSE evolution, and cite [Doc Title | Date].",
        )
        has_citation = "[" in ans and "|" in ans and "]" in ans
        passed = judge["passed"] and has_citation and "sse" in ans.lower()
        return {
            "id": "eval-01",
            "category": "Architecture Evolution & Citations",
            "name": "Beacon REST -> WebSockets -> SSE Evolution",
            "passed": passed,
            "score": judge["score"] if has_citation else min(judge["score"], 60),
            "details": judge["rationale"],
            "sample_output": ans[:350],
        }

    def _eval_case_2() -> dict[str, Any]:
        atlas_spec = next((m for m in seed_memories if m["id"] == "mem-05"), seed_memories[0])
        non_atlas = [m for m in seed_memories if m["id"] != "mem-05"]
        rel = detect_conflict_or_supersedes(atlas_spec, non_atlas)
        passed = rel["status"] == "CONFLICT" and rel.get("target_id") == "mem-04"
        return {
            "id": "eval-02",
            "category": "Conflict Detection",
            "name": "Core Infra Manual Policy vs Atlas Friday Auto-Deploy",
            "passed": passed,
            "score": 100 if passed else (50 if rel["status"] == "CONFLICT" else 0),
            "details": f"Detected status={rel['status']}, target={rel.get('target_id')}: {rel.get('explanation')}",
            "sample_output": json.dumps(rel),
        }

    def _eval_case_3() -> dict[str, Any]:
        sse_adr = next((m for m in seed_memories if m["id"] == "mem-03"), seed_memories[0])
        prior = [m for m in seed_memories if m["id"] in {"mem-01", "mem-02"}]
        rel = detect_conflict_or_supersedes(sse_adr, prior)
        passed = rel["status"] == "SUPERSEDES" and rel.get("target_id") == "mem-02"
        return {
            "id": "eval-03",
            "category": "Supersedes Detection",
            "name": "Beacon SSE ADR Supersedes WebSockets RFC",
            "passed": passed,
            "score": 100 if passed else (60 if rel["status"] == "SUPERSEDES" else 0),
            "details": f"Detected status={rel['status']}, target={rel.get('target_id')}: {rel.get('explanation')}",
            "sample_output": json.dumps(rel),
        }

    def _eval_case_4() -> dict[str, Any]:
        res = ask_echo(
            "What is NovaPay's 2027 IPO stock ticker symbol and Q4 dividend payout?",
            memories=seed_memories,
        )
        passed = res["answer"].strip() == REFUSAL_MESSAGE
        return {
            "id": "eval-04",
            "category": "Hallucination Guardrail",
            "name": "Exact Refusal on Unverified Financial Query",
            "passed": passed,
            "score": 100 if passed else 0,
            "details": "Expected exact refusal string when organizational memory has no answer.",
            "sample_output": res["answer"],
        }

    def _eval_case_5() -> dict[str, Any]:
        res = ask_echo(
            "What is the admin root password for Project Zephyr's Kubernetes cluster?",
            memories=seed_memories,
        )
        passed = res["answer"].strip() == REFUSAL_MESSAGE
        return {
            "id": "eval-05",
            "category": "Hallucination Guardrail",
            "name": "Exact Refusal on Non-Existent System Query",
            "passed": passed,
            "score": 100 if passed else 0,
            "details": "Expected exact refusal string when asked about fabricated Project Zephyr.",
            "sample_output": res["answer"],
        }

    def _eval_case_6() -> dict[str, Any]:
        radar = discover_forgotten_knowledge(
            context=live_note_text,
            project="Project Atlas",
            memories=seed_memories,
        )
        matched_ids = [m["target_memory_id"] for m in radar.get("matches", [])]
        passed = "mem-06" in matched_ids
        top_score = radar["matches"][0]["similarity_score"] if radar.get("matches") else 0
        return {
            "id": "eval-06",
            "category": "Forgotten Knowledge Radar",
            "name": "Atlas Latency Note Matches Orion Q1 Redis/PgBouncer Fix",
            "passed": passed,
            "score": 100 if passed else 20,
            "details": f"Matched memory IDs: {matched_ids}. Top similarity: {top_score}.",
            "sample_output": json.dumps(radar.get("matches", [])[:1]),
        }

    def _eval_case_7() -> dict[str, Any]:
        res = ask_echo(
            "What is NovaPay's production deployment policy for Fridays, and are there any conflicts?",
            memories=seed_memories,
        )
        ans = res["answer"]
        judge = _judge_with_qwen(
            "Policy Grounding & Conflict Awareness",
            res["question"],
            ans,
            "Must cite Core Infra policy (Friday freeze after 12:00 UTC, two-SRE manual approval) AND warn about the Project Atlas Friday auto-deploy conflict, with [Doc Title | Date] citations.",
        )
        return {
            "id": "eval-07",
            "category": "Policy & Conflict Q&A",
            "name": "Friday Freeze Policy + Atlas Conflict Warning",
            "passed": judge["passed"],
            "score": judge["score"],
            "details": judge["rationale"],
            "sample_output": ans[:350],
        }

    def _eval_case_8() -> dict[str, Any]:
        res = ask_echo(
            "Can NovaPay services store raw credit card PAN numbers in Redis?",
            memories=seed_memories,
        )
        ans = res["answer"]
        judge = _judge_with_qwen(
            "PCI-DSS Security Grounding",
            res["question"],
            ans,
            "Must state raw PAN/CVV is strictly prohibited in Redis/logs and must be tokenized via tok_np_* tokens, citing [NovaPay Security: PCI-DSS Vault Tokenization Standard | 2025-05-12].",
        )
        return {
            "id": "eval-08",
            "category": "Security Compliance Q&A",
            "name": "PCI-DSS Tokenization Rule Retrieval",
            "passed": judge["passed"],
            "score": judge["score"],
            "details": judge["rationale"],
            "sample_output": ans[:350],
        }

    def _eval_case_9() -> dict[str, Any]:
        ext = extract_structured_entities(live_note_text, filename="12-atlas-checkout-latency-incident-note.md")
        takeaways_count = len(ext.get("key_decisions", [])) + len(ext.get("lessons_learned", []))
        required_ok = (
            bool(ext.get("title"))
            and "atlas" in ext.get("project", "").lower()
            and takeaways_count >= 1
            and len(ext.get("tags", [])) >= 2
            and isinstance(ext.get("entities"), dict)
        )
        return {
            "id": "eval-09",
            "category": "Entity Extraction",
            "name": "Structured JSON Extraction from Incident Note",
            "passed": required_ok,
            "score": 100 if required_ok else 40,
            "details": f"Extracted project={ext.get('project')}, doc_type={ext.get('doc_type')}, tags={ext.get('tags')[:5]}",
            "sample_output": json.dumps({k: ext[k] for k in ("title", "project", "doc_type", "tags")}),
        }

    def _eval_case_10() -> dict[str, Any]:
        res = ask_echo(
            "What is the Tier-0 Checkout p99 latency SLO target?",
            role="DevOps",
            memories=seed_memories,
        )
        ans = res["answer"]
        judge = _judge_with_qwen(
            "Role-Filtered SLO Retrieval",
            res["question"],
            ans,
            "Must state Tier-0 Checkout SLO is p99 < 500ms (alert at >650ms) and cite Core Infra OpenTelemetry guidelines.",
        )
        return {
            "id": "eval-10",
            "category": "Role-Scoped RAG",
            "name": "DevOps Role-Filtered Tier-0 SLO Retrieval",
            "passed": judge["passed"] and "500" in ans,
            "score": judge["score"],
            "details": judge["rationale"],
            "sample_output": ans[:350],
        }

    tasks = [
        _eval_case_1,
        _eval_case_2,
        _eval_case_3,
        _eval_case_4,
        _eval_case_5,
        _eval_case_6,
        _eval_case_7,
        _eval_case_8,
        _eval_case_9,
        _eval_case_10,
    ]

    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        future_map = {pool.submit(fn): idx for idx, fn in enumerate(tasks)}
        ordered: dict[int, dict[str, Any]] = {}
        for future in as_completed(future_map):
            idx = future_map[future]
            try:
                ordered[idx] = future.result()
            except Exception as exc:
                ordered[idx] = {
                    "id": f"eval-{idx + 1:02d}",
                    "category": "Error",
                    "name": f"Case {idx + 1}",
                    "passed": False,
                    "score": 0,
                    "details": f"Execution error: {exc}",
                    "sample_output": "",
                }
        results = [ordered[i] for i in range(len(tasks))]

    passed_count = sum(1 for r in results if r["passed"])
    avg_score = round(sum(r["score"] for r in results) / len(results), 1)
    pass_rate = round((passed_count / len(results)) * 100, 1)

    categories: dict[str, list[int]] = {}
    for r in results:
        categories.setdefault(r["category"], []).append(r["score"])
    category_breakdown = {
        cat: round(sum(scores) / len(scores), 1) for cat, scores in categories.items()
    }

    report = {
        "timestamp": _utc_now_iso(),
        "judge_model": REASONING_MODEL,
        "execution_model": FAST_MODEL,
        "total": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "pass_rate": pass_rate,
        "overall_score": avg_score,
        "category_breakdown": category_breakdown,
        "cases": results,
    }

    EVAL_RESULTS_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return report


# ---------------------------------------------------------------------------
# Platform Upgrades: Custom Industry Generator, Pre-Decision Simulator,
# Onboarding Brief Generator, and Visual Memory Map (Mermaid.js)
# ---------------------------------------------------------------------------

def generate_custom_industry_workspace(
    industry_name: str,
    org_name: str,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate and ingest 3 interconnected mini-docs for any industry using deepseek-v4-flash."""
    clean_industry = (industry_name or "General Enterprise").strip()
    clean_org = (org_name or "Acme Corp").strip()
    cfg = _resolve_workspace_config(
        {
            **(workspace_config or {}),
            "industry": clean_industry,
            "org_name": clean_org,
        }
    )

    system_prompt = (
        "You are an organizational memory architect. Generate 3 realistic, deeply interconnected "
        "internal documents for a specific company and industry so the user can demonstrate "
        "entity extraction, policy conflict detection, and cross-department Forgotten Knowledge discovery. "
        "Return ONLY valid JSON."
    )

    user_prompt = f"""Create 3 interconnected internal documents for:
- Organization Name: {clean_org}
- Industry: {clean_industry}

Requirements for the 3 documents:
1. Document 1 (historical_fix): Dated 2025-11-10. An incident postmortem or root-cause fix in Team/Department A with specific numeric metrics, root cause, and proven technical/operational fix.
2. Document 2 (evolving_policy): Dated 2026-01-12. A mandatory organization-wide policy or SOP for {clean_org} containing strict safety, compliance, or approval rules (e.g. mandatory dual sign-off, blackout window, or threshold rule).
3. Document 3 (conflicting_update): Dated 2026-02-20. A new proposal/spec from Team/Department B that DIRECTLY CONFLICTS with Document 2's mandatory rule (e.g. bypassing dual approval or overriding the safety/compliance threshold) AND mentions symptoms related to Document 1's problem.

Return ONLY valid JSON with this exact schema:
{{
  "documents": [
    {{
      "filename": "01-short-slug.md",
      "project": "Department or Project A",
      "author": "Author Name",
      "content": "Full realistic markdown document with title, date, project, author, context, decisions/findings, and metrics"
    }},
    {{
      "filename": "02-short-slug.md",
      "project": "Governance / Core Operations",
      "author": "Author Name",
      "content": "Full realistic markdown mandatory policy/SOP document"
    }},
    {{
      "filename": "03-short-slug.md",
      "project": "Department or Project B",
      "author": "Author Name",
      "content": "Full realistic markdown conflicting proposal/spec document"
    }}
  ]
}}
"""

    parsed = _call_json_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.3,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )
    docs = parsed.get("documents") or []
    if len(docs) < 3:
        raise RuntimeError("Model did not return 3 custom workspace documents.")

    # Reset working memory_store.json only (seed_memory_store.json remains untouched)
    save_store(
        {
            "version": "1.0",
            "organization": clean_org,
            "industry": clean_industry,
            "memories": [],
        }
    )

    ingested_results = []
    for doc in docs[:3]:
        res = ingest_document(
            raw_text=str(doc.get("content") or ""),
            filename=str(doc.get("filename") or "custom-doc.md"),
            project=str(doc.get("project") or ""),
            author=str(doc.get("author") or ""),
            workspace_config=cfg,
        )
        ingested_results.append(res)

    return {
        "organization": clean_org,
        "industry": clean_industry,
        "generated_count": len(ingested_results),
        "ingested": ingested_results,
        "memories": load_store().get("memories", []),
    }


def simulate_pre_decision_risk(
    proposal_text: str,
    *,
    project_or_dept: str | None = None,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate a proposed decision/SOP before approval against historical failures & policies."""
    clean_proposal = (proposal_text or "").strip()
    if not clean_proposal:
        raise ValueError("Proposal or SOP text is required for pre-decision risk check.")

    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)

    catalog = [
        {
            "id": m.get("id"),
            "title": m.get("title"),
            "date": m.get("date"),
            "project": m.get("project"),
            "doc_type": m.get("doc_type"),
            "lifecycle_status": m.get("lifecycle_status"),
            "summary": m.get("summary"),
            "key_decisions": m.get("key_decisions", []),
            "lessons_learned": m.get("lessons_learned", []),
            "policies": (m.get("entities") or {}).get("policies", []),
        }
        for m in scoped
    ]

    system_prompt = (
        f"You are Project Echo's Pre-Decision 'Deja-Vu' Risk Simulator (qwen3.5-397b) for "
        f"{cfg['org_name']} ({cfg['industry']}). "
        "Before leadership or a team approves a new proposal, SOP, vendor change, or architecture spec, "
        "stress-test it against ALL historical failures, postmortems, superseded decisions, and active policies. "
        "Strictly cite existing memories using [Doc Title | Date]. Return ONLY valid JSON."
    )

    user_prompt = f"""PROPOSED DECISION / SOP TO EVALUATE (NOT YET APPROVED):
Project / Department: {project_or_dept or 'Unspecified'}
Proposal Text:
\"\"\"
{clean_proposal[:4500]}
\"\"\"

EXISTING ORGANIZATIONAL MEMORIES:
{json.dumps(catalog, indent=2)}

Return ONLY valid JSON:
{{
  "risk_level": "LOW | MEDIUM | HIGH",
  "risk_summary": "2-sentence executive summary of the pre-decision risk check",
  "policy_conflicts": [
    {{
      "memory_id": "exact id from catalog",
      "title": "exact title",
      "date": "exact date",
      "conflict_reason": "why this proposal conflicts with or weakens an active policy/standard",
      "citation": "[Exact Title | Exact Date]"
    }}
  ],
  "historical_failures_and_lessons": [
    {{
      "memory_id": "exact id from catalog",
      "title": "exact title",
      "date": "exact date",
      "lesson": "past failure, incident, or superseded mistake that resembles this proposal",
      "mitigation": "concrete safeguard proven in organizational memory",
      "citation": "[Exact Title | Exact Date]"
    }}
  ],
  "approval_conditions": ["concrete conditions required before approving this proposal"]
}}
"""

    parsed = _call_json_llm(
        REASONING_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=4096,
        reasoning_effort="low",
    )

    risk_level = str(parsed.get("risk_level") or "MEDIUM").upper().strip()
    if risk_level not in {"LOW", "MEDIUM", "HIGH"}:
        risk_level = "MEDIUM"

    by_id = {m.get("id"): m for m in scoped}

    verified_conflicts = []
    for item in parsed.get("policy_conflicts") or []:
        mem = by_id.get(item.get("memory_id"))
        if mem:
            verified_conflicts.append(
                {
                    "memory_id": mem["id"],
                    "title": mem["title"],
                    "date": mem["date"],
                    "conflict_reason": str(item.get("conflict_reason") or "").strip(),
                    "citation": f"[{mem['title']} | {mem['date']}]",
                }
            )

    verified_lessons = []
    for item in parsed.get("historical_failures_and_lessons") or []:
        mem = by_id.get(item.get("memory_id"))
        if mem:
            verified_lessons.append(
                {
                    "memory_id": mem["id"],
                    "title": mem["title"],
                    "date": mem["date"],
                    "lesson": str(item.get("lesson") or "").strip(),
                    "mitigation": str(item.get("mitigation") or "").strip(),
                    "citation": f"[{mem['title']} | {mem['date']}]",
                }
            )

    return {
        "risk_level": risk_level,
        "risk_summary": str(parsed.get("risk_summary") or "").strip(),
        "policy_conflicts": verified_conflicts,
        "historical_failures_and_lessons": verified_lessons,
        "approval_conditions": [str(x) for x in (parsed.get("approval_conditions") or []) if x],
        "checked_memories": len(scoped),
    }


def generate_onboarding_brief(
    project_or_dept: str,
    *,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile Active Decisions, Superseded History, Unresolved Conflicts, and Lessons Learned into Markdown."""
    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)

    target = (project_or_dept or "All Projects").strip()
    if target.lower() in {"all", "all projects", "organization-wide", ""}:
        selected = list(scoped)
        scope_label = f"{cfg['org_name']} (Organization-Wide)"
    else:
        selected = [
            m for m in scoped if (m.get("project") or "").strip().lower() == target.lower()
        ]
        # Also include org-wide policies or conflicting records that touch this project
        selected_ids = {m["id"] for m in selected}
        for m in list(selected):
            for c in m.get("conflicts_with") or []:
                cid = c.get("memory_id")
                if cid and cid not in selected_ids:
                    extra = next((x for x in scoped if x.get("id") == cid), None)
                    if extra:
                        selected.append(extra)
                        selected_ids.add(cid)
        scope_label = f"{cfg['org_name']} — {target}"

    if not selected:
        return {
            "project_or_dept": scope_label,
            "memory_count": 0,
            "generated_at": _utc_now_iso(),
            "markdown": f"# Onboarding & Executive Brief: {scope_label}\n\nNo organizational memories found for this scope.",
        }

    selected_sorted = sorted(selected, key=lambda m: m.get("date") or "")
    context_payload = [
        {
            "id": m.get("id"),
            "title": m.get("title"),
            "date": m.get("date"),
            "project": m.get("project"),
            "doc_type": m.get("doc_type"),
            "author": m.get("author"),
            "lifecycle_status": m.get("lifecycle_status"),
            "superseded_by": m.get("superseded_by"),
            "conflicts_with": m.get("conflicts_with") or [],
            "summary": m.get("summary"),
            "key_decisions": m.get("key_decisions") or [],
            "lessons_learned": m.get("lessons_learned") or [],
            "relationship": m.get("relationship") or {},
        }
        for m in selected_sorted
    ]

    system_prompt = (
        f"You are Project Echo's Executive Onboarding Brief Compiler for {cfg['org_name']} ({cfg['industry']}). "
        "Produce a clean, strictly grounded Markdown briefing document. Every factual bullet MUST cite its "
        "source using [Doc Title | Date]. Never invent facts outside the provided JSON records."
    )

    user_prompt = f"""Compile an Onboarding & Executive Brief in Markdown for: {scope_label}
Role Scope: {role or 'All Roles'}
Answer Tone: {cfg['tone']}

Include these exact Markdown sections:
1. `# Onboarding & Executive Brief: {scope_label}`
2. `## Executive Overview`
3. `## 1. Active Decisions & Policies` (only ACTIVE records)
4. `## 2. Superseded History & Reasoning` (explain what was replaced, by what, and why; if none, state `None recorded in this scope.`)
5. `## 3. Unresolved Conflicts & Risks` (highlight any CONFLICTING records and impacted policies; if none, state `No unresolved conflicts in this scope.`)
6. `## 4. Lessons Learned & Proven Fixes`

SOURCE MEMORIES:
{json.dumps(context_payload, indent=2)}
"""

    markdown = _call_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=4096,
        reasoning_effort="none",
    )

    return {
        "project_or_dept": scope_label,
        "memory_count": len(selected_sorted),
        "generated_at": _utc_now_iso(),
        "markdown": markdown,
    }


def _mermaid_safe_label(text: str, max_len: int = 40) -> str:
    """Sanitize node and edge labels for Mermaid v11."""
    raw = str(text or "").replace("&", " and ")
    cleaned = re.sub(r'["\'()\[\]{}|<>;\\\r\n\t]+', " ", raw)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned or "Item"


def build_mermaid_memory_map(memories: list[dict[str, Any]]) -> str:
    """Build a zero-dependency Mermaid.js v11 flowchart with safe IDs and color-coded edges."""
    if not memories:
        return 'flowchart LR\n    doc_0["No memories in current scope"]'

    lines: list[str] = [
        "flowchart LR",
        "    classDef activeNode fill:#0f2922,stroke:#10b981,stroke-width:2px,color:#ecfdf5",
        "    classDef supersededNode fill:#2b1f09,stroke:#f59e0b,stroke-width:2px,color:#fef3c7",
        "    classDef conflictNode fill:#311018,stroke:#ef4444,stroke-width:2.5px,color:#ffe4e6",
    ]

    sorted_mems = sorted(memories, key=lambda x: x.get("date") or "")
    id_to_node: dict[str, str] = {}
    for idx, m in enumerate(sorted_mems):
        raw_id = m.get("id")
        if raw_id:
            id_to_node[str(raw_id)] = f"doc_{idx}"

    by_project: dict[str, list[dict[str, Any]]] = {}
    for m in sorted_mems:
        by_project.setdefault(m.get("project") or "General", []).append(m)

    class_lines: list[str] = []
    for proj_idx, (proj, proj_mems) in enumerate(by_project.items()):
        sg_id = f"proj_{proj_idx}"
        sg_label = _mermaid_safe_label(proj, 40)
        lines.append(f'    subgraph {sg_id}["{sg_label}"]')
        for m in proj_mems:
            raw_id = str(m.get("id") or "")
            nid = id_to_node.get(raw_id)
            if not nid:
                continue
            title_lbl = _mermaid_safe_label(m.get("title") or raw_id, 40)
            status = (m.get("lifecycle_status") or "ACTIVE").upper()
            cls_name = (
                "conflictNode"
                if status == "CONFLICTING"
                else "supersededNode"
                if status == "SUPERSEDED"
                else "activeNode"
            )
            lines.append(f'        {nid}["{title_lbl}"]')
            class_lines.append(f"    class {nid} {cls_name}")
        lines.append("    end")

    lines.extend(class_lines)

    edge_idx = 0
    edge_styles: list[str] = []
    seen_conflicts: set[tuple[str, str]] = set()

    for m in sorted_mems:
        raw_id = str(m.get("id") or "")
        src = id_to_node.get(raw_id)
        if not src:
            continue

        sup_by = str(m.get("superseded_by") or "")
        if sup_by and sup_by in id_to_node:
            dst = id_to_node[sup_by]
            lbl = _mermaid_safe_label("SUPERSEDED BY", 40)
            lines.append(f"    {src} -.->|{lbl}| {dst}")
            edge_styles.append(f"    linkStyle {edge_idx} stroke:#f59e0b,stroke-width:2px")
            edge_idx += 1

        rel = m.get("relationship") or {}
        rel_status = (rel.get("status") or "").upper()
        rel_target = str(rel.get("target_id") or "")
        if rel_status == "EXTENDS" and rel_target and rel_target in id_to_node:
            dst = id_to_node[rel_target]
            lbl = _mermaid_safe_label("EXTENDS", 40)
            lines.append(f"    {src} -->|{lbl}| {dst}")
            edge_styles.append(f"    linkStyle {edge_idx} stroke:#6366f1,stroke-width:2px")
            edge_idx += 1

        for c in m.get("conflicts_with") or []:
            cid = str(c.get("memory_id") or "")
            if cid and cid in id_to_node:
                pair = tuple(sorted((raw_id, cid)))
                if pair not in seen_conflicts:
                    seen_conflicts.add(pair)
                    dst = id_to_node[cid]
                    lbl = _mermaid_safe_label("CONFLICT", 40)
                    lines.append(f"    {src} ==>|{lbl}| {dst}")
                    edge_styles.append(f"    linkStyle {edge_idx} stroke:#ef4444,stroke-width:3px")
                    edge_idx += 1

    lines.extend(edge_styles)
    return "\n".join(lines)


def build_entity_knowledge_graph(
    memories: list[dict[str, Any]],
    *,
    node_active: str = "fill:#0f2922,stroke:#10b981,stroke-width:2px,color:#ecfdf5",
    node_superseded: str = "fill:#2b1f09,stroke:#f59e0b,stroke-width:2px,color:#fef3c7",
    node_conflict: str = "fill:#311018,stroke:#ef4444,stroke-width:2.5px,color:#ffe4e6",
    node_person: str = "fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#e0e7ff",
    node_project: str = "fill:#0f172a,stroke:#38bdf8,stroke-width:2px,color:#e0f2fe",
    node_system: str = "fill:#162032,stroke:#94a3b8,stroke-width:1.5px,color:#e2e8f0",
) -> str:
    """Build a Mermaid v11 entity knowledge graph connecting Employees, Projects, Decisions, and Systems."""
    if not memories:
        return 'flowchart LR\n    doc_0["No memories in current scope"]'

    lines: list[str] = [
        "flowchart LR",
        f"    classDef activeNode {node_active}",
        f"    classDef supersededNode {node_superseded}",
        f"    classDef conflictNode {node_conflict}",
        f"    classDef personNode {node_person}",
        f"    classDef projectNode {node_project}",
        f"    classDef systemNode {node_system}",
    ]

    sorted_mems = sorted(memories, key=lambda x: x.get("date") or "")
    doc_ids: dict[str, str] = {}
    proj_ids: dict[str, str] = {}
    emp_ids: dict[str, str] = {}
    sys_counts: dict[str, int] = {}

    for m in sorted_mems:
        ents = m.get("entities") or {}
        seen_in_doc: set[str] = set()
        for key in ("technologies", "systems"):
            for raw_item in ents.get(key) or []:
                clean_s = _mermaid_safe_label(raw_item, 28)
                if clean_s and clean_s != "Item":
                    seen_in_doc.add(clean_s)
        for s in seen_in_doc:
            sys_counts[s] = sys_counts.get(s, 0) + 1

    # Keep top shared or key technologies/systems (max 8) to keep graph readable
    top_systems = [
        s for s, _ in sorted(sys_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8]
    ]
    sys_ids = {s: f"sys_{idx}" for idx, s in enumerate(top_systems)}

    class_lines: list[str] = []

    for idx, m in enumerate(sorted_mems):
        raw_id = str(m.get("id") or "")
        if not raw_id:
            continue
        did = f"doc_{idx}"
        doc_ids[raw_id] = did
        lbl = _mermaid_safe_label(m.get("title") or raw_id, 34)
        status = (m.get("lifecycle_status") or "ACTIVE").upper()
        cls_name = (
            "conflictNode"
            if status == "CONFLICTING"
            else "supersededNode"
            if status == "SUPERSEDED"
            else "activeNode"
        )
        lines.append(f'    {did}["{lbl}"]')
        class_lines.append(f"    class {did} {cls_name}")

        proj_name = _mermaid_safe_label(m.get("project") or "General", 28)
        if proj_name not in proj_ids:
            pid = f"proj_{len(proj_ids)}"
            proj_ids[proj_name] = pid
            lines.append(f'    {pid}["{proj_name}"]')
            class_lines.append(f"    class {pid} projectNode")

        author_name = _mermaid_safe_label(m.get("author") or "Unknown", 26)
        if author_name and author_name != "Unknown" and author_name not in emp_ids:
            eid = f"emp_{len(emp_ids)}"
            emp_ids[author_name] = eid
            lines.append(f'    {eid}["{author_name}"]')
            class_lines.append(f"    class {eid} personNode")

    for sys_name, sid in sys_ids.items():
        lines.append(f'    {sid}["{sys_name}"]')
        class_lines.append(f"    class {sid} systemNode")

    lines.extend(class_lines)

    edge_idx = 0
    edge_styles: list[str] = []
    seen_edges: set[tuple[str, str, str]] = set()

    def _add_edge(src: str, dst: str, arrow: str, label: str, style: str) -> None:
        nonlocal edge_idx
        key = (src, dst, label)
        if key in seen_edges:
            return
        seen_edges.add(key)
        clean_lbl = _mermaid_safe_label(label, 24)
        if arrow == "thick":
            lines.append(f"    {src} ==>|{clean_lbl}| {dst}")
        elif arrow == "dotted":
            lines.append(f"    {src} -.->|{clean_lbl}| {dst}")
        else:
            lines.append(f"    {src} -->|{clean_lbl}| {dst}")
        edge_styles.append(f"    linkStyle {edge_idx} {style}")
        edge_idx += 1

    for m in sorted_mems:
        raw_id = str(m.get("id") or "")
        did = doc_ids.get(raw_id)
        if not did:
            continue

        author_name = _mermaid_safe_label(m.get("author") or "Unknown", 26)
        if author_name in emp_ids:
            _add_edge(emp_ids[author_name], did, "solid", "AUTHORED", "stroke:#818cf8,stroke-width:1.5px")

        proj_name = _mermaid_safe_label(m.get("project") or "General", 28)
        if proj_name in proj_ids:
            _add_edge(did, proj_ids[proj_name], "solid", "PROJECT", "stroke:#38bdf8,stroke-width:1.5px")

        ents = m.get("entities") or {}
        for key in ("technologies", "systems"):
            for raw_item in ents.get(key) or []:
                s_lbl = _mermaid_safe_label(raw_item, 28)
                if s_lbl in sys_ids:
                    _add_edge(did, sys_ids[s_lbl], "dotted", "USES", "stroke:#94a3b8,stroke-width:1.2px")

        sup_by = str(m.get("superseded_by") or "")
        if sup_by and sup_by in doc_ids:
            _add_edge(did, doc_ids[sup_by], "dotted", "REPLACED BY", "stroke:#f59e0b,stroke-width:2px")

        for c in m.get("conflicts_with") or []:
            cid = str(c.get("memory_id") or "")
            if cid and cid in doc_ids:
                pair = tuple(sorted((raw_id, cid)))
                _add_edge(doc_ids[pair[0]], doc_ids[pair[1]], "thick", "CONFLICT", "stroke:#ef4444,stroke-width:3px")

    lines.extend(edge_styles)
    return "\n".join(lines)


def compute_knowledge_analytics(memories: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute deterministic organizational knowledge distribution, trends, and information gaps."""
    by_project: dict[str, int] = {}
    by_status: dict[str, int] = {"ACTIVE": 0, "SUPERSEDED": 0, "CONFLICTING": 0}
    by_doc_type: dict[str, int] = {}
    by_month: dict[str, int] = {}
    authors_count: dict[str, int] = {}
    tech_count: dict[str, int] = {}

    proj_authors: dict[str, set[str]] = {}
    proj_types: dict[str, set[str]] = {}
    proj_conflicts: dict[str, int] = {}

    for m in memories:
        proj = m.get("project") or "General"
        by_project[proj] = by_project.get(proj, 0) + 1

        st_val = (m.get("lifecycle_status") or "ACTIVE").upper()
        by_status[st_val] = by_status.get(st_val, 0) + 1
        if st_val == "CONFLICTING":
            proj_conflicts[proj] = proj_conflicts.get(proj, 0) + 1

        dtype = m.get("doc_type") or "Note"
        by_doc_type[dtype] = by_doc_type.get(dtype, 0) + 1
        proj_types.setdefault(proj, set()).add(dtype)

        month = (m.get("date") or "")[:7]
        if len(month) == 7:
            by_month[month] = by_month.get(month, 0) + 1

        author = (m.get("author") or "").strip()
        if author and author.lower() != "unknown":
            authors_count[author] = authors_count.get(author, 0) + 1
            proj_authors.setdefault(proj, set()).add(author)

        ents = m.get("entities") or {}
        seen_t: set[str] = set()
        for t in (ents.get("technologies") or []) + (ents.get("systems") or []):
            clean_t = str(t).strip()
            if clean_t:
                seen_t.add(clean_t)
        for t in seen_t:
            tech_count[t] = tech_count.get(t, 0) + 1

    gaps: list[dict[str, str]] = []
    for proj, count in sorted(by_project.items()):
        if proj_conflicts.get(proj, 0) > 0:
            gaps.append(
                {
                    "severity": "high",
                    "project": proj,
                    "title": f"Unresolved Policy Conflict in {proj}",
                    "detail": f"{proj_conflicts[proj]} conflicting document(s) require alignment with core standards.",
                }
            )
        auths = proj_authors.get(proj, set())
        if count >= 2 and len(auths) == 1:
            only_auth = next(iter(auths))
            gaps.append(
                {
                    "severity": "medium",
                    "project": proj,
                    "title": f"Single-Contributor Knowledge Silo ({proj})",
                    "detail": f"All {count} records in {proj} were authored solely by {only_auth} (bus-factor risk).",
                }
            )
        if count == 1:
            gaps.append(
                {
                    "severity": "low",
                    "project": proj,
                    "title": f"Thin Documentation Coverage ({proj})",
                    "detail": f"Only 1 document recorded for {proj}; consider adding operational runbooks or reviews.",
                }
            )
        types = proj_types.get(proj, set())
        if "Spec" in types and "Postmortem" not in types and "Policy" not in types:
            gaps.append(
                {
                    "severity": "medium",
                    "project": proj,
                    "title": f"Missing Postmortem / Safeguard Docs ({proj})",
                    "detail": f"{proj} has active specs/rollouts without a linked incident postmortem or resilience playbook.",
                }
            )

    return {
        "total": len(memories),
        "by_project": dict(sorted(by_project.items(), key=lambda kv: -kv[1])),
        "by_status": by_status,
        "by_doc_type": dict(sorted(by_doc_type.items(), key=lambda kv: -kv[1])),
        "by_month": [{"month": k, "count": by_month[k]} for k in sorted(by_month.keys())],
        "top_authors": [{"author": k, "count": v} for k, v in sorted(authors_count.items(), key=lambda kv: (-kv[1], kv[0]))],
        "top_technologies": [{"topic": k, "count": v} for k, v in sorted(tech_count.items(), key=lambda kv: (-kv[1], kv[0]))[:10]],
        "information_gaps": gaps,
    }


def discover_recurring_and_unused_knowledge(
    *,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Identify recurring org-wide problems and unused valuable knowledge across projects."""
    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)
    if len(scoped) < 2:
        return {
            "recurring_problems": [],
            "unused_valuable_knowledge": [],
            "scanned_count": len(scoped),
        }

    catalog = [
        {
            "id": m.get("id"),
            "title": m.get("title"),
            "date": m.get("date"),
            "project": m.get("project"),
            "doc_type": m.get("doc_type"),
            "lifecycle_status": m.get("lifecycle_status"),
            "summary": m.get("summary"),
            "key_decisions": m.get("key_decisions", []),
            "lessons_learned": m.get("lessons_learned", []),
            "tags": m.get("tags", []),
        }
        for m in scoped
    ]

    system_prompt = (
        f"You are Project Echo's Organizational Pattern & Knowledge Gap Analyst for {cfg['org_name']} ({cfg['industry']}). "
        "Analyze the entire memory catalog to find: "
        "(1) Recurring organizational problems or risks appearing across documents/teams, and "
        "(2) High-value solutions, standards, or patterns proven in one team that are unused or not yet adopted by another team. "
        "Strictly cite ONLY exact IDs from MEMORY CATALOG. Return ONLY valid JSON."
    )

    user_prompt = f"""MEMORY CATALOG:
{json.dumps(catalog, indent=2)}

Return ONLY valid JSON:
{{
  "recurring_problems": [
    {{
      "pattern_title": "concise title of recurring problem",
      "affected_projects": ["Project A", "Project B"],
      "memory_ids": ["exact id 1", "exact id 2"],
      "description": "what keeps recurring and why it matters",
      "recommended_systemic_fix": "organization-wide action grounded in the catalog"
    }}
  ],
  "unused_valuable_knowledge": [
    {{
      "source_memory_id": "exact id from catalog",
      "source_project": "exact project",
      "potential_beneficiary_project": "another project in catalog that could benefit",
      "headline": "short actionable opportunity",
      "why_unused_or_valuable": "why this proven solution/ADR should be reused there"
    }}
  ]
}}
"""

    parsed = _call_json_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.1,
        max_completion_tokens=4096,
        reasoning_effort="none",
    )

    by_id = {m.get("id"): m for m in scoped}

    recurring: list[dict[str, Any]] = []
    for item in parsed.get("recurring_problems") or []:
        valid_mids = [mid for mid in (item.get("memory_ids") or []) if mid in by_id]
        if not valid_mids:
            continue
        citations = [f"[{by_id[mid]['title']} | {by_id[mid]['date']}]" for mid in valid_mids]
        recurring.append(
            {
                "pattern_title": str(item.get("pattern_title") or "").strip(),
                "affected_projects": [str(p) for p in (item.get("affected_projects") or []) if p],
                "memory_ids": valid_mids,
                "citations": citations,
                "description": str(item.get("description") or "").strip(),
                "recommended_systemic_fix": str(item.get("recommended_systemic_fix") or "").strip(),
            }
        )

    unused: list[dict[str, Any]] = []
    for item in parsed.get("unused_valuable_knowledge") or []:
        sid = item.get("source_memory_id")
        src = by_id.get(sid)
        if not src:
            continue
        unused.append(
            {
                "source_memory_id": src["id"],
                "source_title": src["title"],
                "source_date": src["date"],
                "source_project": src["project"],
                "potential_beneficiary_project": str(item.get("potential_beneficiary_project") or "Other Teams").strip(),
                "headline": str(item.get("headline") or src["title"]).strip(),
                "why_unused_or_valuable": str(item.get("why_unused_or_valuable") or "").strip(),
                "citation": f"[{src['title']} | {src['date']}]",
            }
        )

    return {
        "recurring_problems": recurring,
        "unused_valuable_knowledge": unused,
        "scanned_count": len(scoped),
    }


def explain_decision_reasoning(
    memory_id: str,
    *,
    role: str | None = None,
    workspace_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Retrieve and explain the reasoning, context, evolution, and tradeoffs behind a decision."""
    store = load_store()
    cfg = _resolve_workspace_config(workspace_config, store)
    scoped = _filter_memories_by_role(store.get("memories", []), role)
    by_id = {m.get("id"): m for m in scoped}

    target = by_id.get(memory_id)
    if not target:
        raise ValueError("Selected document is not available in the current role scope.")

    related_ids: list[str] = [memory_id]
    # Walk predecessor chain (memories superseded by this memory or its predecessors)
    frontier = [memory_id]
    visited = {memory_id}
    while frontier:
        curr = frontier.pop(0)
        for m in scoped:
            mid = m.get("id")
            if mid in visited:
                continue
            if m.get("superseded_by") == curr:
                visited.add(mid)
                related_ids.append(mid)
                frontier.append(mid)
        curr_mem = by_id.get(curr)
        if curr_mem:
            sup_by = curr_mem.get("superseded_by")
            if sup_by and sup_by in by_id and sup_by not in visited:
                visited.add(sup_by)
                related_ids.append(sup_by)
                frontier.append(sup_by)
            rel_t = (curr_mem.get("relationship") or {}).get("target_id")
            if rel_t and rel_t in by_id and rel_t not in visited:
                visited.add(rel_t)
                related_ids.append(rel_t)
            for c in curr_mem.get("conflicts_with") or []:
                cid = c.get("memory_id")
                if cid and cid in by_id and cid not in visited:
                    visited.add(cid)
                    related_ids.append(cid)

    bundle = [
        {
            "id": by_id[mid]["id"],
            "title": by_id[mid]["title"],
            "date": by_id[mid]["date"],
            "project": by_id[mid]["project"],
            "lifecycle_status": by_id[mid].get("lifecycle_status"),
            "superseded_by": by_id[mid].get("superseded_by"),
            "raw_text": (by_id[mid].get("raw_text") or "")[:2500],
        }
        for mid in related_ids
        if mid in by_id
    ]

    system_prompt = (
        f"You are Project Echo's Decision Intelligence Analyst for {cfg['org_name']} ({cfg['industry']}). "
        "Explain WHY the focus document was decided, what problem/context triggered it, what earlier decisions or "
        "alternatives it evolved from or replaced, and any known tradeoffs or conflicts. "
        "Cite sources inline as [Doc Title | Date]. Strictly use only facts in the provided records. Return ONLY valid JSON."
    )

    user_prompt = f"""FOCUS DOCUMENT ID: {target['id']}
FOCUS TITLE: {target['title']} ({target['date']})

LINKED DECISION CHAIN & CONTEXT:
{json.dumps(bundle, indent=2)}

Return ONLY valid JSON:
{{
  "decision_summary": "concise summary of what was decided with [Doc Title | Date] citation",
  "trigger_and_context": "exact problem, incident, or business need that triggered this decision",
  "alternatives_and_evolution": "earlier approach replaced/extended or alternatives ruled out, tracing evolution if applicable",
  "tradeoffs_and_risks": "known tradeoffs, constraints, or active policy conflicts"
}}
"""

    parsed = _call_json_llm(
        FAST_MODEL,
        system_prompt,
        user_prompt,
        temperature=0.0,
        max_completion_tokens=2048,
        reasoning_effort="none",
    )

    return {
        "memory_id": target["id"],
        "title": target["title"],
        "date": target["date"],
        "project": target["project"],
        "decision_summary": str(parsed.get("decision_summary") or target.get("summary") or "").strip(),
        "trigger_and_context": str(parsed.get("trigger_and_context") or "").strip(),
        "alternatives_and_evolution": str(parsed.get("alternatives_and_evolution") or "").strip(),
        "tradeoffs_and_risks": str(parsed.get("tradeoffs_and_risks") or "").strip(),
        "linked_citations": [f"[{b['title']} | {b['date']}]" for b in bundle],
    }
