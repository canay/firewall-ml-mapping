#!/usr/bin/env python3
"""Write the numbers of the flow figure from the result files and print the figure from its PowerPoint master."""
import json
import subprocess
import sys
from collections import Counter

import csv

import pipeline_v6 as p

F = p.ROOT / "figures"


def main():
    x = json.loads((p.D / "v6" / "numbers.json").read_text(encoding="utf-8"))
    m = json.loads((p.D / "update_20261227_merge_report.json").read_text(encoding="utf-8")) if (p.D / "update_20261227_merge_report.json").exists() else {}
    dec = list(csv.DictReader(open(p.D / "screening_decisions_v6.csv", encoding="utf-8")))
    by = Counter(d["decided_by"] for d in dec)
    idx = {i for b in json.loads((p.ROOT / "literature/coding/index.json").read_text(encoding="utf-8")) for i in b["ids"]}
    dis = json.loads((p.ROOT / "screening/fulltext_census/disagreements.json").read_text(encoding="utf-8"))
    r1, r2, uniq = 1346, 1809, x["screening"]["identified"]
    n = dict(RoundOne=r1, RoundTwo=r2, Removed=r1 + r2 - uniq, Unique=uniq, Calib=by["human consensus (June 2026)"], Third=len(list(csv.DictReader(open(p.ROOT / "screening/update_20261227/third.csv", encoding="utf-8")))),
             Excluded=x["screening"]["excluded"], Included=x["screening"]["included"], Others=x["screening"]["included"] - x["fw_joint"]["n"],
             Sought=x["fw_joint"]["n"], Read=len(idx), Missing=x["fw_joint"]["n"] - len(idx), Settled=len(dis))
    assert n["Included"] + n["Excluded"] == n["Unique"] and n["Read"] + n["Missing"] == n["Sought"]
    (F / "fig_prisma_numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v:,}}}\n" for k, v in n.items()), encoding="ascii")
    draw = F / "methodology_overview_office/build_figure1.py"  # needs Windows with PowerPoint; not part of the public repository
    if draw.exists() and subprocess.run([sys.executable, "-B", "-X", "utf8", str(draw)]).returncode:
        raise SystemExit(1)
    print(n, m.get("raw_total", ""))


if __name__ == "__main__":
    main()
