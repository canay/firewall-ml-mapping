#!/usr/bin/env python3
"""Data figures of the mapping, drawn from data/processed/v6 only. usage: figures_v6.py [name ...]

Names: trend, composition, reporting, joint, contrasts, census. Every figure is written as a 600 dpi PNG and a
PDF twin into manuscript/. Palette: dark blue, aqua, amber (checked for color-vision deficiency and paired with
marker shapes, so the figures survive grayscale printing).
Output: manuscript/fig_trend.png, fig_composition.png, fig_reporting.png, fig_joint.png, fig_contrasts.png
"""
import csv
import json
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import pipeline_v6 as p  # noqa: E402

from figure_fonts import data_roles  # noqa: E402

OUT = p.ROOT / "manuscript"
V = p.D / "v6"
BLUE, AQUA, AMBER, GRAY = "#1757ac", "#00b894", "#f2a600", "#8a8a8a"
INK, INK2, GRID, AXIS = "#191919", "#555555", "#e7e7e7", "#b5b5b5"
FS = 7.6
roles = data_roles(FS)
D1, D2 = roles["D1"], roles["D2"]
plt.rcParams.update({"text.hinting": "no_hinting", "axes.linewidth": 0.6, "axes.edgecolor": AXIS, "pdf.fonttype": 42,
                     "xtick.major.size": 2.5, "ytick.major.size": 0, "xtick.major.width": 0.6, "axes.unicode_minus": False})
YEARS = p.YEARS


def load():
    x = json.loads((V / "numbers.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(V / "extraction.csv", encoding="utf-8")))
    for r in rows:
        for k in ("acc", "xai", "mn", "imb", "vb", "vs", "soc", "ids", "fw", "fw_strict"):
            r[k] = r[k] == "1"
    return x, rows


def style(ax, grid="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=FS, pad=2)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(D1)
        t.set_color(INK)
    for lab in (ax.xaxis.label, ax.yaxis.label):
        lab.set_fontproperties(D1)
        lab.set_color(INK)


def note(ax, x, y, s, **k):
    k.setdefault("color", INK2)
    return ax.text(x, y, s, fontproperties=D2, **k)


def letter(ax, s, dx=0.0, dy=1.03):
    ax.text(dx, dy, f"({s})", transform=ax.transAxes, fontproperties=D2, fontsize=FS + 1.2, color=INK, va="bottom", ha="left")


def save(fig, name):
    fig.savefig(OUT / f"fig_{name}.png", dpi=600, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / f"fig_{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("yazildi", name)


def trend(x, rows):
    fig, ax = plt.subplots(1, 3, figsize=(7.1, 2.3), gridspec_kw=dict(wspace=0.3, width_ratios=[1, 1.1, 1]))
    xs = np.arange(6)
    # (a) volume
    a = ax[0]
    n = [x["by_year"][y] for y in YEARS]
    fw = [sum(r["fw"] and r["year"] == y for r in rows) for y in YEARS]
    a.vlines(xs, 0, n, color=BLUE, lw=1.4)
    a.plot(xs, n, "o", color=BLUE, ms=5, mec="white", mew=0.6, label="All included records")
    a.plot(xs, fw, "D", color=AMBER, ms=4.2, mec="white", mew=0.6, label="Firewall-anchored")
    for i, v in enumerate(n):
        note(a, i, v + 9, str(v), ha="center", va="bottom", color=INK)
    a.set_ylim(0, 335)
    a.set_ylabel("Records")
    a.legend(prop=D2, frameon=False, loc="upper left", handletextpad=0.3, borderaxespad=0.1, labelcolor=INK)
    letter(a, "a", -0.02)
    # (b) three beyond-accuracy signals with Wilson intervals
    b = ax[1]
    for k, c, m, lab, dy in (("xai", BLUE, "o", "Explainability", 0), ("vs", AQUA, "s", "Validity\ncheck", 0.4),
                             ("mn", AMBER, "^", "Minority-\naware\nmetric", -0.6)):
        ks = [sum(r[k] and r["year"] == y for r in rows) for y in YEARS]
        pc = [100 * u / v for u, v in zip(ks, n)]
        ci = [p.wilson(u, v) for u, v in zip(ks, n)]
        off = {"xai": 0, "vs": -0.07, "mn": 0.07}[k]
        b.vlines(xs + off, [c0[0] for c0 in ci], [c0[1] for c0 in ci], color=c, lw=0.9, alpha=0.55)
        b.plot(xs + off, pc, "-", color=c, lw=1.5)
        b.plot(xs + off, pc, m, color=c, ms=4.4, mec="white", mew=0.6)
        b.plot([], [], m + "-", color=c, ms=4.4, lw=1.5, mec="white", mew=0.6, label=lab.replace("-\n", "-").replace("\n", " "))
    b.set_ylim(0, 25)
    b.legend(prop=D2, frameon=False, loc="upper left", handletextpad=0.4, borderaxespad=0.1, labelcolor=INK, handlelength=1.6)
    b.set_xlim(-0.3, 5.15)
    b.set_ylabel("Records reporting (%)")
    letter(b, "b", -0.02)
    # (c) composition of reporting profiles
    c = ax[2]
    t2 = [x["profiles6"]["minimal_by_year"][y]["pct"] for y in YEARS]
    en = [100 - v for v in t2]
    c.plot(xs, t2, "-", color=GRAY, lw=1.5)
    c.plot(xs, t2, "D", color=GRAY, ms=4.2, mec="white", mew=0.6)
    c.plot(xs, en, "-", color=BLUE, lw=1.5)
    c.plot(xs, en, "o", color=BLUE, ms=4.6, mec="white", mew=0.6)
    note(c, 1.35, 89, "None of the four\nother signals", ha="left", va="center", color=INK, linespacing=1.05)
    note(c, 1.0, 7.5, "At least one of the\nfour other signals", ha="left", va="center", color=INK, linespacing=1.05)
    c.set_ylim(0, 98)
    c.set_ylabel("Share of the year (%)")
    letter(c, "c", -0.02)
    for q in ax:
        q.set_xticks(xs, [YEARS[0]] + ["\u2019" + y[2:] for y in YEARS[1:]])
        style(q, "y")
    b.set_xlim(-0.3, 5.15)
    fig.subplots_adjust(right=0.98)
    # room for the direct labels of panel (b)
    pos = ax[2].get_position()
    ax[2].set_position([pos.x0, pos.y0, pos.width, pos.height])
    save(fig, "trend")


def dumb(ax, labs, f, r, nf, nr, counts, xl):
    ys = np.arange(len(labs))[::-1]
    a, b = 100 * np.array(f) / nf, 100 * np.array(r) / nr
    ax.hlines(ys, np.minimum(a, b), np.maximum(a, b), color="#c9c9c9", lw=1.6)
    ax.plot(b, ys, "o", color=GRAY, ms=4.8, mec="white", mew=0.6, label="Other records", zorder=3)
    ax.plot(a, ys, "D", color=BLUE, ms=4.4, mec="white", mew=0.6, label="Firewall-anchored", zorder=4)
    ax.set_yticks(ys, labs)
    ax.set_xlim(0, xl)
    ax.set_ylim(-0.7, len(labs) - 0.3)
    for y, c in zip(ys, counts):
        note(ax, xl * 1.015, y, str(c), va="center", ha="left")
    note(ax, xl * 1.015, len(labs) - 0.35, "n", va="bottom", ha="left")
    ax.set_xlabel("Share of records (%)")
    style(ax, "x")


def composition(x, rows):
    F = [r for r in rows if r["fw"]]
    O = [r for r in rows if not r["fw"]]
    has = lambda sub, col, k: sum(k in r[col].split(";") for r in sub)  # noqa: E731
    T = [("Intrusion or anomaly detection", "task_types", "Intrusion/anomaly detection"),
         ("Log or event analysis", "task_types", "Log/event analysis"),
         ("Malware, threat, or DDoS", "task_types", "Malware/threat/DDoS"),
         ("Attack or traffic classification", "task_types", "Attack/traffic classification"),
         ("Firewall action prediction", "task_types", "Firewall action prediction")]
    S = [("Real or enterprise data", "datasets", "Real/enterprise/industrial"), ("HDFS, BGL, or Loghub", "datasets", "HDFS/BGL/Loghub"),
         ("CIC-IDS family", "datasets", "CIC-IDS/CSE-CIC"), ("UNSW-NB15", "datasets", "UNSW-NB15"), ("NSL-KDD", "datasets", "NSL-KDD")]
    M = [("Random forest", "model_families", "Random forest"), ("Large language model", "model_families", "LLM/GPT"),
         ("Transformer or attention", "model_families", "Transformer/BERT/attention"), ("Recurrent network", "model_families", "RNN/LSTM/GRU"),
         ("Convolutional network", "model_families", "CNN"), ("Support vector machine", "model_families", "SVM"),
         ("Decision tree", "model_families", "Decision tree"), ("Autoencoder", "model_families", "Autoencoder"),
         ("XGBoost", "model_families", "XGBoost"), ("Federated learning", "model_families", "Federated learning"),
         ("Graph network", "model_families", "Graph (GNN/GCN/GAT)")]
    none = lambda sub: sum(not r["datasets"] for r in sub)  # noqa: E731
    fig = plt.figure(figsize=(7.1, 3.0))
    g = fig.add_gridspec(2, 2, width_ratios=[1, 1], height_ratios=[5, 6], wspace=0.72, hspace=0.62)
    ax = [fig.add_subplot(g[0, 0]), fig.add_subplot(g[1, 0]), fig.add_subplot(g[:, 1])]
    for a, L, l, xl in ((ax[0], T, "a", 72), (ax[1], S, "b", 72), (ax[2], M, "c", 34)):
        labs = [t[0] for t in L]
        f = [has(F, *t[1:]) for t in L]
        r = [has(O, *t[1:]) for t in L]
        if l == "b":
            labs.append("No source named")
            f.append(none(F))
            r.append(none(O))
        dumb(a, labs, f, r, len(F), len(O), [u + v for u, v in zip(f, r)], xl)
        letter(a, l, -0.0, 1.02)
    ax[0].set_xlabel("")
    h, l = ax[2].get_legend_handles_labels()
    ax[2].legend(h[::-1], l[::-1], prop=D2, frameon=False, loc="lower right", handletextpad=0.2, borderaxespad=0.2, labelcolor=INK)
    save(fig, "composition")


def reporting(x, rows):
    C = x["categories"]
    N = len(rows)
    lab = x["verified_labels"]
    A = [("Accuracy", C["metrics"]["Accuracy"], 0), ("F1, type not stated", C["metrics"]["F1 (generic)"], 0),
         ("Recall", C["metrics"]["Recall/sensitivity"], 0), ("Precision", C["metrics"]["Precision"], 0),
         ("False-alarm or miss rate", C["metrics"]["FPR/FNR/false alarm"], 0), ("ROC-AUC", C["metrics"]["ROC-AUC"], 0),
         ("Any minority-aware metric", x["signals"]["mn"]["k"], 1)]
    B = [("Any explainability", x["signals"]["xai"]["k"], 1), ("SHAP", C["xai_methods"]["SHAP"], 0),
         ("Feature importance", C["xai_methods"]["Feature importance"], 0), ("LIME", C["xai_methods"]["LIME"], 0),
         ("With security operations", x["xai_soc"]["k"], 0)]
    D = [("Latency or real-time claim", C["validity_threats"]["Latency/real-time"], 0),
         ("Deployment claim", C["validity_threats"]["Deployment/operational"], 0),
         ("Any validity check", x["signals"]["vs"]["k"], 1), ("Drift", lab["drift"], 0), ("Test on another source", lab["external"], 0),
         ("Leakage", lab["leakage"], 0), ("Time-ordered test", lab["temporal"], 0), ("Shared code or data", lab["repro"], 0)]
    fig = plt.figure(figsize=(7.1, 2.75))
    g = fig.add_gridspec(2, 2, height_ratios=[7, 5], width_ratios=[1, 1], wspace=0.72, hspace=0.55)
    ax = [fig.add_subplot(g[0, 0]), fig.add_subplot(g[1, 0]), fig.add_subplot(g[:, 1])]
    for a, L, l in zip(ax, (A, B, D), "abc"):
        ys = np.arange(len(L))[::-1]
        for y, (n0, k, hi) in zip(ys, L):
            v = 100 * k / N
            col = AMBER if (hi and l == "a") else BLUE if (hi and l == "b") else AQUA if hi else GRAY
            a.hlines(y, 0, v, color=col, lw=1.6)
            a.plot(v, y, "o", color=col, ms=5, mec="white", mew=0.6)
            note(a, v + 1.2, y, f"{v:.1f} ({k})", va="center", color=INK if hi else INK2)
        a.set_yticks(ys, [t[0] for t in L])
        a.set_xlim(0, 62)
        a.set_ylim(-0.7, len(L) - 0.3)
        a.set_xlabel("Share of records (%)")
        style(a, "x")
        letter(a, l, 0.0, 1.02)
    ax[0].set_xlabel("")
    save(fig, "reporting")


def joint(x, rows):
    """Profiles over five signals, most frequent first; the three joint records are drawn at the right end."""
    keys = [("acc", "Accuracy"), ("vb", "Latency or deployment"), ("soc", "Security operations"), ("xai", "Explainability"),
            ("im", "Imbalance or minority metric"), ("vs", "Validity check")]
    for r in rows:
        r["im"] = r["imb"] or r["mn"]
        r["vbg"] = r["vb"] and bool({"Latency/real-time", "Deployment/operational"} & set(r["validity_threats"].split(";")))
    kk = ["acc", "vbg", "soc", "xai", "im", "vs"]
    cnt = Counter(tuple(bool(r[k]) for k in kk) for r in rows)
    top = cnt.most_common(18)
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.1, 2.9), sharex=True, gridspec_kw=dict(height_ratios=[1.25, 1], hspace=0.06))
    xs = np.arange(len(top))
    for i, (pr, c) in enumerate(top):
        rich = any(pr[2:])
        col = BLUE if rich else GRAY
        a.vlines(i, 0, c, color=col, lw=2.2)
        a.plot(i, c, "o", color=col, ms=4.6, mec="white", mew=0.6)
        note(a, i, c + 5, str(c), ha="center", va="bottom", color=INK)
        on = [j for j, v in enumerate(pr) if v]
        for j in range(6):
            b.plot(i, 5 - j, "o", ms=5, color=col if pr[j] else "#dedede", mec="none")
        if len(on) > 1:
            b.vlines(i, 5 - max(on), 5 - min(on), color=col, lw=1.3)
    a.set_ylim(0, 1.2 * top[0][1])
    a.set_ylabel("Records")
    style(a, "y")
    a.tick_params(axis="x", length=0, labelbottom=False)
    b.set_yticks(range(6), [k[1] for k in keys][::-1])
    b.set_ylim(-0.6, 5.6)
    style(b, None)
    b.tick_params(axis="x", length=0, labelbottom=False)
    for s in b.spines.values():
        s.set_visible(False)
    a.set_xlim(-0.6, len(top) - 0.4)
    rest = len(rows) - sum(c for _, c in top)
    note(a, len(top) - 0.5, 1.07 * top[0][1], f"{len(cnt)} profiles in total; the {len(cnt) - len(top)} not shown hold {rest} records", ha="right", va="center")
    from matplotlib.lines import Line2D
    a.legend([Line2D([], [], color=GRAY, marker="o", lw=2.2, ms=4.6), Line2D([], [], color=BLUE, marker="o", lw=2.2, ms=4.6)],
             ["Accuracy, latency or deployment, or no signal", "At least one of the four other signals"], prop=D2, frameon=False,
             loc="upper right", bbox_to_anchor=(1.0, 0.86), labelcolor=INK, handletextpad=0.5)
    save(fig, "joint")


def contrasts(x, rows):
    lab = [("acc", "Accuracy"), ("xai", "Explainability"), ("mn", "Minority-aware metric"), ("imb", "Class imbalance"), ("vs", "Validity check")]
    fig, ax = plt.subplots(1, 3, figsize=(7.1, 1.85), sharey=True, gridspec_kw=dict(wspace=0.2))  # third panel: step of 2026
    ys = np.arange(len(lab))[::-1]
    for a, src, l, t in ((ax[0], x["fw_vs_rest"], "a", "Firewall-anchored\nvs. other records"),
                         (ax[1], x["journal_vs_conf"], "b", "Journal articles vs.\nconference papers"),
                         (ax[2], None, "c", "2026 vs. fitted level\nof 2025, adjusted")):
        for y, (k, _) in zip(ys, lab):
            if src is None:
                q = x["step_2026"][k]["step_2026"]
                o, lo, hi, sig = q["OR"], q["lo"], q["hi"], q["p"] < 0.05
            else:
                q = src[k]
                o, lo, hi, sig = q["OR"], q["lo"], q["hi"], q["p"] < 0.05
            col = BLUE if sig else GRAY
            a.hlines(y, lo, hi, color=col, lw=1.5)
            a.plot(o, y, "o" if sig else "D", color=col, ms=5, mec="white", mew=0.6)
            a.text(1.015, y, f"{o:.2f}", transform=a.get_yaxis_transform(), fontproperties=D2, va="center", ha="left", color=INK)
        a.axvline(1, color=AXIS, lw=0.9, zorder=0)
        a.set_xscale("log")
        a.set_xlim(0.17, 7)
        a.set_xticks([0.25, 0.5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"])
        a.minorticks_off()
        a.set_ylim(-0.7, len(lab) - 0.3)
        a.set_xlabel("Odds ratio (log scale)")
        style(a, "x")
        a.text(0.09, 1.03, t, transform=a.transAxes, fontproperties=D2, color=INK, va="bottom", linespacing=1.05)
        letter(a, l, -0.01, 1.03)
    ax[0].set_yticks(ys, [k[1] for k in lab])
    style(ax[0], "x")
    save(fig, "contrasts")


if __name__ == "__main__":
    X, R = load()
    want = sys.argv[1:] or ["trend", "composition", "reporting", "joint", "contrasts"]
    for w in want:
        globals()[w](X, R)
