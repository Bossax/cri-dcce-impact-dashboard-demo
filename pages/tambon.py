"""Tambon-level people impact page (6 individual DDPM hazards)."""
from __future__ import annotations

import pandas as pd
import pydeck as pdk
import streamlit as st

from components.period_controls import PeriodOption, render_period_choice
from components.table_helpers import render_rank_table
from pages.landing import hazard_badge_html
from runtime import data


def _fmt_tambon_num(metric_key: str, val: float, is_avg: bool) -> str:
    if "rate" in metric_key:
        return f"{val:,.2f}"
    if is_avg and 0 < abs(val) < 1:
        return f"{val:,.2f}"
    return f"{val:,.0f}"


def _geojson_center_zoom(geojson: dict) -> tuple[float, float, float]:
    lons: list[float] = []
    lats: list[float] = []

    def _walk(coords: object) -> None:
        if isinstance(coords, (list, tuple)) and coords:
            if isinstance(coords[0], (int, float)) and len(coords) >= 2:
                lons.append(float(coords[0]))
                lats.append(float(coords[1]))
            else:
                for item in coords:
                    _walk(item)

    for feat in geojson.get("features", []):
        geom = feat.get("geometry") or {}
        _walk(geom.get("coordinates"))

    if not lons or not lats:
        return 13.7367, 100.5231, 7.0
    lat = (min(lats) + max(lats)) / 2
    lon = (min(lons) + max(lons)) / 2
    span = max(max(lats) - min(lats), max(lons) - min(lons))
    zoom = 9.0 if span < 0.5 else (8.0 if span < 1.2 else (7.2 if span < 2.2 else 6.5))
    return lat, lon, zoom


def render() -> None:
    st.subheader("ผลกระทบต่อประชาชนระดับตำบล")

    col_ctrl, col_map = st.columns([1.2, 1.8])

    with col_ctrl:
        period_options = [
            PeriodOption("period_2561_2567", "ค่าเฉลี่ยปี 2561–2567"),
            PeriodOption("period_2567", "เฉพาะปี 2567"),
        ]
        period_key = render_period_choice(control_key="tambon", options=period_options, default_key="period_2561_2567")
        is_avg = period_key == "period_2561_2567"

        # 6 individual DDPM hazards (no combined "all")
        hazard_options = [h for h in data.available_hazard_options() if h["hazard_key"] != "all"]
        selected_hazard = st.selectbox(
            "1. เลือกประเภทภัยพิบัติ",
            options=hazard_options,
            format_func=lambda x: x["hazard_label"],
            key="tambon_hazard_selector",
        )
        hazard_key = selected_hazard["hazard_key"]

        metric_options = {
            "จำนวนผู้เสียชีวิต": "tambon_deaths",
            "อัตราการเสียชีวิตต่อประชากร 100,000 คน": "tambon_deaths_rate",
            "จำนวนผู้ได้รับผลกระทบ": "tambon_affected_people",
            "อัตราส่วนผู้ได้รับผลกระทบต่อประชากร 100,000 คน": "tambon_affected_people_rate",
        }
        selected_metric_label = st.selectbox("2. เลือกตัวชี้วัด", options=list(metric_options.keys()), key="tambon_metric_selector")
        selected_metric = metric_options[selected_metric_label]

        data_available = not (hazard_key == "wildfire" and period_key == "period_2561_2567")
        prov_selected = False

        if not data_available:
            st.warning("ไม่มีข้อมูลค่าเฉลี่ยสะสมสำหรับไฟป่า กรุณาเลือก 'เฉพาะปี 2567'")
        else:
            dataset = data.load_metric(selected_metric, period_key, hazard_key)
            province_options = data.tambon_province_options(dataset)
            selected_province = st.selectbox(
                "3. เลือกจังหวัดเพื่อดูรายละเอียดระดับตำบล",
                options=province_options,
                format_func=lambda x: x["province_name_th"],
                key="tambon_province_selector",
            )

            if not selected_province:
                st.info("กรุณาเลือกจังหวัดเพื่อเรียกดูข้อมูลระดับตำบล")
            else:
                prov_selected = True
                province_code = selected_province["province_code"]
                summary = data.metric_summary(dataset)
                all_tambons = data.tambon_records(dataset, province_code)
                numeric_rows = [r for r in all_tambons if r.get("value") is not None]

                all_zeros = bool(numeric_rows) and all(float(r["value"]) == 0 for r in numeric_rows) and len(numeric_rows) == len(all_tambons)
                if not all_tambons:
                    st.info(f"ไม่พบรายงานเหตุการณ์ภัย{selected_hazard['hazard_label']}ใน{selected_province['province_name_th']}")
                elif all_zeros:
                    st.info(f"ทุกตำบลที่รายงานใน{selected_province['province_name_th']} มีค่าผลกระทบเป็น 0")
                else:
                    show_all = st.checkbox("แสดงครบทุกตำบล", value=False, key="tambon_show_all")
                    rank_rows = data.tambon_rank_rows(dataset, province_code, limit=None if show_all else 10)
                    value_col_label = f"{summary['metric_label']} ({summary['unit_label']})" if summary["unit_label"] else summary["metric_label"]
                    st.markdown(f"**การจัดอันดับ: {selected_province['province_name_th']}**")
                    render_rank_table(rank_rows, area_label="ตำบล · อำเภอ", value_label=value_col_label)

                    df_all = pd.DataFrame(all_tambons)
                    if not df_all.empty:
                        df_all["value_num"] = pd.to_numeric(df_all["value"], errors="coerce")
                        df_all = df_all.sort_values(by="value_num", ascending=False, na_position="last").reset_index(drop=True)
                        df_all["Rank"] = df_all.index + 1
                        df_export = df_all[["Rank", "subdistrict_code", "subdistrict_name_th", "district_name_th", "province_name_th", "display_value"]].rename(
                            columns={
                                "subdistrict_code": "Tambon Code",
                                "subdistrict_name_th": "Tambon Name",
                                "district_name_th": "District Name",
                                "province_name_th": "Province Name",
                                "display_value": "Value",
                            }
                        )
                        st.download_button(
                            label="ดาวน์โหลดข้อมูลระดับตำบล",
                            data=df_export.to_csv(index=False, encoding="utf-8-sig"),
                            file_name=f"tambons_{hazard_key}_{selected_metric}_{period_key}_{province_code}.csv",
                            mime="text/csv",
                            key="tambon_download_button",
                        )

    with col_map:
        if data_available and prov_selected:
            top_rec = max(numeric_rows, key=lambda r: float(r["value"]), default=None)
            is_rate = "rate" in selected_metric
            agg_val = (
                sum(float(r["value"]) for r in numeric_rows) / len(numeric_rows)
                if (is_rate and numeric_rows)
                else sum(float(r["value"]) for r in numeric_rows)
            )
            nonzero_count = sum(1 for r in numeric_rows if float(r["value"]) > 0)

            k1, k2, k3 = st.columns(3)
            k1.metric(
                "ตำบลสูงสุด",
                top_rec.get("subdistrict_name_th", "-") if top_rec else "-",
                top_rec.get("display_value") if top_rec else None,
            )
            k2.metric(
                "ค่าเฉลี่ยจังหวัด" if is_rate else "รวมทั้งจังหวัด",
                _fmt_tambon_num(selected_metric, agg_val, is_avg) if numeric_rows else "-",
            )
            k3.metric("ตำบลที่พบผลกระทบ", f"{nonzero_count} ตำบล")

            local_max = max((float(r["value"]) for r in numeric_rows), default=0.0)
            display_max = _fmt_tambon_num(selected_metric, local_max, is_avg) if local_max > 0 else "0"
            geojson = data.tambon_geojson_for_province_cached(selected_metric, period_key, province_code, hazard_key)

            st.markdown(
                f'<div class="cri-section-title" style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">'
                f'{summary["metric_label"]} {hazard_badge_html(hazard_key)}</div>',
                unsafe_allow_html=True,
            )
            st.caption(f"{selected_province['province_name_th']} · {summary['period_label']}")

            col_map_inner, col_legend = st.columns([0.9, 0.1])
            with col_map_inner:
                center_lat, center_lon, zoom_lvl = _geojson_center_zoom(geojson)
                view_state = pdk.ViewState(latitude=center_lat, longitude=center_lon, zoom=zoom_lvl, pitch=0)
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
                    "html": "<b>{subdistrict_name_th}</b><br/>{district_name_th}, {province_name_th}<br/>ค่า: {display_value}",
                    "style": {"backgroundColor": "#0C4A6E", "color": "white", "fontFamily": "Prompt, sans-serif"},
                }
                st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip=tooltip, map_style="light"))

            with col_legend:
                st.markdown(
                    f'<div style="display:flex; flex-direction:column; align-items:center; height:420px; padding-top:20px;">'
                    f'<div style="writing-mode:vertical-rl; font-size:0.75rem; font-weight:600; color:#374151; margin-bottom:10px; transform:rotate(180deg);">{summary["unit_label"]}</div>'
                    f'<div style="font-size:0.72rem; margin-bottom:4px; font-weight:700;">{display_max}</div>'
                    f'<div style="flex-grow:1; width:14px; background:linear-gradient(to bottom, rgba(200,0,0,1.0), rgba(255,255,255,1.0)); border-radius:7px; border:1px solid #d1d5db;"></div>'
                    f'<div style="font-size:0.72rem; margin-top:4px; font-weight:700;">0</div>'
                    f'<div style="margin-top:12px; display:flex; flex-direction:column; align-items:center; text-align:center;">'
                    f'<div style="width:14px; height:14px; background:rgb(220,220,220); border:1px solid #9ca3af; border-radius:3px;"></div>'
                    f'<div style="font-size:0.65rem; color:#4b5563; margin-top:2px; line-height:1.15;">ไม่มีรายงาน<br/>ไม่มีข้อมูล</div>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

            st.caption(
                "หมายเหตุ: **ไม่มีรายงาน / ไม่มีข้อมูล (สีเทา)** หมายถึงตำบลที่ไม่มีรายงานใน ปภ. "
                "มีรายงานแต่เว้นว่างตัวเลขผลกระทบ หรือไม่มีข้อมูลประชากรสำหรับคำนวณอัตรา "
                "ส่วน **ค่า 0 (สีขาว)** หมายถึงมีรายงานใน ปภ. และบันทึกค่าเป็น 0 อย่างชัดเจน"
            )
        elif not data_available:
            st.info("ไม่มีข้อมูลแผนที่สำหรับตัวเลือกนี้")
        else:
            st.info("กรุณาเลือกจังหวัดเพื่อแสดงแผนที่")
