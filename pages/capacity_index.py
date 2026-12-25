"""Capacity-based Index and 4-Quadrant Gap Analysis page (pilot stage)."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from runtime import content

# Verified pilot dataset: CRI Phase 2 Final Report Tables 4-20, 4-21, 5-2
# and 261224_DCCE_CRI2_Capacity Index for Dashboard.docx.
# Note: Min Buri / Khwaeng Saen Saep Adaptive = 1.37 is classified strictly by
# the 0.76-1.50 rubric ("ต่ำ") to stay consistent with the 4-Quadrant chart.
PILOT_AREAS: list[dict[str, object]] = [
    {
        "id": "bang_o",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตบางพลัด",
        "subdistrict": "แขวงบางอ้อ",
        "label": "แขวงบางอ้อ · เขตบางพลัด (กทม.)",
        "short_label": "แขวงบางอ้อ (บางพลัด)",
        "impact_61_67": 0.000005,
        "coping": 2.79,
        "adaptive": 2.44,
        "transformative": 2.55,
        "categories": {"C1": 2.20, "C2": 2.25, "C3": 1.33, "C4": 3.00, "C5": 2.50, "C6": 2.00, "C7": 3.00, "C8": 3.00},
    },
    {
        "id": "rong_mueang",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตปทุมวัน",
        "subdistrict": "แขวงรองเมือง",
        "label": "แขวงรองเมือง · เขตปทุมวัน (กทม.)",
        "short_label": "แขวงรองเมือง (ปทุมวัน)",
        "impact_61_67": 0.000018,
        "coping": 2.36,
        "adaptive": 1.95,
        "transformative": 2.09,
        "categories": {"C1": 1.60, "C2": 2.25, "C3": 1.67, "C4": 2.00, "C5": 1.50, "C6": 1.50, "C7": 2.75, "C8": 2.20},
    },
    {
        "id": "mae_salong_nai",
        "province": "เชียงราย",
        "jurisdiction": "อบต.แม่สลองใน",
        "subdistrict": "ตำบลแม่สลองใน",
        "label": "ต.แม่สลองใน · อบต.แม่สลองใน (เชียงราย)",
        "short_label": "ต.แม่สลองใน (เชียงราย)",
        "impact_61_67": 0.043425,
        "coping": 1.50,
        "adaptive": 1.81,
        "transformative": 2.09,
        "categories": {"C1": 1.80, "C2": 1.50, "C3": 2.00, "C4": 2.00, "C5": 1.75, "C6": 2.00, "C7": 1.63, "C8": 2.00},
    },
    {
        "id": "thung_khru",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตทุ่งครุ",
        "subdistrict": "แขวงทุ่งครุ",
        "label": "แขวงทุ่งครุ · เขตทุ่งครุ (กทม.)",
        "short_label": "แขวงทุ่งครุ (ทุ่งครุ)",
        "impact_61_67": 0.000085,
        "coping": 1.43,
        "adaptive": 1.24,
        "transformative": 2.40,
        "categories": {"C1": 2.20, "C2": 2.25, "C3": 1.33, "C4": 3.00, "C5": 2.50, "C6": 2.00, "C7": 3.00, "C8": 3.00},
    },
    {
        "id": "saen_saep",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตมีนบุรี",
        "subdistrict": "แขวงแสนแสบ",
        "label": "แขวงแสนแสบ · เขตมีนบุรี (กทม.)",
        "short_label": "แขวงแสนแสบ (มีนบุรี)",
        "impact_61_67": 0.000075,
        "coping": 1.79,
        "adaptive": 1.37,
        "transformative": 1.82,
        "categories": {"C1": 0.80, "C2": 1.25, "C3": 2.33, "C4": 1.33, "C5": 1.00, "C6": 1.00, "C7": 2.00, "C8": 2.00},
    },
    {
        "id": "bang_chueak_nang",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตตลิ่งชัน",
        "subdistrict": "แขวงบางเชือกหนัง",
        "label": "แขวงบางเชือกหนัง · เขตตลิ่งชัน (กทม.)",
        "short_label": "แขวงบางเชือกหนัง (ตลิ่งชัน)",
        "impact_61_67": 0.000056,
        "coping": 1.21,
        "adaptive": 0.98,
        "transformative": 1.18,
        "categories": {"C1": 1.00, "C2": 1.25, "C3": 1.00, "C4": 0.00, "C5": 0.25, "C6": 0.00, "C7": 1.75, "C8": 1.60},
    },
    {
        "id": "bang_pakok",
        "province": "กรุงเทพมหานคร",
        "jurisdiction": "เขตราษฎร์บูรณะ",
        "subdistrict": "แขวงบางปะกอก",
        "label": "แขวงบางปะกอก · เขตราษฎร์บูรณะ (กทม.)",
        "short_label": "แขวงบางปะกอก (ราษฎร์บูรณะ)",
        "impact_61_67": 0.000005,
        "coping": 0.21,
        "adaptive": 0.42,
        "transformative": 0.82,
        "categories": {"C1": 0.60, "C2": 0.75, "C3": 0.00, "C4": 0.00, "C5": 0.00, "C6": 0.00, "C7": 0.38, "C8": 1.20},
    },
    {
        "id": "thoet_thai",
        "province": "เชียงราย",
        "jurisdiction": "อบต.เทอดไท",
        "subdistrict": "ตำบลเทอดไทย",
        "label": "ต.เทอดไทย · อบต.เทอดไท (เชียงราย)",
        "short_label": "ต.เทอดไทย (เชียงราย)",
        "impact_61_67": 0.041930,
        "coping": 0.21,
        "adaptive": 0.79,
        "transformative": 0.27,
        "categories": {"C1": 1.40, "C2": 1.00, "C3": 0.00, "C4": 0.33, "C5": 0.75, "C6": 1.00, "C7": 0.13, "C8": 0.40},
    },
]

CATEGORY_LABELS: dict[str, str] = {
    "C1": "C1 ฐานข้อมูลและประเมินความเสี่ยง",
    "C2": "C2 บูรณาการความเสี่ยงสู่แผนงาน",
    "C3": "C3 งบประมาณและกลไกการเงิน",
    "C4": "C4 ศักยภาพหน่วยงานเครือข่าย",
    "C5": "C5 ศักยภาพสังคมและกลุ่มเปราะบาง",
    "C6": "C6 วงจรเรียนรู้และปรับปรุงแผน",
    "C7": "C7 เผชิญเหตุและบริการต่อเนื่อง",
    "C8": "C8 มาตรการเชิงพื้นที่ระยะยาว",
}

# Custom DCCE Capacity palette (exact user-specified tokens + urgent red)
PALETTE = {
    "baltic_blue": "#255c99",
    "strong_cyan": "#1ccad8",
    "sunlit_clay": "#f4b266",
    "bright_fern": "#71b340",
    "soft_fawn": "#d7b377",
    "grey_olive": "#908b86",
    "hunter_green": "#315c2b",
    "black": "#000000",
    "urgent_red": "#e63946",
}
CHART_FONT = "Prompt, sans-serif"

DIMENSIONS: list[tuple[str, str, str, str, str]] = [
    (
        "coping",
        "ความสามารถในการรับมือ",
        "การรับมือ",
        PALETTE["sunlit_clay"],
        "จัดการภัยเฉพาะหน้าให้ผ่านพ้นได้ทันท่วงทีด้วยทรัพยากรที่มี และคงการทำงานของระบบให้เป็นปกติ",
    ),
    (
        "adaptive",
        "ความสามารถในการปรับตัว",
        "การปรับตัว",
        PALETTE["baltic_blue"],
        "ปรับระบบการทำงานเพื่อหลีกเลี่ยงความเสียหายและฟื้นคืนให้ทนทานกว่าเดิมหลังเกิดภัย",
    ),
    (
        "transformative",
        "ความสามารถในการเปลี่ยนผ่าน",
        "การเปลี่ยนผ่าน",
        PALETTE["hunter_green"],
        "เปลี่ยนแปลงหน้าที่หรือโครงสร้างของระบบอย่างมีนัยสำคัญเพื่อรองรับความเสี่ยงระยะยาว",
    ),
]

LEVEL_ORDER = ["ต่ำมาก", "ต่ำ", "ปานกลาง", "สูง"]
LEVEL_HEX = {
    "ต่ำมาก": PALETTE["grey_olive"],
    "ต่ำ": PALETTE["sunlit_clay"],
    "ปานกลาง": PALETTE["strong_cyan"],
    "สูง": PALETTE["bright_fern"],
}
LEVEL_BG = {
    "ต่ำมาก": "rgba(144, 139, 134, 0.16)",
    "ต่ำ": "rgba(244, 178, 102, 0.22)",
    "ปานกลาง": "rgba(28, 202, 216, 0.15)",
    "สูง": "rgba(113, 179, 64, 0.16)",
}
LEVEL_TEXT = {
    "ต่ำมาก": PALETTE["black"],
    "ต่ำ": PALETTE["black"],
    "ปานกลาง": PALETTE["baltic_blue"],
    "สูง": PALETTE["hunter_green"],
}

QUADRANTS: list[dict[str, str]] = [
    {
        "key": "urgent",
        "title": "พื้นที่เฝ้าระวังเร่งด่วน",
        "condition": "ผลกระทบสูง · ความพร้อมต่ำ",
        "action": "ควรได้รับงบประมาณและการเสริมศักยภาพอย่างเร่งด่วน",
        "bg": "rgba(230, 57, 70, 0.10)",
        "border": PALETTE["urgent_red"],
        "fg": PALETTE["urgent_red"],
        "chart_fill": PALETTE["urgent_red"],
        "dot": PALETTE["urgent_red"],
    },
    {
        "key": "model",
        "title": "พื้นที่ต้นแบบ",
        "condition": "ผลกระทบสูง · ความพร้อมสูง",
        "action": "สนับสนุนให้ยกระดับมาตรการและถอดบทเรียนเพื่อขยายผล",
        "bg": "rgba(37, 92, 153, 0.10)",
        "border": PALETTE["baltic_blue"],
        "fg": PALETTE["baltic_blue"],
        "chart_fill": PALETTE["baltic_blue"],
        "dot": PALETTE["baltic_blue"],
    },
    {
        "key": "latent",
        "title": "พื้นที่เปราะบางแฝง",
        "condition": "ผลกระทบต่ำ · ความพร้อมต่ำ",
        "action": "เสริมความรู้ ฐานข้อมูล แผนรับมือ และระบบเตือนภัยก่อนเกิดเหตุรุนแรง",
        "bg": "rgba(215, 179, 119, 0.22)",
        "border": PALETTE["soft_fawn"],
        "fg": PALETTE["black"],
        "chart_fill": PALETTE["soft_fawn"],
        "dot": PALETTE["grey_olive"],
    },
    {
        "key": "resilient",
        "title": "พื้นที่มั่นคง",
        "condition": "ผลกระทบต่ำ · ความพร้อมสูง",
        "action": "ติดตามต่อเนื่อง รักษาระดับความพร้อม และเป็นกำลังเสริมให้พื้นที่ข้างเคียง",
        "bg": "rgba(113, 179, 64, 0.15)",
        "border": PALETTE["bright_fern"],
        "fg": PALETTE["hunter_green"],
        "chart_fill": PALETTE["bright_fern"],
        "dot": PALETTE["hunter_green"],
    },
]


def score_level(score: float) -> str:
    if score <= 0.75:
        return "ต่ำมาก"
    if score <= 1.50:
        return "ต่ำ"
    if score <= 2.25:
        return "ปานกลาง"
    return "สูง"


def classify_quadrant(impact: float, capacity: float) -> str:
    high_impact = impact > 0.50
    high_cap = capacity > 1.50
    if high_impact and not high_cap:
        return "พื้นที่เฝ้าระวังเร่งด่วน"
    if high_impact and high_cap:
        return "พื้นที่ต้นแบบ"
    if not high_impact and not high_cap:
        return "พื้นที่เปราะบางแฝง"
    return "พื้นที่มั่นคง"


def _level_pill_html(score: float, prefix: str = "") -> str:
    lvl = score_level(score)
    label = f"{prefix}{score:.2f} · {lvl}" if prefix else f"{score:.2f} · {lvl}"
    return (
        f'<span style="display:inline-flex; align-items:center; gap:4px; '
        f'background:{LEVEL_BG[lvl]}; color:{LEVEL_TEXT[lvl]}; font-weight:600; '
        f'font-size:0.86rem; padding:4px 12px; border-radius:999px; white-space:nowrap;">'
        f'{label}</span>'
    )


def _render_level_legend_strip() -> None:
    segments = [
        ("ต่ำมาก", "0.00–0.75", "ยังแทบไม่มีข้อมูลหรือกลไกชัดเจน"),
        ("ต่ำ", "0.76–1.50", "มีบางองค์ประกอบ แต่ยังไม่เป็นระบบ"),
        ("ปานกลาง", "1.51–2.25", "ใช้งานได้บางส่วน แต่ยังไม่ครอบคลุม"),
        ("สูง", "2.26–3.00", "มีระบบครบ มีหลักฐานชัด และใช้งานจริง"),
    ]
    cards = "".join(
        f'<div style="background:{LEVEL_BG[lvl]}; border-top:4px solid {LEVEL_HEX[lvl]}; '
        f'border-radius:10px; padding:0.65rem 0.85rem;">'
        f'<div style="display:flex; justify-content:space-between; align-items:baseline; gap:6px; flex-wrap:wrap;">'
        f'<span style="font-weight:700; color:{LEVEL_TEXT[lvl]}; font-size:0.95rem;">{lvl}</span>'
        f'<span style="font-weight:600; color:{LEVEL_TEXT[lvl]}; font-size:0.82rem;">{rng}</span>'
        f'</div>'
        f'<div style="color:#374151; font-size:0.82rem; line-height:1.4; margin-top:0.25rem;">{desc}</div>'
        f'</div>'
        for lvl, rng, desc in segments
    )
    html = (
        '<div style="margin:0.5rem 0 0.25rem 0;">'
        f'<div style="font-size:0.88rem; font-weight:600; color:{PALETTE["baltic_blue"]}; margin-bottom:0.4rem;">'
        'เกณฑ์แปลผลระดับความพร้อม (คะแนนประเมินตนเองช่วง 0–3)'
        '</div>'
        f'<div style="display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:10px;">{cards}</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def _render_3dim_charts() -> None:
    area_order = [str(a["short_label"]) for a in PILOT_AREAS]
    cols = st.columns([1.48, 1.0, 1.0])

    for col_idx, (key, dim_title, dim_short, _, _) in enumerate(DIMENSIONS):
        rows = []
        for area in PILOT_AREAS:
            val = float(area[key])
            rows.append(
                {
                    "area": str(area["short_label"]),
                    "province": str(area["province"]),
                    "dimension": dim_title,
                    "score": val,
                    "level": score_level(val),
                    "score_text": f"{val:.2f}",
                    "mid": 1.50,
                }
            )
        df = pd.DataFrame(rows)
        y_axis = (
            alt.Axis(labelFontSize=11.5, labelLimit=190, labelColor=PALETTE["black"])
            if col_idx == 0
            else alt.Axis(labels=False, ticks=False, domain=False)
        )
        base = alt.Chart(df)
        bars = base.mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, size=19).encode(
            y=alt.Y("area:N", sort=area_order, title=None, axis=y_axis),
            x=alt.X(
                "score:Q",
                scale=alt.Scale(domain=[0, 3.45]),
                title="คะแนน (0–3)",
                axis=alt.Axis(values=[0, 1.5, 3.0], labelFontSize=11, titleFontSize=11.5, labelColor=PALETTE["black"], titleColor=PALETTE["baltic_blue"]),
            ),
            color=alt.Color(
                "level:N",
                scale=alt.Scale(domain=LEVEL_ORDER, range=[LEVEL_HEX[k] for k in LEVEL_ORDER]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("area:N", title="พื้นที่"),
                alt.Tooltip("province:N", title="จังหวัด"),
                alt.Tooltip("dimension:N", title="มิติ"),
                alt.Tooltip("score:Q", title="คะแนน", format=".2f"),
                alt.Tooltip("level:N", title="ระดับความพร้อม"),
            ],
        )
        labels = base.mark_text(align="left", dx=4, font=CHART_FONT, fontSize=11, fontWeight="bold", color=PALETTE["black"]).encode(
            y=alt.Y("area:N", sort=area_order),
            x=alt.X("score:Q"),
            text="score_text:N",
        )
        midline = base.mark_rule(strokeDash=[4, 4], color=PALETTE["grey_olive"], strokeWidth=1.3).encode(x=alt.X("mid:Q"))
        chart = (
            alt.layer(bars, labels, midline)
            .properties(
                height=280,
                title=alt.TitleParams(dim_short, font=CHART_FONT, fontSize=13, fontWeight="bold", color=PALETTE["baltic_blue"], anchor="middle"),
            )
            .configure(font=CHART_FONT)
            .configure_view(stroke=PALETTE["grey_olive"], strokeOpacity=0.35)
            .configure_axis(gridColor="#ECEBE8", labelFont=CHART_FONT, titleFont=CHART_FONT)
            .configure_title(font=CHART_FONT)
        )
        with cols[col_idx]:
            st.altair_chart(chart, use_container_width=True)


def _build_category_chart(primary: dict[str, object], compare: dict[str, object] | None) -> alt.Chart:
    cat_order = [CATEGORY_LABELS[f"C{i}"] for i in range(1, 9)]
    p_cats = primary["categories"]
    rows = []
    for i in range(1, 9):
        ck = f"C{i}"
        val = float(p_cats[ck])
        rows.append(
            {
                "category": CATEGORY_LABELS[ck],
                "area": str(primary["short_label"]),
                "score": val,
                "level": score_level(val),
                "score_text": f"{val:.2f}",
                "mid": 1.50,
            }
        )

    if compare is None:
        df = pd.DataFrame(rows)
        base = alt.Chart(df)
        bars = base.mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, size=22).encode(
            y=alt.Y("category:N", sort=cat_order, title=None, axis=alt.Axis(labelFontSize=12.5, labelLimit=280, labelColor=PALETTE["black"])),
            x=alt.X("score:Q", scale=alt.Scale(domain=[0, 3.3]), title="คะแนนรายหมวด (0–3)", axis=alt.Axis(values=[0, 0.75, 1.5, 2.25, 3.0], labelFontSize=11.5, labelColor=PALETTE["black"], titleColor=PALETTE["baltic_blue"])),
            color=alt.Color(
                "level:N",
                scale=alt.Scale(domain=LEVEL_ORDER, range=[LEVEL_HEX[k] for k in LEVEL_ORDER]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("category:N", title="หมวด"),
                alt.Tooltip("score:Q", title="คะแนน", format=".2f"),
                alt.Tooltip("level:N", title="ระดับ"),
            ],
        )
        labels = base.mark_text(align="left", dx=6, font=CHART_FONT, fontSize=12, fontWeight="bold", color=PALETTE["black"]).encode(
            y=alt.Y("category:N", sort=cat_order),
            x=alt.X("score:Q"),
            text="score_text:N",
        )
        midline = base.mark_rule(strokeDash=[4, 4], color=PALETTE["grey_olive"], strokeWidth=1.4).encode(x="mid:Q")
        return (
            alt.layer(bars, labels, midline)
            .properties(height=320)
            .configure(font=CHART_FONT)
            .configure_view(stroke=PALETTE["grey_olive"], strokeOpacity=0.35)
            .configure_axis(gridColor="#ECEBE8", labelFont=CHART_FONT, titleFont=CHART_FONT)
        )

    c_cats = compare["categories"]
    for i in range(1, 9):
        ck = f"C{i}"
        val = float(c_cats[ck])
        rows.append(
            {
                "category": CATEGORY_LABELS[ck],
                "area": str(compare["short_label"]),
                "score": val,
                "level": score_level(val),
                "score_text": f"{val:.2f}",
                "mid": 1.50,
            }
        )
    df = pd.DataFrame(rows)
    area_pair = [str(primary["short_label"]), str(compare["short_label"])]
    base = alt.Chart(df)
    bars = base.mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, size=13).encode(
        y=alt.Y("category:N", sort=cat_order, title=None, axis=alt.Axis(labelFontSize=12.5, labelLimit=280, labelColor=PALETTE["black"])),
        yOffset=alt.YOffset("area:N", sort=area_pair),
        x=alt.X("score:Q", scale=alt.Scale(domain=[0, 3.3]), title="คะแนนรายหมวด (0–3)", axis=alt.Axis(values=[0, 0.75, 1.5, 2.25, 3.0], labelFontSize=11.5, labelColor=PALETTE["black"], titleColor=PALETTE["baltic_blue"])),
        color=alt.Color(
            "area:N",
            sort=area_pair,
            scale=alt.Scale(domain=area_pair, range=[PALETTE["baltic_blue"], PALETTE["bright_fern"]]),
            legend=alt.Legend(title="พื้นที่เปรียบเทียบ", orient="top", labelFontSize=12, titleFontSize=12, labelColor=PALETTE["black"], titleColor=PALETTE["baltic_blue"]),
        ),
        tooltip=[
            alt.Tooltip("category:N", title="หมวด"),
            alt.Tooltip("area:N", title="พื้นที่"),
            alt.Tooltip("score:Q", title="คะแนน", format=".2f"),
            alt.Tooltip("level:N", title="ระดับ"),
        ],
    )
    labels = base.mark_text(align="left", dx=5, font=CHART_FONT, fontSize=11, fontWeight="bold", color=PALETTE["black"]).encode(
        y=alt.Y("category:N", sort=cat_order),
        yOffset=alt.YOffset("area:N", sort=area_pair),
        x=alt.X("score:Q"),
        text="score_text:N",
    )
    midline = base.mark_rule(strokeDash=[4, 4], color=PALETTE["grey_olive"], strokeWidth=1.4).encode(x="mid:Q")
    return (
        alt.layer(bars, labels, midline)
        .properties(height=360)
        .configure(font=CHART_FONT)
        .configure_view(stroke=PALETTE["grey_olive"], strokeOpacity=0.35)
        .configure_axis(gridColor="#ECEBE8", labelFont=CHART_FONT, titleFont=CHART_FONT)
        .configure_legend(labelFont=CHART_FONT, titleFont=CHART_FONT)
    )


def _build_quadrant_chart(dim_key: str, dim_title: str, zoom_pilot: bool) -> alt.Chart:
    y_max = 0.068 if zoom_pilot else 1.00
    y_mid = 0.50

    # Background shaded rectangles using exact palette tokens at soft opacity
    if zoom_pilot:
        bg_rows = [
            {"x1": 0.0, "x2": 1.5, "y1": 0.0, "y2": y_max, "fill": PALETTE["soft_fawn"], "label": "พื้นที่เปราะบางแฝง", "lx": 0.06, "ly": 0.065, "lcolor": PALETTE["black"]},
            {"x1": 1.5, "x2": 3.0, "y1": 0.0, "y2": y_max, "fill": PALETTE["bright_fern"], "label": "พื้นที่มั่นคง", "lx": 1.56, "ly": 0.065, "lcolor": PALETTE["hunter_green"]},
        ]
    else:
        bg_rows = [
            {"x1": 0.0, "x2": 1.5, "y1": y_mid, "y2": y_max, "fill": PALETTE["urgent_red"], "label": "พื้นที่เฝ้าระวังเร่งด่วน", "lx": 0.06, "ly": 0.96, "lcolor": PALETTE["urgent_red"]},
            {"x1": 1.5, "x2": 3.0, "y1": y_mid, "y2": y_max, "fill": PALETTE["baltic_blue"], "label": "พื้นที่ต้นแบบ", "lx": 1.56, "ly": 0.96, "lcolor": PALETTE["baltic_blue"]},
            {"x1": 0.0, "x2": 1.5, "y1": 0.0, "y2": y_mid, "fill": PALETTE["soft_fawn"], "label": "พื้นที่เปราะบางแฝง", "lx": 0.06, "ly": 0.47, "lcolor": PALETTE["black"]},
            {"x1": 1.5, "x2": 3.0, "y1": 0.0, "y2": y_mid, "fill": PALETTE["bright_fern"], "label": "พื้นที่มั่นคง", "lx": 1.56, "ly": 0.47, "lcolor": PALETTE["hunter_green"]},
        ]
    bg_df = pd.DataFrame(bg_rows)

    bg_rects = alt.Chart(bg_df).mark_rect(opacity=0.14).encode(
        x=alt.X("x1:Q", scale=alt.Scale(domain=[0, 3.0]), title=f"คะแนน{dim_title} (0–3)"),
        x2="x2:Q",
        y=alt.Y("y1:Q", scale=alt.Scale(domain=[0, y_max]), title="ดัชนีผลกระทบรวม 61–67 (0–1)"),
        y2="y2:Q",
        color=alt.Color("fill:N", scale=None),
    )
    bg_labels = alt.Chart(bg_df).mark_text(align="left", baseline="top", font=CHART_FONT, fontSize=13, fontWeight="bold").encode(
        x="lx:Q",
        y="ly:Q",
        text="label:N",
        color=alt.Color("lcolor:N", scale=None),
    )

    # Dashed midlines
    v_rule = alt.Chart(pd.DataFrame({"x": [1.50]})).mark_rule(strokeDash=[5, 5], color=PALETTE["grey_olive"], strokeWidth=1.5).encode(x="x:Q")
    layers = [bg_rects, bg_labels, v_rule]
    if not zoom_pilot:
        h_rule = alt.Chart(pd.DataFrame({"y": [0.50]})).mark_rule(strokeDash=[5, 5], color=PALETTE["grey_olive"], strokeWidth=1.5).encode(y="y:Q")
        layers.append(h_rule)

    # Compute collision-free multi-tier label coordinates using concise subdistrict names
    pt_rows = []
    sorted_pts = sorted(PILOT_AREAS, key=lambda a: (float(a[dim_key]), float(a["impact_61_67"])))
    full_tiers = [0.08, 0.17, 0.26, 0.35]
    zoom_low_tiers = [0.0085, 0.0195, 0.0305]
    bkk_counter = 0

    for idx, area in enumerate(sorted_pts):
        cap_val = float(area[dim_key])
        imp_val = float(area["impact_61_67"])
        quad = classify_quadrant(imp_val, cap_val)
        sub_label = str(area["subdistrict"]).replace("ตำบล", "ต.")
        label_x = max(0.28, min(2.72, cap_val))

        if zoom_pilot:
            if imp_val >= 0.02:
                # Chiang Rai points sit around y ~ 0.042-0.043, cleanly separated from bottom cluster & top titles (0.065)
                label_y = imp_val + 0.0055
            else:
                label_y = zoom_low_tiers[bkk_counter % len(zoom_low_tiers)]
                bkk_counter += 1
        else:
            label_y = full_tiers[idx % len(full_tiers)]

        pt_rows.append(
            {
                "area": sub_label,
                "province": str(area["province"]),
                "jurisdiction": str(area["jurisdiction"]),
                "subdistrict": str(area["subdistrict"]),
                "capacity": cap_val,
                "impact": imp_val,
                "impact_str": f"{imp_val:.6f}",
                "level": score_level(cap_val),
                "quadrant": quad,
                "label_x": label_x,
                "label_y": label_y,
            }
        )
    pt_df = pd.DataFrame(pt_rows)

    leader_lines = alt.Chart(pt_df).mark_rule(color=PALETTE["grey_olive"], strokeWidth=1.0, opacity=0.85).encode(
        x="capacity:Q",
        x2="label_x:Q",
        y="impact:Q",
        y2="label_y:Q",
    )
    points = alt.Chart(pt_df).mark_circle(size=155, stroke="#FFFFFF", strokeWidth=2).encode(
        x=alt.X("capacity:Q", scale=alt.Scale(domain=[0, 3.0])),
        y=alt.Y("impact:Q", scale=alt.Scale(domain=[0, y_max])),
        color=alt.Color(
            "quadrant:N",
            scale=alt.Scale(
                domain=["พื้นที่เฝ้าระวังเร่งด่วน", "พื้นที่ต้นแบบ", "พื้นที่เปราะบางแฝง", "พื้นที่มั่นคง"],
                range=[q["dot"] for q in QUADRANTS],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("subdistrict:N", title="ตำบล/แขวง"),
            alt.Tooltip("jurisdiction:N", title="เขต/อปท."),
            alt.Tooltip("province:N", title="จังหวัด"),
            alt.Tooltip("impact_str:N", title="ดัชนีผลกระทบ (61–67)"),
            alt.Tooltip("capacity:Q", title=dim_title, format=".2f"),
            alt.Tooltip("level:N", title="ระดับความพร้อม"),
            alt.Tooltip("quadrant:N", title="กลุ่มพื้นที่"),
        ],
    )
    point_labels = alt.Chart(pt_df).mark_text(font=CHART_FONT, fontSize=11, fontWeight="bold", color=PALETTE["black"], dy=-5).encode(
        x="label_x:Q",
        y="label_y:Q",
        text="area:N",
    )

    layers.extend([leader_lines, points, point_labels])
    return (
        alt.layer(*layers)
        .properties(height=440)
        .configure(font=CHART_FONT)
        .configure_view(stroke=PALETTE["grey_olive"], strokeOpacity=0.45)
        .configure_axis(labelFont=CHART_FONT, titleFont=CHART_FONT, labelFontSize=12, titleFontSize=13, labelColor=PALETTE["black"], titleColor=PALETTE["baltic_blue"], gridColor="#ECEBE8")
    )


def _pilot_export_csv() -> str:
    rows = []
    for area in PILOT_AREAS:
        cats = area["categories"]
        row = {
            "Province": area["province"],
            "District_LAO": area["jurisdiction"],
            "Subdistrict_Khwaeng": area["subdistrict"],
            "Impact_Index_61_67": f"{float(area['impact_61_67']):.6f}",
            "Coping_Score": f"{float(area['coping']):.2f}",
            "Coping_Level": score_level(float(area["coping"])),
            "Adaptive_Score": f"{float(area['adaptive']):.2f}",
            "Adaptive_Level": score_level(float(area["adaptive"])),
            "Transformative_Score": f"{float(area['transformative']):.2f}",
            "Transformative_Level": score_level(float(area["transformative"])),
        }
        for i in range(1, 9):
            ck = f"C{i}"
            row[ck] = f"{float(cats[ck]):.2f}"
        rows.append(row)
    return pd.DataFrame(rows).to_csv(index=False, encoding="utf-8-sig")


def _render_capacity_profile_tab() -> None:
    # Card 1: Plain-language guide + 3 dimensions + 4-level color legend strip
    with st.container(border=True):
        st.markdown(f"### {content.get('capacity_intro_heading')}")
        st.write(content.get("capacity_intro_body"))

        dim_cards = "".join(
            f'<div style="background:#FFFFFF; border:1px solid rgba(144,139,134,0.35); border-top:4px solid {accent}; '
            f'border-radius:12px; padding:0.9rem 1rem;">'
            f'<div style="font-weight:700; color:{PALETTE["baltic_blue"]}; font-size:1rem; margin-bottom:0.35rem;">{idx}. {title}</div>'
            f'<div style="color:{PALETTE["black"]}; font-size:0.88rem; line-height:1.55;">{desc}</div>'
            f'</div>'
            for idx, (_, title, _, accent, desc) in enumerate(DIMENSIONS, start=1)
        )
        st.markdown(
            f'<div style="display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:12px; margin:0.5rem 0 0.85rem 0;">{dim_cards}</div>',
            unsafe_allow_html=True,
        )

        _render_level_legend_strip()

    st.write("")

    # Card 2: Visual comparison of all 8 pilot areas across 3 dimensions
    with st.container(border=True):
        st.markdown("### เปรียบเทียบศักยภาพความพร้อมของพื้นที่นำร่อง (8 พื้นที่)")
        st.caption(content.get("capacity_pilot_caption"))

        k1, k2 = st.columns(2)
        k1.metric("พื้นที่นำร่องที่มีผลประเมิน", "8 พื้นที่", "เชียงราย 2 · กรุงเทพมหานคร 6")
        k2.metric("พื้นที่พร้อมระดับสูงครบ 3 มิติ", "แขวงบางอ้อ", "เขตบางพลัด · คะแนน 2.44–2.79")

        _render_3dim_charts()

        st.caption(content.get("capacity_rubric_note"))

    st.write("")

    # Card 3: Interactive C1-C8 local strengths & gaps drill-down
    with st.container(border=True):
        st.markdown("### เจาะลึกจุดแข็งและจุดที่ควรเสริมรายหมวด (C1–C8)")
        st.write(content.get("capacity_cat_intro"))

        area_labels = [str(a["label"]) for a in PILOT_AREAS]
        area_by_label = {str(a["label"]): a for a in PILOT_AREAS}

        c_sel1, c_sel2 = st.columns(2)
        with c_sel1:
            primary_label = st.selectbox(
                "เลือกพื้นที่หลัก",
                options=area_labels,
                index=2,  # Default: ต.แม่สลองใน (clear mixed profile)
                key="cap_primary_area",
            )
        with c_sel2:
            compare_options = ["ไม่เปรียบเทียบ"] + [lbl for lbl in area_labels if lbl != primary_label]
            compare_label = st.selectbox(
                "เปรียบเทียบกับพื้นที่อื่น (เลือกได้)",
                options=compare_options,
                index=0,
                key="cap_compare_area",
            )

        primary = area_by_label[primary_label]
        compare = area_by_label[compare_label] if compare_label != "ไม่เปรียบเทียบ" else None

        # Summary dimension pills + automatic top strength & gap callouts
        p_cats: dict[str, float] = primary["categories"]
        max_val = max(p_cats.values())
        min_val = min(p_cats.values())
        top_cats = [k for k, v in p_cats.items() if v == max_val]
        low_cats = [k for k, v in p_cats.items() if v == min_val]
        top_str = ", ".join(top_cats)
        low_str = ", ".join(low_cats)

        pills_html = (
            '<div style="display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:0.35rem 0 0.75rem 0;">'
            f'{_level_pill_html(float(primary["coping"]), "รับมือ ")}'
            f'{_level_pill_html(float(primary["adaptive"]), "ปรับตัว ")}'
            f'{_level_pill_html(float(primary["transformative"]), "เปลี่ยนผ่าน ")}'
            f'<span style="background:rgba(113,179,64,0.16); color:{PALETTE["hunter_green"]}; border:1px solid {PALETTE["bright_fern"]}; font-size:0.84rem; font-weight:600; padding:4px 12px; border-radius:999px;">'
            f'จุดแข็งเด่น: {top_str} ({max_val:.2f})</span>'
            f'<span style="background:rgba(244,178,102,0.22); color:{PALETTE["black"]}; border:1px solid {PALETTE["sunlit_clay"]}; font-size:0.84rem; font-weight:600; padding:4px 12px; border-radius:999px;">'
            f'จุดที่ควรเร่งเสริม: {low_str} ({min_val:.2f})</span>'
            '</div>'
        )
        st.markdown(pills_html, unsafe_allow_html=True)

        st.altair_chart(_build_category_chart(primary, compare), use_container_width=True)

        st.download_button(
            label="ดาวน์โหลดข้อมูลพื้นที่นำร่องทั้งหมด (CSV)",
            data=_pilot_export_csv(),
            file_name="dcce_cri2_capacity_pilot_8_areas.csv",
            mime="text/csv",
            key="cap_profile_download_csv",
        )


def _render_gap_matrix_tab() -> None:
    with st.container(border=True):
        st.markdown("### การวิเคราะห์ร่วมระหว่างดัชนีผลกระทบและดัชนีศักยภาพความพร้อม")
        st.write(content.get("gap_intro"))

        ctrl1, ctrl2 = st.columns([1.6, 1.0])
        with ctrl1:
            dim_map = {d[1]: d[0] for d in DIMENSIONS}
            selected_dim_title = st.radio(
                "เลือกมิติศักยภาพความพร้อมบนแกนนอน",
                options=list(dim_map.keys()),
                horizontal=True,
                key="cap_quad_dim",
            )
            dim_key = dim_map[selected_dim_title]
        with ctrl2:
            scale_mode = st.radio(
                "มุมมองแกนตั้ง (ดัชนีผลกระทบ)",
                options=["สเกลเต็มรายงาน (0–1.00)", "ซูมพื้นที่นำร่อง (0–0.06)"],
                horizontal=True,
                key="cap_quad_scale",
            )
            zoom_pilot = scale_mode.startswith("ซูม")

        st.altair_chart(_build_quadrant_chart(dim_key, selected_dim_title, zoom_pilot), use_container_width=True)

        if zoom_pilot:
            st.caption(
                "กำลังแสดงช่วงซูมแกนตั้ง 0–0.06 เพื่อให้เห็นตำแหน่งของพื้นที่นำร่องทั้ง 8 แห่งได้ชัดเจน "
                "(ทุกพื้นที่นำร่องมีค่าดัชนีผลกระทบปี 2561–2567 อยู่ระหว่าง 0.000005 ถึง 0.043425 ซึ่งต่ำกว่าเส้นกึ่งกลาง 0.50)"
            )
        else:
            st.caption(
                "แสดงสเกลเต็ม 0–1.00 ตามรายงานฉบับสมบูรณ์ · เส้นประแนวนอนที่ 0.50 และเส้นประแนวตั้งที่ 1.50 "
                "· ชี้เมาส์ที่จุดบนกราฟเพื่อดูค่าดัชนีผลกระทบและคะแนนความพร้อมรายพื้นที่"
            )

        # 4 Quadrant summary cards showing which pilot areas fall into each group (no numeric table)
        grouped: dict[str, list[dict[str, object]]] = {q["title"]: [] for q in QUADRANTS}
        for area in PILOT_AREAS:
            q_name = classify_quadrant(float(area["impact_61_67"]), float(area[dim_key]))
            grouped[q_name].append(area)

        card_html_parts = []
        for q in QUADRANTS:
            members = grouped[q["title"]]
            if members:
                member_pills = "".join(
                    f'<span style="display:inline-flex; align-items:center; background:#FFFFFF; '
                    f'border:1px solid {q["border"]}; color:#1F2937; font-size:0.8rem; font-weight:500; '
                    f'padding:3px 9px; border-radius:999px;">'
                    f'{m["short_label"]} ({float(m[dim_key]):.2f})</span>'
                    for m in members
                )
                members_block = f'<div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:0.55rem;">{member_pills}</div>'
            else:
                members_block = (
                    '<div style="color:#6B7280; font-size:0.8rem; font-style:italic; margin-top:0.5rem;">'
                    'ไม่มีพื้นที่นำร่องในกลุ่มนี้'
                    '</div>'
                )
            card_html_parts.append(
                f'<div style="background:{q["bg"]}; border:1px solid {q["border"]}; border-radius:12px; padding:0.85rem 1rem;">'
                f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">'
                f'<span style="font-weight:700; color:{q["fg"]}; font-size:0.96rem;">{q["title"]}</span>'
                f'<span style="background:#FFFFFF; color:{q["fg"]}; font-size:0.78rem; font-weight:600; padding:2px 9px; border-radius:999px;">{len(members)} พื้นที่</span>'
                f'</div>'
                f'<div style="font-size:0.82rem; font-weight:600; color:#4B5563; margin-top:0.2rem;">{q["condition"]}</div>'
                f'<div style="font-size:0.84rem; color:#1F2937; margin-top:0.25rem; line-height:1.45;">แนวทางสนับสนุน: {q["action"]}</div>'
                f'{members_block}'
                f'</div>'
            )

        st.markdown(
            f'<div style="display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:12px; margin-top:0.5rem;">{"".join(card_html_parts)}</div>',
            unsafe_allow_html=True,
        )

        st.write("")
        st.info(content.get("gap_caution"))

        st.download_button(
            label="ดาวน์โหลดข้อมูลวิเคราะห์ร่วมพื้นที่นำร่อง (CSV)",
            data=_pilot_export_csv(),
            file_name="dcce_cri2_impact_capacity_quadrant_pilot.csv",
            mime="text/csv",
            key="cap_quad_download_csv",
        )


def render() -> None:
    st.subheader(content.get("capacity_title"))
    st.caption(content.get("capacity_subtitle"))
    _render_capacity_profile_tab()


def render_gap_matrix() -> None:
    st.subheader(content.get("gap_title"))
    st.caption(content.get("gap_subtitle"))
    _render_gap_matrix_tab()
