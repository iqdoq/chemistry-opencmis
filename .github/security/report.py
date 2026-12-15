"""Validate the reactor inventory and map Grype SARIF locations to tracked POMs."""
import json
from collections import defaultdict, deque
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def inventory(bom, root=Path(".")):
    if bom["bomFormat"] != "CycloneDX":
        raise ValueError("Expected a CycloneDX inventory")
    components = {item["bom-ref"]: item for item in bom["components"]}
    project = bom["metadata"]["component"]
    edges = {item["ref"]: item["dependsOn"] for item in bom["dependencies"]}
    modules = {}
    for entry in ET.parse(root / "pom.xml").findall("./{*}modules/{*}module"):
        path = Path(entry.text) / "pom.xml"
        artifact = ET.parse(root / path).findtext("{*}artifactId")
        modules[artifact] = path.as_posix()
    if not modules or not edges.get(project["bom-ref"]):
        raise ValueError("Missing reactor dependency graph")
    owners = {}
    for ref, item in components.items():
        if item.get("group") == project["group"] and item["name"] in modules:
            owners[ref] = modules[item["name"]]
    if set(owners.values()) != set(modules.values()):
        raise ValueError("Missing reactor modules")
    if not components.keys() <= edges.keys():
        raise ValueError("Incomplete dependency graph")
    parents = defaultdict(set)
    for ref, children in edges.items():
        for child in children:
            parents[child].add(ref)
    if not any(child not in owners and child in parents for child in components):
        raise ValueError("No external dependencies found")
    return owners, parents


def nearest_pom(refs, owners, parents):
    queue = deque(sorted(refs))
    seen = set()
    while queue:
        ref = queue.popleft()
        if ref in owners:
            return owners[ref]
        if ref not in seen:
            seen.add(ref)
            queue.extend(sorted(parents.get(ref, [])))
    return "pom.xml"


def annotate(report, owners, parents):
    run, = report["runs"]
    driver = run["tool"]["driver"]
    if driver["name"] != "grype" or not isinstance(run["results"], list):
        raise ValueError("Unexpected scanner report")
    rules = {rule["id"]: rule for rule in driver.get("rules", [])}
    for result in run["results"]:
        rule = rules[result["ruleId"]]
        pom = nearest_pom(rule.get("properties", {}).get("purls", []), owners, parents)
        result["locations"] = [{"physicalLocation": {"artifactLocation": {"uri": pom}}}]
    print(f"Reported {len(run['results'])} dependency findings")


if __name__ == "__main__":
    owners, parents = inventory(json.loads(Path(sys.argv[1]).read_text()))
    print(f"Verified {len(set(owners.values()))} modules")
    if len(sys.argv) == 4:
        report = json.loads(Path(sys.argv[2]).read_text())
        annotate(report, owners, parents)
        Path(sys.argv[3]).write_text(json.dumps(report))
