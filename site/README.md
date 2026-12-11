# Public site

The site is built from the records, not written by hand: one page per finding and per contribution, a page per AGRIBALYSE release, the overview, what changed, and the pages of prose named in `site/config.json`.

```sh
uv run --frozen scripts/inventory_quality.py --check
uv run --no-project --python 3.12 --with markdown==3.7 --with 'sentier-diagnostics @ git+https://github.com/sentier-dev/sentier-diagnostics@4fa50c94cd364abf40503cbc43b6656609d2375a' python scripts/build_site.py --last-run site/licensed-run.json --offline --out _site
uv run --no-project --python 3.12 python scripts/check_site.py _site
python3 -m http.server 8765 --bind 127.0.0.1 --directory _site
```

`_site/` is ignored. ADEME's export, the ecoinvent background, scoring caches and Brightway packages are never build inputs, and `check_site.py` refuses data file types. The site links to the local rebuild instructions. AGRIBALYSE is built on a licensed background.

## Compare locally scored products

The public Comparison page shows every food of AGRIBALYSE 4.0 across 19 impact indicators: ADEME's published score, the first import and the current one. In the catalogue, **ADEME impact results** shows the reference values from ADEME’s food workbook. Refresh both with `uv run --with pandas --with pyarrow python -I scripts/build_catalogue.py`.

The comparison is made from two licensed builds:

```sh
uv run --no-project --python 3.12 --with markdown==3.7 --with pandas --with pyarrow --with 'sentier-diagnostics @ git+https://github.com/sentier-dev/sentier-diagnostics@4fa50c94cd364abf40503cbc43b6656609d2375a' \
  python scripts/compare_builds.py --first "$FIRST" --current "$CURRENT" --out chain.json \
  --public-foods site/assets/food-scores-4.0.json --results-csv food-comparison-4.0.csv
```

Each checkout must keep its run report and its scored Parquet. The script checks the fingerprint of the export and the product identifiers. Place the public chain in the run record and update the two checksums of the comparison in `site/config.json`.

## Offer files of a build

`scripts/foreground/strip_foreground.py` writes the foreground of a build without any column that holds ecoinvent amounts. The files for Brightway, openLCA, ILCD and SimaPro are written from that table and read back.

The downloads have the layout of sentier-bafu's build page: the files stand in the run's last step, in the block `<!-- generated: build-files -->`, and beside the text. A file is offered only where a GitHub release holds the same bytes that the run's record lists (`summary.files`). After a new release, `scripts/record_release_files.py` writes its files into the record.

## Shared with sentier-bafu

The scripts that check the records and build the site (`scripts/build_site.py`, `check_site.py`, `community.py`, `triage.py`, `intake.py`, `sync.py`, `github_api.py`, `last_run.py` and the folders `scripts/sitebuild` and `scripts/runrecord`), the stylesheet, the two scripts of the pages, the font, the logo and the schemas of the records are the same files as in [sentier-bafu](https://github.com/sentier-dev/sentier-bafu). They are written and tested there. Its site guide, `site/README.md` at the commit that `site/shared.json` names, is the reference for them: the generated blocks a page of prose can ask for, the words for a status, the keys of `site/config.json`, and the data files of the site.

`site/shared.json` names every shared file with its checksum, and the commit of sentier-bafu it was taken from.

```sh
python3 scripts/shared_files.py check
python3 scripts/shared_files.py take ../sentier-bafu --commit <commit>
```

`check` fails when a shared file differs from the one named, or when a shared folder holds a file that is not named. Do not edit a shared file here: change it in sentier-bafu, then `take` it again. The Checks workflow runs `check` on every pull request.

Until the work lands in `sentier-dev/sentier-bafu`, `site/shared.json` names the repository and the branch the commit is in.

## This repository's own

| File | What it is |
|---|---|
| `site/config.json` | the dataset and the provider, the releases, the index colour, the navigation, the pages, the old addresses that lead on |
| `site/findings.md`, `feedback.md`, `contributions.md`, `build.md`, `take-part.md`, `data.md` | the pages of prose |
| `.github/ISSUE_TEMPLATE/agribalyse-data-finding.yml` | the form for a finding; its headings are read by `scripts/intake.py` |
| `scripts/shared_files.py`, `scripts/build_checks.py` | the check of the shared files; the checks on a build audit |
| `community/tests/test_workspace.py` | the tests of this repository's records, forms and site |

What differs from sentier-bafu, and why:

- **No patched release and no release build.** `site/config.json` lists no page for one, so the build reads no release build and no page links to one. The Build page replays the reviewed local import from `site/licensed-run.json`. That public record contains stage timings, terminal output and food comparison diagnostics.
- **Releases.** A release is one entry under `releases`, with the background it is built on. Register a release only after ADEME has published it; a test holds the list to the published releases.
- **Processes have a name and a process identifier of letters and digits, and no number.** The shared record format lists datasets by number, so `dataset_code_pattern` is left out. A finding lists no datasets and says in `scope` what it is about, for a single process with its process identifier.
- **Numbers.** `older_numbering_until` is 0: the number of a finding is the number of its issue.
- **The index colour.** `index` is aubergine, `#5d4a66`, with its dark, soft and tint shades. Every Sentier dataset site has the same frame (the logo, the paper, the type) and its own index colour; BAFU has slate blue, `#3e5c76`. The build refuses a colour that cannot be read.

The design follows [Départ de Sentier's website](https://www.d-d-s.ch/): the green logo from [Depart-de-Sentier/dds-logo](https://github.com/Depart-de-Sentier/dds-logo) by Sylvain Prevost (CC BY 4.0), and Nunito from [Google Fonts](https://github.com/google/fonts/tree/main/ofl/nunito) under `site/assets/OFL.txt`.

## Deployment

[The Site workflow](../.github/workflows/pages.yml) deploys to GitHub Pages after a push to `main`, once a day, and when an issue is opened, closed or reopened. It needs **Settings → Pages → Source: GitHub Actions**. Pull requests are built and checked by [the Checks workflow](../.github/workflows/checks.yml), without the network and without deploying. A copy that another repository builds, such as a fork, says on every page that it is not the published site.

Not here yet: the two workflows of sentier-bafu that write to issues. Intake proposes a record as a pull request when an issue is filed with the finding form, and Sync keeps the labels of finding issues in line with the records. Their scripts, `scripts/intake.py` and `scripts/sync.py`, are among the shared files and are tested here on the finding form; the workflows that run them are added when the first findings arrive and a maintainer has agreed to the permissions they need. Until then a maintainer writes a finding's record by hand, from the [template](../community/templates/finding.json).

Pages reads the reviewed run record in `site/licensed-run.json` and the matching food table in `site/assets/food-scores-4.0.json`.
