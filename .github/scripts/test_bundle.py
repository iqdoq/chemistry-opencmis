"""Exercise the release scripts against an actual staged Maven repository."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


scripts = Path(__file__).resolve().parent
tag = sys.argv[1]
bundle = Path(f"out/opencmis-{tag[1:]}.zip")


def check(script, argument, expected):
    result = subprocess.run([sys.executable, scripts / script, argument], capture_output=True)
    if result.returncode != expected:
        raise SystemExit(f"Unexpected result for {argument}: {result.stderr!r}")


check("bundle.py", "v0.0.0", 1)
check("verify_bundle.py", bundle, 0)
with zipfile.ZipFile(bundle) as archive:
    index = archive.read("coordinates.txt").decode().splitlines()
    if not index or len(index) != len(set(index)):
        raise SystemExit("Invalid coordinate list")
    for coordinate in index:
        group, artifact, extension, *classifier, version = coordinate.split(":")
        stem = "-".join([artifact, version, *classifier])
        path = f"{group.replace('.', '/')}/{artifact}/{version}/{stem}.{extension}"
        if path not in archive.namelist():
            raise SystemExit(f"Missing coordinate {coordinate}")

with tempfile.TemporaryDirectory() as temp:
    bad = Path(temp) / "invalid.zip"
    for manifest in (None, "invalid"):
        with zipfile.ZipFile(bad, "w") as archive:
            archive.writestr("coordinates.txt", "changed")
            archive.writestr("bom.json", "{}")
            if manifest is not None:
                archive.writestr("SHA256SUMS", manifest)
        check("verify_bundle.py", bad, 1)
