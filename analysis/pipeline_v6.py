#!/usr/bin/env python3
"""v6 result pipeline: one command from screening decisions to every number in the manuscript.

usage: pipeline_v6.py --decisions CSV --tag v6 [--records CSV ...]

Decisions CSV: record_id, decision (include/exclude), reason_code.
Records: the frozen 767-record corpus plus the update records by default.

Definitions are those of map_corpus_v5.py, inferential_v5.py and sensitivity_v5.py; the regression test
(test_pipeline_v6.py) feeds the June 2026 decisions and requires the published numbers back.
Outputs (data/processed/<tag>/): included.csv, extraction.csv, counts.json, numbers.json.
"""
import argparse
import csv
import importlib.util
import json
import math
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import beta, fisher_exact, norm, poisson

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data" / "processed"
spec = importlib.util.spec_from_file_location("cm", ROOT / "analysis" / "corpus_mapping.py")
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)
CATS, tag = cm.CATS, cm.tag

MIN = ("Macro-F1", "Balanced accuracy", "MCC", "PR-AUC/AUPRC", "Per-class/minority recall", "G-mean")
STRICT = ("Data/temporal leakage", "Temporal validation", "External/cross-dataset validation",
          "Dataset shift/concept drift", "Reproducibility/artifacts", "Proxy variable")
YEARS = [str(y) for y in range(2021, 2027)]
DOM = [r"firewall log", r"firewall traffic", r"firewall rule", r"firewall action", r"firewall decision",
       r"network security log", r"security event log", r"security log", r"threat log", r"\bsiem\b",
       r"security information and event management", r"log-?based intrusion detection",
       r"log-?based anomaly detection", r"firewall packet", r"firewall access", r"firewall data",
       r"firewall classification", r"internet firewall", r"firewall performance", r"enhanced firewall",
       r"intelligent firewall", r"next-?generation firewall", r"packet filter"]
ML = [r"machine learning", r"deep learning", r"neural network", r"ensemble learning", r"reinforcement learning",
      r"federated learning", r"random forest", r"gradient boosting", r"xgboost", r"support vector machine",
      r"transformer", r"large language model"]


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]


def share(k, n):
    return dict(k=k, n=n, pct=round(100 * k / n, 1) if n else None, ci=wilson(k, n) if n else None)


def fisher(a, na, c, nc):
    o, p = fisher_exact([[a, na - a], [c, nc - c]])
    lo = hi = None
    if min(a, na - a, c, nc - c) > 0:  # Woolf interval, as drawn in the odds-ratio figure
        se = math.sqrt(1 / a + 1 / (na - a) + 1 / c + 1 / (nc - c))
        lo, hi = round(math.exp(math.log(o) - 1.96 * se), 2), round(math.exp(math.log(o) + 1.96 * se), 2)
    return dict(a=a, na=na, c=c, nc=nc, OR=round(o, 2), lo=lo, hi=hi, p=p)


def ca_trend(rows, key, years):
    n = [sum(r["year"] == y for r in rows) for y in years]
    k = [sum(r["year"] == y and r[key] for r in rows) for y in years]
    s = range(1, len(years) + 1)
    N, K = sum(n), sum(k)
    pb = K / N
    if pb in (0, 1):
        return dict(z=None, p=None, k=k, n=n)
    num = sum(a * b for a, b in zip(k, s)) - pb * sum(a * b for a, b in zip(n, s))
    den = pb * (1 - pb) * (sum(a * b * b for a, b in zip(n, s)) - sum(a * b for a, b in zip(n, s)) ** 2 / N)
    z = num / math.sqrt(den)
    return dict(z=round(z, 2), p=2 * (1 - norm.cdf(abs(z))), k=k, n=n)


def logit(x, y, it=60):
    """Maximum-likelihood logistic regression by Newton steps; returns coefficients and standard errors."""
    b = np.zeros(x.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-x @ b))
        h = x.T @ (x * (p * (1 - p))[:, None])
        step = np.linalg.solve(h, x.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(h)))


def adjusted(rows, key):
    """Logistic regression of a signal on year, text length, and database coverage (robustness of the trend)."""
    y = np.array([bool(r[key]) for r in rows], float)
    x = np.column_stack([np.ones(len(rows)), [int(r["year"]) - 2021 for r in rows],
                         [math.log2(max(r["words"], 20)) for r in rows], ["ieee" in r["dbs"] for r in rows]]).astype(float)
    b, se = logit(x, y)
    return dict(or_per_year=round(math.exp(b[1]), 2), lo=round(math.exp(b[1] - 1.96 * se[1]), 2),
                hi=round(math.exp(b[1] + 1.96 * se[1]), 2), p=float(2 * norm.sf(abs(b[1] / se[1]))),
                or_per_doubling_of_length=round(math.exp(b[2]), 2))


def step(rows, key):
    """Year slope before 2026 and a separate step for 2026, adjusted for text length and IEEE coverage."""
    y = np.array([bool(r[key]) for r in rows], float)
    x = np.column_stack([np.ones(len(rows)), [min(int(r["year"]), 2025) - 2021 for r in rows], [r["year"] == "2026" for r in rows],
                         [math.log2(max(r["words"], 20)) for r in rows], ["ieee" in r["dbs"] for r in rows]]).astype(float)
    b, se = logit(x, y)
    g = lambda i: dict(OR=round(math.exp(b[i]), 2), lo=round(math.exp(b[i] - 1.96 * se[i]), 2), hi=round(math.exp(b[i] + 1.96 * se[i]), 2),  # noqa: E731
                       p=float(2 * norm.sf(abs(b[i] / se[i]))))
    return dict(slope_to_2025=g(1), step_2026=g(2))


def holm(tests):
    order = sorted(tests, key=lambda t: tests[t])
    m, out, run = len(order), {}, 0.0
    for i, t in enumerate(order):
        run = max(run, min(1.0, (m - i) * tests[t]))
        out[t] = run
    return out


RAW = False  # True only in the regression test: the June 2026 run matched the text as exported
DASH = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2212"), "-")


def text_of(r):
    t = r.get("title", "") + ". " + r.get("abstract", "") + ". " + r.get("keywords", "")
    return t if RAW else re.sub(r"\s+", " ", t.translate(DASH))


def flags(r):
    text = text_of(r)
    tg = {c: tag(text, c) for c in CATS}
    f = dict(acc="Accuracy" in tg["metrics"], xai=bool(tg["xai_methods"]), mn=any(m in tg["metrics"] for m in MIN),
             imb=bool(tg["imbalance_handling"]), vb=bool(tg["validity_threats"]),
             vs=any(v in tg["validity_threats"] for v in STRICT), soc=bool(tg["soc_signal"]),
             ids="Intrusion/anomaly detection" in tg["task_types"],
             fw=("Firewall action prediction" in tg["task_types"] or "Firewall log dataset" in tg["datasets"]
                 or "firewall" in (r["title"] or "").lower()),
             fw_strict="Firewall action prediction" in tg["task_types"])
    return tg, f


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--decisions", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--records", nargs="+", default=[str(D / "identified_records_v4_2.csv"),
                                                     str(D / "update_20261227_new_records.csv")])
    ap.add_argument("--overrides", help="CSV record_id,signal,value from the flag verification")
    a = ap.parse_args(argv)
    out = D / a.tag
    out.mkdir(exist_ok=True)
    recs = [r for f in a.records for r in csv.DictReader(open(f, encoding="utf-8"))]
    dec = {r["record_id"]: r for r in csv.DictReader(open(a.decisions, encoding="utf-8"))}
    recs = [r for r in recs if r["record_id"] in dec]
    assert len(recs) == len(dec), (len(recs), len(dec), "records without a decision or the reverse")
    assert all(dec[r["record_id"]]["decision"] in ("include", "exclude") for r in recs)
    if a.overrides and (D / "document_types.csv").exists():  # field missing in some exports of round 1 (document_types.py)
        dt = {r["record_id"]: r["document_type"] for r in csv.DictReader(open(D / "document_types.csv", encoding="utf-8"))}
        for r in recs:
            r["doctype"] = r["doctype"] or dt.get(r["record_id"], "")
    inc = [r for r in recs if dec[r["record_id"]]["decision"] == "include"]
    ov, vlab, read = defaultdict(dict), Counter(), Counter()
    if a.overrides:  # reading-based verification of the rare flags (verify_flags.py)
        for r in csv.DictReader(open(a.overrides, encoding="utf-8")):
            ov[r["record_id"]][r["signal"]] = r["value"] == "1"
            if r["signal"] == "vs":  # a shared artifact supports reproduction and is not a check of validity
                lab = set(filter(None, r["labels"].split(";")))
                ov[r["record_id"]]["vs"] = r["value"] == "1" and bool(lab - {"repro"})
                ov[r["record_id"]]["art"] = r["value"] == "1" and "repro" in lab
            read[r["signal"] + "_read"] += 1
            read[r["signal"] + "_kept"] += r["value"] == "1"
            vlab.update(x for x in r["labels"].split(";") if x)

    rows, counts, joint_ids = [], {c: Counter() for c in CATS}, dict(broad=[], strict=[])
    for r in inc:
        tg, f = flags(r)
        f.update(dict(art=False), **ov.get(r["record_id"], {}))
        if a.overrides:
            f["vb"] = f["vs"] or bool({"Latency/real-time", "Deployment/operational"} & set(tg["validity_threats"]))
        f["words"] = len(text_of(r).split())
        f["nokw"] = not r["keywords"]
        for c in CATS:
            counts[c].update(tg[c])
            counts[c]["__ANY__"] += bool(tg[c])
        jb, js = f["xai"] and f["mn"] and f["vb"], f["xai"] and f["mn"] and f["vs"]
        if jb:
            joint_ids["broad"].append(r["record_id"])
        if js:
            joint_ids["strict"].append(r["record_id"])
        rows.append(dict(record_id=r["record_id"], year=r["year"], dbs=r["dbs"], doctype=r["doctype"],
                         **{c: ";".join(tg[c]) for c in CATS}, **f, jb=jb, js=js))
    N = len(rows)
    S = lambda k, sub=rows: sum(bool(r[k]) for r in sub)  # noqa: E731
    text = {r["record_id"]: text_of(r).lower() for r in inc}
    has = lambda t, pats: any(re.search(p, t) for p in pats)  # noqa: E731

    X = dict(tag=a.tag, verified_labels=dict(vlab), flag_reading=dict(read))
    # identification and screening
    codes = Counter(d["reason_code"] for d in dec.values() if d["decision"] == "exclude")
    X["screening"] = dict(identified=len(recs), included=N, excluded=len(recs) - N, codes=dict(sorted(codes.items())),
                          multi_db=share(sum("|" in r["dbs"] for r in recs), len(recs)),
                          single_db=dict(Counter(r["dbs"] for r in recs if "|" not in r["dbs"])),
                          included_multi_db=share(sum("|" in r["dbs"] for r in inc), N))
    X["by_year"] = {y: sum(r["year"] == y for r in rows) for y in YEARS}
    X["xai_by_year"] = {y: sum(r["year"] == y and r["xai"] for r in rows) for y in YEARS}
    X["mn_by_year"] = {y: sum(r["year"] == y and r["mn"] for r in rows) for y in YEARS}
    X["vs_by_year"] = {y: sum(r["year"] == y and r["vs"] for r in rows) for y in YEARS}
    X["signals"] = {k: share(S(k), N) for k in ("acc", "xai", "mn", "imb", "soc", "vb", "vs", "art", "fw", "fw_strict", "jb", "js")}
    X["art_by_year"] = {y: sum(r["year"] == y and r["art"] for r in rows) for y in YEARS}
    X["joint_ids"] = joint_ids
    X["any_metric"] = counts["metrics"]["__ANY__"]
    X["any_model"] = counts["model_families"]["__ANY__"]
    X["no_dataset"] = share(N - counts["datasets"]["__ANY__"], N)
    X["categories"] = {c: dict(counts[c].most_common()) for c in CATS}
    X["xai_soc"] = share(sum(r["xai"] and r["soc"] for r in rows), N)
    # firewall subset
    F, O = [r for r in rows if r["fw"]], [r for r in rows if not r["fw"]]
    X["fw_joint"] = dict(broad=S("jb", F), strict=S("js", F), n=len(F))
    X["fw_vs_rest"] = {k: fisher(S(k, F), len(F), S(k, O), len(O)) for k in ("acc", "xai", "mn", "imb", "vs", "vb")}
    J = [r for r in rows if any(t in r["doctype"].lower() for t in ("article", "journal", "review"))]
    C = [r for r in rows if "conference" in r["doctype"].lower() or "proceedings" in r["doctype"].lower()]
    X["journal_vs_conf"] = {k: fisher(S(k, J), len(J), S(k, C), len(C)) for k in ("acc", "xai", "mn", "vs", "imb", "vb")}
    ps = {f"fw:{k}": v["p"] for k, v in X["fw_vs_rest"].items()}
    ps.update({f"jc:{k}": v["p"] for k, v in X["journal_vs_conf"].items()})
    X["holm"] = holm(ps)
    X["trend"] = {k: dict(full=ca_trend(rows, k, YEARS), to2025=ca_trend(rows, k, YEARS[:-1]))
                  for k in ("xai", "vs", "mn", "acc", "imb")}
    X["adjusted_trend"] = {k: adjusted(rows, k) for k in ("xai", "mn", "vs", "acc", "imb")}
    X["step_2026"] = {k: step(rows, k) for k in ("xai", "mn", "vs", "acc", "imb")}
    X["holm_trend"] = holm({k: X["trend"][k]["full"]["p"] for k in ("acc", "xai", "mn", "vs")})
    X["words_by_year"] = {y: round(sum(r["words"] for r in rows if r["year"] == y) / (X["by_year"][y] or 1)) for y in YEARS}
    # joint count against independence
    px, pm, pb, pv = (S(k) / N for k in ("xai", "mn", "vb", "vs"))
    eb, es = N * px * pm * pb, N * px * pm * pv
    ob, os_ = S("jb"), S("js")
    X["independence"] = dict(broad=dict(obs=ob, exp=round(eb, 2), p_ge=round(float(poisson.sf(ob - 1, eb)), 3)),
                             strict=dict(obs=os_, exp=round(es, 2), p_ge=round(float(poisson.sf(os_ - 1, es)), 3),
                                         p0=round(float(poisson.pmf(0, es)), 3)))
    # archetypes
    prof = lambda r: (r["acc"], r["xai"], r["imb"] or r["mn"], r["soc"], r["vb"] and not r["vs"], r["vs"])  # noqa: E731
    lab = ("ACC", "XAI", "IMB", "SOC", "VALg", "VALs")
    cnt, cum, arch = Counter(map(prof, rows)), 0, []
    for p, c in cnt.most_common(12):
        cum += c
        arch.append(dict(profile="+".join(l for l, b in zip(lab, p) if b) or "none", n=c,
                         pct=round(100 * c / N, 1), cum=round(100 * cum / N, 1)))
    X["archetypes"] = dict(distinct=len(cnt), top=arch)
    top2 = [p for p, _ in cnt.most_common(2)]
    enr = lambda r: r["xai"] or r["imb"] or r["mn"] or r["soc"] or r["vs"]  # noqa: E731
    X["archetype_years"] = {y: dict(top2=share(sum(prof(r) in top2 for r in rows if r["year"] == y), X["by_year"][y] or 1),
                                    enriched=share(sum(bool(enr(r)) for r in rows if r["year"] == y), X["by_year"][y] or 1))
                            for y in YEARS}
    # profiles over six independent signals (as drawn in the profile figure)
    gen = {"Latency/real-time", "Deployment/operational"}
    p6 = lambda r: (r["acc"], bool(gen & set(r["validity_threats"].split(";"))), r["soc"], r["xai"], r["imb"] or r["mn"], r["vs"])  # noqa: E731
    c6 = Counter(map(p6, rows))
    X["profiles6"] = dict(distinct=len(c6), minimal=share(sum(c for q, c in c6.items() if not any(q[2:])), N),
                          top=[["".join("1" if b else "0" for b in q), c] for q, c in c6.most_common(20)],
                          minimal_by_year={y: share(sum(not any(p6(r)[2:]) for r in rows if r["year"] == y), X["by_year"][y] or 1)
                                           for y in YEARS})
    # five-theme intersections
    th = dict(FW="fw", XAI="xai", IDS="ids", IMB=None, SOC="soc")
    tv = lambda r, t: (r["imb"] or r["mn"]) if t == "IMB" else r[th[t]]  # noqa: E731
    X["themes"] = {"&".join(c): sum(all(tv(r, t) for t in c) for r in rows)
                   for m in range(1, 6) for c in combinations(th, m)}
    # sensitivity: frame-satisfying subset and document type strata
    def strat(sub):
        n = len(sub)
        return dict(n=n, **{k: share(S(k, sub), n) for k in ("acc", "xai", "mn", "vb", "vs", "jb", "js", "fw")}) if n else dict(n=0)
    X["sensitivity"] = dict(frame=strat([r for r in rows if has(text[r["record_id"]], DOM) and has(text[r["record_id"]], ML)]),
                            journal=strat(J), conference=strat(C), doctype_unknown=N - len(J) - len(C),
                            before_2026=strat([r for r in rows if r["year"] != "2026"]),
                            only_2026=strat([r for r in rows if r["year"] == "2026"]),
                            without_adjacent=strat([r for r in rows if dec[r["record_id"]].get("rel") not in ("1", "True", "Y")]))

    with open(out / "included.csv", "w", newline="", encoding="utf-8") as f:
        cols = list(recs[0]) + ["Firewall log/action learning", "XAI for IDS/cybersecurity", "Intrusion detection/NIDS",
                                "Imbalance and metric choice", "SOC/analyst support"]
        cols = list(dict.fromkeys(cols))
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r, x in zip(inc, rows):
            w.writerow({**r, "Firewall log/action learning": x["fw"], "XAI for IDS/cybersecurity": x["xai"],
                        "Intrusion detection/NIDS": x["ids"], "Imbalance and metric choice": x["imb"] or x["mn"],
                        "SOC/analyst support": x["soc"]})
    with open(out / "extraction.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows({k: int(v) if isinstance(v, bool) else v for k, v in r.items()} for r in rows)
    (out / "counts.json").write_text(json.dumps(dict(n_pool=N, categories={c: dict(counts[c]) for c in CATS}), indent=1),
                                     encoding="utf-8")
    (out / "numbers.json").write_text(json.dumps(X, indent=1, ensure_ascii=False), encoding="utf-8")
    return X


def clopper(k, n, a=0.05):
    return (0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1), 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k))


if __name__ == "__main__":
    x = main()
    print(json.dumps({k: x[k] for k in ("screening", "by_year", "signals", "fw_joint", "independence")}, indent=1)[:3500])
