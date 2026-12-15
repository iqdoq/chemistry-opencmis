"""Publish the packaged CycloneDX inventory and a digest-bound VEX assessment."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import uuid
import zipfile

from release_notes import version


def assess(inventory, scan, resolutions, tag):
    bom = json.loads(inventory)
    product = bom["metadata"]["component"]
    if (bom["specVersion"] != "1.6" or product["version"] != tag.removeprefix("v")
            or product["group"] != "com.iqdoq" or product["name"] != "chemistry-opencmis"
            or "fork of Apache Chemistry OpenCMIS" not in product["description"]):
        raise ValueError("Unexpected product or inventory version")
    scanner = scan["descriptor"]
    if scanner["name"] != "grype" or not scanner["db"]["status"]["valid"]:
        raise ValueError("Invalid scanner database")
    packages = {c["purl"].split("?")[0]: c for c in bom["components"] if "purl" in c}
    affected = {}
    statements = []
    active = set()
    for match in scan["matches"]:
        advisory = match["vulnerability"]
        if advisory["severity"].lower() in {"critical", "high"}:
            raise ValueError("Blocking release finding")
        key = match["artifact"]["purl"].split("?")[0]
        component = packages[key]
        active.add((key, advisory["id"]))
        active.update((key, item["id"]) for item in match.get("relatedVulnerabilities", []))
        affected[key] = component
        statements.append({
            "id": advisory["id"],
            "analysis": {"state": "in_triage", "detail": "Scanner match. Exploitability has not been determined."},
            "affects": [{"ref": component["bom-ref"]}],
        })
    for key, records in resolutions.items():
        component = packages[key]
        affected[key] = component
        for cve, fixed in records.items():
            if (key, cve) in active or version(component["version"]) < version(fixed):
                raise ValueError(f"Resolution contradicts scan or fixed version: {cve}")
            statements.append({
                "id": cve,
                "source": {"name": "NVD", "url": "https://nvd.nist.gov/vuln/detail/" + cve},
                "analysis": {
                    "state": "resolved", "response": ["update"],
                    "detail": f"Updated to {component['version']}. Advisory fix version: {fixed}.",
                },
                "affects": [{"ref": component["bom-ref"]}],
            })
    return {
        "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
        "serialNumber": "urn:uuid:" + str(uuid.uuid4()),
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "component": product,
            "properties": [
                {"name": "opencmis:sbom:sha256", "value": sha256(inventory).hexdigest()},
                {"name": "opencmis:sbom:serialNumber", "value": bom["serialNumber"]},
                {"name": "opencmis:grype:version", "value": scanner["version"]},
                {"name": "opencmis:grype:database", "value": scanner["db"]["status"]["built"]},
            ],
        },
        "components": [{field: c[field] for field in ("type", "bom-ref", "group", "name", "version", "purl")}
                       for c in affected.values()],
        "vulnerabilities": statements,
    }


def verify(folder, tag):
    stem = folder / ("opencmis-" + tag.removeprefix("v"))
    inventory = Path(str(stem) + ".sbom.cdx.json").read_bytes()
    with zipfile.ZipFile(str(stem) + ".zip") as archive:
        if archive.read("bom.json") != inventory:
            raise ValueError("Inventory differs from ZIP")
    vex = json.loads(Path(str(stem) + ".vex.cdx.json").read_bytes())
    properties = {p["name"]: p["value"] for p in vex["metadata"]["properties"]}
    bom = json.loads(inventory)
    if (properties["opencmis:sbom:sha256"] != sha256(inventory).hexdigest()
            or properties["opencmis:sbom:serialNumber"] != bom["serialNumber"]
            or vex["metadata"]["component"] != bom["metadata"]["component"]
            or bom["metadata"]["component"]["version"] != tag.removeprefix("v")):
        raise ValueError("Mismatched VEX assessment")


if __name__ == "__main__":
    tag = sys.argv[1]
    version(tag)
    if len(sys.argv) == 3 and sys.argv[2] == "--verify":
        verify(Path.cwd(), tag)
        sys.exit(0)
    stem = "out/opencmis-" + tag.removeprefix("v")
    with zipfile.ZipFile(stem + ".zip") as archive:
        inventory = archive.read("bom.json")
    sbom = Path(stem + ".sbom.cdx.json")
    sbom.write_bytes(inventory)
    scan = subprocess.check_output(["grype", "sbom:" + str(sbom), "--fail-on", "high", "-o", "json"])
    assessments = Path("releases") / (tag + ".resolved.json")
    resolutions = json.loads(assessments.read_text()) if assessments.exists() else {}
    vex = assess(inventory, json.loads(scan), resolutions, tag)
    Path(stem + ".vex.cdx.json").write_text(json.dumps(vex, indent=2) + "\n")
    verify(Path("out"), tag)
