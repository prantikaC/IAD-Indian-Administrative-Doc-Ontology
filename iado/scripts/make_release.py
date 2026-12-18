#!/usr/bin/env python
"""Build the IADO release archive from the iado/ folder.

  python iado/scripts/make_release.py [OUT_DIR]        (default OUT_DIR: release/, next to iado/)

The archive iado-<version>.zip holds the folder iado-<version>/ with every file of iado/ except backups
(*.bak_*), Python caches (__pycache__, *.pyc) and editor or system files. It adds RELEASE-MANIFEST.sha256,
which lists the SHA-256 of every other file in the archive in the format of `sha256sum`, so that after
unpacking, `sha256sum -c RELEASE-MANIFEST.sha256` (run in iado-<version>/) checks them all. Files are written
in sorted order with a fixed time stamp, so the same files give the same archive. The script also writes
iado-<version>.zip.sha256 next to the archive. It uploads nothing.
"""
import hashlib
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
IADO = os.path.dirname(HERE)
SKIP_DIRS = {"__pycache__", ".git", ".ipynb_checkpoints"}
SKIP_FILE = re.compile(r"(\.bak_|\.pyc$|~$|\.swp$|^\.DS_Store$|^Thumbs\.db$)")
STAMP = (2026, 12, 15, 0, 0, 0)


def version():
    txt = open(os.path.join(IADO, "ontology", "iado-core.ttl")).read()
    m = re.search(r'owl:versionInfo\s+"([^"]+)"', txt)
    return m.group(1) if m else "unversioned"


def files():
    out = []
    for d, dirs, names in os.walk(IADO):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for n in sorted(names):
            if not SKIP_FILE.search(n):
                out.append(os.path.relpath(os.path.join(d, n), IADO))
    return sorted(out)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(IADO), "release")
    os.makedirs(out_dir, exist_ok=True)
    v = version()
    top = f"iado-{v}"
    zpath = os.path.join(out_dir, f"{top}.zip")
    rels = [r for r in files() if r != "RELEASE-MANIFEST.sha256"]
    manifest = "".join(f"{sha256(os.path.join(IADO, r))}  {r}\n" for r in rels)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for r in rels:
            info = zipfile.ZipInfo(f"{top}/{r}", STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if r.endswith(".py") else 0o644) << 16
            z.writestr(info, open(os.path.join(IADO, r), "rb").read())
        info = zipfile.ZipInfo(f"{top}/RELEASE-MANIFEST.sha256", STAMP)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, manifest)
    digest = sha256(zpath)
    with open(zpath + ".sha256", "w") as fh:
        fh.write(f"{digest}  {os.path.basename(zpath)}\n")
    print(f"wrote {zpath} ({len(rels)} files + RELEASE-MANIFEST.sha256), sha256 {digest}")


if __name__ == "__main__":
    main()
