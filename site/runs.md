# Build runs

AGRIBALYSE 4.0 has been imported three times on a licensed machine, each time on ecoinvent 3.11 cut-off and from an empty cache.

| Date | Input | Revision | Foods within 5% of ADEME, climate change |
|---|---|---|---:|
| 3 December 2026 | Distributable source | `90d5b39` | 2,423 of 2,452 |
| 3 December 2026 | ADEME's full export | `90d5b39` | 2,427 of 2,452 |
| 11 December 2026 | Distributable source | [`6780934`](https://github.com/mklarmann/sentier-agribalyse/commit/6780934) | 2,425 of 2,452 |

## The recorded run

The [six-stage replay](build.md#the-last-run) follows the build of 11 December. Its stage timings, command outcomes and acceptance checks come from that execution. It includes [the changes in review](https://github.com/sentier-dev/sentier-agribalyse/pull/26) and [five corrections](known-points.md#what-we-corrected-in-our-rebuild) of the import.

- [Read the climate check](build.md#run-step-5). It uses ADEME's score as the denominator.
- [Inspect the export checks and the files](build.md#run-step-6). Each file was read back from the disk and compared with the inventory it was written from.
- [Compare every food](before-after.html) with ADEME's published scores, in 19 indicators. This view uses the larger absolute score as the denominator and groups near-zero results.
- [Read the public run record as JSON](api/v1/last-run.json).

## The run on ADEME's full export

The second run of 3 December read ADEME’s full licensed export, which still holds the ecoinvent datasets. Adapter revision, background and climate target were the same as for the distributable source. Four more foods came within 5%. [Compare both inputs](build.md).

To repeat it on a licensed machine, place the full export at `source/AGB40_WO_EI.CSV` before running the import. The run report names the source it used. [Input selection](../IMPORT.md#the-agribalyse-csv).

## Automated checks

GitHub checks the checksum and the process count of the distributable export. The site keeps showing the licensed run when an automated check finishes. [View the history of automated import checks](https://github.com/mklarmann/sentier-agribalyse/actions/workflows/import-run.yml).
