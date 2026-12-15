import hashlib
from pathlib import PurePosixPath
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    names = archive.namelist()
    if len(set(names)) != len(names):
        raise SystemExit("Duplicate ZIP entries")
    if not {"SHA256SUMS", "coordinates.txt", "bom.json"}.issubset(names):
        raise SystemExit("Missing mandatory entries")
    names.remove("SHA256SUMS")
    manifest = []
    for name in sorted(names):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or str(path) != name or "\\" in name:
            raise SystemExit("Unsafe ZIP path")
        digest = hashlib.sha256(archive.read(name)).hexdigest()
        manifest.append(f"{digest}  {name}\n")
    if archive.read("SHA256SUMS") != "".join(manifest).encode():
        raise SystemExit("Invalid manifest")
