"""Build the site with a comparison page for AGRIBALYSE 4.0 beside the one for 3.2.

Takes the options of build_site.py. That script and scripts/sitebuild are shared with sentier-bafu and write one
comparison, for the last run; this one adds the comparison of a run that a page names. Its settings are in
site/comparison-4.0.json: the named run, the page, and what site/config.json says of the 3.2 page in "comparison_page".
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


build_site.Site.comparison_pages = comparison_pages

if __name__ == "__main__":
    # build_site.py reads the options itself, and only when it is started; it then builds with the class above.
    source = (Path(__file__).resolve().parent / "build_site.py").read_text(encoding="utf-8")
    start = source.index('if __name__ == "__main__":')
    exec(compile("\n" * source[:start].count("\n") + source[start:], str(ROOT / "scripts/build_site.py"), "exec"),
         {**vars(build_site), "__name__": "__main__"})
