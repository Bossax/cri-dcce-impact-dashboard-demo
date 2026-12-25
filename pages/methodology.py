"""Methodology page (Tab 5)."""
from __future__ import annotations

import streamlit as st

from runtime import content


def render() -> None:
    st.subheader("ระเบียบวิธีและข้อแนะนำด้านข้อมูล")

    tab1, tab2 = st.tabs(["ภาพรวม", "ระเบียบวิธีคำนวณ"])

    with tab1:
        st.markdown(content.get("methodology_overview"))

    with tab2:
        st.markdown("### ก. ระเบียบวิธีคำนวณดัชนีผลกระทบ")
        st.markdown(content.get("methodology_calc_a_intro"))
        st.latex(r"\text{Norm}(x_i) = \frac{x_i - x_{\min}}{x_{\max} - x_{\min}}")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### ผลกระทบต่อประชาชน (น้ำหนัก 50%)")
            st.latex(r"S_1 = \text{Norm}(\text{Deaths}) \times 0.075")
            st.latex(r"S_2 = \text{Norm}(\text{DeathRate}) \times 0.225")
            st.latex(r"S_3 = \text{Norm}(\text{AffPpl}) \times 0.050")
            st.latex(r"S_4 = \text{Norm}(\text{AffPplRate}) \times 0.150")

        with col2:
            st.markdown("#### ผลกระทบทางเศรษฐกิจ* (น้ำหนัก 50%)")
            st.latex(r"S_5 = \text{Norm}(\text{EconDamageProxy}) \times 0.125")
            st.latex(r"S_6 = \text{Norm}(\text{EconDamage\_GPP\_Ratio}) \times 0.375")

        st.markdown("#### คะแนนดัชนีผลกระทบรวม")
        st.latex(r"\text{Impact Index} = \sum_{i=1}^{6} S_i")

        st.markdown(
            """
            | องค์ประกอบ | ตัวชี้วัด | รหัสตัวแปร | น้ำหนัก | หน่วย |
            | :--- | :--- | :--- | :--- | :--- |
            | **ผลกระทบต่อประชาชน** | จำนวนผู้เสียชีวิตรวม | `deaths_abs` | 7.5% | คนต่อปี |
            | (50%) | อัตราการเสียชีวิต | `deaths_rate` | 22.5% | ต่อประชากร 100,000 คน |
            | | จำนวนผู้ได้รับผลกระทบรวม | `affected_ppl_abs` | 5.0% | คนต่อปี |
            | | อัตราส่วนผู้ได้รับผลกระทบ | `affected_ppl_rate` | 15.0% | ต่อประชากร 100,000 คน |
            | **ผลกระทบทางเศรษฐกิจ∗** | มูลค่าผลกระทบทางเศรษฐกิจ* | `loss_abs` | 12.5% | บาทต่อปี |
            | (50%) | สัดส่วนต่อผลิตภัณฑ์มวลรวมจังหวัด* | `loss_per_gpp` | 37.5% | ร้อยละ |
            """
        )
        st.caption("∗ ใช้ข้อมูลตัวแทนความเสียหายทางเศรษฐกิจที่มีการบันทึกอย่างเป็นทางการ")

        st.markdown("---")
        st.markdown("### ข. ระเบียบวิธีคำนวณดัชนีศักยภาพความพร้อม")
        st.markdown(content.get("methodology_calc_b_intro"))
        st.markdown(
            "| หมวด | หัวข้อ | จำนวนตัวชี้วัดย่อย | มิติความสามารถหลัก |\n"
            "| :--- | :--- | :---: | :--- |\n"
            "| **C1** | ฐานข้อมูลและความเข้าใจในการประเมินความเสี่ยงภัย | 5 | ปรับตัว |\n"
            "| **C2** | การบูรณาการข้อมูลความเสี่ยงเข้าสู่แผนและการดำเนินงาน | 4 | ปรับตัว, เปลี่ยนผ่าน |\n"
            "| **C3** | งบประมาณและกลไกการสนับสนุนทางการเงิน | 3 | รับมือ, ปรับตัว, เปลี่ยนผ่าน |\n"
            "| **C4** | การเสริมสร้างศักยภาพของหน่วยงานเครือข่าย | 3 | รับมือ, ปรับตัว |\n"
            "| **C5** | การเสริมสร้างศักยภาพทางสังคมและกลุ่มเปราะบาง | 4 | รับมือ, ปรับตัว |\n"
            "| **C6** | วงจรเรียนรู้และปรับปรุงแผนหลังดำเนินงาน/หลังเกิดเหตุ | 2 | ปรับตัว, เปลี่ยนผ่าน |\n"
            "| **C7** | ความสามารถในการเผชิญเหตุและให้บริการอย่างต่อเนื่อง | 8 | รับมือ, ปรับตัว |\n"
            "| **C8** | มาตรการเชิงพื้นที่เพื่อลดความเสี่ยงระยะยาว | 5 | ปรับตัว, เปลี่ยนผ่าน |"
        )

        st.markdown("---")
        st.markdown("### ค. เมทริกซ์ 4 กลุ่มพื้นที่")
        st.markdown(content.get("methodology_calc_c_body"))
