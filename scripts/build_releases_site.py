"""Build the site for two releases: AGRIBALYSE 4.0 beside 3.2.

Takes the options of build_site.py. That script and scripts/sitebuild are shared with sentier-bafu and know the
comparison and the files of one run, the last. This one adds both for a run that a page names:

* the comparison page of AGRIBALYSE 4.0. Its settings are in site/comparison-4.0.json: the named run, the page, and
  what site/config.json says of the 3.2 page in "comparison_page";
* the block <!-- generated: build-files NAME -->, the files of the run NAME, in the layout sentier-bafu has for the
  files of its last build: in the run's last step, under the page's heading for them, and beside the text.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402
from sitebuild import beforeafter, lastrun  # noqa: E402

SHARED_PAGE = "before-after.html"  # the one page for which the shared build draws the case selector and the food table
CRUMB = re.compile(r'<p class="comparison-crumb">.*?</p>')
first_comparison = build_site.Site.comparison_pages
shared_page = beforeafter.page
NAMED_FILES = re.compile(r"<!--\s*(?:generated:\s*)?build-files\s+([A-Za-z0-9][A-Za-z0-9._-]*)\s*-->")
shared_document, shared_render, shared_box = build_site.Site.document, build_site.Site.render, lastrun.rail_box


def releases(current, pages):
    """The releases, each with its comparison; the one shown is not a link."""
    said = " · ".join(f"<strong>{name}</strong>" if name == current else f'<a href="{page}">{name}</a>' for name, page in pages)
    return f'<p class="comparison-crumb">{said}</p>'


def comparison_pages(self):
    settings = json.loads((self.root / "site/comparison-4.0.json").read_text(encoding="utf-8"))
    record = self.named_runs.get(settings["run"]) or {}
    if not record.get("diagnostics"):
        return first_comparison(self)
    page, build = settings["page"], settings["build_page"]
    pages = [("AGRIBALYSE 4.0", page), ("AGRIBALYSE 3.2", SHARED_PAGE)]

    def with_releases(*args, **kwargs):
        html = shared_page(*args, **kwargs)
        return CRUMB.sub(lambda found: found.group(0) + releases("AGRIBALYSE 3.2", pages), html, count=1)

    beforeafter.page = with_releases
    try:
        found = first_comparison(self)
    finally:
        beforeafter.page = shared_page
    kept, walk = self.config["comparison_page"], self.walk_page
    self.config["comparison_page"], self.walk_page = settings["comparison_page"], build
    try:
        html = shared_page(self, None, SHARED_PAGE, (build, "Import and build"), current=walk, diagnostics=record["diagnostics"])
    finally:
        self.config["comparison_page"], self.walk_page = kept, walk
    # The page's own address, in its head only; the menu still leads to the first comparison.
    head, body = html.split("</head>", 1)
    html = head.replace("/" + SHARED_PAGE, "/" + page) + "</head>" + body
    html = CRUMB.sub(lambda got: got.group(0) + releases("AGRIBALYSE 4.0", pages), html, count=1)
    self.page(page, html)
    found[lastrun.named_ids(settings["run"])] = {"compared": page}
    return found


def document(self, doc):
    """A page that asks for the files of a named run gets them from that run's record, in place of the last run's."""
    named = NAMED_FILES.search((self.root / doc["source"]).read_text(encoding="utf-8"))
    if not named or named.group(1) not in self.named_runs:
        return shared_document(self, doc)
    kept, self.last_run = self.last_run, self.named_runs[named.group(1)]
    try:
        return shared_document(self, doc)
    finally:
        self.last_run = kept


def render(self, text, *args, **kwargs):
    return shared_render(self, NAMED_FILES.sub(
        lambda found: "<!-- generated: build-files -->" if found.group(1) in self.named_runs else found.group(0), text), *args, **kwargs)


def rail_box(site, up=""):
    """The box beside the text names the release that holds the files it lists, which need not be the newest."""
    record = site.last_run
    held = {asset["url"] for asset in lastrun.offered(record).values()} if record["state"] == "read" else set()
    releases = [r for r in record.get("releases") or () if any(asset.get("url") in held for asset in r["assets"])]
    site.last_run = record | {"releases": releases or record.get("releases")}
    try:
        return shared_box(site, up)
    finally:
        site.last_run = record


def download(site, url, name, size, label, up=""):
    """A file of a release, with the sign for a download. ADEME's open licence asks for its credit and not for
    consent first, so the link is the file itself and no question stands before it. A long file name may break, or
    it would be wider than a phone."""
    breaks = ' style="white-space: normal; overflow-wrap: anywhere"' if label.startswith("<code>") else ""
    return f'<a class="download" href="{lastrun.esc(url)}"{breaks}>{label}</a>'


build_site.Site.comparison_pages = comparison_pages
build_site.Site.document, build_site.Site.render = document, render
lastrun.rail_box, lastrun.download = rail_box, download

if __name__ == "__main__":
    # build_site.py reads the options itself, and only when it is started; it then builds with the class above.
    source = (Path(__file__).resolve().parent / "build_site.py").read_text(encoding="utf-8")
    start = source.index('if __name__ == "__main__":')
    exec(compile("\n" * source[:start].count("\n") + source[start:], str(ROOT / "scripts/build_site.py"), "exec"),
         {**vars(build_site), "__name__": "__main__"})
