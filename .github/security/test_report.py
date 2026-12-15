import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from report import inventory, nearest_pom, annotate


class SecurityScanTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "pom.xml").write_text("<project><modules><module>app</module></modules></project>")
        (self.root / "app").mkdir()
        (self.root / "app/pom.xml").write_text("<project><artifactId>app</artifactId></project>")
        self.bom = {
            "bomFormat": "CycloneDX",
            "metadata": {"component": {"bom-ref": "root", "group": "example"}},
            "components": [
                {"bom-ref": "app", "name": "app", "group": "example"},
                {"bom-ref": "direct", "group": "other"},
                {"bom-ref": "transitive", "group": "other"},
            ],
            "dependencies": [
                {"ref": "root", "dependsOn": ["app"]},
                {"ref": "app", "dependsOn": ["direct"]},
                {"ref": "direct", "dependsOn": ["transitive"]},
                {"ref": "transitive", "dependsOn": []},
            ],
        }

    def test_direct_and_transitive_locations(self):
        graph = inventory(self.bom, self.root)
        for ref in ("direct", "transitive"):
            self.assertEqual(nearest_pom([ref], *graph), "app/pom.xml")
        self.assertEqual(nearest_pom(["unknown"], *graph), "pom.xml")

    def test_missing_module(self):
        self.bom["components"].pop(0)
        with self.assertRaises(ValueError):
            inventory(self.bom, self.root)

    def test_incomplete_graph(self):
        self.bom["dependencies"].pop()
        with self.assertRaises(ValueError):
            inventory(self.bom, self.root)

    def test_clean_report_without_rules(self):
        annotate({"runs": [{"tool": {"driver": {"name": "grype"}}, "results": []}]}, {}, {})

    def test_scan_exit_codes_and_report(self):
        scripts = self.root / ".github/security"
        scripts.mkdir(parents=True)
        for name in ("scan.sh", "report.py"):
            shutil.copy(Path(__file__).with_name(name), scripts)
        target = self.root / "target"
        target.mkdir()
        (target / "security-bom.json").write_text(json.dumps(self.bom))
        scanner = self.root / "grype"
        scanner.write_text("""#!/usr/bin/env bash
[[ "$*" == "sbom:target/security-bom.json --fail-on high --output sarif" ]] || exit 99
cat fixture.json
exit "$STATUS"
""")
        scanner.chmod(0o755)
        for status in (0, 2, 1):
            with self.subTest(status=status):
                report = target / "security.sarif"
                report.unlink(missing_ok=True)
                rule = {"id": "test", "properties": {"purls": ["transitive"]}}
                driver = {"name": "grype", "rules": [rule]}
                results = [{"ruleId": "test", "level": "error" if status == 2 else "warning"}]
                payload = {"runs": [{"tool": {"driver": driver}, "results": results}]}
                (self.root / "fixture.json").write_text(json.dumps(payload))
                env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"], STATUS=str(status))
                result = subprocess.run(["bash", scripts / "scan.sh"], cwd=self.root, env=env)
                self.assertEqual(result.returncode, status)
                self.assertEqual(report.exists(), status != 1)
                if report.exists():
                    item = json.loads(report.read_text())["runs"][0]["results"][0]
                    self.assertEqual(item["locations"][0]["physicalLocation"]["artifactLocation"]["uri"], "app/pom.xml")
