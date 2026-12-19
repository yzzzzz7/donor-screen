"""Check the installed CLI's balanced run against the default synthetic run."""
import csv
import json
import sys
from pathlib import Path

from openpyxl import load_workbook

base, out = map(Path, sys.argv[1:])
rare, balanced = [json.loads((root / "results.json").read_text()) for root in (base, out)]
assert "frontier" not in rare
assert balanced["cohort"]["selection"] == "balanced"
assert rare["pairwise"] == balanced["pairwise"]
sim = "04_predicted_froh/simulated-f1-froh.tsv"
assert (base / sim).read_bytes() == (out / sim).read_bytes()
a, b = rare["results"][1], balanced["results"][1]
assert b["cap"] == a["cap"] and b["hbd"] <= b["cap"]
assert b["rare"] <= a["rare"] and b["old_donors"] == a["donors"]
assert b["pairs"] == next(r for r in balanced["predicted_froh"]["plans"] if r["plan"] == "Selected")["pairs"]
front = balanced["frontier"]
assert b["front_size"] == len(front) > 0 and b["eligible_plans"] >= len(front)
assert sum(p["selected"] for p in front) == 1
for p in front:
    gaps = []
    for key in ("rare", "het", "r", "long"):
        xs = [row[key] for row in front]
        target = max(xs) if key in ("rare", "het") else min(xs)
        gaps.append(abs(p[key] - target) / (max(xs) - min(xs)) if max(xs) > min(xs) else 0)
    assert max(gaps) == p["score"] and p["hbd"] <= b["cap"]
    assert len({r for d, r in p["line"]}) == 3
assert b["score"] == min(p["score"] for p in front)
assert b["optimal_count"] == sum(p["score"] == b["score"] for p in front)
book = load_workbook(out / "03_combinations/pareto.xlsx", read_only=True)
assert len(list(book.active.values)) == len(front) + 1
book.close()
with (out / "results.csv").open(encoding="utf-8-sig") as f:
    assert list(csv.DictReader(f))[-1]["Selected donors"] == "+".join(b["donors"])
page = (out / "report.html").read_text()
assert "Balanced (recommended)" in page and "综合平衡（推荐）" in page
assert "Rare-first" in page and "稀有变异优先" in page
assert balanced["rare_first"][1]["pairs"] == a["pairs"]
book = load_workbook(out / "01_selection/comparison.xlsx", read_only=True)
header, recommended, original = list(book.active.values)
book.close()
for row, plan, key in [(recommended, b, "Selected"), (original, a, "Rare-first")]:
    froh = next(x for x in balanced["predicted_froh"]["plans"] if x["plan"] == key)
    assert row[2] == ", ".join(plan["donors"])
    assert row[3] == ", ".join(p["parent1"]+" to "+p["parent2"] for p in plan["pairs"])
    assert row[4:] == (plan["rare"], plan["het"]*100, plan["hbd"], plan["r"]*100, froh["total"]*100, froh["long"]*100)
    print("Comparison", row)
assert "综合平衡筛选" in page and "pareto.xlsx" in page
assert "FROH did not enter" not in page and "alongside the three-metric choice" not in page
print("Eligible, Pareto, selected, gap", b["eligible_plans"], len(front), b["donors"], b["score"])
