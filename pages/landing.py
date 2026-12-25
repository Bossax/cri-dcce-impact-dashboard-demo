"""Landing page for general users."""
from __future__ import annotations

import streamlit as st

from runtime import content

HAZARD_BADGES: dict[str, tuple[str, str, str, str]] = {
    # key: (emoji, label_th, text_hex, bg_hex)
    "all": ("📊", "รวม 3 ภัยหลัก", "#0C4A6E", "#E0F2FE"),
    "flood": ("🌊", "อุทกภัย", "#0369A1", "#E0F2FE"),
    "drought": ("☀️", "ภัยแล้ง", "#B45309", "#FEF3C7"),
    "windstorm": ("🌀", "วาตภัย", "#0F766E", "#CCFBF1"),
    "landslide": ("⛰️", "ดินถล่ม", "#78350F", "#EFEBE9"),
    "wildfire": ("🔥", "ไฟป่า", "#B91C1C", "#FEE2E2"),
    "cold_spell": ("❄️", "ภัยหนาว", "#4338CA", "#E0E7FF"),
    "heat": ("🌡️", "ความร้อน", "#BE123C", "#FFE4E6"),
}


def hazard_badge_html(hazard_key: str) -> str:
    icon, label, fg, bg = HAZARD_BADGES.get(hazard_key, ("•", hazard_key, "#374151", "#F3F4F6"))
    return (
        f'<span style="display:inline-flex; align-items:center; gap:6px; '
        f'background:{bg}; color:{fg}; font-weight:600; font-size:0.88rem; '
        f'padding:4px 12px; border-radius:999px; white-space:nowrap;">'
        f'{icon} {label}</span>'
    )


def render() -> None:
    # Full-width horizontal card 1: What is Climate Risk Index?
    with st.container(border=True):
        st.markdown(f"### {content.get('landing_intro_heading')}")
        st.write(content.get("landing_intro_body"))
        st.markdown("---")
        st.markdown(f"#### {content.get('landing_concept_heading')}")
        st.write(content.get("landing_concept_body"))

        col_impact, col_capacity = st.columns(2)

        with col_impact:
            with st.container(border=True):
                st.markdown("#### 1. ดัชนีผลกระทบ")
                st.markdown("**สิ่งที่นำมาคำนวณคะแนน**")
                st.write(content.get("landing_impact_calc"))
                st.markdown("**วิธีอ่านและตีความคะแนน**")
                st.write(content.get("landing_impact_interpret"))
                st.markdown(
                    '<div style="margin-top:0.4rem; display:flex; flex-wrap:wrap; align-items:center; gap:8px;">'
                    '<span style="font-size:0.88rem; font-weight:600; color:#374151;">ภัยที่ใช้คำนวณ:</span>'
                    f'{hazard_badge_html("flood")}{hazard_badge_html("drought")}{hazard_badge_html("windstorm")}'
                    '</div>',
                    unsafe_allow_html=True,
                )
                st.caption(content.get("landing_impact_footnote"))

        with col_capacity:
            with st.container(border=True):
                st.markdown("#### 2. ดัชนีศักยภาพความพร้อม")
                st.markdown("**สิ่งที่นำมาประเมิน**")
                st.write(content.get("landing_capacity_eval"))
                st.markdown("**วิธีอ่านและตีความคะแนน**")
                st.write(content.get("landing_capacity_interpret"))
                st.markdown(
                    '<div style="margin-top:0.4rem; display:flex; flex-wrap:wrap; align-items:center; gap:8px;">'
                    '<span style="background:rgba(113,179,64,0.16); color:#315c2b; border:1px solid #71b340; font-size:0.82rem; font-weight:600; padding:3px 10px; border-radius:999px;">ระยะนำร่อง</span>'
                    '<span style="font-size:0.86rem; color:#4B5563;">พื้นที่นำร่อง 3 จังหวัด (ผลเชิงปริมาณ 8 พื้นที่ในเชียงรายและกรุงเทพฯ)</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )
                st.caption(content.get("landing_capacity_caption"))

        st.markdown(
            '<div style="text-align:center; color:#0C4A6E; font-size:1.3rem; font-weight:700; margin:0.5rem 0 0.25rem 0;">↓</div>'
            '<div style="border:2px solid #255c99; background:#FFFFFF; border-radius:12px; padding:1rem 1.25rem;">'
            '<div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px; margin-bottom:0.4rem;">'
            f'<span style="font-family:\'Prompt\', sans-serif; font-size:1.15rem; font-weight:700; color:#0C4A6E;">{content.get("hero_title")}</span>'
            '<span style="background:rgba(28,202,216,0.16); color:#255c99; border:1px solid #1ccad8; font-size:0.78rem; font-weight:600; padding:3px 10px; border-radius:999px;">เมทริกซ์ 4 กลุ่มพื้นที่</span>'
            '</div>'
            f'<p style="color:#000000; font-size:0.94rem; margin:0 0 0.75rem 0;">{content.get("landing_matrix_intro")}</p>'
            '<div style="display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:10px;">'
            '<div style="background:rgba(230,57,70,0.10); border:1px solid #e63946; border-radius:10px; padding:0.7rem 0.9rem;">'
            '<div style="font-weight:700; color:#e63946; font-size:0.94rem;">1. พื้นที่เฝ้าระวังเร่งด่วน</div>'
            '<div style="color:#374151; font-size:0.85rem;">ผลกระทบสูง · ความพร้อมต่ำ — เร่งสนับสนุนงบประมาณและศักยภาพ</div></div>'
            '<div style="background:rgba(37,92,153,0.10); border:1px solid #255c99; border-radius:10px; padding:0.7rem 0.9rem;">'
            '<div style="font-weight:700; color:#255c99; font-size:0.94rem;">2. พื้นที่ต้นแบบ</div>'
            '<div style="color:#374151; font-size:0.85rem;">ผลกระทบสูง · ความพร้อมสูง — ถอดบทเรียนและขยายผลระบบจัดการ</div></div>'
            '<div style="background:rgba(215,179,119,0.22); border:1px solid #d7b377; border-radius:10px; padding:0.7rem 0.9rem;">'
            '<div style="font-weight:700; color:#000000; font-size:0.94rem;">3. พื้นที่เปราะบางแฝง</div>'
            '<div style="color:#374151; font-size:0.85rem;">ผลกระทบต่ำ · ความพร้อมต่ำ — เสริมฐานข้อมูล แผนรับมือ และระบบเตือนภัย</div></div>'
            '<div style="background:rgba(113,179,64,0.15); border:1px solid #71b340; border-radius:10px; padding:0.7rem 0.9rem;">'
            '<div style="font-weight:700; color:#315c2b; font-size:0.94rem;">4. พื้นที่มั่นคง</div>'
            '<div style="color:#374151; font-size:0.85rem;">ผลกระทบต่ำ · ความพร้อมสูง — รักษาความพร้อมและสนับสนุนพื้นที่ข้างเคียง</div></div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.write("")

    # Full-width horizontal card 2: Structured table of available hazards and indicators
    with st.container(border=True):
        st.markdown("### ตัวชี้วัดรายภัยที่สำรวจเพิ่มเติมได้")
        st.write(content.get("landing_indicators_intro"))

        prov_full = (
            "• ผู้เสียชีวิต<br/>"
            "• อัตราการเสียชีวิต<br/>"
            "• ผู้ได้รับผลกระทบ<br/>"
            "• อัตราส่วนผู้ได้รับผลกระทบ<br/>"
            "• มูลค่าผลกระทบทางเศรษฐกิจ*<br/>"
            "• สัดส่วนต่อผลิตภัณฑ์มวลรวมจังหวัด*"
        )
        prov_human = (
            "• ผู้เสียชีวิต<br/>"
            "• อัตราการเสียชีวิต<br/>"
            "• ผู้ได้รับผลกระทบ<br/>"
            "• อัตราส่วนผู้ได้รับผลกระทบ"
        )
        prov_wildfire = prov_human + '<br/><span style="color:#6B7280; font-size:0.84rem;">(เฉพาะปี 2567)</span>'
        prov_cold = prov_human + '<br/><span style="color:#6B7280; font-size:0.84rem;">(เริ่มบันทึกรายงานต่อเนื่องปี 2567)</span>'
        tambon_human = prov_human
        tambon_wildfire = prov_wildfire
        tambon_cold = prov_cold

        rows = [
            ("flood", True, prov_full, tambon_human),
            ("drought", True, prov_full, tambon_human),
            ("windstorm", True, prov_full, tambon_human),
            ("landslide", False, prov_human, tambon_human),
            ("wildfire", False, prov_wildfire, tambon_wildfire),
            ("cold_spell", False, prov_cold, tambon_cold),
            ("heat", False, "• คะแนนผลกระทบจากความร้อน<br/>• ผู้เสียชีวิต<br/>• ผู้ป่วย", '<span style="color:#9CA3AF;">ไม่มีข้อมูลระดับตำบล</span>'),
        ]

        tr_html = "".join(
            f'<tr style="border-bottom:1px solid #E5E7EB;">'
            f'<td style="padding:10px 14px; vertical-align:middle; white-space:nowrap;">{hazard_badge_html(key)}</td>'
            f'<td style="padding:10px 14px; text-align:center; vertical-align:middle; white-space:nowrap; font-weight:600; color:{"#15803D" if in_cri else "#9CA3AF"};">'
            f'{"✓ รวม" if in_cri else "—"}</td>'
            f'<td style="padding:10px 14px; vertical-align:middle; font-size:0.9rem; line-height:1.55; color:#1F2937;">{prov_ind}</td>'
            f'<td style="padding:10px 14px; vertical-align:middle; font-size:0.9rem; line-height:1.55; color:#1F2937;">{tambon_ind}</td>'
            f'</tr>'
            for key, in_cri, prov_ind, tambon_ind in rows
        )

        table_html = (
            '<div style="overflow-x:auto; margin-top:0.5rem;">'
            '<table style="width:100%; border-collapse:collapse; table-layout:auto; background:#FFFFFF; border:1px solid #E5E7EB; border-radius:10px; overflow:hidden;">'
            '<thead><tr style="background:#F0F9FF; color:#0C4A6E; border-bottom:2px solid #BAE6FD; text-align:left;">'
            '<th style="padding:10px 14px; font-weight:700; white-space:nowrap; width:1%;">ประเภทภัย</th>'
            '<th style="padding:10px 14px; text-align:center; font-weight:700; white-space:nowrap; width:1%;">รวมในดัชนีผลกระทบ</th>'
            '<th style="padding:10px 14px; font-weight:700; width:52%;">ตัวชี้วัดระดับจังหวัด</th>'
            '<th style="padding:10px 14px; font-weight:700; width:46%;">ตัวชี้วัดระดับตำบล</th>'
            '</tr></thead>'
            f'<tbody>{tr_html}</tbody></table></div>'
        )
        st.markdown(table_html, unsafe_allow_html=True)

    st.write("")

    # Full-width horizontal card 3: Definitions of each indicator
    with st.container(border=True):
        st.markdown("### คำอธิบายความหมายของแต่ละตัวชี้วัด")

        def_rows = [
            ("ผลกระทบต่อประชาชน", "จำนวนผู้เสียชีวิต", "จำนวนผู้เสียชีวิตและผู้สูญหายจากภัยพิบัติที่บันทึกในรายงานพื้นที่", "คน หรือ คนต่อปี"),
            ("ผลกระทบต่อประชาชน", "อัตราการเสียชีวิต", "จำนวนผู้เสียชีวิตเทียบต่อประชากร 100,000 คน เพื่อเปรียบเทียบพื้นที่ที่มีขนาดประชากรต่างกันได้อย่างเป็นธรรม", "ต่อประชากร 100,000 คน"),
            ("ผลกระทบต่อประชาชน", "จำนวนผู้ได้รับผลกระทบ", "จำนวนประชาชนที่ได้รับผลกระทบโดยประมาณ (รวมผู้บาดเจ็บ ผู้ที่อพยพ/ไร้ที่อยู่อาศัย และผลกระทบต่อการดำรงชีพ) แปลงจากจำนวนครัวเรือนคูณด้วยขนาดครัวเรือนเฉลี่ย", "คน หรือ คนต่อปี"),
            ("ผลกระทบต่อประชาชน", "อัตราส่วนผู้ได้รับผลกระทบ", "จำนวนประชาชนที่ได้รับผลกระทบเทียบต่อประชากร 100,000 คน", "ต่อประชากร 100,000 คน"),
            ("ผลกระทบทางเศรษฐกิจ", "มูลค่าผลกระทบทางเศรษฐกิจ*", "มูลค่าความเสียหายทางเศรษฐกิจโดยประมาณต่อพื้นที่จากข้อมูลตัวแทนที่มีการบันทึกอย่างเป็นทางการ", "บาท หรือ บาทต่อปี"),
            ("ผลกระทบทางเศรษฐกิจ", "สัดส่วนต่อผลิตภัณฑ์มวลรวมจังหวัด*", "มูลค่าผลกระทบทางเศรษฐกิจคิดเป็นร้อยละของผลิตภัณฑ์มวลรวมจังหวัด เพื่อสะท้อนความรุนแรงเทียบกับขนาดเศรษฐกิจท้องถิ่น", "ร้อยละ"),
            ("ผลกระทบจากความร้อน", "คะแนนผลกระทบจากความร้อน", "คะแนนรวมระดับจังหวัดช่วง 0 ถึง 1 ที่คำนวณจากจำนวนผู้เสียชีวิตและผู้ป่วยจากโรคที่เกี่ยวข้องกับความร้อน", "คะแนน 0–1"),
            ("ผลกระทบจากความร้อน", "ผู้เสียชีวิตและผู้ป่วย", "จำนวนผู้เสียชีวิตและผู้ป่วยจากโรคที่เกี่ยวข้องกับความร้อนที่บันทึกโดยกรมควบคุมโรคและสำนักอนามัย กทม. (ในส่วนผู้ได้รับผลกระทบนับเฉพาะผู้ป่วย)", "คน หรือ คนต่อปี"),
        ]

        group_colors = {
            "ผลกระทบต่อประชาชน": ("#0369A1", "#E0F2FE"),
            "ผลกระทบทางเศรษฐกิจ": ("#B45309", "#FEF3C7"),
            "ผลกระทบจากความร้อน": ("#BE123C", "#FFE4E6"),
        }

        def_tr_html = "".join(
            f'<tr style="border-bottom:1px solid #E5E7EB;">'
            f'<td style="padding:9px 14px; vertical-align:middle; white-space:nowrap;">'
            f'<span style="background:{group_colors[grp][1]}; color:{group_colors[grp][0]}; font-size:0.82rem; font-weight:600; padding:3px 10px; border-radius:999px; white-space:nowrap;">{grp}</span></td>'
            f'<td style="padding:9px 14px; vertical-align:middle; font-weight:600; color:#0C4A6E; white-space:nowrap;">{name}</td>'
            f'<td style="padding:9px 14px; vertical-align:middle; font-size:0.9rem; line-height:1.55; color:#1F2937;">{desc}</td>'
            f'<td style="padding:9px 14px; vertical-align:middle; font-size:0.86rem; color:#4B5563; white-space:nowrap;">{unit}</td>'
            f'</tr>'
            for grp, name, desc, unit in def_rows
        )

        def_table_html = (
            '<div style="overflow-x:auto; margin-top:0.5rem;">'
            '<table style="width:100%; border-collapse:collapse; table-layout:auto; background:#FFFFFF; border:1px solid #E5E7EB; border-radius:10px; overflow:hidden;">'
            '<thead><tr style="background:#F0F9FF; color:#0C4A6E; border-bottom:2px solid #BAE6FD; text-align:left;">'
            '<th style="padding:10px 14px; font-weight:700; white-space:nowrap; width:1%;">มิติข้อมูล</th>'
            '<th style="padding:10px 14px; font-weight:700; white-space:nowrap; width:1%;">ตัวชี้วัด</th>'
            '<th style="padding:10px 14px; font-weight:700;">ความหมาย</th>'
            '<th style="padding:10px 14px; font-weight:700; white-space:nowrap; width:1%;">หน่วย</th>'
            '</tr></thead>'
            f'<tbody>{def_tr_html}</tbody></table></div>'
        )
        st.markdown(def_table_html, unsafe_allow_html=True)

        st.caption(content.get("landing_definitions_footnote"))
