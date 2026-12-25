"""Impact-based Index page with 3 sub-tabs: composite score, province, and tambon indicators."""
from __future__ import annotations

import pandas as pd
import pydeck as pdk
import streamlit as st

from components.period_controls import PeriodOption, render_period_choice
from components.table_helpers import render_rank_table
from pages import province, tambon
from pages.landing import hazard_badge_html
from runtime import content, data

_CRI_HAZARD_KEYS = ("all", "flood", "drought", "windstorm")


def _render_composite_score() -> None:
    st.subheader(content.get("impact_title"))
    st.caption(content.get("impact_subtitle"))

    col_ctrl, col_map = st.columns([1.2, 1.8])

    with col_ctrl:
        period_options = [
            PeriodOption("period_2561_2567", "ค่าเฉลี่ยปี 2561–2567"),
            PeriodOption("period_2567", "เฉพาะปี 2567"),
        ]
        period_key = render_period_choice(control_key="cri", options=period_options, default_key="period_2561_2567")

        hazard_options = [h for h in data.available_hazard_options() if h["hazard_key"] in _CRI_HAZARD_KEYS]
        selected_hazard = st.selectbox(
            "เลือกประเภทภัยพิบัติ",
            options=hazard_options,
            format_func=lambda x: x["hazard_label"],
            key="cri_hazard_selector",
        )
        hazard_key = selected_hazard["hazard_key"]

        dataset = data.load_metric("cri_score", period_key, hazard_key)
        summary = data.metric_summary(dataset, use_score=True)
        records = dataset.get("records", [])

        show_all = st.checkbox("แสดงครบ 77 จังหวัด", value=False, key="cri_show_all")
        rank_rows = data.ranking_rows(dataset, use_score=True, limit=None if show_all else 10)

        st.markdown(f"**การจัดอันดับ: {selected_hazard['hazard_label']}**")
        render_rank_table(rank_rows, area_label="จังหวัด", value_label="คะแนนดัชนีผลกระทบ")

        df_all = pd.DataFrame(records)
        if not df_all.empty:
            cols_to_keep = [c for c in ("rank_desc", "province_code", "province_name_th", "province_name_en", "display_value") if c in df_all.columns]
            rename_map = {
                "rank_desc": "Rank",
                "province_code": "Province Code",
                "province_name_th": "Province Name (Thai)",
                "province_name_en": "Province Name (English)",
                "display_value": "Impact Index Score",
            }
            df_export = df_all[cols_to_keep].rename(columns=rename_map)
            if "Rank" in df_export.columns:
                df_export = df_export.sort_values(by="Rank").reset_index(drop=True)
            st.download_button(
                label="ดาวน์โหลดข้อมูล 77 จังหวัด",
                data=df_export.to_csv(index=False, encoding="utf-8-sig"),
                file_name=f"cri_score_{period_key}_{hazard_key}.csv",
                mime="text/csv",
                key="cri_download_button",
            )

    with col_map:
        valid_recs = [r for r in records if r.get("normalized_score") is not None]
        top_rec = max(valid_recs, key=lambda r: float(r["normalized_score"]), default=None)
        avg_score = sum(float(r["normalized_score"]) for r in valid_recs) / len(valid_recs) if valid_recs else 0.0

        k1, k2 = st.columns(2)
        k1.metric("จังหวัดคะแนนสูงสุด", top_rec.get("province_name_th", "-") if top_rec else "-", f"{float(top_rec['normalized_score']):.2f}" if top_rec else None)
        k2.metric("คะแนนเฉลี่ยทั้งประเทศ", f"{avg_score:.2f}")

        geojson = data.build_province_geojson_cached("cri_score", period_key, hazard_key, use_score=True)
        st.markdown(
            f'<div class="cri-section-title" style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">'
            f'คะแนนดัชนีผลกระทบ {hazard_badge_html(hazard_key)}</div>',
            unsafe_allow_html=True,
        )
        st.caption(summary["period_label"])

        col_map_inner, col_legend = st.columns([0.9, 0.1])
        with col_map_inner:
            view_state = pdk.ViewState(latitude=13.0, longitude=101.0, zoom=4.5, pitch=0)
            layer = pdk.Layer(
                "GeoJsonLayer",
                geojson,
                pickable=True,
                opacity=1.0,
                stroked=True,
                filled=True,
                get_fill_color="properties.fill_color",
                get_line_color="properties.line_color",
                line_width_min_pixels=1,
            )
            tooltip = {
                "html": "<b>{province_name_th}</b><br/>คะแนนดัชนีผลกระทบ: {display_value}",
                "style": {"backgroundColor": "#0C4A6E", "color": "white", "fontFamily": "Prompt, sans-serif"},
            }
            st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip=tooltip, map_style="light"))

        with col_legend:
            st.markdown(
                f'<div style="display:flex; flex-direction:column; align-items:center; height:430px; padding-top:20px;">'
                f'<div style="writing-mode:vertical-rl; font-size:0.78rem; font-weight:600; color:#374151; margin-bottom:10px; transform:rotate(180deg);">{summary["unit_label"]}</div>'
                f'<div style="font-size:0.75rem; margin-bottom:4px; font-weight:700;">{summary["legend_max"]}</div>'
                f'<div style="flex-grow:1; width:14px; background:linear-gradient(to bottom, rgba(0,0,200,1.0), rgba(255,255,255,1.0)); border-radius:7px; border:1px solid #d1d5db;"></div>'
                f'<div style="font-size:0.75rem; margin-top:4px; font-weight:700;">{summary["legend_min"]}</div>'
                f'<div style="margin-top:12px; display:flex; flex-direction:column; align-items:center; text-align:center;">'
                f'<div style="width:14px; height:14px; background:rgb(220,220,220); border:1px solid #9ca3af; border-radius:3px;"></div>'
                f'<div style="font-size:0.68rem; color:#4b5563; margin-top:2px; line-height:1.15;">ไม่มีข้อมูล</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        st.caption(content.get("impact_note"))


def render() -> None:
    sub_score, sub_prov, sub_tambon = st.tabs([
        "คะแนนดัชนีผลกระทบ",
        "ตัวชี้วัดระดับจังหวัด",
        "ตัวชี้วัดระดับตำบล",
    ])
    with sub_score:
        _render_composite_score()
    with sub_prov:
        province.render()
    with sub_tambon:
        tambon.render()
