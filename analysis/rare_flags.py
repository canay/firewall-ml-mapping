#!/usr/bin/env python3
"""Show the matched passage behind every rare flag, so that each can be read and confirmed.

usage: rare_flags.py <mn|vs|joint|xai> [decisions csv]
Only included records are shown. The matched text is given with 90 characters on both sides.
"""
import csv
import re
import sys
from pathlib import Path

import pipeline_v6 as p

kind = sys.argv[1]
dec = sys.argv[2] if len(sys.argv) > 2 else str(p.D / "screening_decisions_v6.csv")
inc = {r["record_id"] for r in csv.DictReader(open(dec, encoding="utf-8")) if r["decision"] == "include"}
recs = [r for f in ("identified_records_v4_2.csv", "update_20261227_new_records.csv")
        for r in csv.DictReader(open(p.D / f, encoding="utf-8")) if r["record_id"] in inc]
CAT, LAB = {"mn": ("metrics", p.MIN), "vs": ("validity_threats", p.STRICT), "joint": (None, None),
            "xai": ("xai_methods", list(p.CATS["xai_methods"]))}[kind]


def hits(text, cat, labels):
    out = []
    for lab in labels:
        for pat in p.CATS[cat][lab]:
            for m in pat.finditer(text):
                out.append((lab, m.start(), m.end()))
    return sorted(out, key=lambda x: x[1])


n = 0
for r in recs:
    text = p.text_of(r)
    _, f = p.flags(r)
    if kind == "joint":
        if not (f["xai"] and f["mn"] and f["vb"]):
            continue
        n += 1
        print(f"\n{r['record_id']} {r['year']} fw={int(f['fw'])} strict={int(f['vs'])} | {r['title']}\n  {text[:1500]}")
        continue
    h = hits(text, CAT, LAB)
    if not h:
        continue
    n += 1
    seen, parts = -1, []
    for lab, a, b in h:
        if a < seen:
            continue
        parts.append(f"[{lab.split('/')[0]}] ..{text[max(0, a - 90):a]}<<{text[a:b]}>>{text[b:b + 90]}..")
        seen = b + 90
    print(f"{r['record_id']} {r['year']} fw={int(f['fw'])} | {r['title'][:80]}")
    for x in parts[:3]:
        print("   ", x)
print("\ntoplam", n)
