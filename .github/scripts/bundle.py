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
        if path.suffix in {".md5", ".sha1", ".sha256", ".sha512"}:
            continue
        if not path.name.startswith(base.name):
            raise SystemExit(f"Unexpected staged file {path}")
        suffix = path.name[len(base.name):]
        classifier, separator, extension = suffix.partition(".")
        if not separator or not extension or (classifier and not classifier.startswith("-")):
            raise SystemExit(f"Invalid staged filename {path}")
        files[path.relative_to("stage").as_posix()] = path
        parts = ["com.iqdoq", artifact, extension, classifier.removeprefix("-"), version]
        coordinates.append(":".join(filter(None, parts)))

if len(set(coordinates)) != len(coordinates):
    raise SystemExit("Duplicate Maven coordinates")
parent = "org/apache/apache/29/apache-29.pom"
files[parent] = Path.home() / ".m2/repository" / parent
# Verify the external parent against Maven Central independently of the local cache.
expected = "3e49037174820bbd0df63420a977255886398954c2a06291fa61f727ac35b377"
if hashlib.sha256(files[parent].read_bytes()).hexdigest() != expected:
    raise SystemExit("Apache parent checksum mismatch")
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
