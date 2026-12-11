"""Write the AGRIBALYSE foreground of a licensed build without any column that holds ecoinvent amounts.

    python scripts/foreground/strip_foreground.py TREE RELEASE OUT

Left out: every ecoinvent activity, every process the import rebuilds from ecoinvent, and every process
that ADEME copied or adapted from ecoinvent (the manifest of the stripped export names them). What stays
must come from a process block of the public, stripped export. Nothing is written when a check fails.
"""
import csv
import gzip
import hashlib
import io
import json
import lzma
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

tree, release, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
short = release.replace(".", "")
package = next((tree / f"cache/{release}/scoring_packages").iterdir())
ids = json.loads((package / "ids.json").read_text())
column = {int(k): int(v) for k, v in ids["technosphere_col_id_to_idx"].items()}
catalog = pd.read_parquet(tree / f"registry/{release}/activity_catalog.parquet").set_index("activity_id")
if not catalog.index.is_unique or set(column) - set(catalog.index):
    raise SystemExit(f"{len(set(column) - set(catalog.index))} columns are not in the activity catalog")
catalog = catalog.loc[list(column)].copy()
catalog["column"] = [column[i] for i in catalog.index]
catalog["code"] = catalog["code"].astype(str)

manifest = json.loads((tree / f"source/agribalyse-{release}-stripped-ecoinvent-processes.json").read_text())
removed = {str(row["identifier"]) for row in manifest["removed"]}
export = lzma.decompress((tree / f"source/AGB{short}_ecoinvent_free.CSV.xz").read_bytes())
assert hashlib.sha256(export).hexdigest() == manifest["stripped_csv"]["sha256"], "not the shipped export"
lines = [line.strip() for line in export.decode("latin-1").split("\n")]
shipped = {next(filter(None, lines[i + 1:i + 4])) for i, line in enumerate(lines) if line == "Process identifier"}
recipe = set(pd.read_parquet(package / "rebuilt_recipe.parquet").output_id.astype("int64"))

own = catalog["database"] == f"agribalyse-{release}"
background = ~own
rebuilt = own & catalog.index.isin(recipe)
adapted = own & ~rebuilt & catalog["code"].isin(removed)
rest = own & ~rebuilt & ~adapted
# The import splits a process with several products: each part is named PROCESS::PART, and the whole keeps the joined name.
parent = catalog["code"].str.split("::").str[0]
parts = own & catalog["code"].str.contains("::")
whole = catalog["name"].str.split(" | ", regex=False).str[0]
parents = catalog[parts].assign(parent=parent, whole=whole).groupby("whole").parent.agg(set).to_dict()
good = shipped - removed
traced = parent.isin(good) | pd.Series([bool(parents.get(n)) and parents[n] <= good for n in catalog["name"]], index=catalog.index)
untraced = rest & ~traced
keep = rest & traced
adapted |= own & ~rebuilt & parent.isin(removed)
keep &= ~adapted
untraced &= ~adapted
print("columns", len(catalog), "ecoinvent", background.sum(), "rebuilt", rebuilt.sum(), "adapted", adapted.sum(),
      "untraced", untraced.sum(), "kept", keep.sum(), "| processes in the shipped export", len(shipped))
print(catalog[untraced][["code", "name", "type"]].head(12).to_string())


def load(kind):
    with np.load(package / f"{kind}.csr.npz", allow_pickle=False) as a:
        return csr_matrix((a["data"], a["indices"], a["indptr"]), shape=tuple(a["shape"])).tocoo()


kept_cols = set(catalog[keep]["column"]); eco_cols = set(catalog[background]["column"])
frames = []
for kind in ("technosphere", "biosphere"):
    m = load(kind)
    f = pd.DataFrame({"kind": kind, "row": m.row, "col": m.col, "value": m.data})
    frames.append(f[f.value != 0])
table = pd.concat(frames, ignore_index=True)
mine, eco = table[table.col.isin(kept_cols)], table[table.col.isin(eco_cols)]

# Independent of the lists above: does a kept column repeat the amounts of an ecoinvent activity?
diagonal = (mine.kind == "technosphere") & (mine.value.abs() == 1)
a = mine[~diagonal].assign(key=lambda d: [f"{x:.9e}" for x in d.value.abs()])
b = eco.assign(key=[f"{x:.9e}" for x in eco.value.abs()])
size = a.groupby("col").size()
hits = a[["kind", "row", "col", "key"]].merge(b[["kind", "row", "col", "key"]], on=["kind", "row", "key"], suffixes=("", "_eco"))
best = hits.groupby(["col", "col_eco"]).size().groupby("col").max()
share = (best / size.reindex(best.index))
alike = share[best >= 3]
names = catalog.set_index("column")["name"]
print("columns that share 3 or more amounts with one ecoinvent activity:", int((best >= 3).sum()), "| left out:", len(alike))
for col in alike.sort_values(ascending=False).index[:25]:
    print(f"  {share[col]:.2f} {best[col]}/{size[col]} {names[col]} | {names[hits[hits.col == col].groupby('col_eco').size().idxmax()]}")

repeats = catalog["column"].isin(set(alike.index))
keep &= ~repeats
kept_cols = set(catalog[keep]["column"])
mine = table[table.col.isin(kept_cols)]
still = alike.index.isin(kept_cols).sum()
gone = own & ~keep
checks = [
    (not table[table.col.isin(set(catalog[background | gone]["column"]))].merge(mine, on=["kind", "row", "col"]).size,
     "stripped package: no entry of an ecoinvent column or of a dataset rebuilt from ecoinvent"),
    (not removed & set(parent[keep]) and not recipe & set(catalog.index[keep]),
     "stripped package: no dataset that ADEME copied or adapted from ecoinvent"),
    (bool(traced[keep].all()), "every published process comes from the stripped export that the repository ships"),
    (not still, "no published process shares three or more amounts with any ecoinvent activity"),
]
if not all(ok for ok, _ in checks):
    raise SystemExit("refused: " + "; ".join(text for ok, text in checks if not ok))
out.mkdir(parents=True, exist_ok=True)
target = out / f"agribalyse-{release}-foreground-exchanges.csv.gz"
rows = {kind: {int(v): k for k, v in ids[f"{kind}_row_id_to_idx"].items()} for kind in ("technosphere", "biosphere")}
info = catalog[keep].assign(activity_id=lambda d: d.index).set_index("column")
ordered = mine.sort_values(["kind", "col", "row"], ascending=[False, True, True])
with target.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as z, \
        io.TextIOWrapper(z, encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["process_id", "process_code", "process_name", "process_unit", "matrix", "row_id", "coefficient"])
    lookup = info[["activity_id", "code", "name", "unit"]].to_dict("index")
    for kind, row, col, value in ordered.itertuples(index=False):
        p = lookup[col]
        writer.writerow([p["activity_id"], p["code"], p["name"], p["unit"], kind, rows[kind][row], repr(float(value))])

# Read the file back, put it beside the columns that were left out, and compare with the build, entry for entry.
again = pd.read_csv(target, dtype={"process_id": "int64", "row_id": str}, float_precision="round_trip")
again["col"] = again.process_id.map(column)
again["row"] = [int(ids[f"{k}_row_id_to_idx"][r]) for k, r in zip(again.matrix, again.row_id)]
joined = pd.concat([table[~table.col.isin(kept_cols)], again.rename(columns={"matrix": "kind", "coefficient": "value"})[["kind", "row", "col", "value"]]])
left = table.sort_values(["kind", "row", "col"]).reset_index(drop=True)
right = joined.sort_values(["kind", "row", "col"]).reset_index(drop=True)
checks.append((len(left) == len(right) and bool((left[["kind", "row", "col", "value"]].to_numpy() == right[["kind", "row", "col", "value"]].to_numpy()).all()),
               "joined with the columns left out, the file gives the build's matrices, entry for entry"))
(out / "checks.json").write_text(json.dumps({
    "checks": [{"passed": bool(ok), "text": text} for ok, text in checks],
    "figures": [[int(keep.sum()), "processes in the stripped package"], [len(mine), "exchanges in it"],
                [int((own & ~keep).sum()), "datasets left out"]],
    "file": {"name": target.name, "bytes": target.stat().st_size, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()},
}, indent=1))
print((out / "checks.json").read_text())
