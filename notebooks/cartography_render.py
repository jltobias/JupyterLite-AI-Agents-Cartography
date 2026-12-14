"""Journal-width SVG for the fictional Ternwater nitrate pilot (standard library)."""

from hashlib import sha256
import json
from math import cos, radians, sin, sqrt
import xml.etree.ElementTree as ET

from cartography_data import EMPTY_CLASS, NUMERIC_CLASSES, SPARSE_CLASS


# Four-class Purples, © 2002 Cynthia Brewer, Mark Harrower and Penn State.
# Official scheme and redistribution notice: https://colorbrewer2.org/export/LICENSE.txt
PERCENT_CLASSES = dict(zip(NUMERIC_CLASSES, ("#f2f0f7", "#cbc9e2", "#9e9ac8", "#6a51a3"),
                           strict=True))
WIDTH_MM, HEIGHT_MM = 89, 173
INK = "#302e40"
MUTED = "#575865"
RULE = "#bab7bf"
SERIF = "Georgia, 'Times New Roman', serif"


def _element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def _text(parent, x, y, content, size=11, **attrs):
    node = _element(parent, "text", x=x, y=y, font_size=size, **attrs)
    node.text = str(content)
    return node


def _rect(parent, x, y, width, height, fill, **attrs):
    return _element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill, **attrs)


def _line(parent, x1, y1, x2, y2, color=RULE, weight=0.7):
    _element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=weight)


def _symbols(svg, prefix):
    defs = _element(svg, "defs")
    hatch = _element(defs, "pattern", id=f"{prefix}-sparse", width=6, height=6,
                     patternUnits="userSpaceOnUse")
    _rect(hatch, 0, 0, 6, 6, "#fbf8f0")
    _element(hatch, "path", d="M-1,1 L1,-1 M0,6 L6,0 M5,7 L7,5",
             stroke="#948c7d", stroke_width=0.75)
    dots = _element(defs, "pattern", id=f"{prefix}-missing", width=5.5, height=5.5,
                    patternUnits="userSpaceOnUse")
    _rect(dots, 0, 0, 5.5, 5.5, "#d4d8d6")
    _element(dots, "circle", cx=2.75, cy=2.75, r=0.65, fill="#747e7a")
    return {**PERCENT_CLASSES, SPARSE_CLASS: f"url(#{prefix}-sparse)",
            EMPTY_CLASS: f"url(#{prefix}-missing)"}


def _local_frame(features):
    """WGS 84 local equidistant cylindrical approximation, distances in km."""
    points = [p for feature in features for p in feature["geometry"]["coordinates"][0]]
    longs, lats = zip(*points)
    lon = (min(longs) + max(longs)) / 2
    lat = (min(lats) + max(lats)) / 2
    a_km, eccentricity_sq = 6378.137, 0.0066943799901413165
    denom = 1 - eccentricity_sq * sin(radians(lat)) ** 2
    km_lon = radians(1) * a_km * cos(radians(lat)) / sqrt(denom)
    km_lat = radians(1) * a_km * (1 - eccentricity_sq) / denom ** 1.5
    units_per_km = min(250 / ((max(longs) - min(longs)) * km_lon),
                       228 / ((max(lats) - min(lats)) * km_lat))

    def project(point):
        return (178 + (point[0] - lon) * km_lon * units_per_km,
                207 - (point[1] - lat) * km_lat * units_per_km)

    return project, units_per_km, lon, lat


def _label_anchor(ring):
    # The four pilot polygons have interior area centroids.
    edges = list(zip(ring, ring[1:]))
    crosses = [x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in edges]
    divisor = 3 * sum(crosses)
    return tuple(sum((p[i] + q[i]) * cross for (p, q), cross in zip(edges, crosses))
                 / divisor for i in (0, 1))


def _map_body(svg, features, colors, project, units_per_km):
    _rect(svg, 16, 82, 324, 264, "#f8f8f5", stroke=RULE, stroke_width=0.7)
    shapes = _element(svg, "g", stroke="#5f5e6d", stroke_width=1, stroke_linejoin="round")
    labels = _element(svg, "g", text_anchor="middle", font_family=SERIF, font_weight="bold")
    for feature in features:
        props = feature["properties"]
        rings = [[project(p) for p in ring] for ring in feature["geometry"]["coordinates"]]
        path = " ".join("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in ring) + " Z"
                        for ring in rings)
        category = props["map_class"]
        polygon = _element(shapes, "path", d=path, fill=colors[category], fill_rule="evenodd",
                           data_feature_id=props["catchment_id"])
        _element(polygon, "title").text = f'{props["name"]} — {category}'
        x, y = _label_anchor(rings[0])
        dark_fill = category == NUMERIC_CLASSES[-1]
        label = _element(labels, "g", fill="#ffffff" if dark_fill else INK,
                         stroke="#52417b" if dark_fill else "#faf9f6", stroke_width=2.7,
                         stroke_linejoin="round", paint_order="stroke")
        share = props["share_pct"]
        name_y = y + 4 if share is None else y - 2
        _text(label, f"{x:.2f}", f"{name_y:.2f}", props["name"], 12)
        if share is not None:
            percent = f"{share:.1f}".removesuffix(".0")
            _text(label, f"{x:.2f}", f"{y + 11:.2f}", f'{props["n_high"]}/{props["n_valid"]} ({percent}%)',
                  10.5, font_family="Arial, Helvetica, sans-serif", font_weight="normal")
    _text(svg, 321, 101, "N", 10.5, font_weight="bold", text_anchor="middle")
    _element(svg, "path", d="M321 106 L315.8 123 L321 119 L326.2 123 Z", fill=INK)
    _element(svg, "path", d="M321 106 L321 119 L326.2 123 Z", fill="#8e8d99")
    bar_length = 5 * units_per_km
    _rect(svg, 27, 334, f"{bar_length:.3f}", 3.1, INK)
    _text(svg, 27, 330, "0", 9)
    _text(svg, f"{27 + bar_length:.3f}", 330, "5 km", 9, text_anchor="middle")


def _legend(svg, variant, colors, threshold):
    _text(svg, 16, 370, "Share of valid samples", 16, font_family=SERIF, font_weight="bold")
    _text(svg, 16, 387, f"Nitrate ≥ {threshold} mg N/L · at least 5 valid samples", 11)

    def swatch(x, y, category, width):
        _rect(svg, x, y, width, 12, colors[category], stroke="#777481", stroke_width=0.65)

    if variant == "grouped":
        for i, category in enumerate(NUMERIC_CLASSES):
            x = 16 + i * 81
            swatch(x, 398, category, 81)
            _text(svg, x + 40.5, 425, category, 10.5, text_anchor="middle")
        _text(svg, 16, 449, "Sampling coverage", 12, font_weight="bold")
        for x, category in ((16, SPARSE_CLASS), (181, EMPTY_CLASS)):
            swatch(x, 457, category, 25)
            _text(svg, x + 32, 467, category, 11)
    else:
        entries = (*NUMERIC_CLASSES, SPARSE_CLASS, EMPTY_CLASS)
        for i, category in enumerate(entries):
            x, y = 16 + (i % 2) * 165, 399 + (i // 2) * 28
            swatch(x, y, category, 25)
            _text(svg, x + 32, y + 10, category, 11)


def _locator(svg, lon, lat):
    _text(svg, 16, 499, "North Atlantic locator", 12, font_weight="bold")
    x, y, width, height = 16, 506, 142, 70
    _rect(svg, x, y, width, height, "#edf4f3", stroke="#8b9f9d", stroke_width=0.7)
    for fraction in (0.25, 0.5, 0.75):
        _line(svg, x + width * fraction, y, x + width * fraction, y + height, "#b4c7c3")
    for fraction in (1 / 3, 2 / 3):
        _line(svg, x, y + height * fraction, x + width, y + height * fraction, "#b4c7c3")
    # The inset spans 80° W to Greenwich and the equator to 60° N.
    px, py = x + (lon + 80) / 80 * width, y + (60 - lat) / 60 * height
    _element(svg, "circle", cx=f"{px:.2f}", cy=f"{py:.2f}", r=4, fill="#bc572d",
             stroke="white", stroke_width=1.3)
    _text(svg, px + 7, py - 5, "Basin", 10, font_weight="bold")
    _text(svg, x + 4, y + 11, "60° N", 9, fill=MUTED)
    _text(svg, x + 4, y + height - 4, "Equator", 9, fill=MUTED)
    _text(svg, x, 589, "80° W", 9.5, fill=MUTED)
    _text(svg, x + width, 589, "0°", 9.5, fill=MUTED, text_anchor="end")


def _finding(svg, features):
    eligible = [f["properties"] for f in features if f["properties"]["share_pct"] is not None]
    _text(svg, 177, 499, "Catchment observation", 12, font_weight="bold")
    if eligible:
        finding = max(eligible, key=lambda p: p["share_pct"])
        _text(svg, 177, 525, finding["name"], 18, font_family=SERIF)
        _text(svg, 177, 546, f'{finding["n_high"]} of {finding["n_valid"]} valid samples', 11.5)
        _text(svg, 177, 561, "reached the threshold", 11.5)
        _text(svg, 177, 576, f'({finding["share_pct"]:.1f}% of samples).', 11.5)
    else:
        _text(svg, 177, 526, "No catchment had five", 11.5)
        _text(svg, 177, 541, "valid samples in this period.", 11.5)


def render_svg(geojson: dict, spec: dict) -> str:
    """Render the aggregated Ternwater fixture. A saved spec replays byte-for-byte."""
    variant, threshold = spec["legend_variant"], spec["threshold_mg_n_l"]
    threshold_text = str(float(threshold)).removesuffix(".0")
    if variant not in ("combined", "grouped"):
        raise ValueError("legend_variant must be 'combined' or 'grouped'")
    features = geojson["features"]
    if not features or any(f["geometry"]["type"] != "Polygon" for f in features):
        raise ValueError("The pilot requires catchment polygons.")
    project, units_per_km, lon, lat = _local_frame(features)
    title = "Share of samples reaching the nitrate threshold by catchment"
    prefix = "tern-" + sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:16]
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": f"{WIDTH_MM}mm",
                            "height": f"{HEIGHT_MM}mm", "viewBox": "0 0 356 692", "role": "img",
                            "aria-labelledby": f"{prefix}-title {prefix}-desc",
                            "font-family": "Arial, Helvetica, sans-serif", "fill": INK})
    _element(svg, "title", id=f"{prefix}-title").text = title
    alt = []
    for feature in features:
        props = feature["properties"]
        share = props["share_pct"]
        value = props["map_class"] if share is None else f"{share:g}%"
        alt.append(f'{props["name"]}: {value}')
    _element(svg, "desc", id=f"{prefix}-desc").text = (
        f"Fictional Ternwater Basin. Spring 2026. Nitrate threshold {threshold_text} mg N/L. "
        + ". ".join(alt) + ". Percentages require at least five valid samples.")
    fixture = geojson["fixture"]
    _element(svg, "metadata").text = json.dumps({
        "prototype_id": spec["prototype_id"], "created_utc": spec["created_utc"],
        "legend_variant": variant, "threshold_mg_n_l": threshold,
        "start_date_inclusive": fixture["start_date_inclusive"],
        "end_date_inclusive": fixture["end_date_inclusive"],
        "sources": ["catchments.geojson", "samples.csv"], "credit": fixture["credit"],
        "projection": f"WGS 84 local equidistant cylindrical approximation at {lat:.3f}° N",
        "classification": "Fixed 25-point intervals; lower bounds and 100% included; minimum n = 5.",
        "palette": "This product includes color specifications and designs developed by Cynthia Brewer (http://colorbrewer.org/).",
        "palette_notice": "https://colorbrewer2.org/export/LICENSE.txt",
    }, ensure_ascii=False, sort_keys=True)
    colors = _symbols(svg, prefix)
    _rect(svg, 0, 0, 356, 692, "#fffefa")
    _text(svg, 16, 19, "TERNWATER BASIN", 10.4, font_weight="bold", letter_spacing=1.1)
    _text(svg, 340, 19, "FICTIONAL  ·  SPRING 2026", 10, fill=MUTED, text_anchor="end")
    for y, line in ((45, "Share of samples reaching the"), (68, "nitrate threshold by catchment")):
        _text(svg, 16, y, line, 19.8, font_family=SERIF, font_weight="bold")
    _map_body(svg, features, colors, project, units_per_km)
    _legend(svg, variant, colors, threshold_text)
    _line(svg, 16, 482, 340, 482)
    _locator(svg, lon, lat)
    _finding(svg, features)
    _line(svg, 16, 600, 340, 600)
    _text(svg, 16, 615, "Sources: synthetic catchments.geojson and samples.csv", 10)
    _text(svg, 16, 628, f'Period: {fixture["start_date_inclusive"]} through {fixture["end_date_inclusive"]}', 10)
    _text(svg, 16, 641, "Data and map: JupyterLite AI Agents for Cartography", 10)
    _text(svg, 16, 654, f"WGS 84 · local cylindrical at {lat:.2f}° N · ColorBrewer Purples", 10)
    _text(svg, 16, 667, f'Figure timestamp: {spec["created_utc"]}', 10, fill=MUTED)
    _text(svg, 16, 680, f'Prototype: {spec["prototype_id"]}', 10, fill=MUTED)
    return ET.tostring(svg, encoding="unicode")
