"""Write into a run's record which of its files a GitHub release holds, so that the page can offer them.

    python scripts/record_release_files.py --record site/licensed-run-4.0.json --repository owner/name \\
        --tag TAG [--tag TAG ...] --only 'agribalyse-4.0-*' --only 'food-comparison-4.0.csv'

A licensed run happens on a local machine, so scripts/last_run.py finds no release beside it. This reads the named
releases from GitHub, newest first, with the checksum GitHub gives each file. The page offers a file of the run only
where one of them holds the very same bytes. `--only` leaves out the files of another AGRIBALYSE release. Needs the
sentier-diagnostics package, as last_run.py does.
"""

import argparse
import fnmatch
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import github_api  # noqa: E402
import last_run  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--repository", required=True, help="owner/name")
    parser.add_argument("--tag", action="append", required=True)
    parser.add_argument("--only", action="append", default=[], metavar="PATTERN")
    args = parser.parse_args(argv)
    record = json.loads(args.record.read_text(encoding="utf-8"))
    releases = [r for r in last_run.releases_of(github_api.GitHub(args.repository, os.environ.get("GITHUB_TOKEN")), "") if r["tag"] in args.tag]
    missing = set(args.tag) - {r["tag"] for r in releases}
    if missing:
        raise SystemExit("no release with the tag " + ", ".join(sorted(missing)))
    for release in releases:
        release["assets"] = [a for a in release["assets"] if not args.only or any(fnmatch.fnmatch(a["name"], p) for p in args.only)]
    record["releases"] = sorted(releases, key=lambda r: r["published"], reverse=True)
    errors = last_run.shape_errors(record)
    if errors:
        raise SystemExit("not written: " + errors[0])
    args.record.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    held = {a["sha256"] for r in releases for a in r["assets"]}
    for file in record["summary"]["files"]:
        print(("offered      " if file["sha256"] in held else "not offered  ") + file["name"])


if __name__ == "__main__":
    main()
