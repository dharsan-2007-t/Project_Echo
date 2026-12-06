"""Project Echo — Customizable Organizational Memory Platform."""

from __future__ import annotations

import html
import inspect
import json
import os
import re
from typing import Any

import streamlit as st
import streamlit.components.v1 as components


def _sync_secret_api_key() -> None:
    """Populate ADAPTION_API_KEY from Streamlit Secrets (top-level or nested) if unset."""
    current = (os.getenv("ADAPTION_API_KEY") or "").strip()
    if current and "replace_me" not in current:
        return
    try:
        secrets_obj = st.secrets
        if "ADAPTION_API_KEY" in secrets_obj:
            val = str(secrets_obj["ADAPTION_API_KEY"]).strip().strip('"').strip("'")
            if val and "replace_me" not in val:
                os.environ["ADAPTION_API_KEY"] = val
                return
        for key in secrets_obj:
            sub = secrets_obj[key]
            if hasattr(sub, "get") and sub.get("ADAPTION_API_KEY"):
                val = str(sub.get("ADAPTION_API_KEY")).strip().strip('"').strip("'")
                if val and "replace_me" not in val:
                    os.environ["ADAPTION_API_KEY"] = val
                    return
    except Exception:
        pass


_sync_secret_api_key()

import echo_engine

_HAS_BTN_STRETCH = "width" in inspect.signature(st.button).parameters
_STRETCH_KW: dict[str, Any] = {"width": "stretch"} if _HAS_BTN_STRETCH else {"use_container_width": True}
_HAS_DF_STRETCH = "width" in inspect.signature(st.dataframe).parameters
_DF_STRETCH_KW: dict[str, Any] = {"width": "stretch"} if _HAS_DF_STRETCH else {"use_container_width": True}

st.set_page_config(
    page_title="Project Echo — Organizational Memory",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Theme & Accent Definitions (Light + Dark Executive Palettes)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict[str, Any]] = {
    "Daylight Executive": {
        "is_dark": False,
        "bg_canvas": "#f4f6fb",
        "bg_sidebar": "#ffffff",
        "bg_card": "#ffffff",
        "bg_card_alt": "#f8fafc",
        "bg_input": "#ffffff",
        "border": "rgba(15, 23, 42, 0.10)",
        "border_strong": "rgba(15, 23, 42, 0.18)",
        "text_main": "#0f172a",
        "text_muted": "#475569",
        "text_soft": "#64748b",
        "shadow": "0 4px 18px rgba(15, 23, 42, 0.05)",
        "mermaid_bg": "#ffffff",
        "mermaid_theme": "default",
        "node_active": "fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#065f46",
        "node_superseded": "fill:#fffbeb,stroke:#f59e0b,stroke-width:2px,color:#92400e",
        "node_conflict": "fill:#fef2f2,stroke:#ef4444,stroke-width:2.5px,color:#991b1b",
        "banner_conflict_bg": "#fef2f2",
        "banner_conflict_fg": "#7f1d1d",
        "banner_sup_bg": "#fffbeb",
        "banner_sup_fg": "#78350f",
        "banner_ext_bg": "#eef2ff",
        "banner_ext_fg": "#312e81",
        "banner_new_bg": "#ecfdf5",
        "banner_new_fg": "#064e3b",
        "radar_bg": "#f0f9ff",
        "radar_border": "#7dd3fc",
        "radar_fg": "#0c4a6e",
    },
    "Warm Editorial": {
        "is_dark": False,
        "bg_canvas": "#faf8f4",
        "bg_sidebar": "#f5f2eb",
        "bg_card": "#ffffff",
        "bg_card_alt": "#fcfbf8",
        "bg_input": "#ffffff",
        "border": "rgba(68, 64, 60, 0.12)",
        "border_strong": "rgba(68, 64, 60, 0.22)",
        "text_main": "#1c1917",
        "text_muted": "#57534e",
        "text_soft": "#78716c",
        "shadow": "0 4px 16px rgba(28, 25, 23, 0.05)",
        "mermaid_bg": "#ffffff",
        "mermaid_theme": "default",
        "node_active": "fill:#ecfdf5,stroke:#059669,stroke-width:2px,color:#064e3b",
        "node_superseded": "fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f",
        "node_conflict": "fill:#fee2e2,stroke:#dc2626,stroke-width:2.5px,color:#7f1d1d",
        "banner_conflict_bg": "#fef2f2",
        "banner_conflict_fg": "#7f1d1d",
        "banner_sup_bg": "#fffbeb",
        "banner_sup_fg": "#78350f",
        "banner_ext_bg": "#eef2ff",
        "banner_ext_fg": "#312e81",
        "banner_new_bg": "#ecfdf5",
        "banner_new_fg": "#064e3b",
        "radar_bg": "#f0fdf4",
        "radar_border": "#86efac",
        "radar_fg": "#14532d",
    },
    "Midnight Slate": {
        "is_dark": True,
        "bg_canvas": "#090e1a",
        "bg_sidebar": "#0d1424",
        "bg_card": "#111a2e",
        "bg_card_alt": "#0f172a",
        "bg_input": "#0b1220",
        "border": "rgba(148, 163, 184, 0.16)",
        "border_strong": "rgba(148, 163, 184, 0.28)",
        "text_main": "#f8fafc",
        "text_muted": "#cbd5e1",
        "text_soft": "#94a3b8",
        "shadow": "0 10px 28px rgba(0, 0, 0, 0.28)",
        "mermaid_bg": "#0b1220",
        "mermaid_theme": "dark",
        "node_active": "fill:#0f2922,stroke:#10b981,stroke-width:2px,color:#ecfdf5",
        "node_superseded": "fill:#2b1f09,stroke:#f59e0b,stroke-width:2px,color:#fef3c7",
        "node_conflict": "fill:#311018,stroke:#ef4444,stroke-width:2.5px,color:#ffe4e6",
        "banner_conflict_bg": "rgba(127, 29, 29, 0.36)",
        "banner_conflict_fg": "#ffe4e6",
        "banner_sup_bg": "rgba(120, 53, 15, 0.36)",
        "banner_sup_fg": "#fef3c7",
        "banner_ext_bg": "rgba(49, 46, 129, 0.36)",
        "banner_ext_fg": "#e0e7ff",
        "banner_new_bg": "rgba(6, 78, 59, 0.34)",
        "banner_new_fg": "#d1fae5",
        "radar_bg": "rgba(8, 51, 68, 0.45)",
        "radar_border": "rgba(34, 211, 238, 0.38)",
        "radar_fg": "#e0f2fe",
    },
    "Emerald Calm": {
        "is_dark": True,
        "bg_canvas": "#071312",
        "bg_sidebar": "#0a1b19",
        "bg_card": "#0e2421",
        "bg_card_alt": "#0b1e1b",
        "bg_input": "#081715",
        "border": "rgba(110, 231, 183, 0.16)",
        "border_strong": "rgba(110, 231, 183, 0.30)",
        "text_main": "#f0fdf4",
        "text_muted": "#cbd5e1",
        "text_soft": "#94a3b8",
        "shadow": "0 10px 28px rgba(0, 0, 0, 0.30)",
        "mermaid_bg": "#081715",
        "mermaid_theme": "dark",
        "node_active": "fill:#0f2922,stroke:#10b981,stroke-width:2px,color:#ecfdf5",
        "node_superseded": "fill:#2b1f09,stroke:#f59e0b,stroke-width:2px,color:#fef3c7",
        "node_conflict": "fill:#311018,stroke:#ef4444,stroke-width:2.5px,color:#ffe4e6",
        "banner_conflict_bg": "rgba(127, 29, 29, 0.36)",
        "banner_conflict_fg": "#ffe4e6",
        "banner_sup_bg": "rgba(120, 53, 15, 0.36)",
        "banner_sup_fg": "#fef3c7",
        "banner_ext_bg": "rgba(49, 46, 129, 0.36)",
        "banner_ext_fg": "#e0e7ff",
        "banner_new_bg": "rgba(6, 78, 59, 0.38)",
        "banner_new_fg": "#d1fae5",
        "radar_bg": "rgba(6, 78, 59, 0.35)",
        "radar_border": "rgba(52, 211, 153, 0.42)",
        "radar_fg": "#d1fae5",
    },
}

ACCENTS: dict[str, dict[str, str]] = {
    "Indigo": {"primary": "#4f46e5", "hover": "#4338ca", "soft": "rgba(79, 70, 229, 0.12)"},
    "Ocean Blue": {"primary": "#0284c7", "hover": "#0369a1", "soft": "rgba(2, 132, 199, 0.12)"},
    "Emerald": {"primary": "#059669", "hover": "#047857", "soft": "rgba(5, 150, 105, 0.12)"},
    "Amber Gold": {"primary": "#d97706", "hover": "#b45309", "soft": "rgba(217, 119, 6, 0.12)"},
    "Rose Coral": {"primary": "#e11d48", "hover": "#be123c", "soft": "rgba(225, 29, 72, 0.12)"},
    "Classic Slate": {"primary": "#334155", "hover": "#1e293b", "soft": "rgba(51, 65, 85, 0.12)"},
}


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val))


def _friendly_status(status: str) -> str:
    return {
        "ACTIVE": "Current & Active",
        "SUPERSEDED": "Replaced by Newer",
        "CONFLICTING": "Conflict Found",
        "CONFLICT": "Conflict Found",
        "SUPERSEDES": "Replaces Older Rule",
        "EXTENDS": "Adds to Existing Info",
        "NEW": "Saved to Library",
    }.get((status or "ACTIVE").upper(), str(status))


def _init_session_state() -> None:
    store = echo_engine.load_store()
    saved = echo_engine.load_workspace_settings() or {}

    if "theme_name" not in st.session_state:
        st.session_state.theme_name = saved.get("theme_name") if saved.get("theme_name") in THEMES else "Daylight Executive"
    if "accent_name" not in st.session_state:
        st.session_state.accent_name = saved.get("accent_name") if saved.get("accent_name") in ACCENTS else "Indigo"
    if "density" not in st.session_state:
        st.session_state.density = saved.get("density") if saved.get("density") in {"Comfortable", "Compact"} else "Comfortable"
    if "show_home_guide" not in st.session_state:
        st.session_state.show_home_guide = bool(saved.get("show_home_guide", True))

    if "enabled_services" not in st.session_state:
        svc = dict(echo_engine.DEFAULT_ENABLED_SERVICES)
        if isinstance(saved.get("enabled_services"), dict):
            for k, v in saved["enabled_services"].items():
                if k in svc:
                    svc[k] = bool(v)
        st.session_state.enabled_services = svc

    if "ws_industry" not in st.session_state:
        cand_ind = saved.get("ws_industry") or store.get("industry") or "Software & Fintech"
        st.session_state.ws_industry = cand_ind if cand_ind in echo_engine.INDUSTRY_PRESETS else "Custom"
    preset = echo_engine.INDUSTRY_PRESETS.get(st.session_state.ws_industry, echo_engine.INDUSTRY_PRESETS["Custom"])

    if "ws_org_name" not in st.session_state:
        st.session_state.ws_org_name = saved.get("ws_org_name") or store.get("organization") or preset["default_org"]
    if "ws_tagline" not in st.session_state:
        st.session_state.ws_tagline = saved.get("ws_tagline") or preset["tagline"]
    if "ws_unit_label" not in st.session_state:
        st.session_state.ws_unit_label = saved.get("ws_unit_label") or preset["unit_label"]
    if "ws_categories" not in st.session_state:
        raw_cats = saved.get("ws_categories") if isinstance(saved.get("ws_categories"), list) else list(preset["categories"])
        valid_cats = [c for c in raw_cats if c in echo_engine.ALL_KNOWLEDGE_CATEGORIES]
        st.session_state.ws_categories = valid_cats or list(preset["categories"])
    if "ws_custom_topics" not in st.session_state:
        st.session_state.ws_custom_topics = saved.get("ws_custom_topics") or ""
    if "ws_tone" not in st.session_state:
        cand_tone = saved.get("ws_tone") or preset["tone"]
        st.session_state.ws_tone = cand_tone if cand_tone in echo_engine.ANSWER_TONES else preset["tone"]
    if "ws_role" not in st.session_state:
        # Role filter is session-scoped so one laptop's filter never locks another user's view.
        st.session_state.ws_role = "All Roles"

    if "runtime_api_key" not in st.session_state:
        st.session_state.runtime_api_key = ""
    if st.session_state.runtime_api_key and not echo_engine.is_api_configured():
        os.environ["ADAPTION_API_KEY"] = st.session_state.runtime_api_key

    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "Home"
    if "radar_mode" not in st.session_state:
        st.session_state.radar_mode = "Find Similar Past Solutions"
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "pending_home_question" not in st.session_state:
        st.session_state.pending_home_question = None
    if "_home_quick_ask_empty" not in st.session_state:
        st.session_state._home_quick_ask_empty = False
    if "_pending_role" not in st.session_state:
        st.session_state._pending_role = None
    if "last_ingest" not in st.session_state:
        st.session_state.last_ingest = None
    if "ingest_text_draft" not in st.session_state:
        st.session_state.ingest_text_draft = ""
    if "ingest_project_hint" not in st.session_state:
        st.session_state.ingest_project_hint = ""
    if "ingest_author_hint" not in st.session_state:
        st.session_state.ingest_author_hint = ""
    if "ingest_errors" not in st.session_state:
        st.session_state.ingest_errors = []
    if "radar_result" not in st.session_state:
        st.session_state.radar_result = None
    if "sim_result" not in st.session_state:
        st.session_state.sim_result = None
    if "sim_draft" not in st.session_state:
        st.session_state.sim_draft = ""
    if "onboarding_brief" not in st.session_state:
        st.session_state.onboarding_brief = None
    if "lib_selected_id" not in st.session_state:
        st.session_state.lib_selected_id = None
    if "lib_search_cache_key" not in st.session_state:
        st.session_state.lib_search_cache_key = None
    if "lib_search_cache_val" not in st.session_state:
        st.session_state.lib_search_cache_val = None
    if "batch_ingest_results" not in st.session_state:
        st.session_state.batch_ingest_results = []
    if "decision_reasoning_cache" not in st.session_state:
        st.session_state.decision_reasoning_cache = {}
    if "pattern_discovery" not in st.session_state:
        st.session_state.pattern_discovery = None
    if "settings_feedback" not in st.session_state:
        st.session_state.settings_feedback = ""


_init_session_state()


def _persist_current_settings() -> None:
    echo_engine.save_workspace_settings(
        {
            "theme_name": st.session_state.theme_name,
            "accent_name": st.session_state.accent_name,
            "density": st.session_state.density,
            "show_home_guide": st.session_state.show_home_guide,
            "enabled_services": st.session_state.enabled_services,
            "ws_industry": st.session_state.ws_industry,
            "ws_org_name": st.session_state.ws_org_name,
            "ws_tagline": st.session_state.ws_tagline,
            "ws_unit_label": st.session_state.ws_unit_label,
            "ws_categories": [
                c for c in st.session_state.ws_categories if c in echo_engine.ALL_KNOWLEDGE_CATEGORIES
            ] or list(echo_engine.ALL_KNOWLEDGE_CATEGORIES),
            "ws_custom_topics": st.session_state.ws_custom_topics,
            "ws_tone": st.session_state.ws_tone,
        }
    )


def _sync_settings_dialog_state() -> None:
    """Populate Settings dialog widget keys cleanly before opening the modal."""
    valid_cats = [c for c in st.session_state.ws_categories if c in echo_engine.ALL_KNOWLEDGE_CATEGORIES]
    if not valid_cats:
        valid_cats = list(echo_engine.INDUSTRY_PRESETS.get(st.session_state.ws_industry, echo_engine.INDUSTRY_PRESETS["Custom"])["categories"])
    st.session_state.dlg_theme_pick = st.session_state.theme_name if st.session_state.theme_name in THEMES else "Daylight Executive"
    st.session_state.dlg_accent_pick = st.session_state.accent_name if st.session_state.accent_name in ACCENTS else "Indigo"
    st.session_state.dlg_density_pick = st.session_state.density if st.session_state.density in {"Comfortable", "Compact"} else "Comfortable"
    st.session_state.dlg_guide_pick = bool(st.session_state.show_home_guide)

    svc_cur = st.session_state.enabled_services
    st.session_state.dlg_svc_ask = svc_cur.get("ask_echo", True)
    st.session_state.dlg_svc_doc = svc_cur.get("doc_checker", True)
    st.session_state.dlg_svc_conf = svc_cur.get("conflict_alerts", True)
    st.session_state.dlg_svc_radar = svc_cur.get("lesson_finder", True)
    st.session_state.dlg_svc_risk = svc_cur.get("risk_check", True)
    st.session_state.dlg_svc_brief = svc_cur.get("team_briefs", True)
    st.session_state.dlg_svc_map = svc_cur.get("knowledge_map", True)
    st.session_state.dlg_svc_qual = svc_cur.get("quality_benchmark", True)

    st.session_state.dlg_ind_pick = st.session_state.ws_industry if st.session_state.ws_industry in echo_engine.INDUSTRY_PRESETS else "Custom"
    st.session_state.dlg_org_pick = st.session_state.ws_org_name
    st.session_state.dlg_tagline_pick = st.session_state.ws_tagline
    st.session_state.dlg_unit_pick = st.session_state.ws_unit_label
    st.session_state.dlg_cats_pick = valid_cats
    st.session_state.dlg_custom_topics = st.session_state.ws_custom_topics
    st.session_state.dlg_tone_pick = st.session_state.ws_tone if st.session_state.ws_tone in echo_engine.ANSWER_TONES else "Strict Audit"
    st.session_state.dlg_gen_ind = st.session_state.ws_industry
    st.session_state.dlg_gen_org = st.session_state.ws_org_name
    st.session_state.settings_feedback = ""


def _apply_industry_preset(preset_name: str) -> None:
    preset = echo_engine.INDUSTRY_PRESETS.get(preset_name, echo_engine.INDUSTRY_PRESETS["Custom"])
    st.session_state.ws_industry = preset_name
    st.session_state.ws_org_name = preset["default_org"]
    st.session_state.ws_tagline = preset["tagline"]
    st.session_state.ws_unit_label = preset["unit_label"]
    st.session_state.ws_categories = list(preset["categories"])
    st.session_state.ws_tone = preset["tone"]
    st.session_state.ws_role = "All Roles"
    st.session_state._pending_role = "All Roles"


def _load_industry_defaults_cb() -> None:
    """Apply selected industry preset directly inside the open Settings dialog."""
    ind = st.session_state.get("dlg_ind_pick") or st.session_state.ws_industry
    preset = echo_engine.INDUSTRY_PRESETS.get(ind, echo_engine.INDUSTRY_PRESETS["Custom"])
    st.session_state.dlg_org_pick = preset["default_org"]
    st.session_state.dlg_tagline_pick = preset["tagline"]
    st.session_state.dlg_unit_pick = preset["unit_label"]
    st.session_state.dlg_cats_pick = list(preset["categories"])
    st.session_state.dlg_tone_pick = preset["tone"]
    st.session_state.dlg_gen_ind = ind
    st.session_state.dlg_gen_org = preset["default_org"]
    st.session_state.settings_feedback = (
        f"Loaded defaults for {ind}. Click 'Save & Apply Settings' below to apply."
    )


def _go_to_page(page_name: str, radar_mode: str | None = None) -> None:
    st.session_state.nav_page = page_name
    if radar_mode:
        st.session_state.radar_mode = radar_mode


def _submit_home_quick_ask() -> None:
    q = (st.session_state.get("home_quick_ask_input") or "").strip()
    if q:
        st.session_state.pending_home_question = q
        st.session_state.nav_page = "Ask Echo"
        st.session_state._home_quick_ask_empty = False
    else:
        st.session_state._home_quick_ask_empty = True


def _ask_echo_about_doc(doc_title: str) -> None:
    st.session_state.pending_home_question = (
        f"Summarize the key rules, decisions, and risks in '{doc_title}'."
    )
    st.session_state.nav_page = "Ask Echo"


def _available_pages(svc: dict[str, bool]) -> list[str]:
    pages = ["Home"]
    if svc.get("ask_echo", True):
        pages.append("Ask Echo")
    if svc.get("doc_checker", True):
        pages.append("Add & Check Docs")
    if svc.get("lesson_finder", True) or svc.get("risk_check", True):
        pages.append("Lessons & Risk Check")
    if svc.get("team_briefs", True):
        pages.append("Team Briefs")
    pages.append("Document Library")
    if svc.get("knowledge_map", True) or svc.get("quality_benchmark", True):
        pages.append("Knowledge Map & Quality")
    return pages


svc = st.session_state.enabled_services
valid_pages = _available_pages(svc)
if st.session_state.nav_page not in valid_pages:
    st.session_state.nav_page = "Home"

# ---------------------------------------------------------------------------
# Inject Active Theme CSS
# ---------------------------------------------------------------------------
T = THEMES[st.session_state.theme_name]
A = ACCENTS[st.session_state.accent_name]
is_compact = st.session_state.density == "Compact"
pad_block = "3.2rem" if is_compact else "3.8rem"
side_pad = "1.25rem" if is_compact else "2.2rem"
card_pad = "11px 14px" if is_compact else "20px 22px"
hero_pad = "14px 18px" if is_compact else "22px 26px"
kpi_pad = "10px 14px" if is_compact else "16px 18px"
launcher_pad = "12px 14px 8px 14px" if is_compact else "18px 18px 14px 18px"
launcher_min_h = "96px" if is_compact else "128px"
card_margin = "8px" if is_compact else "14px"
block_gap = "0.65rem" if is_compact else "1.05rem"

st.markdown(
    f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root, .stApp {{
        color-scheme: {'dark' if T['is_dark'] else 'light'};
        --primary-color: {A['primary']};
        --background-color: {T['bg_canvas']};
        --secondary-background-color: {T['bg_card']};
        --text-color: {T['text_main']};
    }}

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: {T['text_main']};
    }}

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        background-color: {T['bg_canvas']} !important;
        color: {T['text_main']} !important;
    }}

    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {{
        background-color: {T['bg_canvas']} !important;
        color: {T['text_main']} !important;
    }}

    /* Hide ONLY Streamlit's right-side toolbar icons (GitHub, Deploy, Menu) & footer; keep stExpandSidebarButton visible! */
    [data-testid="stToolbarActions"],
    [data-testid="stAppDeployButton"],
    [data-testid="stDeployButton"],
    [data-testid="stMainMenu"],
    [data-testid="stStatusWidget"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {{
        display: none !important;
        visibility: hidden !important;
    }}
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    .stAppToolbar {{
        background: transparent !important;
        pointer-events: none;
    }}
    header[data-testid="stHeader"] button,
    [data-testid="stExpandSidebarButton"] {{
        pointer-events: auto !important;
        visibility: visible !important;
    }}
    [data-testid="stExpandSidebarButton"] {{
        background-color: {T['bg_card']} !important;
        border: 1px solid {T['border_strong']} !important;
        border-radius: 10px !important;
        box-shadow: {T['shadow']} !important;
        color: {T['text_main']} !important;
        padding: 4px 8px !important;
    }}
    [data-testid="stExpandSidebarButton"]:hover {{
        border-color: {A['primary']} !important;
    }}

    [data-testid="stMainBlockContainer"],
    .block-container {{
        padding-top: {pad_block} !important;
        padding-left: {side_pad} !important;
        padding-right: {side_pad} !important;
        padding-bottom: 3rem !important;
        max-width: 1300px;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {{
        gap: {block_gap};
    }}

    /* Headings & Text */
    h1, h2, h3, h4, h5, h6, .stMarkdown p, .stMarkdown li {{
        color: {T['text_main']};
    }}
    .stCaption, [data-testid="stCaptionContainer"] p {{
        color: {T['text_soft']} !important;
    }}

    /* Settings Dialog & Portaled Overlays (immune to OS/Incognito dark mode) */
    [data-testid="stDialog"] div[role="dialog"],
    div[role="dialog"][aria-modal="true"] {{
        background-color: {T['bg_card']} !important;
        color: {T['text_main']} !important;
        border: 1px solid {T['border_strong']} !important;
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.24) !important;
    }}
    div[role="dialog"] header,
    div[role="dialog"] [data-testid="stDialogHeader"],
    div[role="dialog"] [data-testid="stDialogHeader"] * {{
        background-color: transparent !important;
        color: {T['text_main']} !important;
    }}
    div[role="dialog"] button[aria-label="Close"] svg {{
        fill: {T['text_main']} !important;
        color: {T['text_main']} !important;
    }}
    div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3,
    div[role="dialog"] h4, div[role="dialog"] strong,
    div[role="dialog"] .stMarkdown p, div[role="dialog"] .stMarkdown li {{
        color: {T['text_main']} !important;
    }}
    div[role="dialog"] [data-testid="stCaptionContainer"] p {{
        color: {T['text_soft']} !important;
    }}
    button[data-baseweb="tab"],
    button[data-baseweb="tab"] * {{
        color: {T['text_muted']} !important;
        background: transparent !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"],
    button[data-baseweb="tab"][aria-selected="true"] * {{
        color: {A['primary'] if not T['is_dark'] else '#e0e7ff'} !important;
    }}
    [data-baseweb="tab-highlight"] {{
        background-color: {A['primary']} !important;
    }}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background-color: {T['bg_sidebar']} !important;
        border-right: 1px solid {T['border']};
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] {{
        gap: 6px;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 11px;
        padding: 9px 12px !important;
        margin: 0 !important;
        transition: all 0.15s ease;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
        background: {A['soft']};
        border-color: {T['border']};
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
        background: {A['soft']};
        border-color: {A['primary']};
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > label p {{
        font-size: 13.5px !important;
        font-weight: 600 !important;
        color: {T['text_main']} !important;
    }}

    /* Inputs, Selectboxes, Dropdown Popups, Radios, Checkboxes & Dropzone */
    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="textarea"],
    .stTextInput input,
    .stTextArea textarea,
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] textarea,
    .stSelectbox [data-baseweb="select"] > div,
    .stSelectbox [data-baseweb="select"] > div > div,
    .stMultiSelect [data-baseweb="select"] > div,
    .stMultiSelect [data-baseweb="select"] > div > div {{
        background-color: {T['bg_input']} !important;
        color: {T['text_main']} !important;
    }}
    .stSelectbox [data-baseweb="select"] span,
    .stSelectbox [data-baseweb="select"] input,
    .stMultiSelect [data-baseweb="select"] span,
    .stMultiSelect [data-baseweb="select"] input {{
        color: {T['text_main']} !important;
    }}
    .stTextInput [data-baseweb="base-input"],
    .stTextArea [data-baseweb="textarea"],
    .stSelectbox [data-baseweb="select"] > div,
    .stMultiSelect [data-baseweb="select"] > div,
    [data-testid="stChatInput"] > div {{
        border: 1px solid {T['border_strong']} !important;
        border-radius: 11px !important;
    }}
    .stSelectbox [data-baseweb="select"] svg,
    .stMultiSelect [data-baseweb="select"] svg {{
        fill: {T['text_muted']} !important;
        color: {T['text_muted']} !important;
    }}
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    ul[role="listbox"],
    div[role="listbox"] {{
        background-color: {T['bg_card']} !important;
        color: {T['text_main']} !important;
        border-color: {T['border_strong']} !important;
    }}
    [data-baseweb="menu"] li,
    ul[role="listbox"] li,
    [role="option"],
    [role="option"] * {{
        background-color: transparent !important;
        color: {T['text_main']} !important;
    }}
    [role="option"]:hover,
    [role="option"][aria-selected="true"] {{
        background-color: {A['soft']} !important;
        color: {T['text_main']} !important;
    }}
    [data-baseweb="tag"] {{
        background-color: {A['soft']} !important;
        border: 1px solid {A['primary']} !important;
    }}
    [data-baseweb="tag"] * {{
        color: {T['text_main']} !important;
    }}
    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder,
    [data-testid="stChatInput"] textarea::placeholder {{
        color: {T['text_soft']} !important;
    }}
    .stTextInput label, .stTextArea label, .stSelectbox label,
    .stMultiSelect label, .stRadio label, .stCheckbox label,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] p,
    .stRadio div[role="radiogroup"] label p,
    .stRadio div[role="radiogroup"] label span,
    .stCheckbox label p,
    .stCheckbox label span,
    label[data-baseweb="checkbox"] p,
    label[data-baseweb="checkbox"] span,
    [data-testid="stToggle"] p,
    [data-testid="stToggle"] span {{
        color: {T['text_main']} !important;
        font-weight: 600 !important;
    }}
    .stRadio div[role="radiogroup"] label p,
    .stCheckbox label p,
    label[data-baseweb="checkbox"] p,
    [data-testid="stToggle"] p {{
        font-weight: 500 !important;
    }}
    [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stFileUploaderFile"],
    [data-testid="stFileUploaderFile"] *,
    [data-testid="stSpinner"] * {{
        color: {T['text_main']} !important;
    }}
    [data-testid="stFileUploaderDropzone"] {{
        background-color: {T['bg_card_alt']} !important;
        border: 1.5px dashed {A['primary']} !important;
        border-radius: 16px !important;
        padding: 18px !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background-color: {T['bg_card']} !important;
        color: {T['text_main']} !important;
        border: 1px solid {T['border_strong']} !important;
        border-radius: 10px !important;
    }}

    /* Code, Links, Tooltips, Alerts, Charts & DataFrames */
    code {{
        background-color: {T['bg_card_alt']} !important;
        color: {A['primary'] if not T['is_dark'] else '#a5b4fc'} !important;
        padding: 1px 5px;
        border-radius: 5px;
        border: 1px solid {T['border']};
    }}
    pre, pre code {{
        background-color: {T['bg_card_alt']} !important;
        color: {T['text_main']} !important;
    }}
    .stMarkdown a {{
        color: {A['primary'] if not T['is_dark'] else '#93c5fd'} !important;
    }}
    [data-testid="stTooltipContent"],
    div[role="tooltip"] {{
        background-color: {T['bg_card']} !important;
        color: {T['text_main']} !important;
        border: 1px solid {T['border_strong']} !important;
    }}
    div[role="dialog"] [data-testid="stAlert"] p,
    div[role="dialog"] [data-testid="stAlert"] li,
    div[role="dialog"] [data-testid="stAlert"] strong,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] li,
    [data-testid="stAlert"] strong {{
        color: #0f172a !important;
    }}
    {"""
    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"],
    [data-testid="stJson"] {{
        background-color: #ffffff !important;
        border-radius: 12px !important;
        padding: 10px !important;
    }}
    """ if T['is_dark'] else ""}

    /* Buttons */
    .stButton > button, .stDownloadButton > button {{
        border-radius: 11px !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        border: 1px solid {T['border_strong']} !important;
        background-color: {T['bg_card']} !important;
        color: {T['text_main']} !important;
        box-shadow: {T['shadow']};
        transition: transform 0.14s ease, border-color 0.14s ease !important;
    }}
    .stButton > button *, .stDownloadButton > button * {{
        color: {T['text_main']} !important;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        transform: translateY(-1px);
        border-color: {A['primary']} !important;
    }}
    .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{
        background-color: {A['primary']} !important;
        border-color: {A['primary']} !important;
        color: #ffffff !important;
    }}
    .stButton > button[kind="primary"] *, .stDownloadButton > button[kind="primary"] * {{
        color: #ffffff !important;
    }}
    .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {{
        background-color: {A['hover']} !important;
    }}

    /* Expanders, Metrics & Chat */
    [data-testid="stExpander"] {{
        background-color: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        border-radius: 14px !important;
        box-shadow: {T['shadow']};
    }}
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary * {{
        color: {T['text_main']} !important;
    }}
    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {{
        color: {T['text_main']} !important;
    }}
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {{
        color: {T['text_muted']} !important;
    }}
    [data-testid="stChatMessage"] {{
        background-color: {T['bg_card']} !important;
        border: 1px solid {T['border']} !important;
        border-radius: 16px !important;
        padding: 14px 18px !important;
        box-shadow: {T['shadow']};
    }}
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] strong {{
        color: {T['text_main']} !important;
    }}

    /* Custom Surface Components */
    .echo-card {{
        background-color: {T['bg_card']};
        border: 1px solid {T['border']};
        border-radius: 16px;
        padding: {card_pad};
        box-shadow: {T['shadow']};
        margin-bottom: {card_margin};
    }}
    .echo-hero {{
        background-color: {T['bg_card']};
        border: 1px solid {T['border']};
        border-left: 5px solid {A['primary']};
        border-radius: 18px;
        padding: {hero_pad};
        box-shadow: {T['shadow']};
        margin-bottom: {card_margin};
    }}
    .echo-kpi {{
        background-color: {T['bg_card']};
        border: 1px solid {T['border']};
        border-radius: 15px;
        padding: {kpi_pad};
        box-shadow: {T['shadow']};
        position: relative;
        overflow: hidden;
    }}
    .echo-kpi::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: var(--accent, {A['primary']});
    }}
    .echo-kpi-label {{ font-size: 12px; color: {T['text_soft']}; font-weight: 600; }}
    .echo-kpi-val {{ font-size: 28px; font-weight: 800; color: {T['text_main']}; margin-top: 5px; line-height: 1.1; }}
    .echo-kpi-sub {{ font-size: 11px; color: {T['text_soft']}; margin-top: 5px; }}

    .echo-launcher {{
        background-color: {T['bg_card']};
        border: 1px solid {T['border']};
        border-radius: 16px;
        padding: {launcher_pad};
        box-shadow: {T['shadow']};
        min-height: {launcher_min_h};
    }}
    .echo-launcher-title {{ font-size: 15px; font-weight: 700; color: {T['text_main']}; margin-bottom: 6px; }}
    .echo-launcher-desc {{ font-size: 12.5px; color: {T['text_muted']}; line-height: 1.48; }}

    .echo-empty {{
        background-color: {T['bg_card_alt']};
        border: 1.5px dashed {T['border_strong']};
        border-radius: 16px;
        padding: 32px 24px;
        text-align: center;
        color: {T['text_muted']};
    }}

    .echo-chip {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: {T['bg_card_alt']};
        border: 1px solid {T['border']};
        border-radius: 9999px;
        padding: 4px 12px;
        font-size: 12px;
        color: {T['text_muted']};
        font-weight: 600;
    }}
    .echo-chip-accent {{
        background-color: {A['soft']};
        border-color: {A['primary']};
        color: {A['primary'] if not T['is_dark'] else '#e0e7ff'};
    }}

    .echo-banner {{
        border-radius: 15px;
        padding: 16px 18px;
        margin: 6px 0 14px 0;
        border: 1px solid;
    }}
    .echo-conflict {{ background: {T['banner_conflict_bg']}; border-color: #ef4444; color: {T['banner_conflict_fg']}; }}
    .echo-supersedes {{ background: {T['banner_sup_bg']}; border-color: #f59e0b; color: {T['banner_sup_fg']}; }}
    .echo-extends {{ background: {T['banner_ext_bg']}; border-color: #6366f1; color: {T['banner_ext_fg']}; }}
    .echo-new {{ background: {T['banner_new_bg']}; border-color: #10b981; color: {T['banner_new_fg']}; }}

    .echo-radar-card {{
        background: {T['radar_bg']};
        border: 1px solid {T['radar_border']};
        color: {T['radar_fg']};
        border-radius: 15px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }}

    .echo-pill {{
        display: inline-block;
        padding: 2px 10px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .pill-high {{ background: rgba(239, 68, 68, 0.16); color: #dc2626; border: 1px solid rgba(239, 68, 68, 0.45); }}
    .pill-medium {{ background: rgba(245, 158, 11, 0.16); color: #d97706; border: 1px solid rgba(245, 158, 11, 0.45); }}
    .pill-low {{ background: rgba(16, 185, 129, 0.16); color: #059669; border: 1px solid rgba(16, 185, 129, 0.45); }}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Settings Modal Dialog (Triggered from Top-Right Gear Button)
# ---------------------------------------------------------------------------
@st.dialog("Workspace & Theme Settings", width="large")
def open_settings_dialog() -> None:
    st.caption("Tailor Project Echo's appearance, active services, industry tuning, and session API key.")
    if st.session_state.get("settings_feedback"):
        st.success(st.session_state.settings_feedback)

    s_tab1, s_tab2, s_tab3, s_tab4, s_tab5 = st.tabs(
        ["Appearance & Theme", "Services (On / Off)", "Industry & Tuning", "Sample Data", "API Key"]
    )

    with s_tab1:
        if st.session_state.get("dlg_theme_pick") not in THEMES:
            st.session_state.dlg_theme_pick = "Daylight Executive"
        if st.session_state.get("dlg_accent_pick") not in ACCENTS:
            st.session_state.dlg_accent_pick = "Indigo"
        if st.session_state.get("dlg_density_pick") not in {"Comfortable", "Compact"}:
            st.session_state.dlg_density_pick = "Comfortable"

        theme_pick = st.selectbox(
            "Color Theme",
            options=list(THEMES.keys()),
            key="dlg_theme_pick",
        )
        accent_pick = st.selectbox(
            "Brand Accent Color",
            options=list(ACCENTS.keys()),
            key="dlg_accent_pick",
        )
        density_pick = st.radio(
            "Layout Spacing",
            options=["Comfortable", "Compact"],
            horizontal=True,
            key="dlg_density_pick",
        )
        guide_pick = st.checkbox(
            "Show helpful quick-start tips on Home",
            key="dlg_guide_pick",
        )

    with s_tab2:
        st.markdown("**Choose which services are active for your company.** Disabled services are hidden from the menu and Home page.")
        c_s1, c_s2 = st.columns(2)
        with c_s1:
            svc_ask = st.toggle("Ask Echo (Q&A Assistant)", key="dlg_svc_ask")
            svc_doc = st.toggle("Add & Check Documents", key="dlg_svc_doc")
            svc_conf = st.toggle("Automatic Conflict Alerts", key="dlg_svc_conf")
            svc_radar = st.toggle("Past Lesson Finder", key="dlg_svc_radar")
        with c_s2:
            svc_risk = st.toggle("Pre-Approval Risk Check", key="dlg_svc_risk")
            svc_brief = st.toggle("Team Onboarding Briefs", key="dlg_svc_brief")
            svc_map = st.toggle("Visual Knowledge Map", key="dlg_svc_map")
            svc_qual = st.toggle("Accuracy & Quality Benchmark", key="dlg_svc_qual")

    with s_tab3:
        preset_keys = list(echo_engine.INDUSTRY_PRESETS.keys())
        if st.session_state.get("dlg_ind_pick") not in preset_keys:
            st.session_state.dlg_ind_pick = "Custom"
        ind_pick = st.selectbox("Industry Template", options=preset_keys, key="dlg_ind_pick")

        st.button(
            "Load Defaults for Selected Industry",
            on_click=_load_industry_defaults_cb,
            key="dlg_load_defaults_btn",
        )

        org_pick = st.text_input("Company / Organization Name", key="dlg_org_pick")
        tagline_pick = st.text_input("Home Welcome Tagline", key="dlg_tagline_pick")
        unit_pick = st.text_input(
            "Team / Group Label (e.g. Department, Plant, Practice Group, Project)",
            key="dlg_unit_pick",
        )
        raw_dlg_cats = st.session_state.get("dlg_cats_pick") or []
        safe_dlg_cats = [c for c in raw_dlg_cats if c in echo_engine.ALL_KNOWLEDGE_CATEGORIES]
        if safe_dlg_cats != raw_dlg_cats:
            st.session_state.dlg_cats_pick = safe_dlg_cats or list(echo_engine.ALL_KNOWLEDGE_CATEGORIES[:4])

        cats_pick = st.multiselect(
            "Topics Echo Highlights in Documents",
            options=echo_engine.ALL_KNOWLEDGE_CATEGORIES,
            key="dlg_cats_pick",
        )
        custom_topics_pick = st.text_input(
            "Custom Industry Keywords to Track (comma-separated)",
            placeholder="e.g. HIPAA, ISO-9001, Cold Chain, SLA",
            key="dlg_custom_topics",
        )
        tone_labels = {
            "Strict Audit": "Detailed (with exact policy quotes)",
            "Executive Summary": "Short Executive Summary",
        }
        if st.session_state.get("dlg_tone_pick") not in echo_engine.ANSWER_TONES:
            st.session_state.dlg_tone_pick = "Strict Audit"
        tone_pick = st.radio(
            "Default Answer Style",
            options=echo_engine.ANSWER_TONES,
            format_func=lambda x: tone_labels.get(x, x),
            horizontal=True,
            key="dlg_tone_pick",
        )

    with s_tab4:
        st.markdown("**Try Project Echo with Any Industry**")
        st.caption("Generates 3 interconnected sample documents (a past fix, a company policy, and a conflicting proposal) tailored to any industry you enter.")
        gen_ind = st.text_input("Target Industry", key="dlg_gen_ind")
        gen_org = st.text_input("Target Company Name", key="dlg_gen_org")

        d_col1, d_col2 = st.columns(2)
        with d_col1:
            if st.button("Generate 3-Doc Industry Demo", type="primary", **_STRETCH_KW):
                with st.spinner(f"Creating sample workspace for {gen_org} ({gen_ind})..."):
                    try:
                        echo_engine.generate_custom_industry_workspace(
                            gen_ind,
                            gen_org,
                            workspace_config={
                                "industry": gen_ind,
                                "org_name": gen_org,
                                "categories": cats_pick or st.session_state.ws_categories,
                                "tone": tone_pick or st.session_state.ws_tone,
                            },
                        )
                        st.session_state.ws_industry = gen_ind if gen_ind in echo_engine.INDUSTRY_PRESETS else "Custom"
                        st.session_state.ws_org_name = gen_org.strip() or "Acme Corp"
                        st.session_state.ws_categories = cats_pick or st.session_state.ws_categories
                        st.session_state.ws_tone = tone_pick or st.session_state.ws_tone
                        st.session_state._pending_role = "All Roles"
                        st.session_state.chat_history = []
                        st.session_state.last_ingest = None
                        st.session_state.batch_ingest_results = []
                        st.session_state.radar_result = None
                        st.session_state.sim_result = None
                        st.session_state.onboarding_brief = None
                        st.session_state.decision_reasoning_cache = {}
                        st.session_state.pattern_discovery = None
                        st.session_state.lib_search_cache_key = None
                        st.session_state.lib_search_cache_val = None
                        _persist_current_settings()
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not create demo: {exc}")
        with d_col2:
            if st.button("Restore NovaPay Demo (11 Docs)", **_STRETCH_KW):
                echo_engine.reset_memory_store()
                _apply_industry_preset("Software & Fintech")
                st.session_state.chat_history = []
                st.session_state.last_ingest = None
                st.session_state.batch_ingest_results = []
                st.session_state.radar_result = None
                st.session_state.sim_result = None
                st.session_state.onboarding_brief = None
                st.session_state.decision_reasoning_cache = {}
                st.session_state.pattern_discovery = None
                st.session_state.lib_search_cache_key = None
                st.session_state.lib_search_cache_val = None
                _persist_current_settings()
                st.rerun()

    with s_tab5:
        st.markdown("**AI Connection (Adaption API Key)**")
        if echo_engine.is_api_configured():
            src_lbl = (
                "Session Override"
                if st.session_state.get("runtime_api_key")
                else "Environment / .env / Streamlit Secrets"
            )
            st.success(f"API key configured and active ({src_lbl}).")
        else:
            st.warning(
                "No valid `ADAPTION_API_KEY` found on this machine. "
                "If you cloned this repository on another laptop without `.env`, paste your Adaption API key below for this session."
            )
        entered_key = st.text_input(
            "Adaption API Key (stored in memory for this session only)",
            type="password",
            placeholder="pt_live_...",
            key="dlg_api_key_input",
        )
        ak_c1, ak_c2 = st.columns(2)
        with ak_c1:
            if st.button("Apply API Key", type="primary", **_STRETCH_KW):
                cleaned_key = entered_key.strip()
                if cleaned_key and "replace_me" not in cleaned_key:
                    os.environ["ADAPTION_API_KEY"] = cleaned_key
                    st.session_state.runtime_api_key = cleaned_key
                    st.session_state.settings_feedback = "API key activated for this session."
                    st.rerun()
                else:
                    st.error("Please enter a valid Adaption API key (not a placeholder).")
        with ak_c2:
            if st.button("Clear Session Key", **_STRETCH_KW):
                st.session_state.runtime_api_key = ""
                if os.getenv("ADAPTION_API_KEY") == entered_key.strip():
                    os.environ.pop("ADAPTION_API_KEY", None)
                _sync_secret_api_key()
                st.session_state.settings_feedback = "Session override cleared."
                st.rerun()

    st.divider()
    if st.button("Save & Apply Settings", type="primary", **_STRETCH_KW):
        prev_industry = st.session_state.ws_industry
        st.session_state.theme_name = theme_pick
        st.session_state.accent_name = accent_pick
        st.session_state.density = density_pick
        st.session_state.show_home_guide = guide_pick
        st.session_state.enabled_services = {
            "ask_echo": svc_ask,
            "doc_checker": svc_doc,
            "conflict_alerts": svc_conf,
            "lesson_finder": svc_radar,
            "risk_check": svc_risk,
            "team_briefs": svc_brief,
            "knowledge_map": svc_map,
            "quality_benchmark": svc_qual,
        }
        st.session_state.ws_industry = ind_pick
        st.session_state.ws_org_name = org_pick.strip() or "Your Organization"
        st.session_state.ws_tagline = tagline_pick.strip() or echo_engine.INDUSTRY_PRESETS["Custom"]["tagline"]
        st.session_state.ws_unit_label = unit_pick.strip() or "Department / Team"
        st.session_state.ws_categories = [
            c for c in cats_pick if c in echo_engine.ALL_KNOWLEDGE_CATEGORIES
        ] or list(echo_engine.ALL_KNOWLEDGE_CATEGORIES)
        st.session_state.ws_custom_topics = custom_topics_pick.strip()
        st.session_state.ws_tone = tone_pick
        if ind_pick != prev_industry:
            st.session_state._pending_role = "All Roles"
        st.session_state.lib_search_cache_key = None
        st.session_state.settings_feedback = ""
        _persist_current_settings()
        st.rerun()


# ---------------------------------------------------------------------------
# Sidebar Navigation Rail
# ---------------------------------------------------------------------------
with st.sidebar:
    health = echo_engine.get_health()
    org_initial = (st.session_state.ws_org_name[:1] or "E").upper()
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:12px;padding:4px 2px 14px 2px;">
            <div style="width:38px;height:38px;border-radius:11px;
                background:{A['primary']};color:#ffffff;font-weight:800;font-size:17px;
                display:flex;align-items:center;justify-content:center;">
                {_esc(org_initial)}
            </div>
            <div>
                <div style="font-size:15.5px;font-weight:800;color:{T['text_main']};">{_esc(st.session_state.ws_org_name)}</div>
                <div style="font-size:11.5px;color:{T['text_soft']};">Project Echo · {_esc(st.session_state.ws_industry)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.radio(
        "Menu",
        options=valid_pages,
        key="nav_page",
        label_visibility="collapsed",
    )

    st.divider()
    st.caption(f"Active Role: **{st.session_state.ws_role}**")
    st.caption(f"Theme: **{st.session_state.theme_name}**")
    if st.button("⚙️ Customize Theme & Services", **_STRETCH_KW, key="sidebar_settings_btn"):
        _sync_settings_dialog_state()
        open_settings_dialog()


# ---------------------------------------------------------------------------
# Workspace Data & Always-Visible Top Brand + Horizontal Navigation Bar
# ---------------------------------------------------------------------------
custom_topics_list = [t.strip() for t in str(st.session_state.ws_custom_topics or "").split(",") if t.strip()]
workspace_config: dict[str, Any] = {
    "industry": st.session_state.ws_industry,
    "org_name": st.session_state.ws_org_name,
    "categories": st.session_state.ws_categories or echo_engine.ALL_KNOWLEDGE_CATEGORIES,
    "custom_topics": custom_topics_list,
    "tone": st.session_state.ws_tone,
}

all_unfiltered_payload = echo_engine.get_memories(role=None)
all_unfiltered_memories = all_unfiltered_payload.get("memories", [])

preset_roles = echo_engine.INDUSTRY_PRESETS.get(
    st.session_state.ws_industry,
    echo_engine.INDUSTRY_PRESETS["Custom"],
)["roles"]
doc_roles = []
role_doc_counts: dict[str, int] = {}
for mem in all_unfiltered_memories:
    r_vis = mem.get("role_visibility") or []
    for r in r_vis:
        if r and r != "All Roles":
            if r not in doc_roles:
                doc_roles.append(r)
            role_doc_counts[r] = role_doc_counts.get(r, 0) + 1
# Memories with empty role_visibility or "All" are visible to every listed role
universal_count = sum(
    1 for m in all_unfiltered_memories
    if not (m.get("role_visibility") or []) or any(str(r).lower() == "all" for r in (m.get("role_visibility") or []))
)
all_role_opts = list(dict.fromkeys(["All Roles", *preset_roles, *doc_roles]))
for r in all_role_opts:
    if r != "All Roles":
        role_doc_counts[r] = role_doc_counts.get(r, 0) + universal_count

if st.session_state.get("_pending_role"):
    pending_r = st.session_state.pop("_pending_role")
    st.session_state.ws_role = pending_r if pending_r in all_role_opts else "All Roles"
    st.session_state.topbar_role_select = st.session_state.ws_role

if "topbar_role_select" not in st.session_state or st.session_state.topbar_role_select not in all_role_opts:
    st.session_state.topbar_role_select = (
        st.session_state.ws_role if st.session_state.ws_role in all_role_opts else "All Roles"
    )
if st.session_state.ws_role not in all_role_opts:
    st.session_state.ws_role = "All Roles"

# Row 1: Top Brand Bar + Role Filter + Top-Right Settings Gear
hdr_brand, hdr_role, hdr_settings = st.columns([6.8, 2.8, 2.4], gap="small")
with hdr_brand:
    org_initial = (st.session_state.ws_org_name[:1] or "E").upper()
    st.markdown(
        f"""
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:2px 0;">
            <div style="width:34px;height:34px;border-radius:10px;background:{A['primary']};
                color:#ffffff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center;">
                {_esc(org_initial)}
            </div>
            <span style="font-size:18px;font-weight:800;color:{T['text_main']};">Project Echo</span>
            <span class="echo-chip echo-chip-accent">{_esc(st.session_state.ws_org_name)}</span>
            <span class="echo-chip">{_esc(st.session_state.ws_industry)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hdr_role:
    st.session_state.ws_role = st.selectbox(
        "View As Role",
        options=all_role_opts,
        format_func=lambda r: (
            f"All Roles ({len(all_unfiltered_memories)} docs)"
            if r == "All Roles"
            else f"{r} ({role_doc_counts.get(r, 0)} docs)"
        ),
        label_visibility="collapsed",
        key="topbar_role_select",
    )
with hdr_settings:
    if st.button("⚙️ Settings", **_STRETCH_KW, key="topbar_settings_btn", help="Customize theme, brand accent, industry tuning, API key, and enable/disable services"):
        _sync_settings_dialog_state()
        open_settings_dialog()

role_filter = st.session_state.ws_role
unit_label = st.session_state.ws_unit_label

mem_payload = echo_engine.get_memories(role=role_filter)
memories = mem_payload.get("memories", [])
counts = mem_payload.get("counts", {})
projects = mem_payload.get("projects", [])
eval_data = mem_payload.get("last_evaluation")

active_page = st.session_state.nav_page
sample_questions = echo_engine.suggest_sample_questions(
    memories,
    st.session_state.ws_industry,
    st.session_state.ws_org_name,
)

# Row 2: Always-Visible Horizontal Top Navigation Bar
nav_cols = st.columns(len(valid_pages), gap="small")
for idx_nav, pg_name in enumerate(valid_pages):
    is_active = pg_name == active_page
    with nav_cols[idx_nav]:
        st.button(
            pg_name,
            key=f"topnav_{idx_nav}",
            type="primary" if is_active else "secondary",
            **_STRETCH_KW,
            on_click=_go_to_page,
            args=(pg_name,),
        )

st.markdown(f"<hr style='margin:6px 0 18px 0;border:none;border-top:1px solid {T['border']};'>", unsafe_allow_html=True)

if not echo_engine.is_api_configured():
    st.warning(
        "Adaption API key is not configured on this device. Non-AI browsing works, and AI features "
        "(Ask Echo, Document Check, Risk Check, Briefs, Custom Demo) can be enabled right away in **⚙️ Settings → API Key** (or `.env` / Streamlit Secrets)."
    )


def _render_conflict_cards() -> None:
    if not svc.get("conflict_alerts", True):
        return
    seen_pairs: set[tuple[str, str]] = set()
    conflict_cards = []
    for m in memories:
        for c in m.get("conflicts_with") or []:
            pair = tuple(sorted((m["id"], c["memory_id"])))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                conflict_cards.append((m, c))
    if not conflict_cards:
        st.success("No rule conflicts detected in your current view.")
        return
    for m, c in conflict_cards:
        st.markdown(
            f"""
            <div class="echo-banner echo-conflict" style="margin:8px 0;">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                    <strong style="font-size:14px;">{_esc(m['title'])} ({_esc(m['date'])}) &nbsp;vs.&nbsp; {_esc(c['title'])}</strong>
                    <span class="echo-pill pill-high">Needs Review</span>
                </div>
                <div style="font-size:13px;margin-top:6px;line-height:1.5;">{_esc(c['reason'])}</div>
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
        f"    classDef activeNode {T['node_active']}",
        f"    classDef supersededNode {T['node_superseded']}",
        f"    classDef conflictNode {T['node_conflict']}",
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
# PAGE 1: HOME (Complete Launchpad for ALL Enabled Services)
# ===========================================================================
if active_page == "Home":
    st.markdown(
        f"""
        <div class="echo-hero">
            <div style="font-size:26px;font-weight:800;color:{T['text_main']};margin-bottom:6px;">
                {_esc(st.session_state.ws_org_name)} Knowledge Hub
            </div>
            <div style="font-size:14.5px;color:{T['text_muted']};line-height:1.55;max-width:820px;">
                {_esc(st.session_state.ws_tagline)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick Ask right from the Home page (when Ask Echo is enabled)
    if svc.get("ask_echo", True):
        qa_c1, qa_c2 = st.columns([9, 3])
        with qa_c1:
            home_q = st.text_input(
                "Ask a quick question",
                placeholder=f"Ask anything about {st.session_state.ws_org_name}'s rules, procedures, or past lessons...",
                label_visibility="collapsed",
                key="home_quick_ask_input",
            )
        with qa_c2:
            st.button(
                "Ask Echo →",
                type="primary",
                **_STRETCH_KW,
                key="home_quick_ask_btn",
                on_click=_submit_home_quick_ask,
            )
        if st.session_state.pop("_home_quick_ask_empty", False):
            st.warning("Type a question first before clicking Ask Echo.")

    # Dynamic KPI row adapting to enabled services
    kpi_items = [
        ("Saved Documents", counts.get("total", 0), f"Scoped to {role_filter}", A["primary"]),
        ("Active Rules & Decisions", counts.get("active", 0), "Currently in effect", "#10b981"),
        ("Replaced / Historical", counts.get("superseded", 0), "Kept for history", "#f59e0b"),
    ]
    if svc.get("conflict_alerts", True):
        kpi_items.append(("Conflicts to Review", counts.get("conflicting", 0), "Clashing documents", "#ef4444"))
    if svc.get("quality_benchmark", True):
        score_str = f"{eval_data.get('overall_score', 0):.0f}%" if eval_data and eval_data.get("overall_score") is not None else "Not Run"
        kpi_items.append(("Verification Score", score_str, "10-test accuracy check", "#8b5cf6"))

    kpi_cols = st.columns(len(kpi_items))
    for col, (lbl, val, sub, accent_hex) in zip(kpi_cols, kpi_items):
        col.markdown(
            f"<div class='echo-kpi' style='--accent:{accent_hex};'>"
            f"<div class='echo-kpi-label'>{_esc(lbl)}</div>"
            f"<div class='echo-kpi-val'>{_esc(val)}</div>"
            f"<div class='echo-kpi-sub'>{_esc(sub)}</div></div>",
            unsafe_allow_html=True,
        )

    st.write("")

    # Complete All-Services Launcher Grid on Home
    st.markdown("#### Everything Available in Your Workspace")
    launcher_cards: list[tuple[str, str, str, str, str | None]] = []
    if svc.get("ask_echo", True):
        launcher_cards.append(
            ("Ask Echo (Q&A)", "Get instant, verified answers backed by exact source documents and dates.", "Ask Echo", "Open Q&A →", None)
        )
    if svc.get("doc_checker", True):
        launcher_cards.append(
            ("Add & Check Documents", f"Upload PDF, Word-text, or CSV files for any {unit_label.lower()} to check for conflicts.", "Add & Check Docs", "Upload or Paste →", None)
        )
    if svc.get("lesson_finder", True):
        launcher_cards.append(
            ("Past Lesson Finder", f"Surface solved problems and proven fixes from other {unit_label.lower()}s.", "Lessons & Risk Check", "Find Lessons →", "Find Similar Past Solutions")
        )
    if svc.get("risk_check", True):
        launcher_cards.append(
            ("Pre-Approval Risk Check", "Stress-test a new proposal or SOP change before approving it.", "Lessons & Risk Check", "Check a Plan →", "Check a Plan Before Approving")
        )
    if svc.get("team_briefs", True):
        launcher_cards.append(
            ("Team Onboarding Briefs", f"Generate a downloadable executive summary for any {unit_label.lower()}.", "Team Briefs", "Create Brief →", None)
        )
    launcher_cards.append(
        ("Document Library", "Search all company documents by keyword or related concepts and read full records.", "Document Library", "Browse & Search →", None)
    )
    if svc.get("knowledge_map", True) or svc.get("quality_benchmark", True):
        launcher_cards.append(
            ("Knowledge Map & Quality", "View the visual connection map across teams and run 10 automated accuracy checks.", "Knowledge Map & Quality", "Open Map & Quality →", None)
        )

    for row_start in range(0, len(launcher_cards), 3):
        row_items = launcher_cards[row_start : row_start + 3]
        cols = st.columns(3, gap="medium")
        for idx_c, (title, desc, target_pg, btn_lbl, mode_arg) in enumerate(row_items):
            with cols[idx_c]:
                st.markdown(
                    f"<div class='echo-launcher'>"
                    f"<div class='echo-launcher-title'>{_esc(title)}</div>"
                    f"<div class='echo-launcher-desc'>{_esc(desc)}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                st.button(
                    btn_lbl,
                    key=f"home_launch_{row_start}_{idx_c}",
                    **_STRETCH_KW,
                    on_click=_go_to_page,
                    args=(target_pg, mode_arg),
                )

    st.write("")
    if st.session_state.show_home_guide:
        st.markdown(
            f"<div class='echo-card' style='font-size:13px;color:{T['text_muted']};'>"
            f"<strong>Tailored for {_esc(st.session_state.ws_industry)}:</strong> "
            f"Click <strong>⚙️ Settings</strong> in the top-right corner anytime to change the color theme, switch industries, tune tracked topics, or turn any service on or off."
            f"</div>",
            unsafe_allow_html=True,
        )

    col_h_l, col_h_r = st.columns([6, 6], gap="large")
    with col_h_l:
        if svc.get("conflict_alerts", True):
            st.markdown("#### Active Rule Conflicts")
            _render_conflict_cards()
        else:
            st.markdown("#### Active Topics Tracked")
            topics_str = ", ".join(workspace_config["categories"] + custom_topics_list)
            st.info(f"Highlighting: {topics_str}")

    with col_h_r:
        st.markdown(f"#### Recent {unit_label} Documents")
        for m in memories[:4]:
            st.markdown(
                f"""
                <div class="echo-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                        <strong style="font-size:13.5px;color:{T['text_main']};">{_esc(m['title'])}</strong>
                        <span style="font-size:11.5px;color:{T['text_soft']};white-space:nowrap;">{_esc(m['date'])}</span>
                    </div>
                    <div style="font-size:12px;color:{T['text_soft']};margin-top:2px;">{_esc(m['project'])} · {_esc(_friendly_status(m.get('lifecycle_status', 'ACTIVE')))}</div>
                    <div style="font-size:12.5px;color:{T['text_muted']};margin-top:6px;line-height:1.45;">{_esc((m.get('summary') or '')[:150])}...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ===========================================================================
# PAGE 2: ASK ECHO (Q&A)
# ===========================================================================
elif active_page == "Ask Echo":
    ask_hdr_l, ask_hdr_r = st.columns([9.5, 2.5])
    with ask_hdr_l:
        st.markdown(
            f"<div class='echo-card' style='margin-bottom:8px;'>"
            f"<strong>Ask Echo — Verified Answers for {_esc(st.session_state.ws_org_name)}</strong>"
            f"<div style='font-size:12.5px;color:{T['text_muted']};margin-top:3px;'>"
            f"Every answer cites its source document and date. Follow-up questions remember recent context, and Echo refuses to guess if facts aren't verified."
            f"</div></div>",
            unsafe_allow_html=True,
        )
    with ask_hdr_r:
        if st.session_state.chat_history:
            st.write("")
            if st.button("Clear Chat", **_STRETCH_KW, key="ask_clear_btn"):
                st.session_state.chat_history = []
                st.rerun()

    if role_filter != "All Roles":
        st.caption(
            f"Role Scope Active: **{role_filter}** ({len(memories)} visible document{'s' if len(memories) != 1 else ''}). "
            "Switch top-right role filter to **All Roles** to search across all company documents."
        )
        if not memories:
            st.info(f"No documents in this workspace are assigned to **{role_filter}**. Switch to **All Roles** in the top bar.")

    p1, p2, p3 = st.columns(3)
    preset_question: str | None = None
    with p1:
        if st.button(sample_questions[0], **_STRETCH_KW, key="ask_p1"):
            preset_question = sample_questions[0]
    with p2:
        if st.button(sample_questions[1], **_STRETCH_KW, key="ask_p2"):
            preset_question = sample_questions[1]
    with p3:
        if st.button(
            "Guardrail Test: Ask Unverified Fact",
            **_STRETCH_KW,
            key="ask_p3",
            help=f"Tests Echo's anti-hallucination guardrail with: '{sample_questions[2]}'",
        ):
            preset_question = sample_questions[2]

    pending_q = st.session_state.pending_home_question
    st.session_state.pending_home_question = None
    typed_question = st.chat_input(f"Ask a question about {st.session_state.ws_org_name}'s documents...")
    active_question = pending_q or preset_question or typed_question

    if active_question:
        try:
            with st.spinner("Searching company documents and verifying sources..."):
                ans_payload = echo_engine.ask_echo(
                    active_question,
                    role=role_filter,
                    workspace_config=workspace_config,
                    history=st.session_state.chat_history[-4:],
                )
            st.session_state.chat_history.append(ans_payload)
            st.rerun()
        except Exception as exc:
            st.error(
                f"Echo couldn't complete that request right now: {exc}. "
                "Please check your API key in Settings or try again."
            )

    if not st.session_state.chat_history:
        st.markdown(
            "<div class='echo-empty' style='margin-top:14px;'>"
            "<div style='font-size:15.5px;font-weight:700;margin-bottom:6px;'>Type a question below or pick an example above</div>"
            "Echo automatically highlights current rules, warns about replaced or conflicting policies, and attaches the exact sources."
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        for entry in st.session_state.chat_history:
            with st.chat_message("user"):
                st.markdown(entry["question"])
            with st.chat_message("assistant"):
                if entry.get("refused"):
                    st.warning(f"{entry['answer']}  \n*(Guardrail active: no verified organizational record covers this question.)*")
                else:
                    st.markdown(entry["answer"])
                    sources = entry.get("sources") or []
                    if sources:
                        with st.expander(f"Sources Used ({len(sources)} document{'s' if len(sources) > 1 else ''})"):
                            for src in sources:
                                st.markdown(
                                    f"- **{src['title']}** ({src['date']}) · {src['project']} · *{_friendly_status(src['lifecycle_status'])}*\n"
                                    f"  {src['summary']}"
                                )


# ===========================================================================
# PAGE 3: ADD & CHECK DOCS (Supports Batch Multi-File Upload + Pasted Text)
# ===========================================================================
elif active_page == "Add & Check Docs":
    left_col, right_col = st.columns([5, 7], gap="large")

    with left_col:
        st.markdown("#### Step 1: Add Documents or Notes")
        uploaded_files = st.file_uploader(
            "Upload one or multiple files (PDF, Word-exported text, Markdown, or CSV)",
            type=["pdf", "md", "txt", "csv"],
            accept_multiple_files=True,
        )

        st.caption("Or try a 1-click sample document:")
        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("Sample: Incident Note", **_STRETCH_KW):
                if echo_engine.LIVE_DEMO_PATH.exists():
                    st.session_state.ingest_text_draft = echo_engine.LIVE_DEMO_PATH.read_text(encoding="utf-8")
                    st.session_state.ingest_project_hint = "Project Atlas"
                    st.session_state.ingest_author_hint = "Devon Brooks"
                    st.rerun()
        with btn_c2:
            if st.button("Sample: Conflicting Rule", **_STRETCH_KW):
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
            "Or paste meeting notes, emails, or SOP text",
            value=st.session_state.ingest_text_draft,
            height=190,
            placeholder="Paste any decision, policy, meeting note, or incident summary...",
        )

        with st.expander(f"Optional: Specify {unit_label} & Author", expanded=False):
            h_c1, h_c2 = st.columns(2)
            with h_c1:
                st.session_state.ingest_project_hint = st.text_input(
                    unit_label,
                    value=st.session_state.ingest_project_hint,
                    placeholder="Auto-detected if blank",
                )
            with h_c2:
                st.session_state.ingest_author_hint = st.text_input(
                    "Author Name",
                    value=st.session_state.ingest_author_hint,
                    placeholder="Auto-detected if blank",
                )

        if st.session_state.ingest_errors:
            st.error("Some files failed: " + " | ".join(st.session_state.ingest_errors))

        if st.button("Analyze & Save Document(s)", type="primary", **_STRETCH_KW):
            has_files = bool(uploaded_files)
            has_text = bool(st.session_state.ingest_text_draft.strip())
            if not has_files and not has_text:
                st.warning("Please upload one or more files, or paste text first.")
            else:
                st.session_state.ingest_errors = []
                items_to_ingest: list[dict[str, Any]] = []
                for uf in (uploaded_files or []):
                    items_to_ingest.append({"file_bytes": uf.getvalue(), "filename": uf.name, "raw_text": None})
                if has_text:
                    items_to_ingest.append({"file_bytes": None, "filename": "pasted-note.md", "raw_text": st.session_state.ingest_text_draft.strip()})

                batch_results: list[dict[str, Any]] = []
                errors: list[str] = []
                prog = st.progress(0.0, text="Starting analysis...")
                total_items = len(items_to_ingest)

                for idx_i, item in enumerate(items_to_ingest, start=1):
                    label_name = item["filename"] or f"Document {idx_i}"
                    prog.progress((idx_i - 1) / total_items, text=f"Analyzing {label_name} ({idx_i}/{total_items})...")
                    try:
                        ingest_res = echo_engine.ingest_document(
                            file_bytes=item["file_bytes"],
                            filename=item["filename"],
                            raw_text=item["raw_text"],
                            project=st.session_state.ingest_project_hint.strip() or None,
                            author=st.session_state.ingest_author_hint.strip() or None,
                            role=None if role_filter == "All Roles" else role_filter,
                            workspace_config=workspace_config,
                            enable_conflict_check=svc.get("conflict_alerts", True),
                            enable_radar=svc.get("lesson_finder", True),
                        )
                        batch_results.append(ingest_res)
                    except Exception as exc:
                        errors.append(f"{label_name}: {exc}")

                prog.progress(1.0, text="Complete!")
                st.session_state.ingest_errors = errors
                if batch_results:
                    st.session_state.batch_ingest_results = batch_results
                    st.session_state.last_ingest = batch_results[-1]
                    st.session_state.lib_search_cache_key = None
                    st.session_state.pattern_discovery = None
                    st.success(f"Analyzed and saved {len(batch_results)} document(s)!")
                    st.rerun()
                elif errors:
                    st.error("Some files failed: " + " | ".join(errors))

    with right_col:
        st.markdown("#### Step 2: Results")
        batch_list = st.session_state.batch_ingest_results or []
        res = st.session_state.last_ingest

        if len(batch_list) > 1:
            batch_titles = [
                f"{i + 1}. {b['extracted']['title']} [{_friendly_status(b['conflict_alert'].get('status', 'NEW'))}]"
                for i, b in enumerate(batch_list)
            ]
            chosen_idx = st.selectbox(
                f"Batch Upload Summary ({len(batch_list)} documents processed — pick one to inspect)",
                options=list(range(len(batch_list))),
                format_func=lambda idx: batch_titles[idx],
            )
            res = batch_list[chosen_idx]

        if not res:
            st.markdown(
                "<div class='echo-empty'>"
                "<div style='font-size:15.5px;font-weight:700;margin-bottom:6px;'>Ready to review your document(s)</div>"
                "Drop one or multiple files on the left (or click a sample button), then press <strong>Analyze & Save Document(s)</strong>."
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
                        <strong style="font-size:15px;">{_esc(_friendly_status(status))}</strong>
                        <span class="echo-pill {'pill-high' if status == 'CONFLICT' else 'pill-medium' if status == 'SUPERSEDES' else 'pill-low'}">
                            Priority: {_esc(alert.get('severity', 'low'))}
                        </span>
                    </div>
                    {f"<div style='font-size:12.5px;margin-top:6px;'>Related Document: <strong>{_esc(alert.get('target_title'))}</strong></div>" if alert.get('target_title') else ""}
                    <p style="margin-top:8px;font-size:13.5px;line-height:1.55;">{_esc(alert.get('explanation', ''))}</p>
                    <div style="margin-top:8px;font-size:12.5px;"><strong>Next Step:</strong> {_esc(alert.get('recommended_action', ''))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fk_matches = (res.get("forgotten_knowledge") or {}).get("matches", [])
            if svc.get("lesson_finder", True) and fk_matches:
                st.markdown("##### Helpful Past Lessons Found")
                for m in fk_matches:
                    pct = int(round((m.get("similarity_score") or 0.85) * 100))
                    st.markdown(
                        f"""
                        <div class="echo-radar-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span style="font-size:12px;font-weight:700;">From {_esc(m.get('target_project'))} · {_esc(m.get('target_date'))}</span>
                                <span class="echo-pill pill-low">{pct}% Match</span>
                            </div>
                            <div style="font-size:15px;font-weight:700;margin-top:6px;">{_esc(m.get('headline'))}</div>
                            <p style="font-size:13px;margin-top:4px;line-height:1.5;">{_esc(m.get('why_it_matters'))}</p>
                            <p style="font-size:12.5px;margin-top:8px;"><strong>Proven Fix:</strong> {_esc(m.get('recommended_action'))}</p>
                            <div style="font-size:11.5px;opacity:0.85;margin-top:4px;">Source: {_esc(m.get('target_title'))}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            ext = res.get("extracted", {})
            takeaways = list(ext.get("key_decisions") or []) + [
                ll for ll in (ext.get("lessons_learned") or [])
                if ll not in (ext.get("key_decisions") or [])
            ]
            decisions_html = "".join(f"<li>{_esc(d)}</li>" for d in takeaways)
            st.markdown(
                f"""
                <div class="echo-card">
                    <div style="font-size:11px;text-transform:uppercase;color:{T['text_soft']};font-weight:700;">Plain-English Summary</div>
                    <div style="font-size:16px;font-weight:700;color:{T['text_main']};margin-top:4px;">{_esc(ext.get('title'))}</div>
                    <div style="font-size:12px;color:{T['text_soft']};margin-top:2px;">{_esc(unit_label)}: {_esc(ext.get('project'))} · Date: {_esc(ext.get('date'))} · Author: {_esc(ext.get('author'))}</div>
                    <p style="font-size:13.5px;color:{T['text_muted']};margin-top:10px;line-height:1.55;">{_esc(ext.get('summary', ''))}</p>
                    {f"<div style='font-size:12px;font-weight:700;color:{T['text_main']};margin-top:10px;'>Key Takeaways</div><ul style='margin:4px 0 0 18px;font-size:13px;color:{T['text_muted']};'>{decisions_html}</ul>" if decisions_html else ""}
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("Technical Details (Extracted JSON)", expanded=False):
                st.json(ext)

    if svc.get("conflict_alerts", True):
        st.divider()
        st.markdown("#### Active Rule Conflicts")
        _render_conflict_cards()


# ===========================================================================
# PAGE 4: LESSONS & RISK CHECK
# ===========================================================================
elif active_page == "Lessons & Risk Check":
    available_modes = []
    if svc.get("lesson_finder", True):
        available_modes.append("Find Similar Past Solutions")
    if svc.get("risk_check", True):
        available_modes.append("Check a Plan Before Approving")

    if not available_modes:
        st.info("Enable Past Lesson Finder or Pre-Approval Risk Check in Settings to use this view.")
    else:
        if st.session_state.radar_mode not in available_modes:
            st.session_state.radar_mode = available_modes[0]

        if len(available_modes) > 1:
            st.session_state.radar_mode = st.radio(
                "Choose a tool:",
                options=available_modes,
                index=available_modes.index(st.session_state.radar_mode),
                horizontal=True,
            )

    if st.session_state.radar_mode == "Find Similar Past Solutions":
        st.markdown("#### Past Lesson Finder")
        st.caption(f"Describe a current issue—or leave blank to scan across all {unit_label.lower()}s for reusable fixes.")

        rc1, rc2 = st.columns([3, 7])
        with rc1:
            radar_proj = st.text_input(f"Your {unit_label}", placeholder=f"e.g. {projects[0] if projects else 'Operations'}")
        with rc2:
            radar_ctx = st.text_input(
                "Describe the problem or symptom",
                placeholder="e.g. Slow response times during peak traffic, approval bottlenecks, or recurring failures",
            )

        if st.button("Find Past Solutions", type="primary"):
            try:
                with st.spinner("Searching across company history..."):
                    st.session_state.radar_result = echo_engine.discover_forgotten_knowledge(
                        context=radar_ctx.strip() or None,
                        project=radar_proj.strip() or None,
                        role=role_filter,
                        workspace_config=workspace_config,
                    )
            except Exception as exc:
                st.error(f"Could not scan past solutions: {exc}. Please check your API key in Settings -> API Key.")

        rr = st.session_state.radar_result
        if not rr:
            st.markdown(
                "<div class='echo-empty'>"
                "<div style='font-size:15px;font-weight:700;margin-bottom:4px;'>Rediscover solutions your company already proved</div>"
                "Click <strong>Find Past Solutions</strong> to surface solved issues from other teams."
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            if rr.get("scan_summary"):
                st.info(rr["scan_summary"])
            for m in rr.get("matches") or []:
                pct = int(round((m.get("similarity_score") or 0.85) * 100))
                st.markdown(
                    f"""
                    <div class="echo-radar-card">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-size:12px;font-weight:700;">{_esc(m.get('source_project'))} ← Learned from {_esc(m.get('target_project'))} ({_esc(m.get('target_date'))})</span>
                            <span class="echo-pill pill-low">{pct}% Match</span>
                        </div>
                        <div style="font-size:15.5px;font-weight:700;margin-top:6px;">{_esc(m.get('headline'))}</div>
                        <p style="font-size:13.5px;margin-top:4px;line-height:1.5;">{_esc(m.get('why_it_matters'))}</p>
                        <p style="font-size:13px;margin-top:8px;"><strong>Recommended Action:</strong> {_esc(m.get('recommended_action'))}</p>
                        <div style="font-size:11.5px;opacity:0.85;margin-top:4px;">Source: {_esc(m.get('target_title'))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.markdown("#### Check a Plan Before Approving")
        st.caption("Paste a proposal, policy change, or plan BEFORE signing off. Echo checks for rule conflicts and past mistakes.")

        sc1, sc2 = st.columns([4, 6])
        with sc1:
            sim_proj = st.text_input(f"Proposing {unit_label}", value=projects[0] if projects else "Core Team")
        with sc2:
            st.write("")
            st.write("")
            if st.button("Load Example Risky Proposal"):
                st.session_state.sim_draft = (
                    "Proposal: To move faster, we will bypass our standard dual sign-off approval process, "
                    "skip load testing under peak volume, and push policy/system changes directly on Friday afternoons."
                )
                st.rerun()

        st.session_state.sim_draft = st.text_area(
            "Paste your proposal or plan to check",
            value=st.session_state.sim_draft,
            height=170,
            placeholder="Describe the plan or rule change you are considering approving...",
        )

        if st.button("Run Pre-Approval Risk Check", type="primary"):
            if not st.session_state.sim_draft.strip():
                st.warning("Please paste a proposal first.")
            else:
                try:
                    with st.spinner("Checking against company rules and past incidents..."):
                        st.session_state.sim_result = echo_engine.simulate_pre_decision_risk(
                            st.session_state.sim_draft,
                            project_or_dept=sim_proj.strip() or None,
                            role=role_filter,
                            workspace_config=workspace_config,
                        )
                except Exception as exc:
                    st.error(f"Pre-approval risk check failed: {exc}. Please check your API key in Settings -> API Key.")

        sr = st.session_state.sim_result
        if sr:
            lvl = (sr.get("risk_level") or "MEDIUM").upper()
            pill_cls = "pill-high" if lvl == "HIGH" else "pill-medium" if lvl == "MEDIUM" else "pill-low"
            st.markdown(
                f"""
                <div class="echo-banner {'echo-conflict' if lvl == 'HIGH' else 'echo-supersedes' if lvl == 'MEDIUM' else 'echo-new'}">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <strong style="font-size:15px;">Pre-Approval Check Complete ({sr.get('checked_memories', 0)} documents reviewed)</strong>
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
                st.markdown("##### Checklist Before Approving")
                for cond in sr["approval_conditions"]:
                    st.markdown(f"- {cond}")


# ===========================================================================
# PAGE 5: TEAM BRIEFS
# ===========================================================================
elif active_page == "Team Briefs":
    st.markdown("#### Team & Executive Brief Generator")
    st.caption(
        f"Create a clean, ready-to-share briefing for any {unit_label.lower()} covering current rules, replaced decisions, open conflicts, and lessons learned."
    )

    brief_options = [f"All {unit_label}s (Company-Wide)", *projects]
    b_col1, b_col2 = st.columns([6, 4])
    with b_col1:
        selected_brief_scope = st.selectbox(f"Choose {unit_label}", options=brief_options)
    with b_col2:
        st.write("")
        st.write("")
        gen_brief_btn = st.button("Create Executive Brief", type="primary", **_STRETCH_KW)

    if gen_brief_btn:
        scope_arg = "All Projects" if selected_brief_scope == brief_options[0] else selected_brief_scope
        try:
            with st.spinner(f"Compiling summary brief for {selected_brief_scope}..."):
                st.session_state.onboarding_brief = echo_engine.generate_onboarding_brief(
                    scope_arg,
                    role=role_filter,
                    workspace_config=workspace_config,
                )
        except Exception as exc:
            st.error(f"Could not generate brief: {exc}. Please check your API key in Settings -> API Key.")

    ob = st.session_state.onboarding_brief
    if not ob:
        st.markdown(
            "<div class='echo-empty'>"
            "<div style='font-size:15.5px;font-weight:700;margin-bottom:6px;'>1-Click Onboarding & Leadership Summary</div>"
            f"Pick a {unit_label.lower()} above and click <strong>Create Executive Brief</strong> to generate a downloadable summary."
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
        st.markdown("<div class='echo-card'>", unsafe_allow_html=True)
        st.markdown(ob["markdown"])
        st.markdown("</div>", unsafe_allow_html=True)


# ===========================================================================
# PAGE 6: DOCUMENT LIBRARY (Dedicated Smart Concept + Keyword Search & Reader)
# ===========================================================================
elif active_page == "Document Library":
    st.markdown(
        f"<div class='echo-card'>"
        f"<strong>Document Library — Browse & Smart Search</strong>"
        f"<div style='font-size:12.5px;color:{T['text_muted']};margin-top:3px;'>"
        f"Search by exact keywords OR describe a related topic (like <em>\"website slowdown\"</em>, <em>\"weekend releases\"</em>, or <em>\"card security\"</em>) to find relevant documents and read them in full."
        f"</div></div>",
        unsafe_allow_html=True,
    )

    s_c1, s_c2, s_c3 = st.columns([7, 2.8, 2.2], gap="small")
    with s_c1:
        lib_query = st.text_input(
            "Search documents or related topics",
            placeholder="Search keyword or describe a topic (e.g. 'slow checkout', 'Friday rules', 'encryption')...",
            label_visibility="collapsed",
            key="lib_query_input",
        )
    with s_c2:
        smart_mode = st.toggle(
            "Related Concepts (AI)",
            value=True,
            key="lib_smart_toggle",
            help="When enabled, Echo also finds documents conceptually related to your search even if exact words differ.",
        )
    with s_c3:
        search_clicked = st.button("Search Library", type="primary", **_STRETCH_KW, key="lib_search_btn")

    f_c1, f_c2, f_c3 = st.columns(3, gap="small")
    with f_c1:
        proj_opts = ["All", *projects]
        lib_proj = st.selectbox(f"Filter by {unit_label}", options=proj_opts, key="lib_proj_filter")
    with f_c2:
        all_types = sorted({m.get("doc_type") or "Document" for m in memories})
        lib_type = st.selectbox("Filter by Document Type", options=["All", *all_types], key="lib_type_filter")
    with f_c3:
        status_map = {
            "All Documents": "ALL",
            "Current & Active": "ACTIVE",
            "Replaced by Newer": "SUPERSEDED",
            "Conflict Found": "CONFLICTING",
        }
        lib_status_lbl = st.selectbox("Filter by Status", options=list(status_map.keys()), key="lib_status_filter")
    lib_status = status_map[lib_status_lbl]

    cache_key = (
        lib_query.strip(),
        role_filter,
        lib_proj,
        lib_status,
        lib_type,
        smart_mode,
        len(memories),
    )
    if search_clicked or st.session_state.lib_search_cache_key != cache_key:
        if lib_query.strip() and smart_mode:
            with st.spinner("Searching documents by keywords and related concepts..."):
                search_res = echo_engine.search_memories(
                    lib_query,
                    role=role_filter,
                    project=lib_proj,
                    status=lib_status,
                    doc_type=lib_type,
                    smart_expand=True,
                    workspace_config=workspace_config,
                )
        else:
            search_res = echo_engine.search_memories(
                lib_query,
                role=role_filter,
                project=lib_proj,
                status=lib_status,
                doc_type=lib_type,
                smart_expand=False,
                workspace_config=workspace_config,
            )
        st.session_state.lib_search_cache_key = cache_key
        st.session_state.lib_search_cache_val = search_res

    search_res = st.session_state.lib_search_cache_val or {"results": [], "total_searched": 0}
    results = search_res.get("results") or []

    st.caption(
        f"Showing **{len(results)}** of **{search_res.get('total_searched', 0)}** documents"
        + (f" matching **\"{lib_query.strip()}\"**" if lib_query.strip() else "")
    )

    if not results:
        st.markdown(
            "<div class='echo-empty'>"
            "<div style='font-size:15.5px;font-weight:700;margin-bottom:6px;'>No matching documents found</div>"
            "Try turning on <strong>Related Concepts (AI)</strong>, clearing filters, or using broader search terms."
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        valid_result_ids = [r["memory"]["id"] for r in results]
        if st.session_state.lib_selected_id not in valid_result_ids:
            st.session_state.lib_selected_id = valid_result_ids[0]

        list_col, reader_col = st.columns([5.5, 6.5], gap="large")

        with list_col:
            st.markdown("##### Matching Documents")
            for idx_r, item in enumerate(results):
                m = item["memory"]
                is_selected = m["id"] == st.session_state.lib_selected_id
                st_lbl = _friendly_status(m.get("lifecycle_status", "ACTIVE"))
                m_type = item.get("match_type", "")
                m_reason = item.get("match_reason", "")
                border_css = f"2px solid {A['primary']}" if is_selected else f"1px solid {T['border']}"

                st.markdown(
                    f"""
                    <div class="echo-card" style="border:{border_css};">
                        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
                            <span style="font-size:11.5px;font-weight:700;color:{A['primary']};">{_esc(m['project'])} · {_esc(m.get('doc_type'))}</span>
                            <span style="font-size:11px;color:{T['text_soft']};">{_esc(m['date'])} · {_esc(st_lbl)}</span>
                        </div>
                        <div style="font-size:14.5px;font-weight:700;color:{T['text_main']};margin-top:4px;">{_esc(m['title'])}</div>
                        <div style="font-size:12px;color:{T['text_muted']};margin-top:5px;line-height:1.45;">{_esc((m.get('summary') or '')[:140])}...</div>
                        {f"<div style='font-size:11.5px;color:{T['text_soft']};margin-top:6px;'><strong>{_esc(m_type)}:</strong> {_esc(m_reason)}</div>" if lib_query.strip() else ""}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Reading Now ✓" if is_selected else "Read Full Document →",
                    key=f"lib_open_{m['id']}_{idx_r}",
                    type="primary" if is_selected else "secondary",
                    **_STRETCH_KW,
                ):
                    st.session_state.lib_selected_id = m["id"]
                    st.rerun()

        with reader_col:
            selected_mem = next((r["memory"] for r in results if r["memory"]["id"] == st.session_state.lib_selected_id), results[0]["memory"])
            st_lbl = _friendly_status(selected_mem.get("lifecycle_status", "ACTIVE"))
            st.markdown("##### Document Reader")
            st.markdown(
                f"""
                <div class="echo-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                        <span class="echo-chip echo-chip-accent">{_esc(selected_mem['project'])}</span>
                        <span class="echo-chip">{_esc(st_lbl)}</span>
                    </div>
                    <h3 style="margin:10px 0 4px 0;font-size:19px;color:{T['text_main']};">{_esc(selected_mem['title'])}</h3>
                    <div style="font-size:12.5px;color:{T['text_soft']};margin-bottom:12px;">
                        Date: <strong>{_esc(selected_mem['date'])}</strong> · Author: <strong>{_esc(selected_mem.get('author'))}</strong> · Type: <strong>{_esc(selected_mem.get('doc_type'))}</strong>
                    </div>
                    <div style="font-size:13.5px;color:{T['text_muted']};line-height:1.6;">{_esc(selected_mem.get('summary', ''))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            act_c1, act_c2 = st.columns(2, gap="small")
            with act_c1:
                if st.button("Why Was This Decided? (Trace Reasoning)", type="primary", **_STRETCH_KW, key=f"lib_why_{selected_mem['id']}"):
                    try:
                        with st.spinner("Tracing decision context, history, and tradeoffs..."):
                            st.session_state.decision_reasoning_cache[selected_mem["id"]] = echo_engine.explain_decision_reasoning(
                                selected_mem["id"],
                                role=role_filter,
                                workspace_config=workspace_config,
                            )
                    except Exception as exc:
                        st.error(f"Could not explain reasoning: {exc}")
            with act_c2:
                if svc.get("ask_echo", True):
                    st.button(
                        "Ask Echo About This Document →",
                        **_STRETCH_KW,
                        key="lib_ask_about",
                        on_click=_ask_echo_about_doc,
                        args=(selected_mem["title"],),
                    )

            cached_why = st.session_state.decision_reasoning_cache.get(selected_mem["id"])
            if cached_why:
                st.markdown(
                    f"""
                    <div class="echo-banner echo-extends" style="margin-top:10px;">
                        <strong style="font-size:14.5px;">Decision Intelligence — Why Was This Decided?</strong>
                        <p style="margin-top:8px;font-size:13px;line-height:1.5;"><strong>Summary:</strong> {_esc(cached_why.get('decision_summary', ''))}</p>
                        <p style="margin-top:6px;font-size:13px;line-height:1.5;"><strong>Trigger & Context:</strong> {_esc(cached_why.get('trigger_and_context', ''))}</p>
                        <p style="margin-top:6px;font-size:13px;line-height:1.5;"><strong>Evolution & Alternatives:</strong> {_esc(cached_why.get('alternatives_and_evolution', ''))}</p>
                        <p style="margin-top:6px;font-size:13px;line-height:1.5;"><strong>Tradeoffs & Risks:</strong> {_esc(cached_why.get('tradeoffs_and_risks', ''))}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            if selected_mem.get("superseded_by"):
                st.warning(f"This document was replaced by newer record `{selected_mem['superseded_by']}`.")
            if selected_mem.get("conflicts_with"):
                for cw in selected_mem["conflicts_with"]:
                    st.error(f"Conflicts with **{cw['title']}**: {cw['reason']}")

            if selected_mem.get("key_decisions"):
                st.markdown("**Key Decisions & Policies**")
                for kd in selected_mem["key_decisions"]:
                    st.markdown(f"- {kd}")

            if selected_mem.get("lessons_learned"):
                st.markdown("**Lessons Learned**")
                for ll in selected_mem["lessons_learned"]:
                    st.markdown(f"- {ll}")

            st.markdown("**Full Document Text**")
            st.markdown(
                f"<div class='echo-card' style='background:{T['bg_card_alt']};max-height:440px;overflow-y:auto;font-size:13.5px;line-height:1.6;white-space:pre-wrap;'>{_esc(selected_mem.get('raw_text') or '')}</div>",
                unsafe_allow_html=True,
            )


# ===========================================================================
# PAGE 7: KNOWLEDGE MAP & QUALITY (Entity Graph, Analytics, Gaps & Eval)
# ===========================================================================
elif active_page == "Knowledge Map & Quality":
    if svc.get("knowledge_map", True):
        st.markdown("#### Visual Knowledge Map & Entity Graph")
        map_mode = st.radio(
            "Choose Graph View",
            options=[
                "Document Relationships (Teams & Rules)",
                "Full Knowledge Graph (Employees, Projects, Decisions & Systems)",
            ],
            horizontal=True,
            key="km_graph_mode",
        )

        if map_mode.startswith("Document"):
            st.markdown(
                """
                <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#10b981;display:inline-block;"></span> Current Policy / Decision</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#f59e0b;display:inline-block;"></span> Replaced / Outdated</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#ef4444;display:inline-block;"></span> Conflict Found</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#6366f1;display:inline-block;"></span> Builds On</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            mermaid_code = _build_safe_mermaid_map(memories)
        else:
            st.markdown(
                """
                <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#818cf8;display:inline-block;"></span> Employee / Author</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#38bdf8;display:inline-block;"></span> Project / Team</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#10b981;display:inline-block;"></span> Current Decision</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#ef4444;display:inline-block;"></span> Conflict</span>
                    <span class="echo-chip"><span style="width:9px;height:9px;border-radius:9999px;background:#94a3b8;display:inline-block;"></span> System / Tech</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            mermaid_code = echo_engine.build_entity_knowledge_graph(
                memories,
                node_active=T["node_active"],
                node_superseded=T["node_superseded"],
                node_conflict=T["node_conflict"],
                node_person=(
                    "fill:#eef2ff,stroke:#6366f1,stroke-width:2px,color:#312e81"
                    if not T["is_dark"]
                    else "fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#e0e7ff"
                ),
                node_project=(
                    "fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e"
                    if not T["is_dark"]
                    else "fill:#0c4a6e,stroke:#38bdf8,stroke-width:2px,color:#e0f2fe"
                ),
                node_system=(
                    "fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#334155"
                    if not T["is_dark"]
                    else "fill:#162032,stroke:#94a3b8,stroke-width:1.5px,color:#e2e8f0"
                ),
            )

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
              background-color: {T['mermaid_bg']};
              color: {T['text_main']};
              font-family: 'Plus Jakarta Sans', Inter, system-ui, sans-serif;
            }}
            #mermaid-container {{
              width: 100%;
              min-height: 450px;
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
              color: #ef4444;
              font-size: 12px;
              white-space: pre-wrap;
            }}
          </style>
        </head>
        <body>
          <div id="mermaid-container">Loading Visual Knowledge Map...</div>
          <div id="mermaid-error"></div>
          <script type="module">
            const container = document.getElementById('mermaid-container');
            const errBox = document.getElementById('mermaid-error');
            const diagramSource = {mermaid_json};
            let mermaid = null;

            async function initAndRender() {{
              try {{
                const mod = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
                mermaid = mod.default;
                mermaid.initialize({{
                  startOnLoad: false,
                  theme: '{T['mermaid_theme']}',
                  securityLevel: 'loose',
                  suppressErrorRendering: true,
                  flowchart: {{ useMaxWidth: true, htmlLabels: false, curve: 'linear' }}
                }});
              }} catch (loadErr) {{
                container.textContent = '';
                errBox.textContent = 'Visual graph library could not load from cdn.jsdelivr.net (check network/proxy access on this device).';
                return;
              }}

              let rendered = false;
              let rendering = false;

              async function renderWhenVisible() {{
                if (!mermaid || rendered || rendering) return;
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
            }}

            initAndRender();
          </script>
        </body>
        </html>
        """
        components.html(mermaid_html, height=510, scrolling=True)
        st.divider()

    # Knowledge Analytics, Trends & Information Gaps
    analytics = echo_engine.compute_knowledge_analytics(memories)
    st.markdown("#### Knowledge Analytics & Information Gaps")
    st.caption("Visualize how organizational knowledge is distributed over time and spot silos, missing playbooks, or recurring issues.")

    ch_c1, ch_c2 = st.columns(2, gap="large")
    with ch_c1:
        st.markdown(f"**Documents by {unit_label}**")
        if analytics["by_project"]:
            st.bar_chart(analytics["by_project"], height=230)
        else:
            st.caption("No data in current scope.")
    with ch_c2:
        st.markdown("**Knowledge Growth Over Time (Monthly)**")
        if analytics["by_month"]:
            month_map = {row["month"]: row["count"] for row in analytics["by_month"]}
            st.bar_chart(month_map, height=230)
        else:
            st.caption("No dated documents in current scope.")

    gap_c1, gap_c2 = st.columns([6, 6], gap="large")
    with gap_c1:
        st.markdown("**Detected Information Gaps & Knowledge Silos**")
        if not analytics["information_gaps"]:
            st.success("No structural knowledge gaps detected.")
        for g in analytics["information_gaps"]:
            if g["severity"] == "high":
                st.error(f"**{g['title']}** — {g['detail']}")
            elif g["severity"] == "medium":
                st.warning(f"**{g['title']}** — {g['detail']}")
            else:
                st.info(f"**{g['title']}** — {g['detail']}")

    with gap_c2:
        st.markdown("**Top Contributors & Referenced Technologies**")
        auth_chips = " · ".join(f"{a['author']} ({a['count']})" for a in analytics["top_authors"][:6])
        tech_chips = " · ".join(f"{t['topic']} ({t['count']})" for t in analytics["top_technologies"][:8])
        st.markdown(
            f"<div class='echo-card'>"
            f"<div style='font-size:12px;font-weight:700;color:{T['text_soft']};text-transform:uppercase;'>Key Authors</div>"
            f"<div style='font-size:13px;margin:4px 0 12px 0;'>{_esc(auth_chips or 'None')}</div>"
            f"<div style='font-size:12px;font-weight:700;color:{T['text_soft']};text-transform:uppercase;'>Most Referenced Systems & Tech</div>"
            f"<div style='font-size:13px;margin-top:4px;'>{_esc(tech_chips or 'None')}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # AI Recurring Problems & Unused Knowledge Scanner (§4.1)
    if st.button("Scan for Recurring Problems & Unused Valuable Knowledge", key="km_pattern_scan_btn"):
        try:
            with st.spinner("Scanning across teams for recurring patterns and overlooked solutions..."):
                st.session_state.pattern_discovery = echo_engine.discover_recurring_and_unused_knowledge(
                    role=role_filter,
                    workspace_config=workspace_config,
                )
        except Exception as exc:
            st.error(f"Pattern scan failed: {exc}")

    pd_res = st.session_state.pattern_discovery
    if pd_res:
        p_col1, p_col2 = st.columns(2, gap="large")
        with p_col1:
            st.markdown("##### Recurring Organizational Problems")
            if not pd_res.get("recurring_problems"):
                st.caption("No recurring cross-team problems identified.")
            for rp in pd_res.get("recurring_problems") or []:
                st.warning(
                    f"**{rp['pattern_title']}** ({', '.join(rp.get('affected_projects') or [])})\n\n"
                    f"{rp['description']}\n\n"
                    f"- **Systemic Fix:** {rp['recommended_systemic_fix']}\n"
                    f"- **Sources:** {' | '.join(rp.get('citations') or [])}"
                )
        with p_col2:
            st.markdown("##### Unused Valuable Knowledge")
            if not pd_res.get("unused_valuable_knowledge"):
                st.caption("No unused cross-team solutions identified.")
            for uk in pd_res.get("unused_valuable_knowledge") or []:
                st.info(
                    f"**{uk['headline']}** (`{uk['source_project']}` → `{uk['potential_beneficiary_project']}`)\n\n"
                    f"{uk['why_unused_or_valuable']}\n\n"
                    f"- **Source:** {uk['citation']}"
                )

    st.divider()

    if svc.get("quality_benchmark", True):
        st.markdown("#### Verification & Quality Check")
        st.caption("10 automated checks confirming accurate citations, conflict alerts, and safe refusal when facts are missing.")
        if st.button("Run Quality Check (10 Tests)", type="primary"):
            try:
                with st.spinner("Running 10 accuracy checks..."):
                    eval_data = echo_engine.run_evaluation()
                if eval_data.get("failed", 0) == 0:
                    st.success(f"Quality Check Passed: {eval_data['passed']}/{eval_data['total']} ({eval_data['overall_score']}%)")
                else:
                    st.warning(f"Quality Check Completed with Failures: {eval_data['passed']}/{eval_data['total']} ({eval_data['overall_score']}%)")
            except Exception as exc:
                st.error(f"Quality Check failed: {exc}")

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
            st.dataframe(rows, **_DF_STRETCH_KW, hide_index=True)
        else:
            st.info("Click **Run Quality Check (10 Tests)** to generate accuracy metrics.")
