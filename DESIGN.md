---
product: Thailand Climate Risk Index Dashboard
owner: Department of Climate Change and Environment (DCCE)
source_theme: https://ccic.dcce.go.th/
tokens:
  colors:
    hero_gradient_start: "#4ADE80"
    hero_gradient_end: "#0EA5E9"
    primary_green: "#16A34A"
    primary_green_soft: "#22C55E"
    heading_navy: "#0C4A6E"
    canvas_bg: "#F9FAFB"
    surface_card: "#FFFFFF"
    border: "#E5E7EB"
    text_main: "#1F2937"
    text_muted: "#4B5563"
    missing_data_rgb: [220, 220, 220]
    relief_gap_outline_rgb: [217, 119, 6]
  capacity_palette:
    baltic_blue: "#255c99"
    strong_cyan: "#1ccad8"
    sunlit_clay: "#f4b266"
    bright_fern: "#71b340"
    soft_fawn: "#d7b377"
    grey_olive: "#908b86"
    hunter_green: "#315c2b"
    black: "#000000"
    urgent_red: "#e63946"
  typography:
    font_family: "Prompt, sans-serif"
    source: "Google Fonts (weights 300, 400, 500, 600, 700)"
    body_px: 16
    tab_px: 16
    label_px: 15
  map_defaults:
    country_latitude: 13.0
    country_longitude: 101.0
    country_zoom: 4.5
---

# DESIGN.md — DCCE Thailand Climate Risk Index (CRI) App

Product-specific visual identity, taxonomy, terminology, and layout choices for `src/dcce-cri/app/`. Pair with the generic `dashboard-design-rules` skill.

## 1. Brand Identity
- Match the vivid DCCE CCIC tokens (`#4ADE80` → `#0EA5E9` hero banner gradient, `#16A34A` active controls, `#0C4A6E` headings/KPIs/tooltips, `#F9FAFB` page canvas, `#FFFFFF` cards).
- Do **not** copy any temporary mourning/grayscale CSS filter (e.g., `grayscale(60%)`) seen on the live CCIC portal.
- Header banner shows only:
  - Title: `ดัชนีความเสี่ยงจากภูมิอากาศของประเทศไทย`
  - Subtitle: `กรมการเปลี่ยนแปลงสภาพภูมิอากาศและสิ่งแวดล้อม`
- **Typography enforcement**:
  - `app.py` applies `'Prompt', sans-serif !important` universally across Streamlit Emotion nodes (`st-emotion-cache-*`), popovers, selects, tables, and `svg text` while excluding icon fonts (`.material-symbols-rounded`, `.material-icons`, `[data-testid="stIconMaterial"]`), `code`, `pre`, and KaTeX math.
  - Heading levels `h2, h3, h4` and inline section titles (including the 4-Quadrant card title in `landing.py`) share `#0C4A6E` bold `Prompt`.
  - All Altair charts must set `font="Prompt, sans-serif"` via `.configure(font=CHART_FONT)` plus explicit axis/title/legend/text fonts so SVGs never fall back to `"Source Sans"`.
- **Capacity & 4-Quadrant custom palette** (no default PowerPoint hues):
  - Readiness levels: `ต่ำมาก` `#908b86` (`grey-olive`), `ต่ำ` `#f4b266` (`sunlit-clay`), `ปานกลาง` `#1ccad8` (`strong-cyan`), `สูง` `#71b340` (`bright-fern`).
  - Dimension card accents: Coping `#f4b266`, Adaptive `#255c99`, Transformative `#315c2b`.
  - C1–C8 comparison bars: `#255c99` (`baltic-blue`) vs `#71b340` (`bright-fern`).
  - 4-Quadrant Matrix: `พื้นที่เฝ้าระวังเร่งด่วน` `#e63946` (urgent red), `พื้นที่ต้นแบบ` `#255c99`, `พื้นที่เปราะบางแฝง` `#d7b377` (`#908b86` dot), `พื้นที่มั่นคง` `#71b340` (`#315c2b` dot/title).
- **Editable prose source**: Keep user-facing narrative text in `src/dcce-cri/app/content.md` (loaded via `runtime/content.py` with `mtime`-keyed caching; format 3+ items/levels vertically as Markdown lists, never inline middot chains).

## 2. Tab Architecture (5 Conceptual Top-Level Tabs)
1. `หน้าแรก` (`pages/landing.py`) — Two-index guide, 4-Quadrant Matrix overview, 7-hazard indicator matrix, indicator definitions table. (Never imply a single combined CRI score is computed.)
2. `ดัชนีผลกระทบ` (`pages/impact_index.py`) — Three sub-tabs:
   - `คะแนนดัชนีผลกระทบ` — Composite Impact Index only (`รวม 3 ภัยหลัก`, `อุทกภัย`, `ภัยแล้ง`, `วาตภัย`). Exact subheadline: `คำนวณเฉพาะ 3 ภัยที่มีข้อมูลครบ ได้แก่ อุทกภัย ภัยแล้ง และวาตภัย`
   - `ตัวชี้วัดระดับจังหวัด` (`pages/province.py`) — Hazard-first 2-step selector across 7 individual hazards (no `รวม 3 ภัยหลัก`); includes DDC/BMA `ความร้อน` (`ผู้ป่วย`). Shows real-world values (`use_score=False`).
   - `ตัวชี้วัดระดับตำบล` (`pages/tambon.py`) — Title `ผลกระทบต่อประชาชนระดับตำบล`; 6 individual DDPM hazards (no `รวม 3 ภัยหลัก`, no `ความร้อน`); province bbox auto-centering.
3. `ดัชนีศักยภาพความพร้อม` (`pages/capacity_index.py:render`) — Visual-only pilot Capacity-based Index profile (3 dimension cards, 4-level color legend strip, 3-column Altair bar chart across 8 pilot areas, interactive C1–C8 horizontal bar chart with optional comparison and CSV download). Zero dense numeric tables.
4. `วิเคราะห์ความเสี่ยงจากการเปลี่ยนแปลงสภาพภูมิอากาศ` (`pages/capacity_index.py:render_gap_matrix`) — Joint Impact vs. Capacity 4-Quadrant Matrix (interactive Altair scatter plot with dimension switcher and full/zoom Y-axis toggle + 4 visual quadrant summary cards with area pills + CSV download).
5. `ระเบียบวิธี` (`pages/methodology.py`) — Two sub-tabs (`ภาพรวม`, `ระเบียบวิธีคำนวณ`) documenting both indices, Min-Max formula, agencies, limitations, and missing-data rules.

## 3. Product Model (CRI Phase 2)
- **Impact-based Index (`0–1`)**: Rescaled `0–1` display on Tab 2 (`use_score=True`, top province = `1.00`). Composite uses 3 complete hazards (`flood`, `drought`, `windstorm`); `all` sums strictly those 3 hazards everywhere.
- **Capacity-based Index (`ดัชนีศักยภาพความพร้อม`, `0–3`)**: Self-assessment profile (not a single aggregate ranking) across 3 dimensions (`รับมือ`, `ปรับตัว`, `เปลี่ยนผ่าน`), 8 categories (`C1–C8`), and 34 sub-indicators (`C1.1–C8.5`); pilot stage (3 provinces consulted, 8 quantitative pilot areas in Chiang Rai & Bangkok). Always visualize via Altair charts and visual strips/pills (never dense numeric tables for general users), and compute level badges strictly from the 4-level rubric (`0.00–0.75` ต่ำมาก, `0.76–1.50` ต่ำ, `1.51–2.25` ปานกลาง, `2.26–3.00` สูง).
- **4-Quadrant Matrix** (`เมทริกซ์ 4 กลุ่มพื้นที่`): Never merged into a single numeric score. Impact (vertical, `0.50` midline) vs. Capacity (horizontal, midpoint `1.50`) yields 4 groups: `พื้นที่เฝ้าระวังเร่งด่วน`, `พื้นที่ต้นแบบ`, `พื้นที่เปราะบางแฝง`, `พื้นที่มั่นคง`.

## 4. Hazard Taxonomy & Colored Badges
Defined in `pages/landing.py:HAZARD_BADGES` and reused across map titles:

| Key | Badge | Label | Text Hex | Bg Hex | Notes |
|---|---|---|---|---|---|
| `all` | 📊 | `รวม 3 ภัยหลัก` | `#0C4A6E` | `#E0F2FE` | Tab 2 only |
| `flood` | 🌊 | `อุทกภัย` | `#0369A1` | `#E0F2FE` | Complete (in CRI) |
| `drought` | ☀️ | `ภัยแล้ง` | `#B45309` | `#FEF3C7` | Complete (in CRI) |
| `windstorm` | 🌀 | `วาตภัย` | `#0F766E` | `#CCFBF1` | Complete (use `windstorm`, not `tropical cyclone`) |
| `landslide` | ⛰️ | `ดินถล่ม` | `#78350F` | `#EFEBE9` | Human impact only |
| `wildfire` | 🔥 | `ไฟป่า` | `#B91C1C` | `#FEE2E2` | Human impact only; `2567` only in app |
| `cold_spell` | ❄️ | `ภัยหนาว` | `#4338CA` | `#E0E7FF` | Human impact only; report recording started `2567` |
| `heat` | 🌡️ | `ความร้อน` | `#BE123C` | `#FFE4E6` | Provincial only (`กรมควบคุมโรค` since 2561, `สำนักอนามัย กทม.` since 2567; counts `ผู้ป่วย`) |

## 5. Missing-Data & Map Semantics
- **Grey `[220, 220, 220]`**: `ไม่มีข้อมูล` / `ไม่มีรายงานเหตุการณ์` / `ไม่มีข้อมูลประชากร` (do not emit English `(No Data)`, `(No Record)`, `(N/A)`).
- **White**: Recorded explicit `0`.
- **Amber outline `[217, 119, 6]`** (economic proxy metrics only): Human impact > 0 while economic proxy = 0. Swatch label: `มีผลกระทบ ไม่มีมูลค่า`.
- Every data page carries a `st.caption(...)` note below the map explaining grey vs. white (and amber on economic metrics).

## 6. Product Terminology, Bans & Number Formatting
- **Use**: `ผลกระทบต่อประชาชน` (not `ผลกระทบต่อมนุษย์`), `ผลกระทบทางเศรษฐกิจ*` (with proxy footnote), `ผลิตภัณฑ์มวลรวมจังหวัด` (translate `GPP`).
- **Banned in public UI (`app/pages/*.py`, `app/runtime/data.py`, `app/data/manifest.json`)**: `เงินทดรองราชการ`, `ภาระเงินเยียวยา`, `เงินเยียวยา`, `เยียวยา=0`, `(No Data)`, `(No Record)`, `(N/A)`, `(Methodology)`, `Time period`.
- **Decimals** (`export_cri_app_assets.py:_fmt_val`):
  - Scores, rates per 100k, and `%` of GPP: **2 decimals** (`0.51`, `45.00`).
  - Counts and THB: **whole numbers** (`89,937,320`, `154`); keep **2 decimals** only on 7-year averages where `0 < |x| < 1` so non-zero averages do not round to `0`.
- **KPI cards**: Keep 2 cards on Tabs 2–3 (do not re-add `"จังหวัดที่มีผลกระทบ"` / `"จังหวัดที่พบผลกระทบ"`).

## 7. Quick Enforcement Check
```powershell
src\dcce-cri\.venv\Scripts\python.exe -c "import pathlib; bad=['เงินทดรองราชการ','ภาระเงินเยียวยา','เงินเยียวยา','เยียวยา=0','คะแนนรวมดัชนีความเสี่ยงจากภูมิอากาศ','ใช้คำนวณคะแนน']; files=list(pathlib.Path('src/dcce-cri/app/pages').glob('*.py'))+[pathlib.Path('src/dcce-cri/app/runtime/data.py'),pathlib.Path('src/dcce-cri/app/content.md')]; hits=[(str(f),b) for f in files for b in bad if b in f.read_text(encoding='utf-8')]; assert not hits, hits; print('OK')"
```
