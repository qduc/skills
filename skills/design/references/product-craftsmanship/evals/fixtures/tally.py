"""Count the lines in each text file."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--json", action="store_true", help="Output a JSON object of path to count")
parser.add_argument("files", nargs="+")
args = parser.parse_args()
counts = {}
for path in args.files:
    try:
        counts[path] = len(Path(path).read_text(encoding="utf-8").splitlines())
    except (OSError, UnicodeError):
        print("Skipped a file")
if args.json:
    print(json.dumps(counts))
else:
    for name, count in counts.items():
        print(name, count)
