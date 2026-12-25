"""Thailand Climate Risk Index (CRI) App v5.0."""
from __future__ import annotations

import streamlit as st

from pages import capacity_index, impact_index, landing, methodology
from runtime import content


def _apply_global_style() -> None:
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&display=swap');

          /* Universal Prompt font across Streamlit Emotion nodes, tables, SVG charts (preserving icons & KaTeX math) */
          html, body, .stApp, .stApp *:not(.material-symbols-rounded):not(.material-icons):not([data-testid="stIconMaterial"]):not(code):not(pre):not(.katex):not(.katex *),
          [data-baseweb="popover"], [data-baseweb="popover"] *,
          [data-baseweb="select"], [data-baseweb="select"] *,
          svg text {
            font-family: 'Prompt', sans-serif !important;
          }
          .stApp { background-color: #F9FAFB; color: #1F2937; font-size: 16px; }
          .block-container { padding-top: 1rem; padding-bottom: 2.5rem; max-width: 1400px; }
          h2, h3, h4 { color: #0C4A6E !important; font-weight: 700 !important; }
          p, li, .stMarkdown { font-size: 16px; line-height: 1.65; }
          label[data-testid="stWidgetLabel"] p { font-size: 15px !important; font-weight: 500 !important; color: #374151 !important; }

          /* Tabs */
          button[data-baseweb="tab"] {
            font-size: 15.5px !important;
            font-weight: 600 !important;
            padding: 12px 16px !important;
            color: #374151 !important;
            white-space: nowrap !important;
          }
          button[data-baseweb="tab"][aria-selected="true"] {
            color: #0C4A6E !important;
          }
          div[data-baseweb="tab-highlight"] {
            background: linear-gradient(90deg, #22C55E 0%, #0EA5E9 100%) !important;
            height: 3px !important;
          }

          /* DCCE Header Banner */
          .dcce-hero {
            background: linear-gradient(135deg, #4ADE80 0%, #0EA5E9 100%);
            border-radius: 16px;
            padding: 1.25rem 1.75rem;
            margin-bottom: 1rem;
            color: #FFFFFF;
            box-shadow: 0 6px 18px rgba(14, 165, 233, 0.18);
          }
          .dcce-hero h1 {
            color: #FFFFFF !important;
            font-size: 2rem !important;
            font-weight: 700 !important;
            margin: 0 0 0.2rem 0 !important;
            line-height: 1.25 !important;
          }
          .dcce-hero p {
            color: rgba(255, 255, 255, 0.94) !important;
            font-size: 0.98rem !important;
            margin: 0 !important;
          }
          .cri-section-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #0C4A6E;
            margin: 0 0 0.25rem 0;
          }

          /* Metric cards */
          div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 0.75rem 1rem;
            box-shadow: 0 2px 8px rgba(12, 74, 110, 0.05);
          }
          div[data-testid="stMetricLabel"] p { font-size: 0.88rem !important; color: #6B7280 !important; }
          div[data-testid="stMetricValue"] { font-size: 1.4rem !important; color: #0C4A6E !important; font-weight: 700 !important; }

          /* Hide Sidebar completely */
          [data-testid="collapsedControl"] { display: none !important; }
          section[data-testid="stSidebar"] { display: none !important; width: 0px !important; }
          div[data-testid="stSidebarUserContent"] { display: none !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title=content.get("hero_title", "ดัชนีความเสี่ยงจากภูมิอากาศของประเทศไทย"),
        page_icon="🌏",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _apply_global_style()

    st.markdown(
        f"""
        <div class="dcce-hero">
          <h1>{content.get("hero_title")}</h1>
          <p>{content.get("hero_subtitle")}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs([
        "หน้าแรก",
        "ดัชนีผลกระทบ",
        "ดัชนีศักยภาพความพร้อม",
        "วิเคราะห์ความเสี่ยงจากการเปลี่ยนแปลงสภาพภูมิอากาศ",
        "ระเบียบวิธี",
    ])

    with tabs[0]:
        landing.render()
    with tabs[1]:
        impact_index.render()
    with tabs[2]:
        capacity_index.render()
    with tabs[3]:
        capacity_index.render_gap_matrix()
    with tabs[4]:
        methodology.render()


if __name__ == "__main__":
    main()
