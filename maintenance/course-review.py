"""Export a standalone, read-only review of the course data shipped in the APK."""
import argparse
from pathlib import Path
from zipfile import ZipFile

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()
out = args.output
out.mkdir(parents=True, exist_ok=True)
prefix = "app/src/main/assets/"
files = ["course.js", "course-packs.js", "course-world.js", "course-world-data.js",
         "aerial.js", "course-data-license.txt"]
with ZipFile(here.parent / "r10-source.zip") as source:
    files += [n[len(prefix):] for n in source.namelist()
              if n.startswith(prefix+"aerial/") and n.endswith(".webp")]
    for name in files:
        dest = out / name
        if not dest.resolve().is_relative_to(out.resolve()):
            raise ValueError(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(source.read(prefix + name))
(out / "index.html").write_bytes((here / "course-review.html").read_bytes())
