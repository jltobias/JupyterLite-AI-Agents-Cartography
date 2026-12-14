import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebooks"))
import cartography


class ProofWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geojson = json.loads((ROOT / "integrations/rustgis/catchments.geojson").read_text(encoding="utf-8"))
        cls.samples = (ROOT / "notebooks/samples.csv").read_text(encoding="utf-8")
        cls.parent = cartography.build_proof(cls.geojson, cls.samples)
        comment = cartography.reader_comment(
            cls.parent, "I read the sampling hatch as a percentage.", "Separate the coverage keys.",
            feature_id=cls.geojson["features"][0]["properties"]["catchment_id"],
        )
        cls.imported = json.loads(json.dumps(comment))
        cls.decision = "Group the two coverage keys under their own heading."

    def revise(self, parent, comments, samples=None):
        return cartography.revise_proof(
            parent, self.geojson, self.samples if samples is None else samples, comments,
            legend_variant="grouped", decision=self.decision, created_utc=cartography.BASELINE_UTC,
        )

    def test_feedback_round_trip_and_deduplicated_revision(self):
        child = self.revise(self.parent, [self.imported, self.imported.copy()])
        original_id = self.parent["spec"]["prototype_id"]
        self.assertEqual(self.imported["prototype_id"], original_id)
        self.assertEqual(self.imported["svg_sha256"], hashlib.sha256(self.parent["svg"].encode()).hexdigest())
        self.assertEqual(child["review"]["comments"], [self.imported])
        self.assertEqual(child["review"]["author_decision"], self.decision)
        self.assertEqual(child["review"]["reader_retest"], "pending")
        self.assertEqual(child["review"]["parent_id"], original_id)
        self.assertEqual(child["spec"]["parent_id"], original_id)
        self.assertNotEqual(child["spec"]["prototype_id"], original_id)
        self.assertNotEqual(child["svg"], self.parent["svg"])
        self.assertEqual(child["layer"], self.parent["layer"])
        self.assertEqual(child["audit"], self.parent["audit"])

    def test_wrong_edition_wrong_svg_and_changed_inputs_rejected(self):
        alternate = cartography.build_proof(self.geojson, self.samples, threshold=3.0)
        with self.assertRaises(ValueError):
            self.revise(alternate, [self.imported])
        other_image = dict(self.imported, svg_sha256=hashlib.sha256(alternate["svg"].encode()).hexdigest())
        with self.assertRaises(ValueError):
            self.revise(self.parent, [other_image])
        with self.assertRaises(ValueError):
            self.revise(self.parent, [self.imported], samples=self.samples + "\n")

    def test_svg_accessibility_physical_width_and_catchment_identity(self):
        self.assertEqual(self.parent["svg"].encode(), (ROOT / "examples/ternwater.svg").read_bytes())
        root = ET.fromstring(self.parent["svg"])
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(root.attrib["width"], "89mm")
        self.assertEqual(root.attrib["height"], f'{self.parent["spec"]["height_mm"]}mm')
        title, desc = root.find(ns + "title"), root.find(ns + "desc")
        self.assertEqual(title.text, self.parent["spec"]["title"])
        self.assertEqual(root.attrib["aria-labelledby"].split(), [title.attrib["id"], desc.attrib["id"]])
        expected_ids = []
        for feature in self.geojson["features"]:
            props = feature["properties"]
            expected_ids.append(props["catchment_id"])
            self.assertIn(props["name"], desc.text)
        plotted_ids = [path.attrib["data-feature-id"] for path in root.iter(ns + "path")
                       if "data-feature-id" in path.attrib]
        self.assertCountEqual(plotted_ids, expected_ids)
        visible_labels = [element.text for element in root.iter(ns + "text")]
        self.assertIn("0/8 (0%)", visible_labels)
        self.assertIn("3/10 (30%)", visible_labels)

    def test_bundle_hashes_restore_and_standalone_replay(self):
        baseline_zip = (ROOT / "examples/ternwater.zip").read_bytes()
        self.assertEqual(cartography.restore_proof(baseline_zip, self.geojson, self.samples), self.parent)
        child = self.revise(self.parent, [self.imported])
        bundle = cartography.export_bundle(child, self.geojson, self.samples)
        self.assertEqual(cartography.restore_proof(bundle, self.geojson, self.samples), child)
        with tempfile.TemporaryDirectory() as directory, ZipFile(BytesIO(bundle)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["prototype_id"], child["spec"]["prototype_id"])
            self.assertEqual(set(manifest["sha256"]), set(archive.namelist()) - {"manifest.json"})
            self.assertIn("ColorBrewer-LICENSE.txt", manifest["sha256"])
            for name, digest in manifest["sha256"].items():
                self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), digest, name)
            archive.extractall(directory)
            replay = subprocess.run(
                [sys.executable, "-E", "-B", "cartography.py"], cwd=directory,
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(replay.returncode, 0, replay.stderr)
            self.assertIn(child["spec"]["prototype_id"], replay.stdout)
