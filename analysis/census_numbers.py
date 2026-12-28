#!/usr/bin/env python3
"""Every number of the full-text census: rates, abstract-to-full-text recall, calibrated corpus rates, design profile.

usage: census_numbers.py        reads screening/fulltext_census/final.json and data/processed/v6/extraction.csv,
                                writes data/processed/v6/census.json and data/processed/v6/fulltext_codes.csv
"""
import csv
import json
import random
import statistics
from collections import Counter

import pipeline_v6 as p

HERE = p.ROOT / "screening" / "fulltext_census"
V = p.D / "v6"


def share(k, n):
    return p.share(k, n)


def main():
    fin = json.loads((HERE / "final.json").read_text(encoding="utf-8"))
    for k, c in json.loads((HERE / "corrections.json").read_text(encoding="utf-8")).items():  # verified against the paper, see reasons there
        next(r for r in fin if r["id"] == k).update(c["set"])
    ext = {r["record_id"]: r for r in csv.DictReader(open(V / "extraction.csv", encoding="utf-8"))}
    fw = [k for k, r in ext.items() if r["fw"] == "1"]
    for r in fin:
        assert all(r[k] is not None for k in r if k not in ("id",)), r["id"]
        r["mn"] = r["mn_sum"] or r["mn_class"]
        r["vs"] = r["split_time"] or r["split_ext"] or r["leak"] or r["drift"]
        r["shift"] = r["split_time"] or r["split_ext"]
        r["year"] = ext[r["id"]]["year"]
    X = dict(sought=len(fw), read=len(fin), not_retrieved=sorted(set(fw) - {r["id"] for r in fin}))
    X["role"] = Counter(r["role"] for r in fin)
    X["object"] = Counter(r["fw"] for r in fin)
    E = [r for r in fin if r["role"] == "E"]
    n = len(E)
    X["evaluated"] = n
    X["object_eval"] = Counter(r["fw"] for r in E)
    items = ["data_uci", "data_own", "data_bench", "data_gen", "data_none", "dist", "acc", "mn_sum", "mn_class", "mn", "cm", "imb", "xai", "xai_rank",
             "xai_use", "split_time", "split_ext", "split_none", "leak", "drift", "shift", "vs", "lat", "dep", "code", "data_open", "lim"]
    X["rates"] = {k: share(sum(bool(r[k]) for r in E), n) for k in items}
    A = [r for r in E if r["fw"] == "A"]
    X["action"] = dict(n=len(A), rates={k: share(sum(bool(r[k]) for r in A), len(A)) for k in items})
    X["groups"] = {q: dict(n=len(s), rates={k: share(sum(bool(r[k]) for r in s), len(s)) for k in items}) for q in "ATWRN" for s in [[r for r in E if r["fw"] == q]]}
    U = [r for r in A if r["data_uci"]]
    X["uci_checks"] = {k: sum(bool(r[k]) for r in U) for k in ("leak", "shift", "mn", "xai", "dist")}
    acc = [max(v for v in r["acc_best"] if v is not None) for r in U if any(v is not None for v in r["acc_best"])]
    X["uci"] = dict(n=len(U), share_of_action=share(len(U), len(A)), acc_n=len(acc), acc_min=min(acc), acc_max=max(acc),
                    acc_median=round(statistics.median(acc), 3), ge99=sum(v >= 99 for v in acc), all_uses=sum(r["data_uci"] for r in E))
    aacc = [max(v for v in r["acc_best"] if v is not None) for r in A if any(v is not None for v in r["acc_best"])]
    X["action_acc"] = dict(n=len(aacc), ge99=sum(v >= 99 for v in aacc), median=round(statistics.median(aacc), 3))
    joint = [r["id"] for r in E if r["xai"] and r["mn"] and r["vs"]]
    X["joint_full"] = dict(ids=joint, share=share(len(joint), n))
    X["none_full"] = share(sum(not (r["xai"] or r["mn"] or r["vs"]) for r in E), n)
    X["by_period"] = {}
    for lab, sub in (("to2025", [r for r in E if r["year"] != "2026"]), ("2026", [r for r in E if r["year"] == "2026"])):
        X["by_period"][lab] = dict(n=len(sub), **{k: share(sum(bool(r[k]) for r in sub), len(sub)) for k in ("acc", "mn", "mn_sum", "xai", "vs", "leak", "dist", "imb")})
    # abstract signal against full text, same definition; explained models only
    M = {"acc": "acc", "mn": "mn", "imb": "imb", "xai": "xai", "vs": "vs"}  # same definitions at both levels
    cal, rng = {}, random.Random(7)
    N = len(ext)
    for a, f in M.items():
        pr = [(ext[r["id"]][a] == "1", bool(r[f])) for r in E]
        tp, fp, fn, tn = (sum(x == y for x in pr) for y in ((True, True), (True, False), (False, True), (False, False)))
        corp = sum(r[a] == "1" for r in ext.values()) / N

        def corrected(q):
            t, u, v, w = (sum(x == y for x in q) for y in ((True, True), (True, False), (False, True), (False, False)))
            if t + v == 0 or u + w == 0 or t == 0:
                return None
            se, sp = t / (t + v), w / (u + w)
            return min(1.0, max(0.0, (corp + sp - 1) / (se + sp - 1))) if se + sp > 1.02 else None

        boot = sorted(b for b in (corrected([pr[rng.randrange(n)] for _ in range(n)]) for _ in range(4000)) if b is not None)
        c = corrected(pr)
        cal[a] = dict(full_item=f, tp=tp, fp=fp, fn=fn, tn=tn, abstract=share(tp + fp, n), full=share(tp + fn, n),
                      recall=share(tp, tp + fn) if tp + fn else None, ratio=round((tp + fn) / (tp + fp), 1) if tp + fp else None,
                      corpus_abstract=round(100 * corp, 1), corpus_corrected=None if c is None else round(100 * c, 1),
                      ci=[round(100 * boot[int(.025 * len(boot))], 1), round(100 * boot[int(.975 * len(boot))], 1)] if boot else None, boot_n=len(boot))
    X["calibration"] = cal
    agr = json.loads((HERE / "agreement.json").read_text(encoding="utf-8"))
    X["agreement"] = dict(items=len(agr), records=len(fin), decisions=len(agr) * len(fin),
                          overall=round(1 - len(json.loads((HERE / "disagreements.json").read_text(encoding="utf-8"))) / (len(agr) * len(fin)), 3),
                          kappa={k: v["kappa"] for k, v in agr.items()})
    X["settled"] = Counter(v for r in fin for v in r["by"].values())
    (V / "census.json").write_text(json.dumps(X, indent=1, ensure_ascii=False), encoding="utf-8")
    cols = ["id", "year", "role", "fw"] + items + ["acc_best", "models", "data_name"]
    with open(V / "fulltext_codes.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in fin:
            w.writerow({k: (int(r[k]) if isinstance(r[k], bool) else " | ".join(str(z) for z in r[k]) if isinstance(r[k], list) else r[k]) for k in cols})
    return X


if __name__ == "__main__":
    X = main()
    S = lambda s: f"{s['k']}/{s['n']} {s['pct']} {s['ci']}"  # noqa: E731
    print("aranan", X["sought"], "okunan", X["read"], "rol", dict(X["role"]), "nesne", dict(X["object"]), "degerlendirilen", X["evaluated"], dict(X["object_eval"]))
    for k, v in X["rates"].items():
        print(f"  {k:10s} {S(v):28s} eylem {S(X['action']['rates'][k])}")
    print("UCI", X["uci"], "eylem dogruluk", X["action_acc"])
    print("ortak", X["joint_full"], "hicbiri", X["none_full"])
    print("donem", {a: {k: (v if k == "n" else v["pct"]) for k, v in b.items()} for a, b in X["by_period"].items()})
    for k, v in X["calibration"].items():
        print("  kalibrasyon", k, {a: (b if not isinstance(b, dict) else S(b)) for a, b in v.items()})
    print("uyusma", X["agreement"]["overall"], X["agreement"]["decisions"], dict(X["settled"]))
