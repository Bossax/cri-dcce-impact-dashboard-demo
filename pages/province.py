"""Province-level indicators page (all 7 individual hazards incl. heat)."""
from __future__ import annotations

import pandas as pd
import pydeck as pdk
import streamlit as st

from components.period_controls import PeriodOption, render_period_choice
from components.table_helpers import render_rank_table
from pages.landing import hazard_badge_html
from runtime import data

_HUMAN_METRICS = {
    "จำนวนผู้เสียชีวิต": "deaths_abs",
    "อัตราการเสียชีวิตต่อประชากร 100,000 คน": "deaths_rate",
    "จำนวนผู้ได้รับผลกระทบ": "affected_ppl_abs",
    "อัตราส่วนผู้ได้รับผลกระทบต่อประชากร 100,000 คน": "affected_ppl_rate",
}
_RELIEF_METRICS = {
    "มูลค่าผลกระทบทางเศรษฐกิจ*": "loss_abs",
    "สัดส่วนผลกระทบทางเศรษฐกิจต่อผลิตภัณฑ์มวลรวมจังหวัด*": "loss_per_gpp",
}
_DISPLAY_LABEL_OVERRIDE = {
    "loss_abs": "มูลค่าผลกระทบทางเศรษฐกิจ*",
    "loss_per_gpp": "สัดส่วนผลกระทบทางเศรษฐกิจต่อผลิตภัณฑ์มวลรวมจังหวัด*",
    "heat_injured": "จำนวนผู้ป่วยจากความร้อน",
}
_UNIT_LABEL_OVERRIDE = {
    "loss_per_gpp": "ร้อยละของผลิตภัณฑ์มวลรวมจังหวัด",
}
_HEAT_METRICS = {
    "คะแนนผลกระทบจากความร้อน": "heat_score",
    "จำนวนผู้เสียชีวิตจากความร้อน": "heat_deaths",
    "จำนวนผู้ป่วยจากความร้อน": "heat_injured",
}


def _fmt_kpi(metric_key: str, val: float, is_avg: bool) -> str:
    if metric_key in ("heat_score",) or "rate" in metric_key or "per_gpp" in metric_key:
        return f"{val:,.2f}"
    if is_avg and 0 < abs(val) < 1:
        return f"{val:,.2f}"
    return f"{val:,.0f}"


def render() -> None:
    st.subheader("ตัวชี้วัดผลกระทบระดับจังหวัด")

    col_ctrl, col_map = st.columns([1.2, 1.8])

    with col_ctrl:
        period_options = [
            PeriodOption("period_2561_2567", "ค่าเฉลี่ยปี 2561–2567"),
            PeriodOption("period_2567", "เฉพาะปี 2567"),
        ]
        period_key = render_period_choice(control_key="prov", options=period_options, default_key="period_2561_2567")
        is_avg = period_key == "period_2561_2567"

        # Step 1: Hazard first (7 individual hazards, no combined "all")
        hazard_options = [h for h in data.available_hazard_options() if h["hazard_key"] != "all"]
        hazard_options.append({"hazard_key": "heat", "hazard_label": "ความร้อน"})
        selected_hazard = st.selectbox(
            "1. เลือกประเภทภัยพิบัติ",
            options=hazard_options,
            format_func=lambda x: x["hazard_label"],
            key="prov_hazard_selector",
        )
        hazard_key = selected_hazard["hazard_key"]

        # Step 2: Indicators available for the chosen hazard
        if hazard_key == "heat":
            metric_options = _HEAT_METRICS
        elif hazard_key in ("flood", "drought", "windstorm"):
            metric_options = {**_HUMAN_METRICS, **_RELIEF_METRICS}
        else:
            metric_options = _HUMAN_METRICS
            st.caption("ภัยนี้ไม่มีบันทึกข้อมูลผลกระทบทางเศรษฐกิจ จึงแสดงเฉพาะตัวชี้วัดผลกระทบต่อประชาชน")

        selected_label = st.selectbox("2. เลือกตัวชี้วัด", options=list(metric_options.keys()), key="prov_metric_selector")
        selected_metric = metric_options[selected_label]

        if hazard_key == "wildfire" and period_key == "period_2561_2567":
            data_available = False
            st.warning("ไม่มีข้อมูลค่าเฉลี่ยสะสมสำหรับไฟป่า กรุณาเลือก 'เฉพาะปี 2567'")
        else:
            data_available = True
            load_hazard = "all" if hazard_key == "heat" else hazard_key
            dataset = data.load_metric(selected_metric, period_key, load_hazard)
            summary = data.metric_summary(dataset, use_score=False)
            summary["metric_label"] = _DISPLAY_LABEL_OVERRIDE.get(selected_metric, summary["metric_label"])
            summary["unit_label"] = _UNIT_LABEL_OVERRIDE.get(selected_metric, summary["unit_label"])
            records = dataset.get("records", [])

            show_all = st.checkbox("แสดงครบ 77 จังหวัด", value=False, key="prov_show_all")
            rank_rows = data.ranking_rows(dataset, use_score=False, limit=None if show_all else 10)

            value_col_label = f"{summary['metric_label']} ({summary['unit_label']})" if summary["unit_label"] else summary["metric_label"]
            st.markdown(f"**การจัดอันดับ: {selected_hazard['hazard_label']}**")
            render_rank_table(rank_rows, area_label="จังหวัด", value_label=value_col_label)

            df_all = pd.DataFrame(records)
            if not df_all.empty:
                cols_to_keep = [c for c in ("rank_desc", "province_code", "province_name_th", "province_name_en", "display_value") if c in df_all.columns]
                rename_map = {
                    "rank_desc": "Rank",
                    "province_code": "Province Code",
                    "province_name_th": "Province Name (Thai)",
                    "province_name_en": "Province Name (English)",
                    "display_value": "Value",
                }
                if "administrative_gap" in df_all.columns:
                    df_all["data_flag_label"] = df_all["administrative_gap"].map(
                        lambda x: "Impact recorded, Relief = 0 (Unreported / Non-eligible)" if bool(x) else ""
                    )
                    cols_to_keep.append("data_flag_label")
                    rename_map["data_flag_label"] = "Data Flag"
                df_export = df_all[cols_to_keep].rename(columns=rename_map)
                if "Rank" in df_export.columns:
                    df_export = df_export.sort_values(by="Rank").reset_index(drop=True)
                st.download_button(
                    label="ดาวน์โหลดข้อมูล 77 จังหวัด",
                    data=df_export.to_csv(index=False, encoding="utf-8-sig"),
                    file_name=f"province_{hazard_key}_{selected_metric}_{period_key}.csv",
                    mime="text/csv",
                    key="prov_download_button",
                )

    with col_map:
        if data_available:
            valid_recs = [r for r in records if r.get("value") is not None]
            top_rec = max(valid_recs, key=lambda r: float(r["value"]), default=None)
            is_ratio_or_score = selected_metric == "heat_score" or "rate" in selected_metric or "per_gpp" in selected_metric
            agg_val = (
                sum(float(r["value"]) for r in valid_recs) / len(valid_recs)
                if (is_ratio_or_score and valid_recs)
                else sum(float(r["value"]) for r in valid_recs)
            )

            k1, k2 = st.columns(2)
            k1.metric(
                "จังหวัดสูงสุด",
                top_rec.get("province_name_th", "-") if top_rec else "-",
                top_rec.get("display_value") if top_rec else None,
            )
            k2.metric(
                "ค่าเฉลี่ยประเทศ" if is_ratio_or_score else "รวมทั้งประเทศ",
                _fmt_kpi(selected_metric, agg_val, is_avg),
            )

            geojson = data.build_province_geojson_cached(selected_metric, period_key, load_hazard, use_score=False)
            st.markdown(
                f'<div class="cri-section-title" style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">'
                f'{summary["metric_label"]} {hazard_badge_html(hazard_key)}</div>',
                unsafe_allow_html=True,
            )
            st.caption(f"{summary['period_label']} · {summary['unit_label']}")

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
                    "html": "<b>{province_name_th}</b><br/>ค่า: {display_value}",
                    "style": {"backgroundColor": "#0C4A6E", "color": "white", "fontFamily": "Prompt, sans-serif"},
                }
                st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip=tooltip, map_style="light"))

            with col_legend:
                gap_swatch = ""
                if selected_metric in ("loss_abs", "loss_per_gpp"):
                    gap_swatch = (
                        '<div style="margin-top:10px; display:flex; flex-direction:column; align-items:center; text-align:center;">'
                        '<div style="width:14px; height:14px; background:#fff; border:2px solid #d97706; border-radius:3px;"></div>'
                        '<div style="font-size:0.65rem; color:#92400e; margin-top:2px; line-height:1.15;">มีผลกระทบ<br/>ไม่มีมูลค่า</div>'
                        '</div>'
                    )
                st.markdown(
                    f'<div style="display:flex; flex-direction:column; align-items:center; height:430px; padding-top:20px;">'
                    f'<div style="writing-mode:vertical-rl; font-size:0.78rem; font-weight:600; color:#374151; margin-bottom:10px; transform:rotate(180deg);">{summary["unit_label"]}</div>'
                    f'<div style="font-size:0.72rem; margin-bottom:4px; font-weight:700;">{summary["legend_max"]}</div>'
                    f'<div style="flex-grow:1; width:14px; background:linear-gradient(to bottom, rgba(200,0,0,1.0), rgba(255,255,255,1.0)); border-radius:7px; border:1px solid #d1d5db;"></div>'
                    f'<div style="font-size:0.72rem; margin-top:4px; font-weight:700;">{summary["legend_min"]}</div>'
                    f'<div style="margin-top:12px; display:flex; flex-direction:column; align-items:center; text-align:center;">'
                    f'<div style="width:14px; height:14px; background:rgb(220,220,220); border:1px solid #9ca3af; border-radius:3px;"></div>'
                    f'<div style="font-size:0.65rem; color:#4b5563; margin-top:2px; line-height:1.15;">ไม่มีข้อมูล</div>'
                    f'</div>{gap_swatch}</div>',
                    unsafe_allow_html=True,
                )

            gap_note = (
                " · **กรอบสีส้ม** หมายถึงมีรายงานผลกระทบต่อประชาชน แต่ไม่พบข้อมูลผลกระทบทางเศรษฐกิจ*"
                if selected_metric in ("loss_abs", "loss_per_gpp")
                else ""
            )
            econ_note = (
                " · * ใช้ข้อมูลตัวแทนความเสียหายทางเศรษฐกิจที่มีการบันทึกอย่างเป็นทางการ"
                if selected_metric in ("loss_abs", "loss_per_gpp")
                else ""
            )
            st.caption(
                f"หมายเหตุ: **ไม่มีข้อมูล (สีเทา)** หมายถึงไม่มีข้อมูลรายงานในฐานข้อมูล "
                f"ส่วน **ค่า 0 (สีขาว)** หมายถึงมีข้อมูลบันทึกไว้ชัดเจนว่าไม่พบผลกระทบตามตัวชี้วัดนี้{gap_note}{econ_note}"
            )
        else:
            st.info("ไม่มีข้อมูลแผนที่สำหรับตัวเลือกนี้")
