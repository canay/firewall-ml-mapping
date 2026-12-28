#!/usr/bin/env python3
"""Figure, study table, and checklist rates of the full-text census, drawn from census.json and final.json only.

usage: census_outputs.py       writes manuscript/fig_census.{png,pdf}, tables/tab_action.tex, literature/bib_sources.json (study keys)
"""
import csv
import json
import re
import unicodedata

import numpy as np

import figures_v6 as g
import pipeline_v6 as p

LIT = p.ROOT / "literature"
NAME = {}  # short model names for the table, keyed by record; filled below from the coded names
SHORT = {"decision tree (c4.5)": "Decision tree (C4.5)", "cart maximum tree": "Decision tree (CART)", "cart": "Decision tree (CART)",
         "simple cart": "Decision tree (CART)", "decision tree": "Decision tree", "decision tree (network)": "Decision tree", "random forest": "Random forest", "rf": "Random forest",
         "ann + borderlinesmote": "Neural network", "artificial neural network": "Neural network", "ann (mlp)": "Neural network", "ann (mlp) with borderlinesmote": "Neural network", "mlp (relu": "Neural network", "stacking ensemble": "Stacked ensemble",
         "els-svdd": "One-class support vectors", "cnn-lstm": "CNN-LSTM", "lightgbm": "LightGBM"}
V = p.D / "v6"


def ascii_(t):
    return unicodedata.normalize("NFKD", t.replace("\u0131", "i").replace("\u0142", "l").replace("\u00f8", "o")).encode("ascii", "ignore").decode()


def figure(c):
    plt, D2, INK = g.plt, g.D2, g.INK
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 3.25), gridspec_kw=dict(width_ratios=[0.8, 1.15], wspace=0.62))
    L = [("acc", "Accuracy"), ("imb", "Class imbalance"), ("mn", "Minority-aware metric"), ("vs", "Validity check"), ("xai", "Explained output")]
    ys = np.arange(len(L))[::-1]
    for y, (k, _) in zip(ys, L):
        q = c["calibration"][k]
        u, v = q["abstract"]["pct"], q["full"]["pct"]
        a.hlines(y, min(u, v), max(u, v), color="#c9c9c9", lw=1.6)
        a.plot(u, y, "o", color=g.GRAY, ms=5, mec="white", mew=0.6, label="Indexed text" if y == ys[0] else None)
        a.plot(v, y, "D", color=g.BLUE, ms=4.6, mec="white", mew=0.6, label="Full text" if y == ys[0] else None)
        s = 1 if v >= u else -1
        g.note(a, v + 3 * s, y, f"{v:.0f}", va="center", ha="left" if s > 0 else "right", color=INK)
        g.note(a, u - 3 * s, y, f"{u:.0f}", va="center", ha="right" if s > 0 else "left")
    a.set_yticks(ys, [t[1] for t in L])
    a.set_xlim(-9, 100)
    a.set_xticks([0, 25, 50, 75, 100])
    a.set_ylim(-0.7, len(L) - 0.3)
    a.set_xlabel("Share of studies (%)")
    g.style(a, "x")
    a.legend(prop=D2, frameon=False, loc="upper center", bbox_to_anchor=(0.32, -0.13), handletextpad=0.2, labelcolor=INK, ncol=2, columnspacing=1.0)
    g.letter(a, "a", 0.0, 1.01)
    M = [("dist", "Class distribution given"), ("cm", "Confusion matrix"), ("mn", "Minority-aware metric"), ("xai", "Output explained"),
         ("xai_use", "Explanation tested with analysts"), ("split_none", "Split not described"), ("shift", "Test on later data or another source"),
         ("leak", "Leakage checked or prevented"), ("drift", "Drift measured or handled"), ("lat", "Speed or resources measured"),
         ("dep", "Operational results"), ("code", "Code shared"), ("lim", "Own limits stated")]
    ys = np.arange(len(M))[::-1]
    for y, (k, _) in zip(ys, M):
        u, v = c["rates"][k]["pct"], c["action"]["rates"][k]["pct"]
        b.hlines(y, min(u, v), max(u, v), color="#c9c9c9", lw=1.4)
        b.plot(u, y, "o", color=g.BLUE, ms=4.8, mec="white", mew=0.6, label="All evaluated studies" if y == ys[0] else None, zorder=3)
        b.plot(v, y, "D", color=g.AMBER, ms=4.2, mec="white", mew=0.6, label="Studies of the enforced action" if y == ys[0] else None, zorder=4)
        g.note(b, 101.5, y, f"{u:.0f}", va="center", ha="left", color=INK)
    b.set_yticks(ys, [t[1] for t in M])
    b.set_xlim(-2, 100)
    b.set_ylim(-0.7, len(M) - 0.3)
    b.set_xlabel("Share of studies (%)")
    g.style(b, "x")
    b.legend(prop=D2, frameon=False, loc="upper center", bbox_to_anchor=(0.42, -0.13), handletextpad=0.2, labelcolor=INK, ncol=2, columnspacing=1.2)
    g.letter(b, "b", 0.0, 1.01)
    g.save(fig, "census")


def table(fin):
    for r in fin:
        m = (r["models"][1] or r["models"][0] or "").split(",")[0].split(";")[0].strip().lower()
        NAME[r["id"]] = SHORT.get(m) or ("Neural network" if m.startswith("tpso") else "Stacked ensemble" if "stacki" in m else None)
    rec = {r["record_id"]: r for f in ("identified_records_v4_2.csv", "update_20261227_new_records.csv") for r in csv.DictReader(open(p.D / f, encoding="utf-8"))}
    src = json.loads((LIT / "bib_sources.json").read_text(encoding="utf-8"))
    man = json.loads((LIT / "bib_manual.json").read_text(encoding="utf-8"))
    used = {v.get("record"): k for k, v in src.items() if "record" in v} | {"V4-0467": "ali2025fw", "V6-0233": "rojarath2026fw"}
    dois = {v["doi"].lower(): k for k, v in src.items() if "doi" in v}
    A = sorted([r for r in fin if r["role"] == "E" and r["fw"] == "A"], key=lambda r: (rec[r["id"]]["year"], ascii_(rec[r["id"]]["authors"]).lower()))
    out, nodoi = [], []
    for r in A:
        x = rec[r["id"]]
        k = used.get(r["id"]) or dois.get(x["doi"].lower())
        if not k:
            a0 = ascii_(re.split(r"[;,]| and ", x["authors"])[0]).strip()
            w = [z for z in re.split(r"[\s.]+", a0) if len(z) > 2] or [a0]
            k = re.sub(r"[^a-z]", "", w[-1 if re.match(r"^[A-Z]\.", a0) else 0].lower()) + x["year"] + "fw"
            while k in src or k in man:
                k += "b"
            if x["doi"]:
                src[k] = dict(record=r["id"])
            else:
                nodoi.append((k, r["id"], x["title"], x["authors"], x["source_title"]))
        acc = [v for v in r["acc_best"] if v is not None]
        data = "+".join(n for n, b in (("UCI", r["data_uci"]), ("own", r["data_own"]), ("benchmark", r["data_bench"]), ("generated", r["data_gen"])) if b) or ("n.i." if r["data_none"] else "other")
        Y = lambda b: r"\checkmark" if b else ""  # noqa: E731
        m = NAME.get(r["id"]) or (r["models"][1] or r["models"][0] or "").split(",")[0].split(";")[0].strip()
        assert len(m) <= 26, (r["id"], m)
        out.append(rf"\citet{{{k}}} & {data} & {m} & {max(acc):.2f}".replace("100.00", "100").replace(".00", ".0") + f" & {Y(r['dist'])} & {Y(r['mn_sum'])} & {Y(r['mn_class'])} & {Y(r['leak'])} \\\\"
                   if acc else rf"\citet{{{k}}} & {data} & {m} & n.s. & {Y(r['dist'])} & {Y(r['mn_sum'])} & {Y(r['mn_class'])} & {Y(r['leak'])} \\")
    (p.ROOT / "tables" / "tab_action.tex").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    (LIT / "bib_sources.json").write_text(json.dumps(src, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(A), "satir; DOI'siz:", nodoi)


if __name__ == "__main__":
    c = json.loads((V / "census.json").read_text(encoding="utf-8"))
    figure(c)
    fin = json.loads((p.ROOT / "screening/fulltext_census/final.json").read_text(encoding="utf-8"))
    for k, x in json.loads((p.ROOT / "screening/fulltext_census/corrections.json").read_text(encoding="utf-8")).items():
        next(r for r in fin if r["id"] == k).update(x["set"])
    table(fin)
