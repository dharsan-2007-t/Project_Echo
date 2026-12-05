"""Project Echo — Customizable Organizational Memory Platform (Streamlit UI)."""

from __future__ import annotations

import html
import json
import re
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

import echo_engine

st.set_page_config(
    page_title="Project Echo — Organizational Memory OS",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Dark-Mode SaaS Styling
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    .stApp {
        background-color: #070b14;
        color: #e2e8f0;
    }
    section[data-testid="stSidebar"] {
        background-color: #0b1120;
        border-right: 1px solid #1e293b;
    }
    .echo-kpi {
        background: linear-gradient(145deg, #0f172a 0%, #111c33 100%);
        border: 1px solid #1e293b;
        border-radius: 14px;
        padding: 14px 16px;
    }
    .echo-kpi-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
        font-weight: 600;
    }
    .echo-kpi-val {
        font-size: 26px;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 4px;
    }
    .echo-banner {
        border-radius: 14px;
        padding: 16px 18px;
        margin: 10px 0 14px 0;
        border: 1px solid;
    }
    .echo-conflict {
        background: rgba(127, 29, 29, 0.28);
        border-color: rgba(239, 68, 68, 0.55);
        color: #ffe4e6;
    }
    .echo-supersedes {
        background: rgba(120, 53, 15, 0.28);
        border-color: rgba(245, 158, 11, 0.55);
        color: #fef3c7;
    }
    .echo-extends {
        background: rgba(49, 46, 129, 0.28);
        border-color: rgba(99, 102, 241, 0.55);
        color: #e0e7ff;
    }
    .echo-new {
        background: rgba(6, 78, 59, 0.25);
        border-color: rgba(16, 185, 129, 0.50);
        color: #d1fae5;
    }
    .echo-radar-card {
        background: rgba(8, 51, 68, 0.35);
        border: 1px solid rgba(34, 211, 238, 0.35);
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .echo-pill {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .pill-high { background: rgba(239, 68, 68, 0.2); color: #fda4af; border: 1px solid rgba(239, 68, 68, 0.45); }
    .pill-medium { background: rgba(245, 158, 11, 0.2); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.45); }
    .pill-low { background: rgba(16, 185, 129, 0.2); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.45); }
</style>
""",
    unsafe_allow_html=True,
)


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val))


def _init_session_state() -> None:
    store = echo_engine.load_store()
    if "ws_industry" not in st.session_state:
        st.session_state.ws_industry = store.get("industry") or "Software & Fintech"
    if "ws_org_name" not in st.session_state:
        st.session_state.ws_org_name = store.get("organization") or "NovaPay"
    if "ws_categories" not in st.session_state:
        preset = echo_engine.INDUSTRY_PRESETS.get(
            st.session_state.ws_industry,
            echo_engine.INDUSTRY_PRESETS["Custom"],
        )
        st.session_state.ws_categories = list(preset["categories"])
    if "ws_tone" not in st.session_state:
        st.session_state.ws_tone = "Strict Audit"
    if "ws_role" not in st.session_state:
        st.session_state.ws_role = "All Roles"
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "last_ingest" not in st.session_state:
        st.session_state.last_ingest = None
    if "ingest_text_draft" not in st.session_state:
        st.session_state.ingest_text_draft = ""
    if "ingest_project_hint" not in st.session_state:
        st.session_state.ingest_project_hint = ""
    if "ingest_author_hint" not in st.session_state:
        st.session_state.ingest_author_hint = ""
    if "radar_result" not in st.session_state:
        st.session_state.radar_result = None
    if "sim_result" not in st.session_state:
        st.session_state.sim_result = None
    if "sim_draft" not in st.session_state:
        st.session_state.sim_draft = ""
    if "onboarding_brief" not in st.session_state:
        st.session_state.onboarding_brief = None


_init_session_state()


def _on_industry_preset_change() -> None:
    preset_name = st.session_state.ws_industry_selector
    st.session_state.ws_industry = preset_name
    preset = echo_engine.INDUSTRY_PRESETS.get(preset_name, echo_engine.INDUSTRY_PRESETS["Custom"])
    st.session_state.ws_org_name = preset["default_org"]
    st.session_state.ws_categories = list(preset["categories"])
    st.session_state.ws_tone = preset["tone"]
    st.session_state.ws_role = "All Roles"


# ---------------------------------------------------------------------------
# Sidebar: Workspace Studio + Live Any-Industry Generator + Reset
# ---------------------------------------------------------------------------
with st.sidebar:
    health = echo_engine.get_health()
    st.markdown("### Project Echo")
    if health["api_configured"]:
        st.success(
            f"Adaption API Ready\n\nFast: `{health['models']['fast']}` · Judge: `{health['models']['reasoning']}`"
        )
    else:
        st.warning("ADAPTION_API_KEY missing or placeholder in `.env`.")

    with st.expander("Workspace Studio", expanded=True):
        preset_keys = list(echo_engine.INDUSTRY_PRESETS.keys())
        current_idx = (
            preset_keys.index(st.session_state.ws_industry)
            if st.session_state.ws_industry in preset_keys
            else preset_keys.index("Custom")
        )
        st.selectbox(
            "Industry Preset",
            options=preset_keys,
            index=current_idx,
            key="ws_industry_selector",
            on_change=_on_industry_preset_change,
        )

        st.session_state.ws_org_name = st.text_input(
            "Organization Name",
            value=st.session_state.ws_org_name,
        )

        st.session_state.ws_categories = st.multiselect(
            "Knowledge Categories to Extract",
            options=echo_engine.ALL_KNOWLEDGE_CATEGORIES,
            default=st.session_state.ws_categories,
        )

        st.session_state.ws_tone = st.radio(
            "Answer Tone",
            options=echo_engine.ANSWER_TONES,
            index=echo_engine.ANSWER_TONES.index(st.session_state.ws_tone)
            if st.session_state.ws_tone in echo_engine.ANSWER_TONES
            else 0,
            horizontal=True,
        )

        preset_roles = echo_engine.INDUSTRY_PRESETS.get(
            st.session_state.ws_industry,
            echo_engine.INDUSTRY_PRESETS["Custom"],
        )["roles"]
        all_role_opts = list(dict.fromkeys(["All Roles", *preset_roles, *echo_engine.AVAILABLE_ROLES]))
        role_idx = (
            all_role_opts.index(st.session_state.ws_role)
            if st.session_state.ws_role in all_role_opts
            else 0
        )
        st.session_state.ws_role = st.selectbox(
            "Role / Access Filter",
            options=all_role_opts,
            index=role_idx,
        )

    st.divider()
    st.markdown("#### Live 'Any-Industry' Workspace")
    custom_ind_input = st.text_input(
        "Target Industry",
        value=st.session_state.ws_industry,
        placeholder="e.g. Aerospace Robotics, Retail Logistics, Biotech",
    )
    custom_org_input = st.text_input(
        "Target Org Name",
        value=st.session_state.ws_org_name,
        placeholder="e.g. Orbital Dynamics",
    )

    col_gen, col_rst = st.columns(2)
    with col_gen:
        gen_clicked = st.button("Generate 3-Doc Demo", type="primary", width="stretch")
    with col_rst:
        reset_clicked = st.button("Reset to NovaPay Demo (11 Docs)", width="stretch")

    if gen_clicked:
        with st.spinner(f"Generating 3 interconnected docs for {custom_org_input} ({custom_ind_input})..."):
            try:
                workspace_cfg_gen = {
                    "industry": custom_ind_input,
                    "org_name": custom_org_input,
                    "categories": st.session_state.ws_categories or echo_engine.ALL_KNOWLEDGE_CATEGORIES,
                    "tone": st.session_state.ws_tone,
                }
                gen_res = echo_engine.generate_custom_industry_workspace(
                    custom_ind_input,
                    custom_org_input,
                    workspace_config=workspace_cfg_gen,
                )
                st.session_state.ws_industry = custom_ind_input
                st.session_state.ws_org_name = custom_org_input
                st.session_state.chat_history = []
                st.session_state.last_ingest = None
                st.session_state.radar_result = None
                st.session_state.sim_result = None
                st.session_state.onboarding_brief = None
                st.success(f"Generated {gen_res['generated_count']} interconnected memories for {custom_org_input}!")
                st.rerun()
            except Exception as exc:
                st.error(f"Workspace generation failed: {exc}")

    if reset_clicked:
        echo_engine.reset_memory_store()
        st.session_state.ws_industry = "Software & Fintech"
        st.session_state.ws_org_name = "NovaPay"
        st.session_state.ws_categories = list(
            echo_engine.INDUSTRY_PRESETS["Software & Fintech"]["categories"]
        )
        st.session_state.ws_tone = "Strict Audit"
        st.session_state.ws_role = "All Roles"
        st.session_state.chat_history = []
        st.session_state.last_ingest = None
        st.session_state.radar_result = None
        st.session_state.sim_result = None
        st.session_state.onboarding_brief = None
        st.success("Restored clean NovaPay demo seed (11 docs).")
        st.rerun()


workspace_config: dict[str, Any] = {
    "industry": st.session_state.ws_industry,
    "org_name": st.session_state.ws_org_name,
    "categories": st.session_state.ws_categories or echo_engine.ALL_KNOWLEDGE_CATEGORIES,
    "tone": st.session_state.ws_tone,
}
role_filter = st.session_state.ws_role

mem_payload = echo_engine.get_memories(role=role_filter)
memories = mem_payload.get("memories", [])
counts = mem_payload.get("counts", {})
projects = mem_payload.get("projects", [])
eval_data = mem_payload.get("last_evaluation")

# ---------------------------------------------------------------------------
# Header & 5 KPI Metric Cards
# ---------------------------------------------------------------------------
st.markdown(
    f"## Project Echo — `{st.session_state.ws_org_name}` "
    f"<span style='font-size:14px;color:#94a3b8;font-weight:400'>({st.session_state.ws_industry} · Scope: {role_filter} · Tone: {st.session_state.ws_tone})</span>",
    unsafe_allow_html=True,
)

avg_eval_str = (
    f"{eval_data.get('overall_score', 0):.1f}%"
    if eval_data and eval_data.get("overall_score") is not None
    else "Not Run"
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.markdown(
    f"<div class='echo-kpi'><div class='echo-kpi-label'>Total Memories</div><div class='echo-kpi-val'>{counts.get('total', 0)}</div></div>",
    unsafe_allow_html=True,
)
k2.markdown(
    f"<div class='echo-kpi'><div class='echo-kpi-label'>Active Decisions</div><div class='echo-kpi-val' style='color:#34d399'>{counts.get('active', 0)}</div></div>",
    unsafe_allow_html=True,
)
k3.markdown(
    f"<div class='echo-kpi'><div class='echo-kpi-label'>Flagged Conflicts</div><div class='echo-kpi-val' style='color:#fb7185'>{counts.get('conflicting', 0)}</div></div>",
    unsafe_allow_html=True,
)
k4.markdown(
    f"<div class='echo-kpi'><div class='echo-kpi-label'>Superseded Items</div><div class='echo-kpi-val' style='color:#fbbf24'>{counts.get('superseded', 0)}</div></div>",
    unsafe_allow_html=True,
)
k5.markdown(
    f"<div class='echo-kpi'><div class='echo-kpi-label'>Avg Eval Faithfulness</div><div class='echo-kpi-val' style='color:#a78bfa'>{avg_eval_str}</div></div>",
    unsafe_allow_html=True,
)

st.write("")

# ---------------------------------------------------------------------------
# 5 Main Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "1. Ingest & Conflict Hub",
        "2. Ask Echo Chat",
        "3. Radar & Pre-Decision Simulator",
        "4. Onboarding & Executive Brief",
        "5. Visual Memory Map, Timeline & Eval",
    ]
)

# ==================== TAB 1: INGEST & CONFLICT HUB ====================
with tab1:
    left_col, right_col = st.columns([5, 7], gap="large")

    with left_col:
        st.subheader("Ingest Document or Data Export")
        st.caption("Supports `.pdf` (PyMuPDF), `.md`, `.txt`, and `.csv` — plus pasted notes.")

        uploaded_file = st.file_uploader(
            "Upload PDF, Markdown, TXT, or CSV",
            type=["pdf", "md", "txt", "csv"],
        )

        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("Load Doc #12: Atlas Latency", width="stretch"):
                if echo_engine.LIVE_DEMO_PATH.exists():
                    st.session_state.ingest_text_draft = echo_engine.LIVE_DEMO_PATH.read_text(encoding="utf-8")
                    st.session_state.ingest_project_hint = "Project Atlas"
                    st.session_state.ingest_author_hint = "Devon Brooks"
                    st.rerun()
        with btn_c2:
            if st.button("Load Sample Conflict", width="stretch"):
                st.session_state.ingest_text_draft = (
                    "# RFC-099: Express Friday Hotfix Auto-Deploy Override\n\n"
                    "- **Date:** 2026-03-05\n- **Project:** Project Atlas\n- **Author:** Devon Brooks\n\n"
                    "## Proposal\nConfigure GitHub Actions to **automatically deploy all merges to main directly "
                    "to production on Friday afternoons (13:00-20:00 UTC) with zero manual SRE sign-off**."
                )
                st.session_state.ingest_project_hint = "Project Atlas"
                st.session_state.ingest_author_hint = "Devon Brooks"
                st.rerun()

        h_c1, h_c2 = st.columns(2)
        with h_c1:
            st.session_state.ingest_project_hint = st.text_input(
                "Project / Dept Hint",
                value=st.session_state.ingest_project_hint,
                placeholder="Optional",
            )
        with h_c2:
            st.session_state.ingest_author_hint = st.text_input(
                "Author Hint",
                value=st.session_state.ingest_author_hint,
                placeholder="Optional",
            )

        st.session_state.ingest_text_draft = st.text_area(
            "Or Paste Document / SOP / Incident Note",
            value=st.session_state.ingest_text_draft,
            height=210,
            placeholder="Paste text here...",
        )

        if st.button("Ingest & Analyze Memory", type="primary", width="stretch"):
            if uploaded_file is None and not st.session_state.ingest_text_draft.strip():
                st.warning("Upload a PDF/MD/TXT/CSV file or paste document text first.")
            else:
                with st.spinner("Extracting entities, checking conflicts (qwen3.5-397b), and scanning radar..."):
                    try:
                        f_bytes = uploaded_file.read() if uploaded_file is not None else None
                        f_name = uploaded_file.name if uploaded_file is not None else None
                        ingest_res = echo_engine.ingest_document(
                            file_bytes=f_bytes,
                            filename=f_name,
                            raw_text=st.session_state.ingest_text_draft.strip() or None,
                            project=st.session_state.ingest_project_hint.strip() or None,
                            author=st.session_state.ingest_author_hint.strip() or None,
                            role=None if role_filter == "All Roles" else role_filter,
                            workspace_config=workspace_config,
                        )
                        st.session_state.last_ingest = ingest_res
                        st.success("Memory ingested and indexed.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Ingestion failed: {exc}")

    with right_col:
        st.subheader("Ingestion Analysis & Conflict Alerts")
        res = st.session_state.last_ingest
        if not res:
            st.info(
                "Upload a file (`.pdf`, `.md`, `.txt`, `.csv`) or click **Load Doc #12: Atlas Latency** on the left to test live extraction, conflict detection, and automatic Forgotten Knowledge matching."
            )
        else:
            alert = res.get("conflict_alert", {})
            status = (alert.get("status") or "NEW").upper()
            banner_cls = {
                "CONFLICT": "echo-conflict",
                "SUPERSEDES": "echo-supersedes",
                "EXTENDS": "echo-extends",
                "NEW": "echo-new",
            }.get(status, "echo-new")

            st.markdown(
                f"""
                <div class="echo-banner {banner_cls}">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <strong>{_esc(status)} — {_esc(alert.get('target_title') or 'New Organizational Memory')}</strong>
                        <span style="font-size:11px;text-transform:uppercase;">Severity: {_esc(alert.get('severity', 'none'))}</span>
                    </div>
                    <p style="margin-top:8px;font-size:13px;">{_esc(alert.get('explanation', ''))}</p>
                    <p style="margin-top:6px;font-size:12px;opacity:0.9;"><strong>Action:</strong> {_esc(alert.get('recommended_action', ''))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fk_matches = (res.get("forgotten_knowledge") or {}).get("matches", [])
            if fk_matches:
                st.markdown("#### Auto-Triggered Forgotten Knowledge Matches")
                for m in fk_matches:
                    pct = int(round((m.get("similarity_score") or 0.85) * 100))
                    st.markdown(
                        f"""
                        <div class="echo-radar-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span style="font-size:12px;color:#67e8f9;font-weight:600;">{_esc(m.get('source_project'))} → {_esc(m.get('target_project'))}</span>
                                <span class="echo-pill pill-low">{pct}% Match</span>
                            </div>
                            <div style="font-size:15px;font-weight:700;color:#fff;margin-top:6px;">{_esc(m.get('headline'))}</div>
                            <p style="font-size:13px;color:#cbd5e1;margin-top:4px;">{_esc(m.get('why_it_matters'))}</p>
                            <p style="font-size:12px;color:#6ee7b7;margin-top:6px;"><strong>Recommended Fix:</strong> {_esc(m.get('recommended_action'))}</p>
                            <code style="font-size:11px;color:#67e8f9;">{_esc(m.get('citation'))}</code>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            with st.expander("Extracted Structured JSON & Categories", expanded=True):
                ext = res.get("extracted", {})
                st.markdown(f"**Title:** {ext.get('title')}  |  **Project:** `{ext.get('project')}`  |  **Date:** `{ext.get('date')}`")
                st.write(ext.get("summary", ""))
                if ext.get("category_highlights"):
                    st.markdown("**Category Highlights:**")
                    for cat, items in ext["category_highlights"].items():
                        st.markdown(f"- **{cat}:** " + "; ".join(items))
                st.json(ext)

    st.divider()
    st.markdown("#### Active Organizational Conflicts Watchlist")
    seen_pairs: set[tuple[str, str]] = set()
    conflict_cards = []
    for m in memories:
        for c in m.get("conflicts_with") or []:
            pair = tuple(sorted((m["id"], c["memory_id"])))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                conflict_cards.append((m, c))
    if not conflict_cards:
        st.caption("No active policy conflicts in the current role/workspace scope.")
    else:
        for m, c in conflict_cards:
            st.error(f"**{m['title']}** ({m['date']}) vs. **{c['title']}** — {c['reason']}")

# ==================== TAB 2: ASK ECHO CHAT ====================
with tab2:
    st.subheader("Ask Echo — Strictly Grounded Q&A")
    st.caption(
        f"Organization: **{st.session_state.ws_org_name}** | Tone: **{st.session_state.ws_tone}** | "
        "Citations use `[Doc Title | Date]`. Unverified questions trigger exact refusal."
    )

    # 3 One-Click Preset Demo Buttons above the Ask Echo chat box
    p1, p2, p3 = st.columns(3)
    preset_question: str | None = None
    with p1:
        if st.button("Preset 1: Beacon Evolution (REST → WS → SSE)", width="stretch"):
            preset_question = "How did Project Beacon's real-time notification transport evolve, and what should we use today?"
    with p2:
        if st.button("Preset 2: Friday Deploy Policy & Conflicts", width="stretch"):
            preset_question = "What is NovaPay's production deployment policy for Fridays, and are there any conflicts?"
    with p3:
        if st.button("Preset 3: Unverified Refusal Test", width="stretch"):
            preset_question = "What is NovaPay's 2027 IPO stock ticker symbol and Q4 dividend payout?"

    for entry in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(entry["question"])
        with st.chat_message("assistant"):
            if entry.get("refused"):
                st.warning(entry["answer"])
            else:
                st.markdown(entry["answer"])
                sources = entry.get("sources") or []
                if sources:
                    with st.expander(f"Verified Source Citations ({len(sources)})"):
                        for src in sources:
                            st.markdown(
                                f"- **[{src['title']} | {src['date']}]** · `{src['project']}` · `{src['lifecycle_status']}`\n"
                                f"  {src['summary']}"
                            )

    typed_question = st.chat_input(f"Ask anything about {st.session_state.ws_org_name}'s verified memory...")
    active_question = preset_question or typed_question

    if active_question:
        with st.chat_message("user"):
            st.markdown(active_question)
        with st.chat_message("assistant"):
            with st.spinner("Querying verified organizational memory (deepseek-v4-flash)..."):
                ans_payload = echo_engine.ask_echo(
                    active_question,
                    role=role_filter,
                    workspace_config=workspace_config,
                )
            if ans_payload.get("refused"):
                st.warning(ans_payload["answer"])
            else:
                st.markdown(ans_payload["answer"])
                sources = ans_payload.get("sources") or []
                if sources:
                    with st.expander(f"Verified Source Citations ({len(sources)})"):
                        for src in sources:
                            st.markdown(
                                f"- **[{src['title']} | {src['date']}]** · `{src['project']}` · `{src['lifecycle_status']}`\n"
                                f"  {src['summary']}"
                            )
        st.session_state.chat_history.append(ans_payload)

# ==================== TAB 3: RADAR & PRE-DECISION SIMULATOR ====================
with tab3:
    radar_mode = st.radio(
        "Select Intelligence Mode",
        options=["Troubleshoot Current Issue", "Pre-Decision Risk Check ('Deja-Vu' Simulator)"],
        horizontal=True,
    )

    if radar_mode == "Troubleshoot Current Issue":
        st.subheader("Forgotten Knowledge Radar")
        st.caption("Surface proven fixes, historical incidents, and hidden lessons from sibling teams.")

        rc1, rc2 = st.columns([3, 7])
        with rc1:
            radar_proj = st.text_input("Current Project / Dept", placeholder="e.g. Project Atlas")
        with rc2:
            radar_ctx = st.text_input(
                "Current Issue or Context (leave blank for Organization-Wide Scan)",
                placeholder="e.g. Checkout p99 latency spikes with PostgreSQL connection pool timeouts and cache stampedes",
            )

        if st.button("Run Forgotten Knowledge Radar", type="primary"):
            with st.spinner("Scanning organizational history (deepseek-v4-flash)..."):
                st.session_state.radar_result = echo_engine.discover_forgotten_knowledge(
                    context=radar_ctx.strip() or None,
                    project=radar_proj.strip() or None,
                    role=role_filter,
                    workspace_config=workspace_config,
                )

        rr = st.session_state.radar_result
        if rr:
            if rr.get("scan_summary"):
                st.info(rr["scan_summary"])
            matches = rr.get("matches") or []
            if not matches:
                st.caption("No cross-project matches surfaced for this context.")
            else:
                for m in matches:
                    pct = int(round((m.get("similarity_score") or 0.85) * 100))
                    st.markdown(
                        f"""
                        <div class="echo-radar-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span style="font-size:12px;color:#67e8f9;font-weight:600;">{_esc(m.get('source_project'))} → {_esc(m.get('target_project'))}</span>
                                <span class="echo-pill pill-low">{pct}% Match</span>
                            </div>
                            <div style="font-size:16px;font-weight:700;color:#fff;margin-top:6px;">{_esc(m.get('headline'))}</div>
                            <p style="font-size:13px;color:#cbd5e1;margin-top:4px;">{_esc(m.get('why_it_matters'))}</p>
                            <p style="font-size:12px;color:#6ee7b7;margin-top:6px;"><strong>Proven Fix / Action:</strong> {_esc(m.get('recommended_action'))}</p>
                            <code style="font-size:11px;color:#67e8f9;">{_esc(m.get('citation'))}</code>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
    else:
        st.subheader("Pre-Decision 'Deja-Vu' Risk Simulator")
        st.caption(
            "Paste a proposed policy, SOP, or architecture change BEFORE approving it. "
            "`qwen3.5-397b` checks for historical failures, policy conflicts, and forgotten lessons."
        )

        sc1, sc2 = st.columns([3, 7])
        with sc1:
            sim_proj = st.text_input("Proposing Project / Dept", value="Project Atlas")
        with sc2:
            if st.button("Load Sample Risky Proposal"):
                st.session_state.sim_draft = (
                    "Proposal: To accelerate Q2 checkout conversion, Project Atlas will increase PostgreSQL "
                    "max_connections directly to 2500 without PgBouncer, cache merchant_config with a flat "
                    "300s TTL (no jitter), and allow automated Friday afternoon production deploys without SRE approval."
                )
                st.rerun()

        st.session_state.sim_draft = st.text_area(
            "Proposal / SOP / Policy Draft to Stress-Test",
            value=st.session_state.sim_draft,
            height=170,
            placeholder="Paste proposal or SOP before approval...",
        )

        if st.button("Run Pre-Decision Risk Check", type="primary"):
            if not st.session_state.sim_draft.strip():
                st.warning("Paste a proposal or SOP first.")
            else:
                with st.spinner("Simulating pre-decision risk against organizational memory (qwen3.5-397b)..."):
                    st.session_state.sim_result = echo_engine.simulate_pre_decision_risk(
                        st.session_state.sim_draft,
                        project_or_dept=sim_proj.strip() or None,
                        role=role_filter,
                        workspace_config=workspace_config,
                    )

        sr = st.session_state.sim_result
        if sr:
            lvl = (sr.get("risk_level") or "MEDIUM").upper()
            pill_cls = "pill-high" if lvl == "HIGH" else "pill-medium" if lvl == "MEDIUM" else "pill-low"
            st.markdown(
                f"""
                <div class="echo-banner {'echo-conflict' if lvl == 'HIGH' else 'echo-supersedes' if lvl == 'MEDIUM' else 'echo-new'}">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <strong>Pre-Decision Simulation Complete ({sr.get('checked_memories', 0)} memories checked)</strong>
                        <span class="echo-pill {pill_cls}">RISK LEVEL: {lvl}</span>
                    </div>
                    <p style="margin-top:8px;font-size:13px;">{_esc(sr.get('risk_summary', ''))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            col_p, col_h = st.columns(2)
            with col_p:
                st.markdown("##### Policy Conflicts Detected")
                if not sr.get("policy_conflicts"):
                    st.caption("No direct policy conflicts detected.")
                for pc in sr.get("policy_conflicts") or []:
                    st.error(f"**{pc['citation']}**\n\n{pc['conflict_reason']}")

            with col_h:
                st.markdown("##### Historical Failures & Forgotten Lessons")
                if not sr.get("historical_failures_and_lessons"):
                    st.caption("No matching historical failures found.")
                for hl in sr.get("historical_failures_and_lessons") or []:
                    st.warning(
                        f"**{hl['citation']}**\n\n"
                        f"- **Past Lesson:** {hl['lesson']}\n"
                        f"- **Proven Mitigation:** {hl['mitigation']}"
                    )

            if sr.get("approval_conditions"):
                st.markdown("##### Required Conditions Before Approval")
                for cond in sr["approval_conditions"]:
                    st.markdown(f"- {cond}")

# ==================== TAB 4: ONBOARDING & EXECUTIVE BRIEF ====================
with tab4:
    st.subheader("1-Click Onboarding & Executive Brief Generator")
    st.caption(
        "Compiles Active Decisions, Superseded History + Reasoning, Unresolved Conflicts, "
        "and Lessons Learned into a downloadable Markdown brief."
    )

    brief_options = ["All Projects (Organization-Wide)", *projects]
    selected_brief_scope = st.selectbox("Select Project or Department", options=brief_options)

    if st.button("Generate Onboarding Brief", type="primary"):
        scope_arg = "All Projects" if selected_brief_scope.startswith("All Projects") else selected_brief_scope
        with st.spinner(f"Compiling grounded brief for {selected_brief_scope}..."):
            st.session_state.onboarding_brief = echo_engine.generate_onboarding_brief(
                scope_arg,
                role=role_filter,
                workspace_config=workspace_config,
            )

    ob = st.session_state.onboarding_brief
    if ob:
        slug = re.sub(r"[^a-z0-9]+", "-", ob["project_or_dept"].lower()).strip("-") or "echo"
        st.download_button(
            label="Download Brief (.md)",
            data=ob["markdown"],
            file_name=f"{slug}-onboarding-brief.md",
            mime="text/markdown",
            type="primary",
        )
        st.markdown("---")
        st.markdown(ob["markdown"])

def _sanitize_mermaid_label(text: Any, max_len: int = 40) -> str:
    """Strip unsafe Mermaid characters and newlines, then truncate to max_len."""
    raw = "" if text is None else str(text)
    raw = raw.replace("&", " and ")
    cleaned = re.sub(r'["\'()\[\]{}|<>;\\\r\n\t]+', " ", raw)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned or "Item"


def _build_safe_mermaid_map(memories_list: list[dict[str, Any]]) -> str:
    """Generate a Mermaid v11 flowchart LR with safe alphanumeric IDs and sanitized labels."""
    if not memories_list:
        return 'flowchart LR\n    doc_0["No memories in current scope"]'

    lines: list[str] = [
        "flowchart LR",
        "    classDef activeNode fill:#0f2922,stroke:#10b981,stroke-width:2px,color:#ecfdf5",
        "    classDef supersededNode fill:#2b1f09,stroke:#f59e0b,stroke-width:2px,color:#fef3c7",
        "    classDef conflictNode fill:#311018,stroke:#ef4444,stroke-width:2.5px,color:#ffe4e6",
    ]

    sorted_mems = sorted(memories_list, key=lambda x: x.get("date") or "")
    id_to_node: dict[str, str] = {}
    for idx, m in enumerate(sorted_mems):
        raw_id = str(m.get("id") or "")
        if raw_id:
            id_to_node[raw_id] = f"doc_{idx}"

    by_project: dict[str, list[dict[str, Any]]] = {}
    for m in sorted_mems:
        by_project.setdefault(m.get("project") or "General", []).append(m)

    class_lines: list[str] = []
    for proj_idx, (proj, proj_mems) in enumerate(by_project.items()):
        sg_id = f"proj_{proj_idx}"
        sg_label = _sanitize_mermaid_label(proj, 40)
        lines.append(f'    subgraph {sg_id}["{sg_label}"]')
        for m in proj_mems:
            raw_id = str(m.get("id") or "")
            nid = id_to_node.get(raw_id)
            if not nid:
                continue
            title_lbl = _sanitize_mermaid_label(m.get("title") or raw_id, 40)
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
            lbl = _sanitize_mermaid_label("SUPERSEDED BY", 40)
            lines.append(f"    {src} -.->|{lbl}| {dst}")
            edge_styles.append(f"    linkStyle {edge_idx} stroke:#f59e0b,stroke-width:2px")
            edge_idx += 1

        rel = m.get("relationship") or {}
        rel_status = (rel.get("status") or "").upper()
        rel_target = str(rel.get("target_id") or "")
        if rel_status == "EXTENDS" and rel_target and rel_target in id_to_node:
            dst = id_to_node[rel_target]
            lbl = _sanitize_mermaid_label("EXTENDS", 40)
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
                    lbl = _sanitize_mermaid_label("CONFLICT", 40)
                    lines.append(f"    {src} ==>|{lbl}| {dst}")
                    edge_styles.append(f"    linkStyle {edge_idx} stroke:#ef4444,stroke-width:3px")
                    edge_idx += 1

    lines.extend(edge_styles)
    return "\n".join(lines)


# ==================== TAB 5: VISUAL MEMORY MAP, TIMELINE & EVAL ====================
with tab5:
    st.subheader("Visual Memory Map (Live Mermaid.js Graph)")
    st.caption(
        "Nodes colored by lifecycle (`ACTIVE` green, `SUPERSEDED` amber, `CONFLICTING` red); "
        "edges color-coded for `EXTENDS` (indigo), `SUPERSEDED BY` (amber dashed), and `CONFLICT` (red thick)."
    )

    mermaid_code = _build_safe_mermaid_map(memories)
    mermaid_json = json.dumps(mermaid_code)
    mermaid_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        body {{
          margin: 0;
          padding: 12px;
          background-color: #0b1120;
          color: #e2e8f0;
          font-family: Inter, system-ui, sans-serif;
        }}
        #mermaid-container {{
          width: 100%;
          min-height: 440px;
          display: flex;
          justify-content: center;
          align-items: flex-start;
          overflow-x: auto;
        }}
        #mermaid-container svg {{
          max-width: 100%;
          height: auto;
        }}
        #mermaid-error {{
          color: #fda4af;
          font-size: 12px;
          white-space: pre-wrap;
        }}
      </style>
    </head>
    <body>
      <div id="mermaid-container">Waiting for Visual Memory Map layout...</div>
      <div id="mermaid-error"></div>
      <script type="module">
        import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
        const diagramSource = {mermaid_json};
        mermaid.initialize({{
          startOnLoad: false,
          theme: 'dark',
          securityLevel: 'loose',
          suppressErrorRendering: true,
          flowchart: {{ useMaxWidth: true, htmlLabels: false, curve: 'linear' }}
        }});

        const container = document.getElementById('mermaid-container');
        const errBox = document.getElementById('mermaid-error');
        let rendered = false;
        let rendering = false;

        async function renderWhenVisible() {{
          if (rendered || rendering) return;
          const rect = container.getBoundingClientRect();
          if (rect.width < 40) return;

          rendering = true;
          try {{
            await mermaid.parse(diagramSource);
            const graphId = 'echoMemoryGraph_' + Math.random().toString(36).slice(2, 9);
            const {{ svg }} = await mermaid.render(graphId, diagramSource);
            container.innerHTML = svg;
            errBox.textContent = '';
            rendered = true;
            if (pollId) clearInterval(pollId);
            resizeObs.disconnect();
            interObs.disconnect();
          }} catch (err) {{
            container.textContent = '';
            errBox.textContent = 'Mermaid render error: ' + (err?.message || err);
          }} finally {{
            rendering = false;
          }}
        }}

        const resizeObs = new ResizeObserver(() => renderWhenVisible());
        resizeObs.observe(document.body);
        resizeObs.observe(container);

        const interObs = new IntersectionObserver(() => renderWhenVisible());
        interObs.observe(container);

        const pollId = setInterval(() => {{
          if (rendered) {{
            clearInterval(pollId);
            return;
          }}
          renderWhenVisible();
        }}, 200);

        renderWhenVisible();
      </script>
    </body>
    </html>
    """
    components.html(mermaid_html, height=500, scrolling=True)

    with st.expander("Inspect Raw Mermaid Graph Definition"):
        st.code(mermaid_code, language="mermaid")

    st.divider()

    col_tl, col_ev = st.columns([6, 6], gap="large")
    with col_tl:
        st.subheader("Memory Timeline")
        status_pick = st.selectbox(
            "Filter by Lifecycle Status",
            options=["ALL", "ACTIVE", "SUPERSEDED", "CONFLICTING"],
        )
        filtered_tl = [
            m for m in memories
            if status_pick == "ALL" or m.get("lifecycle_status") == status_pick
        ]
        for m in filtered_tl:
            st_lbl = m.get("lifecycle_status", "ACTIVE")
            with st.expander(f"[{st_lbl}] {m['title']} ({m['date']} · {m['project']})"):
                st.markdown(f"**Author:** {m.get('author')} | **Type:** `{m.get('doc_type')}` | **ID:** `{m.get('id')}`")
                st.write(m.get("summary", ""))
                if m.get("superseded_by"):
                    st.warning(f"Superseded by `{m['superseded_by']}`")
                if m.get("conflicts_with"):
                    for cw in m["conflicts_with"]:
                        st.error(f"Conflicts with `{cw['title']}`: {cw['reason']}")
                st.code((m.get("raw_text") or "")[:1500], language="markdown")

    with col_ev:
        st.subheader("AI Evaluation Metrics (10-Case Suite)")
        if st.button("Run 10-Case Evaluation (qwen3.5-397b)", type="primary"):
            with st.spinner("Running 10-case benchmark and grading with qwen3.5-397b..."):
                eval_data = echo_engine.run_evaluation()
                st.success(f"Evaluation complete: {eval_data['passed']}/{eval_data['total']} passed ({eval_data['overall_score']}%)")

        if eval_data:
            ec1, ec2, ec3 = st.columns(3)
            ec1.metric("Overall Score", f"{eval_data.get('overall_score')}%")
            ec2.metric("Pass Rate", f"{eval_data.get('pass_rate')}%")
            ec3.metric("Passed / Total", f"{eval_data.get('passed')} / {eval_data.get('total')}")

            rows = [
                {
                    "ID": c["id"],
                    "Case": c["name"],
                    "Category": c["category"],
                    "Pass": "PASS" if c["passed"] else "FAIL",
                    "Score": c["score"],
                    "Details": c["details"],
                }
                for c in eval_data.get("cases", [])
            ]
            st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.info("Click **Run 10-Case Evaluation** to generate `eval_results.json`.")
