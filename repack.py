"""Repack reviewed source files from a trusted checkout, excluding local build output."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("candidate", type=Path)
parser.add_argument("add", nargs="*", help="New file paths relative to extracted source")
args = parser.parse_args()
root = args.source.resolve()
bundles = {"app/src/main/assets/" + f + ".js" for f in
           ("real-assets", "three-runtime", "tour-recordings", "commentary-pack")}
with ZipFile(Path(__file__).with_name("r10-source.zip")) as old:
    names = old.namelist() + args.add
    if len(set(names)) != len(names):
        parser.error("Duplicate archive entry")
    for name in names:
        path = (root / name).resolve()
        if not path.is_relative_to(root) or path.relative_to(root).as_posix() != name or not path.is_file():
            parser.error("Missing or noncanonical file " + name)
    with ZipFile(args.candidate, "x", ZIP_DEFLATED, compresslevel=7) as new:
        for name in names:
            data = old.read(name) if name in bundles else (root / name).read_bytes()
            if name in args.add or data != old.read(name):
                print("Add" if name in args.add else "Edit", name)
            new.writestr(name, data)
with ZipFile(args.candidate) as check:
    if check.namelist() != names or check.testzip() is not None:
        raise SystemExit("Archive verification failed")
    print("Verified", len(names), "entries")
