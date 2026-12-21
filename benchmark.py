"""Measure first relevant page rank on a single-gold-page CSV."""
import argparse
import csv
from pathlib import Path
from time import perf_counter

import numpy as np
from app.engine import extract, rank
from app.main import embed

parser = argparse.ArgumentParser()
parser.add_argument("--folder", type=Path, default=Path("examples"))
parser.add_argument("--mode", choices=["bm25","dense","hybrid"], default="bm25")
args = parser.parse_args()
rows = [{"name":p.name,"page":n,"body":s} for p in sorted(args.folder.glob("*.pdf"))
        for n,s in extract(p.read_bytes())]
ranks, times = [], []
with (args.folder/"queries.csv").open(encoding="utf-8-sig") as f:
    for q in csv.DictReader(f):
        gold = (q["name"],int(q["page"]))
        if not any((r["name"],r["page"]) == gold for r in rows):
            raise ValueError(f"Missing gold page {gold}")
        start = perf_counter()
        hits = rank(q["question"],rows,args.mode,embed)
        times.append(1000*(perf_counter()-start))
        position = next((i for i,h in enumerate(hits,1)
                         if (h["name"],h["page"]) == gold),0)
        print(position or "miss",q["question"])
        ranks.append(position)
if not ranks:
    raise ValueError("No queries")
print(args.mode, "N",len(ranks),"Recall@5",np.mean(np.array(ranks)>0),
      "MRR@5",np.mean([1/i if i else 0 for i in ranks]),
      "P95 ms",round(np.percentile(times,95),2))
