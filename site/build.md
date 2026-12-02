# Import and build

ADEME released **AGRIBALYSE 4.0** on 2 December 2026. It is built on ecoinvent 3.11. The
import and build of the previous release are on [AGRIBALYSE 3.2](build-3.2.md).

## What ADEME published

The public release holds ADEME's results and the reports that explain them. It does not
hold the inventory. [See the release](https://doi.org/10.57745/8DDAKF).

| What | In the release |
|---|---|
| Results by food | 2,452 foods, per kilogram at the consumer: the 16 indicators of the EF method and three parts of climate change. ADEME gives no single score for 4.0. |
| Results by farm product | One workbook for conventional and one for organic products |
| Metadata | Crop production, livestock, allocations and proxies, data quality |
| Reports | What changed since 3.2, the methods for farming and for food, a note on soy |
| The inventory | Not included |

Source: ADEME, AGRIBALYSE 4.0, last updated 2 December 2026,
[Licence Ouverte / Etalab Open Licence 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence).

## In this repository

- `source/agribalyse-4.0/manifest.json` names every file of the release, and of the five
  datasets ADEME published with it, with its checksum.
  `python3 -I scripts/agribalyse_release.py fetch` downloads them and checks each one.
- `source/AGRIBALYSE4.0_reference_synthese_raw.parquet` holds ADEME's results by food, as
  published.

## The build of 4.0

The six stages of the [build of 3.2](build-3.2.md) start from ADEME's export of the
inventory. The public release of 4.0 has no such export, so no stage has run for 4.0. Once
it does, the same stages run on ecoinvent 3.11, and this page shows that run.
