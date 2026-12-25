"""Stage 1 export loading helpers for CRI Impact App v3 (Cloud Deploy)."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any
import streamlit as st


def _data_root() -> Path:
    # In deployment, data/ is in the same directory as app.py
    return Path(__file__).resolve().parents[1] / "data"


STAGE1_DIR = _data_root()
MANIFEST_PATH = STAGE1_DIR / "manifest.json"
SPATIAL_MANIFEST_PATH = STAGE1_DIR / "spatial" / "manifest.json"


@st.cache_data
def load_manifest() -> dict[str, Any]:
    with MANIFEST_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@st.cache_data
def load_spatial_manifest() -> dict[str, Any]:
    with SPATIAL_MANIFEST_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@st.cache_data
def load_metric(metric_key: str, period_key: str = "period_2561_2567", hazard_key: str = "all") -> dict[str, Any]:
    if metric_key.startswith("heat_"):
        hazard_key = "all"
    path = STAGE1_DIR / period_key / hazard_key / f"{metric_key}.json"
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@st.cache_data
def load_stage1_json(relative_path: str) -> dict[str, Any]:
    path = STAGE1_DIR / relative_path
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def available_period_options() -> list[dict[str, str]]:
    return list(load_manifest().get("periods", []))


def available_hazard_options() -> list[dict[str, str]]:
    return list(load_manifest().get("hazards", []))


def ranking_rows(
    dataset: dict[str, Any],
    ranking_key: str = "top_10",
    use_score: bool = False,
    limit: int | None = 10,
) -> list[dict[str, Any]]:
    rankings = dataset.get("rankings") or {}
    records = dataset.get("records") or []
    record_score_map = {
        str(r.get("province_code")).zfill(2): r.get("normalized_score") if r.get("normalized_score") is not None else r.get("normalized_value")
        for r in records if r.get("province_code")
    }

    if limit is None or limit > 10:
        source_items = sorted(
            records,
            key=lambda item: (
                item.get("rank_desc") is None,
                int(item.get("rank_desc") or 999999),
            ),
        )
        if limit is not None:
            source_items = source_items[:limit]
    else:
        source_items = rankings.get(ranking_key, [])[:limit]

    rows: list[dict[str, Any]] = []
    for item in source_items:
        code = str(item.get("province_code") or "").zfill(2)
        norm_score = record_score_map.get(code)
        if use_score and norm_score is not None:
            disp_val = f"{float(norm_score):.2f}"
        else:
            disp_val = item.get("display_value") if item.get("display_value") is not None else item.get("value", "-")
        rows.append(
            {
                "rank": item.get("rank_desc") or item.get("rank") or "-",
                "thai_name": item.get("province_name_th") or item.get("thai_name") or "-",
                "value": disp_val,
            }
        )
    return rows


def metric_summary(dataset: dict[str, Any], use_score: bool = False) -> dict[str, Any]:
    legend = dataset.get("legend") or {}
    records = dataset.get("records", [])
    if use_score and records and any(r.get("normalized_score") is not None for r in records):
        scores = [float(r["normalized_score"]) for r in records if r.get("normalized_score") is not None]
        min_score = min(scores, default=0.0)
        max_score = max(scores, default=1.0)
        return {
            "metric_label": dataset.get("metric_label", "ตัวชี้วัด"),
            "period_label": dataset.get("period_label", ""),
            "unit_label": "คะแนน 0–1",
            "source_mode": dataset.get("source_mode", ""),
            "legend_min": f"{min_score:.2f}",
            "legend_max": f"{max_score:.2f}",
            "legend_scheme": "OrRd" if dataset.get("metric_key") != "cri_score" else "GnBu",
        }
    return {
        "metric_label": dataset.get("metric_label", "ตัวชี้วัด"),
        "period_label": dataset.get("period_label", ""),
        "unit_label": dataset.get("unit_label", ""),
        "source_mode": dataset.get("source_mode", ""),
        "legend_min": legend.get("display_min", legend.get("min", "-")),
        "legend_max": legend.get("display_max", legend.get("max", "-")),
        "legend_scheme": legend.get("color_scheme", ""),
    }


@st.cache_data
def build_province_geojson_cached(metric_key: str, period_key: str, hazard_key: str = "all", use_score: bool = False) -> dict[str, Any]:
    dataset = load_metric(metric_key, period_key, hazard_key)
    spatial_manifest = load_spatial_manifest()
    province_asset = str((load_manifest().get("assets") or {}).get("province_geometry", "spatial/province_boundaries.geojson"))
    base_geojson = load_stage1_json(province_asset)
    record_map = {str(item.get("province_code") or ""): item for item in dataset.get("records", []) if item.get("province_code")}

    def get_val(rec):
        if use_score and rec.get("normalized_score") is not None:
            return float(rec["normalized_score"])
        return float(rec.get("value") or 0)

    max_val = max([get_val(r) for r in record_map.values()], default=0.0)
    color_scheme = (dataset.get("legend") or {}).get("color_scheme", "OrRd")
    if metric_key == "cri_score":
        color_scheme = "GnBu"

    new_features = []
    for feature in base_geojson.get("features", []):
        old_props = feature.get("properties", {})
        code = str(old_props.get("prov_code") or old_props.get("province_code") or "")
        has_data = code in record_map
        record = record_map.get(code, {})
        val = get_val(record) if has_data else None
        is_admin_gap = bool(record.get("administrative_gap")) if has_data else False

        new_props = old_props.copy()
        new_props["province_name_th"] = record.get("province_name_th") or old_props.get("province_name_th") or code
        new_props["province_code"] = code
        new_props["value"] = val
        new_props["has_data"] = has_data
        new_props["administrative_gap"] = is_admin_gap

        if not has_data:
            new_props["display_value"] = "ไม่มีข้อมูล"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        else:
            intensity = (val / max_val) if max_val > 0 else 0.0
            if use_score and record.get("normalized_score") is not None:
                disp = f"{float(record['normalized_score']):.2f}"
            else:
                disp = record.get("display_value") if record.get("display_value") is not None else str(record.get("value") or 0)

            if is_admin_gap:
                disp = f"{disp}<br/>มีผลกระทบต่อประชาชน แต่ไม่พบข้อมูลผลกระทบทางเศรษฐกิจ*"

            new_props["display_value"] = disp

            if color_scheme == "GnBu":
                r = int(255 * (1 - intensity))
                g = int(255 * (1 - intensity))
                b = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
            else:
                r = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
                g = int(255 * (1 - intensity))
                b = int(255 * (1 - intensity))

            new_props["fill_color"] = [r, g, b]
            new_props["line_color"] = [217, 119, 6] if is_admin_gap else [80, 80, 80]

        new_features.append({
            "type": feature.get("type", "Feature"),
            "geometry": feature.get("geometry"),
            "properties": new_props
        })

    return {
        "type": base_geojson.get("type", "FeatureCollection"),
        "features": new_features
    }


def build_province_geojson(dataset: dict[str, Any]) -> dict[str, Any]:
    # Fallback/Backward compatibility: if called with dataset directly, we can't easily cache by key,
    # but we will redirect pages to use build_province_geojson_cached instead.
    # For now, let's keep it but it won't be optimized unless called via the new cached method.
    spatial_manifest = load_spatial_manifest()
    province_asset = str((load_manifest().get("assets") or {}).get("province_geometry", "spatial/province_boundaries.geojson"))
    base_geojson = load_stage1_json(province_asset)
    record_map = {str(item.get("province_code") or ""): item for item in dataset.get("records", []) if item.get("province_code")}

    # Color Scaling
    max_val = max([float(r.get("value") or 0) for r in record_map.values()], default=0.0)
    color_scheme = (dataset.get("legend") or {}).get("color_scheme", "OrRd")

    new_features = []
    for feature in base_geojson.get("features", []):
        old_props = feature.get("properties", {})
        code = str(old_props.get("prov_code") or old_props.get("province_code") or "")
        has_data = code in record_map
        record = record_map.get(code, {})

        new_props = old_props.copy()
        new_props["province_name_th"] = record.get("province_name_th") or old_props.get("province_name_th") or code
        new_props["province_code"] = code
        new_props["has_data"] = has_data

        if not has_data:
            new_props["value"] = None
            new_props["display_value"] = "ไม่มีข้อมูล"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        else:
            value = float(record.get("value") or 0)
            intensity = (value / max_val) if max_val > 0 else 0.0
            new_props["value"] = value
            new_props["display_value"] = record.get("display_value") if record.get("display_value") is not None else str(record.get("value") or 0)

            if color_scheme == "GnBu":
                r = int(255 * (1 - intensity))
                g = int(255 * (1 - intensity))
                b = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
            else:
                r = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
                g = int(255 * (1 - intensity))
                b = int(255 * (1 - intensity))

            new_props["fill_color"] = [r, g, b]
            new_props["line_color"] = [80, 80, 80]

        new_features.append({
            "type": feature.get("type", "Feature"),
            "geometry": feature.get("geometry"),
            "properties": new_props
        })

    return {
        "type": base_geojson.get("type", "FeatureCollection"),
        "features": new_features
    }


def tambon_period_key(period_choice: str) -> str:
    valid = {"period_2561_2567", "period_2567"}
    return period_choice if period_choice in valid else "period_2561_2567"


def tambon_records(dataset: dict[str, Any], province_code: str | None = None) -> list[dict[str, Any]]:
    rows = list(dataset.get("records", []))
    if province_code:
        rows = [row for row in rows if str(row.get("province_code") or "") == str(province_code)]
    return rows


def tambon_province_options(dataset: dict[str, Any]) -> list[dict[str, str]]:
    seen: dict[str, str] = {}
    for row in tambon_records(dataset):
        province_code = str(row.get("province_code") or "")
        province_name = str(row.get("province_name_th") or province_code)
        if province_code and province_code not in seen:
            seen[province_code] = province_name
    return [{"province_code": province_code, "province_name_th": seen[province_code]} for province_code in sorted(seen, key=lambda code: seen[code])]


def tambon_rank_rows(
    dataset: dict[str, Any],
    province_code: str | None = None,
    *,
    descending: bool = True,
    limit: int | None = 10,
) -> list[dict[str, Any]]:
    rows = tambon_records(dataset, province_code=province_code)
    if descending:
        rows = sorted(
            rows,
            key=lambda item: (
                item.get("value") is None,
                -(float(item["value"])) if item.get("value") is not None else 0.0,
            ),
        )
    else:
        rows = sorted(
            rows,
            key=lambda item: (
                item.get("value") is None,
                float(item["value"]) if item.get("value") is not None else 0.0,
            ),
        )
    output: list[dict[str, Any]] = []
    sliced = rows if limit is None else rows[:limit]
    for index, item in enumerate(sliced, start=1):
        tambon_name = item.get("subdistrict_name_th")
        district_name = item.get("district_name_th")
        
        if tambon_name:
            tambon_name = str(tambon_name).strip()
        if district_name:
            district_name = str(district_name).strip()
            
        if not tambon_name or tambon_name in ["-", "·", "· -"]:
            tambon_name = ""
        if not district_name or district_name in ["-", "·"]:
            district_name = ""
            
        if tambon_name and district_name:
            thai_name = f"{tambon_name} · {district_name}"
        elif tambon_name:
            thai_name = tambon_name
        elif district_name:
            thai_name = district_name
        else:
            thai_name = f"ตำบล {item.get('subdistrict_code') or '-'}"

        output.append(
            {
                "rank": index,
                "thai_name": thai_name,
                "value": item.get("display_value") if item.get("display_value") is not None else item.get("value", "-"),
            }
        )
    return output


@st.cache_data
def tambon_geojson_for_province_cached(metric_key: str, period_key: str, province_code: str, hazard_key: str = "all") -> dict[str, Any]:
    dataset = load_metric(metric_key, period_key, hazard_key)
    spatial_manifest = load_spatial_manifest()
    tambon_files = {
        str(item.get("province_code")): item.get("file")
        for item in spatial_manifest.get("tambon_by_province", [])
        if item.get("province_code") and item.get("file")
    }
    relative_path = tambon_files[str(province_code)]
    base_geojson = load_stage1_json(relative_path)

    record_map = {
        str(item.get("subdistrict_code") or ""): item
        for item in tambon_records(dataset, province_code=province_code)
        if item.get("subdistrict_code")
    }
    
    # Linear scaling (ignore None values for missing DOPA population)
    raw_values = [float(r["value"]) for r in record_map.values() if r.get("value") is not None]
    max_val = max(raw_values, default=0.0)
    color_scheme = (dataset.get("legend") or {}).get("color_scheme", "OrRd")

    new_features = []
    for feature in base_geojson.get("features", []):
        old_props = feature.get("properties", {})
        code = str(old_props.get("subdistrict_code") or "")
        has_data = code in record_map
        record = record_map.get(code, {})
        raw_val = record.get("value") if has_data else None

        new_props = old_props.copy()
        new_props["subdistrict_name_th"] = record.get("subdistrict_name_th") or old_props.get("subdistrict_name_th") or code
        new_props["district_name_th"] = record.get("district_name_th") or old_props.get("district_name_th") or "-"
        new_props["province_name_th"] = record.get("province_name_th") or old_props.get("province_name_th") or "-"
        new_props["has_data"] = has_data

        if not has_data:
            new_props["value"] = None
            new_props["display_value"] = "ไม่มีรายงานเหตุการณ์"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        elif raw_val is None:
            new_props["value"] = None
            new_props["display_value"] = record.get("display_value") or "ไม่มีข้อมูลประชากร"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        else:
            value = float(raw_val)
            intensity = (value / max_val) if max_val > 0 else 0.0
            new_props["value"] = value
            new_props["display_value"] = record.get("display_value") if record.get("display_value") is not None else str(value)

            if color_scheme == "GnBu":
                r = int(255 * (1 - intensity))
                g = int(255 * (1 - intensity))
                b = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
            else:
                r = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
                g = int(255 * (1 - intensity))
                b = int(255 * (1 - intensity))

            new_props["fill_color"] = [r, g, b]
            new_props["line_color"] = [80, 80, 80]

        new_features.append({
            "type": feature.get("type", "Feature"),
            "geometry": feature.get("geometry"),
            "properties": new_props
        })

    return {
        "type": base_geojson.get("type", "FeatureCollection"),
        "features": new_features
    }


def tambon_geojson_for_province(dataset: dict[str, Any], province_code: str) -> dict[str, Any]:
    spatial_manifest = load_spatial_manifest()
    tambon_files = {
        str(item.get("province_code")): item.get("file")
        for item in spatial_manifest.get("tambon_by_province", [])
        if item.get("province_code") and item.get("file")
    }
    relative_path = tambon_files[str(province_code)]
    base_geojson = load_stage1_json(relative_path)

    record_map = {
        str(item.get("subdistrict_code") or ""): item
        for item in tambon_records(dataset, province_code=province_code)
        if item.get("subdistrict_code")
    }
    
    raw_values = [float(r["value"]) for r in record_map.values() if r.get("value") is not None]
    max_val = max(raw_values, default=0.0)
    color_scheme = (dataset.get("legend") or {}).get("color_scheme", "OrRd")

    new_features = []
    for feature in base_geojson.get("features", []):
        old_props = feature.get("properties", {})
        code = str(old_props.get("subdistrict_code") or "")
        has_data = code in record_map
        record = record_map.get(code, {})
        raw_val = record.get("value") if has_data else None

        new_props = old_props.copy()
        new_props["subdistrict_name_th"] = record.get("subdistrict_name_th") or old_props.get("subdistrict_name_th") or code
        new_props["district_name_th"] = record.get("district_name_th") or old_props.get("district_name_th") or "-"
        new_props["province_name_th"] = record.get("province_name_th") or old_props.get("province_name_th") or "-"
        new_props["has_data"] = has_data

        if not has_data:
            new_props["value"] = None
            new_props["display_value"] = "ไม่มีรายงานเหตุการณ์"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        elif raw_val is None:
            new_props["value"] = None
            new_props["display_value"] = record.get("display_value") or "ไม่มีข้อมูลประชากร"
            new_props["fill_color"] = [220, 220, 220]
            new_props["line_color"] = [140, 140, 140]
        else:
            value = float(raw_val)
            intensity = (value / max_val) if max_val > 0 else 0.0
            new_props["value"] = value
            new_props["display_value"] = record.get("display_value") if record.get("display_value") is not None else str(value)

            if color_scheme == "GnBu":
                r = int(255 * (1 - intensity))
                g = int(255 * (1 - intensity))
                b = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
            else:
                r = 255 if intensity < 0.5 else int(255 - (intensity - 0.5) * 2 * 55)
                g = int(255 * (1 - intensity))
                b = int(255 * (1 - intensity))

            new_props["fill_color"] = [r, g, b]
            new_props["line_color"] = [80, 80, 80]

        new_features.append({
            "type": feature.get("type", "Feature"),
            "geometry": feature.get("geometry"),
            "properties": new_props
        })

    return {
        "type": base_geojson.get("type", "FeatureCollection"),
        "features": new_features
    }

