import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from evidence import assess, verify
from release_notes import classify, previous


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.package = "pkg:maven/example/api@2.0.0"
        self.inventory = json.dumps({
            "specVersion": "1.6", "serialNumber": "urn:uuid:test",
            "metadata": {"component": {
                "version": "1.2.4", "name": "chemistry-opencmis", "group": "com.iqdoq",
                "description": "A fork of Apache Chemistry OpenCMIS",
            }},
            "components": [{"name": "api", "type": "library", "group": "example",
                            "version": "2.0.0", "purl": self.package, "bom-ref": self.package}],
        }).encode()
        self.scan = {"descriptor": {"name": "grype", "version": "test",
                                   "db": {"status": {"valid": True, "built": "test"}}}, "matches": []}

    def test_triage_and_blockers(self):
        self.scan["matches"].append({
            "artifact": {"purl": self.package}, "vulnerability": {"id": "test", "severity": "Medium"},
            "relatedVulnerabilities": [{"id": "CVE-2025-1234"}],
        })
        result = assess(self.inventory, self.scan, {}, "v1.2.4")
        self.assertEqual(result["vulnerabilities"][0]["analysis"]["state"], "in_triage")
        with self.assertRaises(ValueError):
            assess(self.inventory, self.scan, {self.package: {"CVE-2025-1234": "2.0.0"}}, "v1.2.4")
        for severity in ("High", "Critical"):
            self.scan["matches"][0]["vulnerability"]["severity"] = severity
            with self.assertRaises(ValueError):
                assess(self.inventory, self.scan, {}, "v1.2.4")

    def test_resolutions_and_clean_inventory(self):
        self.assertEqual(assess(self.inventory, self.scan, {}, "v1.2.4")["vulnerabilities"], [])
        result = assess(self.inventory, self.scan, {self.package: {"test": "1.9.9"}}, "v1.2.4")
        self.assertEqual(result["vulnerabilities"][0]["analysis"]["state"], "resolved")
        with self.assertRaises(ValueError):
            assess(self.inventory, self.scan, {self.package: {"test": "2.1.0"}}, "v1.2.4")
        with self.assertRaises(ValueError):
            assess(self.inventory, self.scan, {}, "v1.2.5")

    def test_binding(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            stem = folder / "opencmis-1.2.4"
            with zipfile.ZipFile(str(stem) + ".zip", "w") as archive:
                archive.writestr("bom.json", self.inventory)
            sbom = Path(str(stem) + ".sbom.cdx.json")
            sbom.write_bytes(self.inventory)
            vex = Path(str(stem) + ".vex.cdx.json")
            document = assess(self.inventory, self.scan, {}, "v1.2.4")
            vex.write_text(json.dumps(document))
            verify(folder, "v1.2.4")
            sbom.write_bytes(self.inventory + b" ")
            with self.assertRaises(ValueError):
                verify(folder, "v1.2.4")
            sbom.write_bytes(self.inventory)
            document["metadata"]["properties"][0]["value"] = "wrong"
            vex.write_text(json.dumps(document))
            with self.assertRaises(ValueError):
                verify(folder, "v1.2.4")

    def test_categories(self):
        for kind in ("fix", "feat", "security", "deps", "refactor", "test", "docs", "ci", "build", "chore"):
            self.assertEqual(classify(kind + "(api): change")[0], kind)
        kind, text = classify("feat(api)!: change\n\nBREAKING CHANGE: migrate first")
        self.assertEqual(kind, "breaking")
        self.assertIn("migrate first", text)
        for message in ("feat!: missing instructions", "unknown change"):
            with self.assertRaises(ValueError):
                classify(message)

    def test_tag_selection(self):
        tags = ["1.2.2", "v1.2.3-rc1", "v1.2.10", "v1.2.11"]
        self.assertEqual(previous(tags, "v1.2.4"), "1.2.2")
        self.assertEqual(previous(tags, "v1.2.11"), "v1.2.10")
        self.assertIsNone(previous([], "v1.0.0"))
