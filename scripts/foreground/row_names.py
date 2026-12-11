"""The names behind the row numbers of a stripped foreground file: products and elementary flows, no amount.

    python scripts/foreground/row_names.py TREE RELEASE FOREGROUND.csv.gz OUT.csv.gz

Run it with the environment of the build (TREE), whose registry holds the names.
"""

import gzip
import sys
from pathlib import Path

import pandas as pd
from scoring.exchange_frame_builder import ExchangeFrameBuilder

tree, release, foreground, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
registry = tree / f"registry/{release}"
used = pd.read_csv(foreground, usecols=["matrix", "row_id"], dtype=str).drop_duplicates()
keep = ["row_id", "database", "name", "reference_product", "location", "unit"]
products = pd.read_parquet(registry / "activity_catalog.parquet").drop_duplicates("product_id")
products["row_id"] = products.product_id.astype(str)
flows = pd.read_parquet(registry / "biosphere_catalog.parquet")
flows["row_id"] = [str(ExchangeFrameBuilder.flow_id_for((d, c))) for d, c in zip(flows.database, flows.code)]
flows["location"] = flows["region"]
flows["reference_product"] = [" / ".join(x) if x is not None else "" for x in flows.categories]
table = pd.concat([used[used.matrix == kind].merge(names[keep].drop_duplicates("row_id"), on="row_id", how="left")
                   for kind, names in (("technosphere", products), ("biosphere", flows))])
if table.name.isna().any():
    raise SystemExit(f"{table.name.isna().sum()} rows have no name")
table = table.rename(columns={"reference_product": "product_or_compartment"}).sort_values(["matrix", "row_id"], ascending=[False, True])
with out.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as packed:
    packed.write(table.to_csv(index=False).encode())
