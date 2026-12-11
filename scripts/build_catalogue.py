"""Refresh the public browse index using ADEME's open food workbook and foreground metadata.

    uv run --with pandas --with pyarrow python -I scripts/build_catalogue.py

The foods and their results are read from the committed copy of the sheet "Synthese 4.0"
(scripts/agribalyse_release.py synthese) and written to site/assets/ademe-reference-4.0.json.
The names of the flows and parameters are read from ADEME's export as the repository ships it,
without the ecoinvent datasets it carried: names, compartments and units only, never an amount
or a parameter value. They go to site/assets/agribalyse-catalogue-4.0.json.
"""

import csv
import hashlib
import json
import lzma
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = re.compile(
    r"^(Resources|Emissions to air|Emissions to water|Emissions to soil|Input parameters|Calculated parameters)\n"
    r"((?:[^\n]+\n)+)", re.MULTILINE
)


# Stable indicator IDs shared with the comparison, in the order of the sheet's columns.
IMPACTS = ("climate", "ozone", "radiation", "photo_ox", "pm", "ht_nc", "ht_c", "acid", "e_fw", "e_m",
           "e_t", "ecotox", "land", "water", "energy", "mater", "cc_bio", "cc_fos", "cc_luc")


# ADEME's export as the repository ships it, and the manifest that records its checksum.
EXPORT = "source/AGB40_ecoinvent_free.CSV.xz"
MANIFEST = "source/agribalyse-4.0-stripped-ecoinvent-processes.json"


def foreground_labels():
    flows = set()
    parameters = set()
    with lzma.open(ROOT / EXPORT, "rb") as stream:
        raw = stream.read()
    recorded = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))["stripped_csv"]["sha256"]
    if hashlib.sha256(raw).hexdigest() != recorded:
        raise ValueError("Foreground export differs from the file its manifest records")
    processes = raw.decode("latin-1").replace("\r\n", "\n").split("\nProcess\n")
    for process in processes[1:]:
        # The stripped release still has empty process shells from other libraries.
        # Read only the release's own namespace, and never publish exchange or parameter values.
        if not re.search(r"^Process identifier\nAGRIBALU[0-9]+$", process, re.MULTILINE):
            continue
        inventory = process.partition("\nEnd\n")[0]
        for section in SECTIONS.finditer(inventory):
            kind = section[1]
            for row in csv.reader(section[2].rstrip("\n").split("\n"), delimiter=";"):
                if len(row) < 3 or not row[0].strip():
                    raise ValueError(f"Unexpected foreground metadata format in {kind}")
                if kind.endswith("parameters"):
                    parameters.add((row[0].strip(), kind.split()[0]))
                else:
                    flows.add((row[0].strip(), kind, row[1].strip(), row[2].strip()))
    if not flows or not parameters:
        raise ValueError("Missing foreground metadata")
    return sorted(flows), sorted(parameters)


# The sheet "Synthese 4.0": three rows of headings, then one row per food. Its columns 11-29 are
# the indicators of IMPACTS in the same order; the names below are the sheet's own, checked
# before anything is read, so a reordered sheet stops the build instead of mixing indicators.
# The sheet puts a no-break space before each colon, as French typography does.
SYNTHESE = ROOT / "source/AGRIBALYSE4.0_reference_synthese_raw.parquet"
INDICATORS = (
    "Changement climatique", "Appauvrissement de la couche d'ozone", "Rayonnements ionisants",
    "Formation photochimique d'ozone", "Particules fines",
    "Effets toxicologiques sur la santé humaine*\u00a0: substances non-cancérogènes",
    "Effets toxicologiques sur la santé humaine*\u00a0: substances cancérogènes",
    "Acidification terrestre et eaux douces", "Eutrophisation eaux douces", "Eutrophisation marine",
    "Eutrophisation terrestre", "Écotoxicité pour écosystèmes aquatiques d'eau douce",
    "Utilisation du sol", "Épuisement des ressources eau", "Épuisement des ressources énergétiques",
    "Épuisement des ressources minéraux", "Changement climatique - Biogenic",
    "Changement climatique - Fossil", "Changement climatique - Land use and Land use change",
)
FOOD_COLUMNS = ("Code\nAGB", "Code\nCIQUAL", "Groupe d'aliment", "Sous-groupe d'aliment",
                   "Nom du Produit en Français", "LCI Name")


def published_foods():
    import pandas as pd  # refreshing only

    sheet = pd.read_parquet(SYNTHESE)
    names, headings = sheet.iloc[1].tolist(), sheet.iloc[2].tolist()
    if tuple(names[11:30]) != INDICATORS or tuple(headings[:6]) != FOOD_COLUMNS:
        raise ValueError("The sheet Synthese 4.0 is not laid out as this script reads it")
    units = [str(h).split("/kg de produit")[0].strip() for h in headings[11:30]]
    run = json.loads((ROOT / "site/licensed-run.json").read_text())["diagnostics"]
    methods = {field["id"]: field for field in run["indicators"]}
    indicators = [{"id": key, "name": methods[key]["name"], "unit": unit}
                  for key, unit in zip(IMPACTS, units, strict=True)]
    rows, scores = [], {}
    for record in sheet.iloc[3:].itertuples(index=False):
        cells = ["" if c is None else str(c).strip() for c in record]
        agb, ciqual, group, _, french, english = cells[:6]
        if not agb or agb in scores:
            raise ValueError(f"Missing or repeated AGRIBALYSE code {agb!r}")
        values = [float(c) if c else None for c in cells[11:30]]
        if any(v is not None and not math.isfinite(v) for v in values):
            raise ValueError(f"Invalid public score for {agb}")
        rows.append([french, english, agb, ciqual, group])
        scores[agb] = values
    return {
        "edition": "4.0", "updated": "2026-12-02", "source": "https://doi.org/10.57745/8DDAKF",
        "indicators": indicators, "scores": scores,
        "foods": sorted(rows, key=lambda row: (row[1].casefold(), row[2])),
    }


def write(name, data):
    path = ROOT / f"site/assets/{name}.json"
    with path.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    reference = published_foods()
    flow_rows, parameter_rows = foreground_labels()
    write("ademe-reference-4.0", reference)
    # the foods are in the reference file; this one adds the names
    write("agribalyse-catalogue-4.0", {"flows": flow_rows, "parameters": parameter_rows})
    print(f"{len(reference['foods']):,} foods, {len(flow_rows):,} flows, {len(parameter_rows):,} parameters of AGRIBALYSE 4.0")
