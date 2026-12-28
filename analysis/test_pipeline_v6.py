#!/usr/bin/env python3
"""Regression test: with the June 2026 decisions the v6 pipeline must return the published numbers."""
from pathlib import Path

import pipeline_v6 as p

p.RAW = True
D = p.D
x = p.main(["--decisions", str(D / "screening_decisions_v5.csv"), "--tag", "v5_regression",
            "--records", str(D / "identified_records_v4_2.csv")])
bad = []


def eq(name, got, want):
    if got != want:
        bad.append(f"{name}: {got!r} != {want!r}")


# Values as printed in manuscript/main.tex (June 2026 text).
eq("included", x["screening"]["included"], 654)
eq("codes", x["screening"]["codes"], {"E1": 62, "E2": 40, "E8": 11})
eq("multi db", x["screening"]["multi_db"]["k"], 443)
eq("multi db pct", x["screening"]["multi_db"]["pct"], 57.8)
eq("single db", x["screening"]["single_db"], {"scopus": 202, "wos": 7, "ieee": 115})
eq("included multi", x["screening"]["included_multi_db"]["k"], 397)
eq("years", x["by_year"], {"2021": 50, "2022": 52, "2023": 84, "2024": 142, "2025": 237, "2026": 89})
for k, v in dict(acc=(296, 45.3), xai=(71, 10.9), mn=(13, 2.0), soc=(110, 16.8), vb=(325, 49.7), fw=(107, 16.4),
                 fw_strict=(15, 2.3), jb=(2, 0.3), js=(0, 0.0)).items():
    eq(k, (x["signals"][k]["k"], x["signals"][k]["pct"]), v)
eq("any metric", x["any_metric"], 376)
# The June text of RQ3 printed 439, 97, 77, 92, 29, 23, 27, 63, 80: counts of the unscreened 767 records.
# The values below are those of the June table and of the 654 included records.
eq("any model", x["any_model"], 403)
eq("no dataset", (x["no_dataset"]["k"], x["no_dataset"]["pct"]), (399, 61.0))
eq("xai&soc", (x["xai_soc"]["k"], x["xai_soc"]["pct"]), (26, 4.0))
t = x["categories"]
eq("tasks", [t["task_types"][k] for k in ("Intrusion/anomaly detection", "Malware/threat/DDoS", "Log/event analysis",
                                          "Attack/traffic classification")], [403, 202, 206, 49])
eq("models", [t["model_families"][k] for k in ("Transformer/BERT/attention", "LLM/GPT", "Random forest", "XGBoost",
              "Graph (GNN/GCN/GAT)", "Federated learning", "CNN", "RNN/LSTM/GRU")], [85, 68, 88, 28, 21, 25, 54, 77])
eq("metrics", [t["metrics"][k] for k in ("Precision", "Recall/sensitivity", "F1 (generic)", "MCC",
               "Per-class/minority recall", "PR-AUC/AUPRC", "Balanced accuracy")], [100, 124, 111, 6, 5, 3, 1])
eq("macro-F1", t["metrics"].get("Macro-F1", 0), 0)
eq("shap/lime", (t["xai_methods"]["SHAP"], t["xai_methods"]["LIME"]), (14, 7))
eq("smote/imb", (t["imbalance_handling"]["SMOTE"], t["imbalance_handling"]["Imbalance (named)"]), (12, 34))
eq("validity", [t["validity_threats"][k] for k in ("Latency/real-time", "Deployment/operational",
                "Reproducibility/artifacts", "Data/temporal leakage", "External/cross-dataset validation",
                "Dataset shift/concept drift", "Temporal validation")], [206, 163, 40, 9, 6, 7, 1])
f = x["fw_vs_rest"]
eq("fw acc", (f["acc"]["a"], f["acc"]["c"], f["acc"]["OR"], round(f["acc"]["p"], 4)), (65, 231, 2.12, 0.0006))
eq("fw mn", (f["mn"]["OR"], round(f["mn"]["p"], 3)), (3.3, 0.046))
eq("fw vs", (f["vs"]["a"], f["vs"]["c"], f["vs"]["OR"], round(f["vs"]["p"], 3)), (4, 55, 0.35, 0.041))
eq("fw xai", (f["xai"]["OR"], round(f["xai"]["p"], 2)), (1.17, 0.61))
tr = x["trend"]
eq("trend", [tr[k]["full"]["z"] for k in ("xai", "vs", "mn")], [5.97, 3.07, 1.67])
eq("trend25", [tr[k]["to2025"]["z"] for k in ("xai", "vs", "mn")], [4.88, 2.27, 0.93])
i = x["independence"]
eq("indep", (i["broad"]["exp"], round(i["broad"]["p_ge"], 2), i["strict"]["exp"], round(i["strict"]["p0"], 2)),
   (0.70, 0.16, 0.13, 0.88))
a = x["archetypes"]
eq("arch", (a["distinct"], [q["pct"] for q in a["top"][:4]], a["top"][3]["cum"]), (39, [20.6, 17.3, 16.7, 10.6], 65.1))
eq("arch years", (round(x["archetype_years"]["2021"]["top2"]["pct"]), round(x["archetype_years"]["2025"]["top2"]["pct"]),
                  round(x["archetype_years"]["2021"]["enriched"]["pct"]), round(x["archetype_years"]["2025"]["enriched"]["pct"])),
   (50, 31, 22, 42))
eq("frame", (x["sensitivity"]["frame"]["n"], x["sensitivity"]["frame"]["acc"]["pct"], x["sensitivity"]["frame"]["xai"]["pct"],
             x["sensitivity"]["frame"]["mn"]["pct"], x["sensitivity"]["frame"]["vb"]["pct"], x["sensitivity"]["frame"]["fw"]["k"]),
   (588, 46.6, 11.2, 1.9, 50.3, 98))
eq("strata n", (x["sensitivity"]["journal"]["n"], x["sensitivity"]["conference"]["n"]), (56, 346))
# Logistic solver: with one binary predictor the estimate is the log odds ratio of the 2 x 2 table.
xx = p.np.array([[1, 1]] * 30 + [[1, 0]] * 70, float)
yy = p.np.array([1] * 12 + [0] * 18 + [1] * 14 + [0] * 56, float)
bb, ss = p.logit(xx, yy)
eq("logit", (round(p.math.exp(bb[1]), 6), round(ss[1], 6)),
   (round((12 * 56) / (18 * 14), 6), round(p.math.sqrt(1 / 12 + 1 / 18 + 1 / 14 + 1 / 56), 6)))
print("REGRESYON", "GECTI" if not bad else f"{len(bad)} FARK")
print("\n".join(bad))
