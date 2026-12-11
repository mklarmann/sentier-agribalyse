"""The downloads of the two Build pages: each lists the files of its own run, in the layout of sentier-bafu's build page.

Each file stands three times: in the last step of the run, in the table under "Download and reproduce the
inventories", and in the box beside the text. Run with the site build's packages (markdown, sentier-diagnostics).
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGES = {"build.html": "site/licensed-run-4.0.json", "build-3.2.html": "site/licensed-run.json"}

try:
    import markdown  # noqa: F401
    import sentier_diagnostics  # noqa: F401
except ImportError:
    markdown = None


@unittest.skipIf(markdown is None, "the site build needs the markdown and sentier-diagnostics packages")
class BuildFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        out = Path(cls.temp.name) / "site"
        # In a process of its own: the script changes the shared modules it imports.
        subprocess.run([sys.executable, str(ROOT / "scripts/build_releases_site.py"), "--offline", "--out", str(out),
                        "--last-run", str(ROOT / "site/licensed-run.json"),
                        "--last-run-of", f"4.0={ROOT / 'site/licensed-run-4.0.json'}"],
                       cwd=ROOT, check=True, capture_output=True)
        cls.html = {page: (out / page).read_text(encoding="utf-8") for page in PAGES}
        cls.records = {page: json.loads((ROOT / path).read_text(encoding="utf-8")) for page, path in PAGES.items()}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_each_file_of_the_run_is_offered_in_the_step_in_the_table_and_beside_the_text(self):
        for page, html in self.html.items():
            held = {asset["sha256"]: asset["url"] for release in self.records[page]["releases"] for asset in release["assets"]}
            files = self.records[page]["summary"]["files"]
            self.assertTrue(files, page)
            self.assertEqual(html.count('id="build-files"'), 1, page)
            run, rest = html.split('id="build-files"')
            table, box = rest.split('<div class="downloads"')
            for file in files:
                link = f'<a class="download" href="{held[file["sha256"]]}"'
                for where, part in (("step", run), ("table", table), ("box", box)):
                    self.assertEqual(part.count(link), 1, f"{page}: {file['name']} in the {where}")

    def test_a_page_lists_no_file_of_the_other_release_and_no_button_of_its_own(self):
        for page, html in self.html.items():
            other = "agribalyse-3.2-foreground" if page == "build.html" else "agribalyse-4.0-foreground"
            self.assertNotIn(other, html, page)
            self.assertIsNone(re.search(r'class="button[^>]*releases/download', html), page)

    def test_the_box_names_the_release_that_holds_its_files(self):
        for page, html in self.html.items():
            box = html.split('<div class="downloads"')[1].split("</div>")[0]
            tag = re.search(r"<code>([^<]+)</code>", box).group(1)
            self.assertEqual({tag}, set(re.findall(r"releases/download/([^/]+)/", box)), page)


if __name__ == "__main__":
    unittest.main()
