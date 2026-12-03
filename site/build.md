# AGRIBALYSE 4.0: import and build

ADEME released AGRIBALYSE 4.0 on 2 December 2026. It is built on ecoinvent 3.11. The import has not run on 4.0 yet: it starts from ADEME's export of the inventory, and the public release holds none. When it runs, the climate check asks what it asks of 3.2: whether at least 99% of comparable foods fall within 5% of ADEME’s published result.

| AGRIBALYSE 4.0 input | Foods within 5% of ADEME | Outside tolerance | 99% target |
|---|---|---:|---|
| Distributable source | Not run: no export in hand | – | – |
| Full licensed source | Not run: no export in hand | – | – |

ADEME's release holds the results by food and by farm product, the metadata, the data quality matrix and the reports, among them the report of what changed since 3.2. Its results by food are already in the repository: 2,452 foods with the 16 indicators of the EF method and three parts of climate change, and no single score. They are the values the climate check compares with. [See the release](https://doi.org/10.57745/8DDAKF) · [Search its foods](browse.md).

The import and build of the previous release are on [AGRIBALYSE 3.2](build-3.2.md).

## Recorded import run
<!-- generated: last-run 4.0 -->

None yet for AGRIBALYSE 4.0. Each stage below says what it waits for.

### ADEME's export, as it is shipped

Waits for ADEME's export of AGRIBALYSE 4.0. The public release holds no inventory.

### Read the licensed inputs

Waits for stage 1, and for the background and method snapshots of ecoinvent 3.11, prepared under a local licence.

### One registry of every mapping

Waits for stage 2. The curated mappings are those of 3.2; each one that names an ecoinvent 3.9.1 dataset has to be checked against its name in ecoinvent 3.11.

### Assemble the linked inventory

Waits for the registry and for ADEME's export.

### Scored and compared with ADEME's results

ADEME's side is ready: its results for the 2,452 foods are in the repository. The scores wait for the linked inventory.

### Export, strip and refill

Waits for the linked inventory.

## Download and reproduce the inventories

Nothing of 4.0 to download yet. Once the build has run, and as far as ADEME's terms allow, the rebuild kit, the patched foreground exchanges and ADEME's and the rebuilt results side by side are offered here, as they are for [3.2](build-3.2.md#download-and-reproduce-the-inventories).

ADEME's results by food are in the repository: `source/AGRIBALYSE4.0_reference_synthese_raw.parquet`, the sheet “Synthese 4.0” of ADEME's food workbook, every cell as published. Source: ADEME, AGRIBALYSE 4.0, last updated 2 December 2026, [Licence Ouverte / Etalab Open Licence 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence).

## What you need

The [source register](sources.md) identifies the public inputs.

| What | Where it comes from |
|---|---|
| ADEME's export of AGRIBALYSE 4.0 | Not public: ADEME's release of 2 December 2026 holds no inventory. Once an export can be used, it goes into the repository without the ecoinvent datasets it carries, as 3.2's does. |
| ADEME's results of AGRIBALYSE 4.0 | In the repository: `source/agribalyse-4.0/manifest.json` names every file of the release and of the five datasets ADEME published with it, with its checksum. `python3 -I scripts/agribalyse_release.py fetch` downloads them and checks each one. |
| The list of elementary flows | `dds-fetch-harmonised-flows` downloads it once (Brightway Flows, under the ODbL). |
| ecoinvent 3.11 | Your own licence. The repository holds no ecoinvent data, and a guard refuses to commit any. |
| The EF 3.1 methods | Read by the import from their published sources. |
| The import | This repository: the code, the curated mappings and the tests. It reads AGRIBALYSE 3.2 today; reading 4.0 and linking it to ecoinvent 3.11 is still to be written. |

## Import and build it yourself

```sh
git clone https://github.com/sentier-dev/sentier-agribalyse.git
cd sentier-agribalyse
uv sync --extra test
python3 -I scripts/agribalyse_release.py fetch
```

The last command downloads ADEME's release of 4.0 and checks each file. The steps below build AGRIBALYSE 3.2 today; none of them reads 4.0 yet. [BOOTSTRAP.md](../BOOTSTRAP.md) covers the files that come from your ecoinvent licence, and [the import reference](../IMPORT.md) has every command with its options.

## The steps, from ADEME's export to a build

| Stage | What happens | What it needs |
|---|---|---|
| 1. ADEME's export | The export of 4.0 is unpacked, compared with the checksum recorded beside it, and its processes are counted. The checksum and process count are checked against the manifest. | ADEME's export of 4.0, not public |
| 2. Licensed files | The run reads the background and method snapshots of ecoinvent 3.11, prepared under the local licence, as [BOOTSTRAP.md](../BOOTSTRAP.md) describes for 3.9.1. | An ecoinvent 3.11 licence |
| 3. Registry | `dds-build-registry` and the four builders after it put every mapping, flow list and factor table under `source/` into one registry. Every later stage reads the registry. | The files of stage 2 |
| 4. Link | `dds-link-all` reads ADEME's export, applies the curated mappings and resolves supplier and elementary-flow links. It writes the linked system and a report of the run. | The registry |
| 5. Score | `dds-backtest` scores every mapped product with the 19 headline EF 3.1 methods and compares each score with ADEME's results of 4.0, which the repository holds. `dds-compare-cfs` and `dds-build-flow-decomp` write the data of the dashboard, which shows each score beside ADEME's. | The linked system |
| 6. Export | `dds-build-bw-package` writes a local Brightway package. `dds-build-skeleton` strips the licensed columns from a separate scoring package. The run refills it and compares its matrices and scores with the original. | The linked system |

Keep what the build was made from beside it: the release, the hashes of the source files, the background version, the method source, the mappings and any parameter overrides. [How builds are checked](../community/build-validation.md) says what the checks on a build cover and what they do not.

See [Mapping](mapping.md) for the rules the import applies and [Inventory quality](../community/build-validation.md) for the evidence about the resulting inventory.

## What stays on your machine

- ADEME's full export, with the ecoinvent datasets it carries, and everything derived from the ecoinvent background: the snapshots, the factor tables keyed by ecoinvent flows, the scoring caches and the Brightway package.
- Anything from a release that ADEME has not published.

The repository's `.gitignore` and its pre-commit guard keep these files out of a commit. [Data and terms](../community/data-and-attribution.md) says which terms apply to what.

## Apply a contribution

A [contribution](contributions.md) is applied in your own build, beside the unchanged one. Work in a separate checkout with its own source, cache, registry and output folders. Keep the background, the units, the allocation, the boundary, the geography and the method the same in both builds, unless the contribution is about one of them. [Application and testing](../community/application-and-testing.md) describes the comparison.
