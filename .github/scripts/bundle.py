"""Package the staged reactor, excluding repository metadata and remote dependencies."""
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile


def value(root, name):
    return root.findtext("{*}" + name)


version = value(ET.parse("pom.xml").getroot().find("{*}properties"), "global.version")
if sys.argv[1] != "v" + version:
    raise SystemExit("Tag does not match the Maven version")

files = {}
coordinates = []
for module in [Path(".")] + [Path(m.text) for m in ET.parse("pom.xml").findall(".//{*}modules/{*}module")]:
    model = ET.parse(module / "pom.xml").getroot()
    artifact = value(model, "artifactId")
    packaging = value(model, "packaging") or "jar"
    directory = Path("stage/com/iqdoq") / artifact / version
    base = directory / f"{artifact}-{version}"
    pom = Path(f"{base}.pom")
    staged = ET.parse(pom).getroot()
    if [value(staged, key) for key in ("groupId", "artifactId", "version")] != ["com.iqdoq", artifact, version]:
        raise SystemExit(f"Unexpected coordinates for {artifact}")
    extension = {"bundle": "jar", "maven-archetype": "jar"}.get(packaging, packaging)
    required = [pom, Path(f"{base}.{extension}")]
    if any((module / "src/main/java").rglob("*.java")):
        required.extend(Path(f"{base}-{kind}.jar") for kind in ("sources", "javadoc"))
    for path in required:
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"Missing artifact {path}")
    for path in directory.iterdir():
        if path.suffix in {".jar", ".war", ".pom", ".zip", ".gz", ".xml", ".json"}:
            files[path.relative_to("stage").as_posix()] = path
            classifier = path.name[len(base.name):].split(".")[0].lstrip("-")
            coordinates.append(":".join(filter(None, ["com.iqdoq", artifact, path.suffix[1:], classifier, version])))

parent = "org/apache/apache/29/apache-29.pom"
files[parent] = Path.home() / ".m2/repository" / parent
coordinates.append("org.apache:apache:pom:29")
inventory = Path("target/bom.json")
if not json.loads(inventory.read_text())["components"]:
    raise SystemExit("Empty CycloneDX inventory")
files["bom.json"] = inventory
output = Path("out")
output.mkdir(exist_ok=True)
index = output / "coordinates.txt"
index.write_text("\n".join(sorted(coordinates)) + "\n")
files[index.name] = index
bundle = output / f"opencmis-{version}.zip"
manifest = []
with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
    for name, path in sorted(files.items()):
        data = path.read_bytes()
        manifest.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
        archive.writestr(name, data)
    archive.writestr("SHA256SUMS", "".join(manifest))
digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
bundle.with_suffix(".zip.sha256").write_text(f"{digest}  {bundle.name}\n")
