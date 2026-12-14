"""Build, review and export a Ternwater manuscript proof in CPython or Pyodide."""

import hashlib
import json
import platform
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from cartography_data import END_DATE, MIN_VALID, START_DATE, analyze_samples
from cartography_render import HEIGHT_MM, PERCENT_CLASSES, SERIF, WIDTH_MM, render_svg


BASELINE_UTC = "2026-12-14T12:00:00Z"  # Fixed edition timestamp for the shared teaching proof.
MODULES = ("cartography.py", "cartography_data.py", "cartography_render.py")
HERE = Path(__file__).resolve().parent


def _json(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _inputs(geojson, csv_text):
    return {"catchments.geojson": _json(geojson), "samples.csv": csv_text.replace("\r\n", "\n").encode("utf-8")}


def _tools():
    return {name: (HERE / name).read_bytes().replace(b"\r\n", b"\n") for name in MODULES}


def _hashes(files):
    return {name: _digest(data) for name, data in files.items()}


def build_proof(geojson, csv_text, *, threshold=2.0, legend_variant="combined",
                created_utc=BASELINE_UTC, parent_id=None, review=None):
    """Recompute from raw measurements. A fixed edition, inputs and code yield the same proof."""
    if legend_variant not in {"combined", "grouped"}:
        raise ValueError("Choose 'combined' or 'grouped' for the legend")
    if not created_utc.endswith("Z"):
        raise ValueError("The edition timestamp must be UTC and end in Z")
    datetime.fromisoformat(created_utc[:-1] + "+00:00")
    layer, audit = analyze_samples(geojson, csv_text, threshold)
    spec = {
        "schema_version": 1, "title": "Share of samples reaching the nitrate threshold by catchment",
        "author": "JupyterLite AI Agents for Cartography", "area": "Fictional Ternwater Basin",
        "created_utc": created_utc, "parent_id": parent_id, "width_mm": WIDTH_MM, "height_mm": HEIGHT_MM,
        "extent_lon_lat": geojson["bbox"], "coordinates": "OGC:CRS84",
        "projection": "Local equidistant cylindrical approximation on WGS 84 at the map center.",
        "scale_bar_km": 5, "orientation": "north up", "locator": "North Atlantic graticule",
        "class_colors": dict(PERCENT_CLASSES), "sparse_symbol": "diagonal hatching",
        "missing_symbol": "dotted fill", "heading_font": SERIF,
        "body_font": "Arial, Helvetica, sans-serif", "palette": "ColorBrewer Purples, four classes",
        "period_inclusive": [START_DATE.isoformat(), END_DATE.isoformat()],
        "threshold_mg_n_l": audit["threshold_mg_n_l"], "comparison": ">=",
        "min_valid": MIN_VALID, "breaks_pct": [0, 25, 50, 75, 100],
        "interval_rule": "Lower bound included in every class; final upper bound included.",
        "missingness": "1–4 valid samples and no valid samples have separate symbols.",
        "legend_variant": legend_variant, "input_sha256": _hashes(_inputs(geojson, csv_text)),
        "code_sha256": _hashes(_tools()), "review_sha256": _digest(_json(review)) if review else None,
    }
    spec["prototype_id"] = "TW-" + _digest(_json(spec))[:16]
    return {"spec": spec, "layer": layer, "audit": audit, "svg": render_svg(layer, spec),
            "review": review}


def reader_comment(proof, observation, suggestion="", *, feature_id=None):
    """Create a portable record of a reader's own words, attached to the viewed SVG."""
    if not isinstance(observation, str) or not observation.strip():
        raise ValueError("Enter the reader's observation")
    if feature_id and feature_id not in {f["properties"]["catchment_id"] for f in proof["layer"]["features"]}:
        raise ValueError("Unknown catchment in reader comment")
    return {"prototype_id": proof["spec"]["prototype_id"], "svg_sha256": _digest(proof["svg"].encode()),
            "observation": observation.strip(), "suggestion": suggestion.strip(), "feature_id": feature_id}


def revise_proof(parent, geojson, csv_text, comments, *, legend_variant, decision, created_utc=None):
    """Apply one legend decision. Retain each distinct reader observation and its original proof."""
    if _hashes(_inputs(geojson, csv_text)) != parent["spec"]["input_sha256"]:
        raise ValueError("Revision inputs differ from the reviewed proof")
    if legend_variant == parent["spec"]["legend_variant"]:
        raise ValueError("Choose a different legend for the comparison proof")
    observations = {}
    for comment in comments:
        checked = reader_comment(parent, comment["observation"], comment["suggestion"],
                                 feature_id=comment["feature_id"])
        if comment != checked:
            raise ValueError("Feedback does not match the reviewed proof or figure")
        observations[_digest(_json(checked))] = checked
    if not observations or not decision.strip():
        raise ValueError("A reader observation and the author's decision are required")
    review = {"parent_id": parent["spec"]["prototype_id"], "comments": list(observations.values()),
              "author_decision": decision.strip(), "reader_retest": "pending"}
    return build_proof(geojson, csv_text, threshold=parent["spec"]["threshold_mg_n_l"],
                       legend_variant=legend_variant, created_utc=created_utc or utc_now(),
                       parent_id=review["parent_id"], review=review)


def export_bundle(proof, geojson, csv_text, *, exported_utc=None):
    """Return a ZIP containing the detached figure, plotted data, review and replay materials."""
    spec = proof["spec"]
    files = _inputs(geojson, csv_text)
    code = _tools()
    if _hashes(files) != spec["input_sha256"] or _hashes(code) != spec["code_sha256"]:
        raise ValueError("Export inputs or code differ from the edition used for this proof")
    files.update(code)
    files.update({
        "map.svg": proof["svg"].encode(), "MapSpec.json": _json(spec),
        "mapped-catchments.geojson": _json(proof["layer"]), "audit.json": _json(proof["audit"]),
        "review.json": _json(proof["review"]),
        "ColorBrewer-LICENSE.txt": (HERE / "ColorBrewer-LICENSE.txt").read_bytes(),
    })
    files["manifest.json"] = _json({
        "prototype_id": spec["prototype_id"], "exported_utc": exported_utc or utc_now(),
        "python_version": platform.python_version(), "sha256": _hashes(files),
        "replay": "Extract the ZIP and run python cartography.py from its directory.",
    })
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def restore_proof(zip_bytes, geojson, csv_text):
    """Resume reviewing a saved edition with the installed, matching pilot code."""
    with ZipFile(BytesIO(zip_bytes)) as archive:
        spec = json.loads(archive.read("MapSpec.json"))
        review = json.loads(archive.read("review.json"))
        proof = build_proof(geojson, csv_text, threshold=spec["threshold_mg_n_l"],
                            legend_variant=spec["legend_variant"], created_utc=spec["created_utc"],
                            parent_id=spec["parent_id"], review=review)
        if proof["spec"] != spec or proof["svg"].encode() != archive.read("map.svg"):
            raise ValueError("Saved edition differs from the current inputs, renderer or proof")
        return proof


if __name__ == "__main__":
    def read_json(name):
        return json.loads((HERE / name).read_text(encoding="utf-8"))

    saved = read_json("MapSpec.json")
    rebuilt = build_proof(read_json("catchments.geojson"), (HERE / "samples.csv").read_text(encoding="utf-8"),
                          threshold=saved["threshold_mg_n_l"], legend_variant=saved["legend_variant"],
                          created_utc=saved["created_utc"], parent_id=saved["parent_id"], review=read_json("review.json"))
    if (rebuilt["spec"] != saved or rebuilt["svg"].encode() != (HERE / "map.svg").read_bytes()
            or rebuilt["layer"] != read_json("mapped-catchments.geojson") or rebuilt["audit"] != read_json("audit.json")):
        raise SystemExit("Replay differs from the saved proof")
    print("Reproduced", saved["prototype_id"])
