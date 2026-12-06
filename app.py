"""Project Echo — Organizational Memory OS (Executive SaaS UI/UX)."""

from __future__ import annotations

import html
import json
import re
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

import echo_engine

st.set_page_config(
    page_title="Project Echo — Company Memory & Decision Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "Home & Overview",
    "Ask Echo",
    "Add & Check Docs",
    "Risk & Lesson Finder",
    "Team Briefs",
    "Knowledge Map & Quality",
]

# ---------------------------------------------------------------------------
# Comprehensive Modern Dark SaaS Design System (CSS)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --bg-canvas: #060913;
        --bg-surface: #0d1424;
        --bg-elevated: #121b30;
        --border-subtle: rgba(148, 163, 184, 0.14);
        --border-hover: rgba(99, 102, 241, 0.45);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --accent-indigo: #6366f1;
        --accent-cyan: #06b6d4;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    .stApp {
        background:
            radial-gradient(900px 420px at 15% -5%, rgba(79, 70, 229, 0.16), transparent 60%),
            radial-gradient(700px 380px at 90% 0%, rgba(6, 182, 212, 0.10), transparent 55%),
            var(--bg-canvas);
        color: #e2e8f0;
    }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    [data-testid="stDeployButton"] { display: none; }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* ---- Sidebar Shell & Nav Rail ---- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1020 0%, #070b15 100%);
        border-right: 1px solid var(--border-subtle);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem;
    }

    /* Style sidebar radio as sleek app navigation links */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 6px;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(15, 23, 42, 0.45);
        border: 1px solid rgba(148, 163, 184, 0.10);
        border-radius: 12px;
        padding: 9px 12px !important;
        margin: 0 !important;
        transition: all 0.18s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(99, 102, 241, 0.12);
        border-color: rgba(99, 102, 241, 0.35);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.28), rgba(6, 182, 212, 0.14));
        border-color: rgba(99, 102, 241, 0.65);
        box-shadow: 0 4px 14px rgba(79, 70, 229, 0.18);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
        font-size: 13.5px !important;
        font-weight: 600 !important;
        color: #e2e8f0 !important;
    }

    /* ---- Inputs, Textareas, Selectboxes, Dropzone ---- */
    .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div,
    .stMultiSelect [data-baseweb="select"] > div {
        background-color: #0b1222 !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 12px !important;
        color: #f1f5f9 !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.22) !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.8), rgba(11, 17, 32, 0.9)) !important;
        border: 1.5px dashed rgba(99, 102, 241, 0.45) !important;
        border-radius: 16px !important;
        padding: 18px !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #22d3ee !important;
        background: rgba(15, 23, 42, 0.95) !important;
    }

    /* ---- Buttons ---- */
    .stButton > button, .stDownloadButton > button {
        border-radius: 11px !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        padding: 0.5rem 1rem !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        background: rgba(18, 27, 48, 0.85) !important;
        color: #e2e8f0 !important;
        transition: transform 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-1px);
        border-color: rgba(99, 102, 241, 0.6) !important;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.45);
    }
    .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 60%, #0ea5e9 140%) !important;
        border: none !important;
        color: #ffffff !important;
        box-shadow: 0 6px 18px rgba(79, 70, 229, 0.35) !important;
    }

    /* ---- Expanders & Chat ---- */
    [data-testid="stExpander"] {
        background: rgba(13, 20, 36, 0.72) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 14px !important;
    }
    [data-testid="stChatMessage"] {
        background: rgba(13, 20, 36, 0.82) !important;
        border: 1px solid var(--border-subtle);
        border-radius: 16px !important;
        padding: 14px 18px !important;
        margin-bottom: 10px !important;
    }

    /* ---- Custom Executive Cards ---- */
    .echo-topbar {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        background: rgba(13, 20, 36, 0.78);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 12px 18px;
        margin-bottom: 20px;
    }
    .echo-topbar-title {
        font-size: 16px;
        font-weight: 700;
        color: #f8fafc;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .echo-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 9999px;
        padding: 4px 11px;
        font-size: 12px;
        color: #cbd5e1;
        font-weight: 500;
    }
    .echo-chip-indigo {
        background: rgba(99, 102, 241, 0.16);
        border-color: rgba(99, 102, 241, 0.38);
        color: #c7d2fe;
    }

    .echo-hero-card {
        background: linear-gradient(135deg, rgba(23, 33, 58, 0.92) 0%, rgba(12, 18, 34, 0.96) 100%);
        border: 1px solid rgba(99, 102, 241, 0.25);
        border-radius: 20px;
        padding: 26px 28px;
        margin-bottom: 20px;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.32);
    }
    .echo-hero-h1 {
        font-size: 28px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #ffffff;
        margin: 0 0 8px 0;
    }
    .echo-hero-p {
        font-size: 14.5px;
        color: #cbd5e1;
        line-height: 1.6;
        max-width: 780px;
        margin: 0;
    }

    .echo-kpi {
        background: linear-gradient(160deg, rgba(18, 27, 48, 0.95) 0%, rgba(11, 17, 32, 0.96) 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 16px 18px;
        position: relative;
        overflow: hidden;
    }
    .echo-kpi::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: var(--accent, #6366f1);
    }
    .echo-kpi-label {
        font-size: 12px;
        color: #94a3b8;
        font-weight: 600;
    }
    .echo-kpi-val {
        font-size: 30px;
        font-weight: 800;
        color: #f8fafc;
        margin-top: 6px;
        line-height: 1.1;
    }
    .echo-kpi-sub {
        font-size: 11.5px;
        color: #64748b;
        margin-top: 6px;
    }

    .echo-action-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 18px 20px 10px 20px;
        min-height: 132px;
    }
    .echo-action-title {
        font-size: 15.5px;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 6px;
    }
    .echo-action-desc {
        font-size: 13px;
        color: #94a3b8;
        line-height: 1.5;
    }

    .echo-surface {
        background: rgba(13, 20, 36, 0.85);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }
    .echo-empty-box {
        background: rgba(13, 20, 36, 0.55);
        border: 1.5px dashed rgba(148, 163, 184, 0.22);
        border-radius: 18px;
        padding: 36px 26px;
        text-align: center;
        color: #94a3b8;
    }

    .echo-banner {
        border-radius: 16px;
        padding: 18px 20px;
        margin: 6px 0 14px 0;
        border: 1px solid;
    }
    .echo-conflict {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.36), rgba(69, 10, 10, 0.48));
        border-color: rgba(248, 113, 113, 0.55);
        color: #ffe4e6;
    }
    .echo-supersedes {
        background: linear-gradient(135deg, rgba(120, 53, 15, 0.36), rgba(69, 26, 3, 0.48));
        border-color: rgba(251, 191, 36, 0.55);
        color: #fef3c7;
    }
    .echo-extends {
        background: linear-gradient(135deg, rgba(49, 46, 129, 0.36), rgba(30, 27, 75, 0.48));
        border-color: rgba(129, 140, 248, 0.55);
        color: #e0e7ff;
    }
    .echo-new {
        background: linear-gradient(135deg, rgba(6, 78, 59, 0.34), rgba(2, 44, 34, 0.48));
        border-color: rgba(52, 211, 153, 0.50);
        color: #d1fae5;
    }

    .echo-radar-card {
        background: linear-gradient(145deg, rgba(8, 51, 68, 0.45), rgba(13, 20, 36, 0.90));
        border: 1px solid rgba(34, 211, 238, 0.35);
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 12px;
    }

    .echo-pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .pill-high { background: rgba(239, 68, 68, 0.22); color: #fda4af; border: 1px solid rgba(239, 68, 68, 0.45); }
    .pill-medium { background: rgba(245, 158, 11, 0.22); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.45); }
    .pill-low { background: rgba(16, 185, 129, 0.22); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.45); }

    .echo-legend {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 12px;
    }
    .echo-legend-item {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: rgba(13, 20, 36, 0.85);
        border: 1px solid var(--border-subtle);
        border-radius: 9999px;
        padding: 5px 13px;
        font-size: 12px;
        color: #cbd5e1;
    }
    .dot { width: 9px; height: 9px; border-radius: 9999px; display: inline-block; }
</style>
""",
    unsafe_allow_html=True,
)


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val))


def _friendly_status_label(status: str) -> str:
    return {
        "ACTIVE": "Current & Active",
        "SUPERSEDED": "Outdated (Replaced)",
        "CONFLICTING": "Conflict Detected",
        "CONFLICT": "Conflict Detected",
        "SUPERSEDES": "Replaces Older Rule",
        "EXTENDS": "Builds on Existing Info",
        "NEW": "New Knowledge Saved",
    }.get((status or "ACTIVE").upper(), str(status))


def _go_to_page(page_name: str) -> None:
    if page_name in PAGES:
        st.session_state.nav_page = page_name


def _init_session_state() -> None:
    store = echo_engine.load_store()
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = PAGES[0]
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
# Sidebar: Brand Rail, Clean Page Navigation & Unified Workspace Setup
# ---------------------------------------------------------------------------
with st.sidebar:
    health = echo_engine.get_health()
    status_dot = "#10b981" if health["api_configured"] else "#f59e0b"
    status_txt = "AI Assistant Ready" if health["api_configured"] else "API Key Needed"

    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:12px;padding:4px 2px 14px 2px;">
            <div style="width:40px;height:40px;border-radius:12px;
                background:linear-gradient(135deg,#4f46e5,#06b6d4);
                display:flex;align-items:center;justify-content:center;
                box-shadow:0 6px 18px rgba(79,70,229,0.35);">
                <svg width="22" height="22" fill="none" viewBox="0 0 24 24" stroke="white" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v18m9-9H3m15.364-6.364l-12.728 12.728m0-12.728l12.728 12.728" />
                </svg>
            </div>
            <div>
                <div style="font-size:17px;font-weight:800;color:#ffffff;letter-spacing:-0.01em;">Project Echo</div>
                <div style="font-size:11.5px;color:#94a3b8;display:flex;align-items:center;gap:6px;">
                    <span style="width:7px;height:7px;border-radius:9999px;background:{status_dot};display:inline-block;"></span>
                    {status_txt}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#64748b;margin-bottom:6px;'>Workspace Pages</div>", unsafe_allow_html=True)
    st.radio(
        "Navigation",
        options=PAGES,
        key="nav_page",
        label_visibility="collapsed",
    )

    st.divider()

    with st.expander("Company & Role Settings", expanded=False):
        preset_keys = list(echo_engine.INDUSTRY_PRESETS.keys())
        current_idx = (
            preset_keys.index(st.session_state.ws_industry)
            if st.session_state.ws_industry in preset_keys
            else preset_keys.index("Custom")
        )
        st.selectbox(
            "Industry Template",
            options=preset_keys,
            index=current_idx,
            key="ws_industry_selector",
            on_change=_on_industry_preset_change,
        )

        st.session_state.ws_org_name = st.text_input(
            "Company Name",
            value=st.session_state.ws_org_name,
        )

        st.session_state.ws_categories = st.multiselect(
            "Topics Echo Highlights",
            options=echo_engine.ALL_KNOWLEDGE_CATEGORIES,
            default=st.session_state.ws_categories,
        )

        tone_labels = {
            "Strict Audit": "Detailed (with exact policy quotes)",
            "Executive Summary": "Short Executive Summary",
        }
        st.session_state.ws_tone = st.radio(
            "Answer Style",
            options=echo_engine.ANSWER_TONES,
            format_func=lambda x: tone_labels.get(x, x),
            index=echo_engine.ANSWER_TONES.index(st.session_state.ws_tone)
            if st.session_state.ws_tone in echo_engine.ANSWER_TONES
            else 0,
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
            "View As Role",
            options=all_role_opts,
            index=role_idx,
        )

    with st.expander("Switch Sample Industry", expanded=False):
        st.caption("Try Echo with any custom company and industry (creates 3 interconnected sample docs).")
        demo_ind = st.text_input(
            "Sample Industry",
            value=st.session_state.ws_industry,
            placeholder="e.g. Healthcare, Retail, Logistics",
        )
        demo_org = st.text_input(
            "Sample Company",
            value=st.session_state.ws_org_name,
            placeholder="e.g. Meridian Health",
        )
        if st.button("Generate 3-Doc Demo", type="primary", width="stretch"):
            with st.spinner(f"Building sample workspace for {demo_org}..."):
                try:
                    workspace_cfg_gen = {
                        "industry": demo_ind,
                        "org_name": demo_org,
                        "categories": st.session_state.ws_categories or echo_engine.ALL_KNOWLEDGE_CATEGORIES,
                        "tone": st.session_state.ws_tone,
                    }
                    gen_res = echo_engine.generate_custom_industry_workspace(
                        demo_ind,
                        demo_org,
                        workspace_config=workspace_cfg_gen,
                    )
                    st.session_state.ws_industry = demo_ind
                    st.session_state.ws_org_name = demo_org
                    st.session_state.chat_history = []
                    st.session_state.last_ingest = None
                    st.session_state.radar_result = None
                    st.session_state.sim_result = None
                    st.session_state.onboarding_brief = None
                    st.success(f"Created {gen_res['generated_count']} docs for {demo_org}!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not generate demo: {exc}")

    if st.button("Reset to NovaPay Demo (11 Docs)", width="stretch"):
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
        st.success("Restored NovaPay demo (11 documents).")
        st.rerun()


# ---------------------------------------------------------------------------
# Shared Data & Compact Context Top Bar
# ---------------------------------------------------------------------------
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

active_page = st.session_state.nav_page
tone_short = "Detailed Audit" if st.session_state.ws_tone == "Strict Audit" else "Executive Summary"

st.markdown(
    f"""
    <div class="echo-topbar">
        <div class="echo-topbar-title">
            <span>{_esc(active_page)}</span>
            <span class="echo-chip echo-chip-indigo">{_esc(st.session_state.ws_org_name)}</span>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
            <span class="echo-chip">{_esc(st.session_state.ws_industry)}</span>
            <span class="echo-chip">Role: <strong>{_esc(role_filter)}</strong></span>
            <span class="echo-chip">Docs: <strong>{counts.get('total', 0)}</strong></span>
            <span class="echo-chip" style="border-color:{'rgba(244,63,94,0.45);color:#fda4af;' if counts.get('conflicting', 0) > 0 else 'rgba(16,185,129,0.4);color:#6ee7b7;'}">
                Conflicts: <strong>{counts.get('conflicting', 0)}</strong>
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def _render_conflict_cards() -> None:
    seen_pairs: set[tuple[str, str]] = set()
    conflict_cards = []
    for m in memories:
        for c in m.get("conflicts_with") or []:
            pair = tuple(sorted((m["id"], c["memory_id"])))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                conflict_cards.append((m, c))
    if not conflict_cards:
        st.success("No unresolved rule conflicts in your current view.")
        return
    for m, c in conflict_cards:
        st.markdown(
            f"""
            <div class="echo-banner echo-conflict" style="margin:8px 0;">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                    <strong style="font-size:14.5px;">{_esc(m['title'])} ({_esc(m['date'])}) &nbsp;vs.&nbsp; {_esc(c['title'])}</strong>
                    <span class="echo-pill pill-high">Needs Resolution</span>
                </div>
                <div style="font-size:13.5px;margin-top:6px;line-height:1.5;">{_esc(c['reason'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _sanitize_mermaid_label(text: Any, max_len: int = 40) -> str:
    raw = "" if text is None else str(text)
    raw = raw.replace("&", " and ")
    cleaned = re.sub(r'["\'()\[\]{}|<>;\\\r\n\t]+', " ", raw)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned or "Item"


def _build_safe_mermaid_map(memories_list: list[dict[str, Any]]) -> str:
    if not memories_list:
        return 'flowchart LR\n    doc_0["No documents in current view"]'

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
            lbl = _sanitize_mermaid_label("REPLACED BY", 40)
            lines.append(f"    {src} -.->|{lbl}| {dst}")
            edge_styles.append(f"    linkStyle {edge_idx} stroke:#f59e0b,stroke-width:2px")
            edge_idx += 1

        rel = m.get("relationship") or {}
        rel_status = (rel.get("status") or "").upper()
        rel_target = str(rel.get("target_id") or "")
        if rel_status == "EXTENDS" and rel_target and rel_target in id_to_node:
            dst = id_to_node[rel_target]
            lbl = _sanitize_mermaid_label("BUILDS ON", 40)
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


# ===========================================================================
# PAGE 1: HOME & OVERVIEW
# ===========================================================================
if active_page == "Home & Overview":
    st.markdown(
        f"""
        <div class="echo-hero-card">
            <h1 class="echo-hero-h1">Welcome to {_esc(st.session_state.ws_org_name)}'s Living Memory</h1>
            <p class="echo-hero-p">
                Never lose a hard-earned lesson or approve a conflicting rule again.
                Echo reads your company's documents, spots contradictions across teams, remembers what worked before,
                and answers questions strictly from verified records.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    avg_eval_str = (
        f"{eval_data.get('overall_score', 0):.0f}%"
        if eval_data and eval_data.get("overall_score") is not None
        else "Not Run"
    )
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.markdown(
        f"<div class='echo-kpi' style='--accent:#6366f1;'><div class='echo-kpi-label'>Saved Documents</div>"
        f"<div class='echo-kpi-val'>{counts.get('total', 0)}</div>"
        f"<div class='echo-kpi-sub'>In current role view</div></div>",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"<div class='echo-kpi' style='--accent:#10b981;'><div class='echo-kpi-label'>Current Rules & Decisions</div>"
        f"<div class='echo-kpi-val' style='color:#34d399'>{counts.get('active', 0)}</div>"
        f"<div class='echo-kpi-sub'>Active & verified</div></div>",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"<div class='echo-kpi' style='--accent:#f43f5e;'><div class='echo-kpi-label'>Conflicts to Resolve</div>"
        f"<div class='echo-kpi-val' style='color:#fb7185'>{counts.get('conflicting', 0)}</div>"
        f"<div class='echo-kpi-sub'>Clashing policies</div></div>",
        unsafe_allow_html=True,
    )
    k4.markdown(
        f"<div class='echo-kpi' style='--accent:#f59e0b;'><div class='echo-kpi-label'>Outdated / Replaced</div>"
        f"<div class='echo-kpi-val' style='color:#fbbf24'>{counts.get('superseded', 0)}</div>"
        f"<div class='echo-kpi-sub'>Saved for audit trail</div></div>",
        unsafe_allow_html=True,
    )
    k5.markdown(
        f"<div class='echo-kpi' style='--accent:#a855f7;'><div class='echo-kpi-label'>Accuracy Score</div>"
        f"<div class='echo-kpi-val' style='color:#c084fc'>{avg_eval_str}</div>"
        f"<div class='echo-kpi-sub'>10-test quality check</div></div>",
        unsafe_allow_html=True,
    )

    st.write("")
    st.markdown("#### Quick Actions")
    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            "<div class='echo-action-card'>"
            "<div class='echo-action-title'>Ask a Question</div>"
            "<div class='echo-action-desc'>Get fast, verified answers about company rules, past incidents, and current standards—with exact source links.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.button("Open Ask Echo →", type="primary", width="stretch", on_click=_go_to_page, args=("Ask Echo",))
    with a2:
        st.markdown(
            "<div class='echo-action-card'>"
            "<div class='echo-action-title'>Add & Check a Document</div>"
            "<div class='echo-action-desc'>Drop a PDF, Word note, Markdown, or CSV. Echo checks for rule conflicts and surfaces relevant past team fixes.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.button("Upload or Paste Doc →", width="stretch", on_click=_go_to_page, args=("Add & Check Docs",))
    with a3:
        st.markdown(
            "<div class='echo-action-card'>"
            "<div class='echo-action-title'>Check a Plan Before Approving</div>"
            "<div class='echo-action-desc'>Paste a new proposal or SOP change before signing off to catch hidden policy clashes or repeated mistakes.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.button("Run Risk Check →", width="stretch", on_click=_go_to_page, args=("Risk & Lesson Finder",))

    st.write("")
    col_home_l, col_home_r = st.columns([6, 6], gap="large")
    with col_home_l:
        st.markdown("#### Rule Conflicts Requiring Attention")
        _render_conflict_cards()

    with col_home_r:
        st.markdown("#### Recent Company Knowledge")
        for m in memories[:4]:
            st_lbl = _friendly_status_label(m.get("lifecycle_status", "ACTIVE"))
            st.markdown(
                f"""
                <div class="echo-surface" style="padding:14px 16px;margin-bottom:10px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                        <strong style="font-size:13.5px;color:#f8fafc;">{_esc(m['title'])}</strong>
                        <span style="font-size:11px;color:#94a3b8;white-space:nowrap;">{_esc(m['date'])}</span>
                    </div>
                    <div style="font-size:12px;color:#94a3b8;margin-top:3px;">{_esc(m['project'])} · {_esc(st_lbl)}</div>
                    <div style="font-size:12.5px;color:#cbd5e1;margin-top:6px;line-height:1.45;">{_esc((m.get('summary') or '')[:155])}...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ===========================================================================
# PAGE 2: ASK ECHO
# ===========================================================================
elif active_page == "Ask Echo":
    st.markdown(
        f"<div class='echo-surface' style='padding:14px 18px;'>"
        f"<strong style='color:#f8fafc;'>Strictly Verified Answers for {_esc(st.session_state.ws_org_name)}</strong>"
        f"<div style='font-size:12.5px;color:#94a3b8;margin-top:3px;'>"
        f"Style: <strong>{_esc(tone_short)}</strong> · Every fact cites its exact source document. If Echo doesn't have verified proof, it will clearly say so instead of guessing."
        f"</div></div>",
        unsafe_allow_html=True,
    )

    p1, p2, p3 = st.columns(3)
    preset_question: str | None = None
    with p1:
        if st.button("How do real-time alerts work today?", width="stretch"):
            preset_question = "How did Project Beacon's real-time notification transport evolve, and what should we use today?"
    with p2:
        if st.button("Can we deploy changes on Fridays?", width="stretch"):
            preset_question = "What is NovaPay's production deployment policy for Fridays, and are there any conflicts?"
    with p3:
        if st.button("Test: Ask about unverified info", width="stretch"):
            preset_question = "What is NovaPay's 2027 IPO stock ticker symbol and Q4 dividend payout?"

    if not st.session_state.chat_history:
        st.markdown(
            "<div class='echo-empty-box' style='margin-top:14px;'>"
            "<div style='font-size:16px;font-weight:700;color:#e2e8f0;margin-bottom:6px;'>Ask a question below or pick an example above</div>"
            "Echo checks current policies, warns if an older rule was replaced or has a conflict, and links the exact source."
            "</div>",
            unsafe_allow_html=True,
        )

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
                    with st.expander(f"Sources Checked ({len(sources)} document{'s' if len(sources) > 1 else ''})"):
                        for src in sources:
                            st.markdown(
                                f"- **{src['title']}** ({src['date']}) · {src['project']} · *{_friendly_status_label(src['lifecycle_status'])}*\n"
                                f"  {src['summary']}"
                            )

    typed_question = st.chat_input(f"Ask anything about {st.session_state.ws_org_name}'s policies, decisions, or past incidents...")
    active_question = preset_question or typed_question

    if active_question:
        with st.chat_message("user"):
            st.markdown(active_question)
        with st.chat_message("assistant"):
            with st.spinner("Checking verified company documents..."):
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
                    with st.expander(f"Sources Checked ({len(sources)} document{'s' if len(sources) > 1 else ''})"):
                        for src in sources:
                            st.markdown(
                                f"- **{src['title']}** ({src['date']}) · {src['project']} · *{_friendly_status_label(src['lifecycle_status'])}*\n"
                                f"  {src['summary']}"
                            )
        st.session_state.chat_history.append(ans_payload)


# ===========================================================================
# PAGE 3: ADD & CHECK DOCS
# ===========================================================================
elif active_page == "Add & Check Docs":
    st.markdown(
        "<div class='echo-surface' style='padding:12px 18px;font-size:13px;color:#cbd5e1;'>"
        "<strong>3-Step Workflow:</strong> &nbsp;① Upload a file or paste notes &nbsp;→&nbsp; "
        "② Echo checks for clashes with existing company rules &nbsp;→&nbsp; "
        "③ Echo automatically matches helpful past lessons from other teams."
        "</div>",
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([5, 7], gap="large")

    with left_col:
        st.markdown("#### Step 1: Add Document or Notes")
        uploaded_file = st.file_uploader(
            "Upload PDF, Markdown, Text, or CSV spreadsheet",
            type=["pdf", "md", "txt", "csv"],
        )

        st.caption("Or load a 1-click sample to see how Echo works:")
        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("Sample: Checkout Delay Note", width="stretch"):
                if echo_engine.LIVE_DEMO_PATH.exists():
                    st.session_state.ingest_text_draft = echo_engine.LIVE_DEMO_PATH.read_text(encoding="utf-8")
                    st.session_state.ingest_project_hint = "Project Atlas"
                    st.session_state.ingest_author_hint = "Devon Brooks"
                    st.rerun()
        with btn_c2:
            if st.button("Sample: Conflicting Policy", width="stretch"):
                st.session_state.ingest_text_draft = (
                    "# Proposal: Express Friday Auto-Deploy Override\n\n"
                    "- **Date:** 2026-03-05\n- **Project:** Project Atlas\n- **Author:** Devon Brooks\n\n"
                    "## Proposal\nConfigure automated pipelines to **automatically push all updates directly "
                    "to live production on Friday afternoons (13:00-20:00 UTC) with no manual SRE approval**."
                )
                st.session_state.ingest_project_hint = "Project Atlas"
                st.session_state.ingest_author_hint = "Devon Brooks"
                st.rerun()

        st.session_state.ingest_text_draft = st.text_area(
            "Or paste meeting notes, emails, or policy text",
            value=st.session_state.ingest_text_draft,
            height=195,
            placeholder="Paste text here...",
        )

        with st.expander("Optional: Specify Team & Author", expanded=False):
            h_c1, h_c2 = st.columns(2)
            with h_c1:
                st.session_state.ingest_project_hint = st.text_input(
                    "Team / Project Name",
                    value=st.session_state.ingest_project_hint,
                    placeholder="Auto-detected if blank",
                )
            with h_c2:
                st.session_state.ingest_author_hint = st.text_input(
                    "Author Name",
                    value=st.session_state.ingest_author_hint,
                    placeholder="Auto-detected if blank",
                )

        if st.button("Analyze & Save Document", type="primary", width="stretch"):
            if uploaded_file is None and not st.session_state.ingest_text_draft.strip():
                st.warning("Please upload a file or paste text first.")
            else:
                with st.spinner("Reading document, checking rules, and searching past lessons..."):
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
                        st.success("Document analyzed and saved!")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not analyze document: {exc}")

    with right_col:
        st.markdown("#### Step 2: Echo Analysis")
        res = st.session_state.last_ingest
        if not res:
            st.markdown(
                "<div class='echo-empty-box'>"
                "<div style='font-size:16px;font-weight:700;color:#e2e8f0;margin-bottom:6px;'>No document analyzed yet</div>"
                "Drop a file on the left or click <strong>Sample: Checkout Delay Note</strong>, then click "
                "<strong>Analyze & Save Document</strong>."
                "</div>",
                unsafe_allow_html=True,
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
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
                        <strong style="font-size:15.5px;">{_esc(_friendly_status_label(status))}</strong>
                        <span class="echo-pill {'pill-high' if status == 'CONFLICT' else 'pill-medium' if status == 'SUPERSEDES' else 'pill-low'}">
                            Priority: {_esc(alert.get('severity', 'low'))}
                        </span>
                    </div>
                    {f"<div style='font-size:12.5px;margin-top:6px;opacity:0.9;'>Related Document: <strong>{_esc(alert.get('target_title'))}</strong></div>" if alert.get('target_title') else ""}
                    <p style="margin-top:8px;font-size:13.5px;line-height:1.55;">{_esc(alert.get('explanation', ''))}</p>
                    <div style="margin-top:10px;background:rgba(0,0,0,0.22);border-radius:10px;padding:10px 12px;font-size:12.5px;">
                        <strong>Suggested Next Step:</strong> {_esc(alert.get('recommended_action', ''))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fk_matches = (res.get("forgotten_knowledge") or {}).get("matches", [])
            if fk_matches:
                st.markdown("##### Helpful Past Lessons Found Automatically")
                for m in fk_matches:
                    pct = int(round((m.get("similarity_score") or 0.85) * 100))
                    st.markdown(
                        f"""
                        <div class="echo-radar-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span style="font-size:12px;color:#67e8f9;font-weight:600;">Learned from {_esc(m.get('target_project'))} · {_esc(m.get('target_date'))}</span>
                                <span class="echo-pill pill-low">{pct}% Relevant</span>
                            </div>
                            <div style="font-size:15.5px;font-weight:700;color:#fff;margin-top:6px;">{_esc(m.get('headline'))}</div>
                            <p style="font-size:13px;color:#cbd5e1;margin-top:4px;line-height:1.5;">{_esc(m.get('why_it_matters'))}</p>
                            <p style="font-size:12.5px;color:#6ee7b7;margin-top:8px;"><strong>Proven Fix:</strong> {_esc(m.get('recommended_action'))}</p>
                            <div style="font-size:11.5px;color:#67e8f9;margin-top:4px;">Source: {_esc(m.get('target_title'))}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            ext = res.get("extracted", {})
            decisions_html = "".join(f"<li>{_esc(d)}</li>" for d in (ext.get("key_decisions") or []))
            st.markdown(
                f"""
                <div class="echo-surface">
                    <div style="font-size:11px;text-transform:uppercase;color:#94a3b8;font-weight:700;letter-spacing:0.05em;">Plain-English Summary</div>
                    <div style="font-size:16px;font-weight:700;color:#f8fafc;margin-top:4px;">{_esc(ext.get('title'))}</div>
                    <div style="font-size:12px;color:#94a3b8;margin-top:2px;">Team: {_esc(ext.get('project'))} · Date: {_esc(ext.get('date'))} · Author: {_esc(ext.get('author'))}</div>
                    <p style="font-size:13.5px;color:#cbd5e1;margin-top:10px;line-height:1.55;">{_esc(ext.get('summary', ''))}</p>
                    {f"<div style='font-size:12px;font-weight:700;color:#e2e8f0;margin-top:10px;'>Key Takeaways</div><ul style='margin:4px 0 0 18px;font-size:13px;color:#cbd5e1;'>{decisions_html}</ul>" if decisions_html else ""}
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("Technical View (Extracted Data JSON)", expanded=False):
                st.json(ext)

    st.divider()
    st.markdown("#### Active Rule Conflicts Requiring Attention")
    _render_conflict_cards()


# ===========================================================================
# PAGE 4: RISK & LESSON FINDER
# ===========================================================================
elif active_page == "Risk & Lesson Finder":
    radar_mode = st.radio(
        "Choose a tool:",
        options=["Find Similar Past Solutions", "Check a Plan Before Approving"],
        horizontal=True,
    )

    if radar_mode == "Find Similar Past Solutions":
        st.markdown("#### Past Lesson Finder")
        st.caption("Describe an issue your team is facing—or leave it blank to scan all teams for overlooked solutions.")

        rc1, rc2 = st.columns([3, 7])
        with rc1:
            radar_proj = st.text_input("Your Team / Project", placeholder="e.g. Project Atlas")
        with rc2:
            radar_ctx = st.text_input(
                "Describe the problem or symptom",
                placeholder="e.g. Checkout is slowing down during peak hours due to database connection limits",
            )

        if st.button("Find Past Solutions", type="primary"):
            with st.spinner("Searching across company teams and past postmortems..."):
                st.session_state.radar_result = echo_engine.discover_forgotten_knowledge(
                    context=radar_ctx.strip() or None,
                    project=radar_proj.strip() or None,
                    role=role_filter,
                    workspace_config=workspace_config,
                )

        rr = st.session_state.radar_result
        if not rr:
            st.markdown(
                "<div class='echo-empty-box'>"
                "<div style='font-size:15px;font-weight:700;color:#e2e8f0;margin-bottom:4px;'>Avoid reinventing the wheel</div>"
                "Click <strong>Find Past Solutions</strong> to surface solved incidents and reusable fixes from other teams."
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            if rr.get("scan_summary"):
                st.info(rr["scan_summary"])
            matches = rr.get("matches") or []
            if not matches:
                st.caption("No similar past lessons found for this topic.")
            else:
                for m in matches:
                    pct = int(round((m.get("similarity_score") or 0.85) * 100))
                    st.markdown(
                        f"""
                        <div class="echo-radar-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span style="font-size:12px;color:#67e8f9;font-weight:600;">{_esc(m.get('source_project'))} ← Learned from {_esc(m.get('target_project'))} ({_esc(m.get('target_date'))})</span>
                                <span class="echo-pill pill-low">{pct}% Match</span>
                            </div>
                            <div style="font-size:16px;font-weight:700;color:#fff;margin-top:6px;">{_esc(m.get('headline'))}</div>
                            <p style="font-size:13.5px;color:#cbd5e1;margin-top:4px;line-height:1.5;">{_esc(m.get('why_it_matters'))}</p>
                            <p style="font-size:13px;color:#6ee7b7;margin-top:8px;"><strong>Recommended Action:</strong> {_esc(m.get('recommended_action'))}</p>
                            <div style="font-size:11.5px;color:#67e8f9;margin-top:4px;">Source: {_esc(m.get('target_title'))}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
    else:
        st.markdown("#### Check a Plan Before Approving")
        st.caption(
            "Paste a proposal, policy change, or plan BEFORE signing off. Echo checks if it clashes with company rules or repeats a past mistake."
        )

        sc1, sc2 = st.columns([4, 6])
        with sc1:
            sim_proj = st.text_input("Team / Department Proposing This", value="Project Atlas")
        with sc2:
            st.write("")
            st.write("")
            if st.button("Load Example Risky Proposal"):
                st.session_state.sim_draft = (
                    "Proposal: To speed up checkout changes, Project Atlas will increase database "
                    "max_connections directly to 2500 without a connection pooler, cache config with a flat "
                    "300s TTL (no jitter), and allow automated Friday afternoon production releases without SRE approval."
                )
                st.rerun()

        st.session_state.sim_draft = st.text_area(
            "Paste your proposal or plan to check",
            value=st.session_state.sim_draft,
            height=175,
            placeholder="Describe the change or policy you are considering approving...",
        )

        if st.button("Run Pre-Approval Risk Check", type="primary"):
            if not st.session_state.sim_draft.strip():
                st.warning("Please paste a proposal or click 'Load Example Risky Proposal' first.")
            else:
                with st.spinner("Checking against company rules and past incidents..."):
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
                        <strong style="font-size:15.5px;">Pre-Approval Check Complete ({sr.get('checked_memories', 0)} documents reviewed)</strong>
                        <span class="echo-pill {pill_cls}">{lvl} RISK</span>
                    </div>
                    <p style="margin-top:8px;font-size:13.5px;line-height:1.55;">{_esc(sr.get('risk_summary', ''))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            col_p, col_h = st.columns(2)
            with col_p:
                st.markdown("##### Rule & Policy Conflicts")
                if not sr.get("policy_conflicts"):
                    st.success("No rule conflicts found.")
                for pc in sr.get("policy_conflicts") or []:
                    st.error(f"**{pc['title']}** ({pc['date']})\n\n{pc['conflict_reason']}")

            with col_h:
                st.markdown("##### Past Lessons to Keep in Mind")
                if not sr.get("historical_failures_and_lessons"):
                    st.info("No matching past incidents found.")
                for hl in sr.get("historical_failures_and_lessons") or []:
                    st.warning(
                        f"**{hl['title']}** ({hl['date']})\n\n"
                        f"- **What Happened Before:** {hl['lesson']}\n"
                        f"- **How to Prevent It:** {hl['mitigation']}"
                    )

            if sr.get("approval_conditions"):
                st.markdown("##### Recommended Checklist Before Approving")
                for cond in sr["approval_conditions"]:
                    st.markdown(f"- {cond}")


# ===========================================================================
# PAGE 5: TEAM BRIEFS
# ===========================================================================
elif active_page == "Team Briefs":
    st.markdown("#### Team & Executive Brief Generator")
    st.caption(
        "Need to bring a new team member or executive up to speed? Generate a clean, cited briefing covering current rules, replaced decisions, open conflicts, and lessons learned."
    )

    brief_options = ["All Teams (Company-Wide)", *projects]
    b_col1, b_col2 = st.columns([6, 4])
    with b_col1:
        selected_brief_scope = st.selectbox("Choose a Team or Department", options=brief_options)
    with b_col2:
        st.write("")
        st.write("")
        gen_brief_btn = st.button("Create Executive Brief", type="primary", width="stretch")

    if gen_brief_btn:
        scope_arg = "All Projects" if selected_brief_scope.startswith("All Teams") else selected_brief_scope
        with st.spinner(f"Compiling summary brief for {selected_brief_scope}..."):
            st.session_state.onboarding_brief = echo_engine.generate_onboarding_brief(
                scope_arg,
                role=role_filter,
                workspace_config=workspace_config,
            )

    ob = st.session_state.onboarding_brief
    if not ob:
        st.markdown(
            "<div class='echo-empty-box'>"
            "<div style='font-size:16px;font-weight:700;color:#e2e8f0;margin-bottom:6px;'>1-Click Team Briefing</div>"
            "Pick a team above and click <strong>Create Executive Brief</strong> to generate a ready-to-share Markdown summary."
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        slug = re.sub(r"[^a-z0-9]+", "-", ob["project_or_dept"].lower()).strip("-") or "echo"
        st.download_button(
            label="Download Brief (.md)",
            data=ob["markdown"],
            file_name=f"{slug}-onboarding-brief.md",
            mime="text/markdown",
            type="primary",
        )
        st.markdown("<div class='echo-surface'>", unsafe_allow_html=True)
        st.markdown(ob["markdown"])
        st.markdown("</div>", unsafe_allow_html=True)


# ===========================================================================
# PAGE 6: KNOWLEDGE MAP & QUALITY
# ===========================================================================
elif active_page == "Knowledge Map & Quality":
    st.markdown("#### Visual Knowledge Map")
    st.caption("See how company documents connect across teams—including replaced policies and active conflicts.")

    st.markdown(
        """
        <div class="echo-legend">
            <span class="echo-legend-item"><span class="dot" style="background:#10b981;"></span> Current Policy / Decision</span>
            <span class="echo-legend-item"><span class="dot" style="background:#f59e0b;"></span> Replaced / Outdated</span>
            <span class="echo-legend-item"><span class="dot" style="background:#ef4444;"></span> Conflict Detected</span>
            <span class="echo-legend-item"><span class="dot" style="background:#6366f1;"></span> Builds On</span>
        </div>
        """,
        unsafe_allow_html=True,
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
          padding: 14px;
          background-color: #0b1120;
          color: #e2e8f0;
          font-family: 'Plus Jakarta Sans', Inter, system-ui, sans-serif;
        }}
        #mermaid-container {{
          width: 100%;
          min-height: 460px;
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
      <div id="mermaid-container">Loading Visual Knowledge Map...</div>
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
            errBox.textContent = 'Map render error: ' + (err?.message || err);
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
    components.html(mermaid_html, height=520, scrolling=True)

    with st.expander("Technical View (Diagram Source)", expanded=False):
        st.code(mermaid_code, language="mermaid")

    st.divider()

    col_tl, col_ev = st.columns([6, 6], gap="large")
    with col_tl:
        st.markdown("#### Document Library")
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            search_q = st.text_input("Search documents", placeholder="Keyword, system, or author...")
        with f_col2:
            status_map = {
                "All Documents": "ALL",
                "Current & Active": "ACTIVE",
                "Outdated (Replaced)": "SUPERSEDED",
                "Conflict Detected": "CONFLICTING",
            }
            status_choice = st.selectbox("Filter by Status", options=list(status_map.keys()))
        status_pick = status_map[status_choice]

        filtered_tl = []
        q_low = search_q.strip().lower()
        for m in memories:
            if status_pick != "ALL" and m.get("lifecycle_status") != status_pick:
                continue
            if q_low:
                blob = f"{m.get('title','')} {m.get('summary','')} {m.get('project','')} {m.get('author','')}".lower()
                if q_low not in blob:
                    continue
            filtered_tl.append(m)

        if not filtered_tl:
            st.caption("No documents match your search or status filter.")
        for m in filtered_tl:
            st_lbl = _friendly_status_label(m.get("lifecycle_status", "ACTIVE"))
            with st.expander(f"{m['title']}  ·  {m['date']}  ({st_lbl})"):
                st.caption(f"Team: **{m['project']}** · Author: **{m.get('author')}** · Type: **{m.get('doc_type')}**")
                st.write(m.get("summary", ""))
                if m.get("key_decisions"):
                    st.markdown("**Key Takeaways:**")
                    for kd in m["key_decisions"]:
                        st.markdown(f"- {kd}")
                if m.get("superseded_by"):
                    st.warning(f"Replaced by newer document (`{m['superseded_by']}`)")
                if m.get("conflicts_with"):
                    for cw in m["conflicts_with"]:
                        st.error(f"Conflicts with **{cw['title']}**: {cw['reason']}")
                if st.toggle("Show full original document", key=f"raw_{m['id']}"):
                    st.markdown((m.get("raw_text") or "")[:3000])

    with col_ev:
        st.markdown("#### Accuracy & Quality Benchmark")
        st.caption("10 automated checks verifying source citations, conflict alerts, and refusal when info is missing.")
        if st.button("Run Quality Check (10 Tests)", type="primary"):
            with st.spinner("Running 10 automated accuracy tests..."):
                eval_data = echo_engine.run_evaluation()
                st.success(f"Quality Check Passed: {eval_data['passed']}/{eval_data['total']} ({eval_data['overall_score']}%)")

        if eval_data:
            ec1, ec2, ec3 = st.columns(3)
            ec1.metric("Overall Accuracy", f"{eval_data.get('overall_score')}%")
            ec2.metric("Pass Rate", f"{eval_data.get('pass_rate')}%")
            ec3.metric("Tests Passed", f"{eval_data.get('passed')} / {eval_data.get('total')}")

            rows = [
                {
                    "Test": c["name"],
                    "Area": c["category"],
                    "Status": "PASS" if c["passed"] else "FAIL",
                    "Score": f"{c['score']}%",
                    "Summary": c["details"],
                }
                for c in eval_data.get("cases", [])
            ]
            st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.info("Click **Run Quality Check (10 Tests)** to generate accuracy metrics.")
