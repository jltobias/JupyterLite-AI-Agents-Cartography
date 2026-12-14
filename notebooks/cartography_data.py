"""Aggregate the fictional Ternwater nitrate observations using only Python's standard library."""

import csv
from collections import Counter
from copy import deepcopy
from datetime import date
from io import StringIO
from math import isfinite
from typing import NamedTuple


START_DATE = date(2026, 3, 1)
END_DATE = date(2026, 5, 31)
MIN_VALID = 5
NUMERIC_CLASSES = ("0 to <25%", "25 to <50%", "50 to <75%", "75 to 100%")
SPARSE_CLASS = "1–4 valid samples"
EMPTY_CLASS = "No valid samples"


class _Sample(NamedTuple):
    sample_id: str
    catchment_id: str
    sample_date: str
    nitrate_mg_n_l: str
    qc_status: str


def _read_samples(csv_text):
    reader = csv.DictReader(StringIO(csv_text.lstrip("\ufeff")), strict=True)
    fields = reader.fieldnames or []
    missing = set(_Sample._fields).difference(fields)
    if missing:
        raise ValueError("Missing sample columns: " + ", ".join(sorted(missing)))
    if len(set(fields)) != len(fields):
        raise ValueError("Duplicate sample column name")

    records = []
    originals = {}
    conflicts = set()
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Wrong number of columns at CSV line {reader.line_num}")
        sample = _Sample(*(row[name].strip() for name in _Sample._fields))
        records.append((reader.line_num, sample))
        if originals.setdefault(sample.sample_id, sample) != sample:
            conflicts.add(sample.sample_id)
    return records, conflicts


def _measurement(sample, catchments):
    if sample.catchment_id not in catchments:
        return None, "unknown_catchment"
    try:
        collected = date.fromisoformat(sample.sample_date)
    except ValueError:
        return None, "invalid_date"
    if collected.isoformat() != sample.sample_date:
        return None, "invalid_date"
    if not START_DATE <= collected <= END_DATE:
        return None, "outside_period"
    if sample.qc_status.casefold() != "pass":
        return None, "qc_rejected"
    try:
        value = float(sample.nitrate_mg_n_l)
    except ValueError:
        return None, "invalid_concentration"
    if not isfinite(value) or value < 0:
        return None, "invalid_concentration"
    return value, None


def _classify(n_valid, n_high):
    if n_valid == 0:
        return None, EMPTY_CLASS
    if n_valid < MIN_VALID:
        return None, SPARSE_CLASS
    # Use counts to select intervals before any rounding for a figure.
    index = min(4 * n_high // n_valid, 3)
    return 100 * n_high / n_valid, NUMERIC_CLASSES[index]


def analyze_samples(geojson: dict, csv_text: str, threshold=2.0) -> tuple[dict, dict]:
    """Join on the supplied catchment_id and return a fresh layer and a JSON-ready audit.

    The first identical row per sample ID is assessed. All rows sharing an ID
    with conflicting sample fields are excluded, regardless of order. The audit
    gives one primary reason per excluded row. Unknown catchments are excluded.
    A catchment with zero accepted rows remains in the layer.
    """
    if isinstance(threshold, bool):
        raise ValueError("The nitrate threshold must be a finite, nonnegative number")
    threshold = float(threshold)
    if not isfinite(threshold) or threshold < 0:
        raise ValueError("The nitrate threshold must be a finite, nonnegative number")

    if geojson.get("type") != "FeatureCollection":
        raise ValueError("Expected a catchment FeatureCollection")
    layer = deepcopy(geojson)
    catchments = {}
    for feature in layer["features"]:
        props = feature["properties"]
        key = props.get("catchment_id")
        if not isinstance(key, str) or not key.strip() or key in catchments:
            raise ValueError(f"Missing or duplicate catchment_id: {key!r}")
        catchments[key] = props
        props.update(n_valid=0, n_high=0)

    records, conflicts = _read_samples(csv_text)
    seen = set()
    exclusions = []
    exclusion_counts = Counter()
    for line, sample in records:
        if not sample.sample_id:
            reason = "missing_sample_id"
        elif sample.sample_id in conflicts:
            reason = "conflicting_sample_id"
        elif sample.sample_id in seen:
            reason = "duplicate_sample_id"
        else:
            seen.add(sample.sample_id)
            value, reason = _measurement(sample, catchments)
            if reason is None:
                props = catchments[sample.catchment_id]
                props["n_valid"] += 1
                if value >= threshold:
                    props["n_high"] += 1
                continue
        exclusion_counts[reason] += 1
        exclusions.append(dict(line=line, sample_id=sample.sample_id,
                               catchment_id=sample.catchment_id, reason=reason))

    for props in catchments.values():
        props["share_pct"], props["map_class"] = _classify(props["n_valid"], props["n_high"])

    threshold_text = str(threshold).removesuffix(".0")
    layer.setdefault("fixture", {})["measure"] = (
        "n_valid counts valid samples in the period. n_high counts those at or above "
        f"{threshold_text} mg N/L. share_pct is 100 times n_high divided by n_valid "
        "for catchments with at least five valid samples. All other share_pct values are null."
    )
    audit = {
        "threshold_mg_n_l": threshold,
        "input_rows": len(records),
        "accepted_rows": len(records) - len(exclusions),
        "excluded_rows": len(exclusions),
        "exclusion_counts": dict(exclusion_counts),
        "exclusions": exclusions,
    }
    return layer, audit
