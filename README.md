# CRI Impact Dashboard V5.1

This is the standalone production deployment repository for the Thailand Climate Risk Index (CRI) Dashboard, serving pre-computed Stage 1 analytical data for Impact-based Index indicators alongside CRI Phase 2 pilot Capacity-based Index and 4-Quadrant Gap Analysis views.

**v5.1 tabs (5 conceptual top-level tabs)**:
1. `หน้าแรก` — General-user landing page explaining the 2-index CRI framework (Impact Index + Capacity Index, never merged into one score), 4-Quadrant Matrix, 7-hazard coverage, and plain-language indicator definitions
2. `ดัชนีผลกระทบ` — 3 sub-tabs: `คะแนนดัชนีผลกระทบ` (`รวม 3 ภัยหลัก`, `อุทกภัย`, `ภัยแล้ง`, `วาตภัย`), `ตัวชี้วัดระดับจังหวัด` (7 individual hazards incl. `ความร้อน`), and `ตัวชี้วัดระดับตำบล` (6 DDPM hazards)
3. `ดัชนีศักยภาพความพร้อม` — Visual pilot Capacity-based Index (3 dimensions & C1–C8 profiles across 8 pilot areas)
4. `วิเคราะห์ความเสี่ยงจากการเปลี่ยนแปลงสภาพภูมิอากาศ` — Interactive Impact vs. Capacity 4-Quadrant Matrix analysis
5. `ระเบียบวิธี` — Methodology, formulas, data lineage, and missing-data rules

---

## 🚀 Release V4.5 Summary: Data Accuracy & Visual Integrity (Missing Data vs. Zero)

Release **v4.5** fixes multi-year denominator bugs and separates missing/blank records from recorded `0` values across Silver, Gold, and the interactive maps:

* **Blank DDPM Cells Preserved as No Data (`NaN` / `null`)**:
  Updated Silver and Gold DDPM pipelines (`consolidate_ddpm_master_silver.py`, `build_gold_ddpm_tambon_impact_climate*_2560_2567.py`) to stop coercing blank cells into `0.0` and to aggregate with `sum(min_count=1)`. Tambons with 100% blank impact rows now display in neutral grey (`ไม่มีข้อมูลผลกระทบในรายงาน ปภ. (No Data)`), distinct from explicit recorded `0`s (white) and absent subdistricts (`ไม่มีรายงานเหตุการณ์ (No Record)`).
* **Multi-Year Calculation Fixes (`2561–2567`)**:
  Fixed `pop_avg` triple-counting in `export_cri_app_assets.py` (filtering `geography_level == "province"`), aligned `gpp_avg` strictly to the 7-year `2561–2567` window, standardized Relief 7-year averaging (`sum / 7.0`), and removed stale `cold_spell/cri_score.json` files.
* **Relief Administrative Gap Flag & Missing-Population `N/A` Guard**:
  Flagged provinces where human impact is recorded (`> 0`) while Government Advance Payment is `0` with an amber outline, tooltip note, and `Data Flag` CSV column. Tambon rates with missing/zero DOPA population now emit `null` (`ไม่มีข้อมูลประชากร DOPA (N/A)`) in grey.
* **Methodology Tab Update**:
  Added Section 8 explaining Missing Data & Zero-Value Handling and corrected the `2561–2567` period description from 8 years to 7 years.

---

## 🚀 Release V4.4 Summary: Thai Localization & Sub-Score Engine

Release **v4.4** implements full Thai localization, normalized sub-score rendering, and heatwave score scaling:

* **Full Thai Methodology & UI Localization**:
  Fully translated all 8 methodology sections, agency data lineage matrix (DDPM, DOPA, NESDC, MOPH), navigation tabs, dropdown selectors, zoom controls, and warning alerts into Thai.

* **Sub-Score Rendering Engine**:
  Fixed `runtime/data.py` to extract 4-decimal `normalized_score` ($S_i \in [0.0, 1.0]$) in ranking tables, map color scales, and tooltips for all CRI sub-indicators.

* **Heatwave Casualty Score MinMax Normalization**:
  Updated `export_cri_app_assets.py` to apply MinMax scaling (`minmax(0.5 * s_deaths + 0.5 * s_injured)`) to `heat_score`, scaling the top heatwave casualty province to **1.0000** (consistent with `cri_score`).

* **Data Export Pipeline Schema**:
  Preserved English column header names (`Rank`, `Province Code`, `Province Name (Thai)`, `Province Name (English)`, `Value`) in exported CSV files for downstream pipeline compatibility.

---

## 🚀 Release V4.3 Summary: Core Pipeline & Exporter Fixes

Release **v4.3** implements the core architectural fixes and feature specifications defined in the [v4.3 Requirements Specification Document](file:///C:/Users/sitth/OracleWorkspace/Arun_Creagy/ψ/incubate/DCCE/CRI/data_system/artifacts/analysis/2026-07-30_v4.3-cri-pipeline-and-exporter-requirements.md):

* **REQ-1: Full Medallion Rebuild & Comma String Sanitization**:
  Fixed a silent data loss bug in numeric parsing where formatted comma strings (e.g. `"1,422"`) were coerced to `NaN` 0.0. Rebuilt all Silver & Gold DDPM impact facts using `parse_clean_numeric()`, recovering **1,100,814 affected households** nationwide (including restoring 123,849 flood households in Nakhon Si Thammarat).

* **REQ-2: Canonical Multi-Year Baseline Window Standard (`2561–2567`)**:
  Officially deprecated legacy 8-year export folders (`period_2560_2567`) and locked **`period_2561_2567`** (7-year baseline window) as the sole canonical multi-year window alongside single-year **`period_2567`**.

* **REQ-3: Unified Export Payload Contract**:
  Standardized JSON export payloads across all UI metric cards to include explicit `raw_value`, `normalized_score`, `display_value`, `rank_desc`, and `unit_metadata`.

* **REQ-4: Standalone Heatwave Casualty Score & DOH Attribution**:
  Added a standalone equal-weighted MinMax score ($50\%\text{ Deaths} + 50\%\text{ Injuries}$) under **Department of Health (DOH / กรมอนามัย)** attribution. Standardized UI tab title to **"Heat Casualties"** and selector metric to **"Heat Casualty Score"**.

---

## 📜 Version History & Cumulative Changelog

### V4.2 Data & UI Upgrade
1. **Household-data normalization**: Annual population and household registrations are consolidated to unique subdistrict-year records before impact data joins.
2. **Exporter join guardrail**: Household values are pre-aggregated by subdistrict and year, preventing accidental join fan-out.
3. **Normalized CRI components**: The six province component metrics display min-max normalized values on the `Score [0-1]` scale.
4. **Tambon population rates**: Tambon views include deaths and affected-people rates per 100,000 population.

### V4.1 Refinements: Cold Spell Exclusion & Metadata Cleanups
1. **Cold Spell Exclusion**: Excluded Cold Spell (ภัยหนาว) from the hazard disaggregation options and all cumulative climate calculations, updating overall averages (`ALL` hazard) to represent the sum of Flood, Drought, Windstorm, and Landslide.
2. **Data Owner Registry**: Corrected Department of Health (DOH) attribution for heatwave statistics and MOF CGD/DDPM for government advance payment relief.

### V4.0 Feature Additions: Hazard Disaggregation
1. **Hazard Selector Dimension**: Added interactive selector dropdowns across CRI province metrics and Tambon-level human impact pages, supporting Flood (อุทกภัย), Drought (ภัยแล้ง), Windstorm (วาตภัย), Landslide (ดินโคลนถล่ม), and All Climate Hazards (รวมทุกภัย).
2. **Disaggregated Spatial Caching**: Custom `hazard_key` support across `load_metric` caching layers.
3. **Adoption of Nested Data Structure**: Swapped old flat JSON outputs with nested hazard-specific subdirectories under `period_2561_2567/` and `period_2567/`.

### V3.1 Optimizations
1. **Payload Reduction**: Heavy geospatial boundaries downsampled by ~90% (from 32MB to 2.5MB) to eliminate websocket serialization latency.
2. **Aggressive Caching**: Native `st.cache_data` implemented across data loading and geometry-building pipelines.
3. **Standalone Architecture**: Relies entirely on static pre-exported JSON assets located in the `data/` directory.

---

## 🏃 Running Locally

Ensure you have Python 3.9+ installed.

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. Launch Streamlit:
   ```bash
   streamlit run app.py
   ```

---

## ☁️ Deployment

This repository is pre-configured for instant deployment on Streamlit Cloud. Connect the repository and set the main file path to `app.py`.

---

## 📁 Data Assets Structure
All app assets are self-contained inside `data/`:
* `/data/manifest.json`: Root metadata, period, and hazard definitions.
* `/data/spatial/`: Geospatial boundary overlays.
* `/data/period_2561_2567/[hazard_key]/`: Pre-calculated metrics for the 7-year baseline window (2561–2567).
* `/data/period_2567/[hazard_key]/`: Pre-calculated metrics for the single-year 2567 scope.
