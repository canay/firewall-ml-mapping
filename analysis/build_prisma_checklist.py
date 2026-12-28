#!/usr/bin/env python3
"""PRISMA 2020 checklist of the mapping. Section, table, and figure numbers are read from manuscript/main.aux, so the list follows the text.
Output: supplementary/prisma_2020_checklist.md"""
import re

import pipeline_v6 as p

AUX = (p.ROOT / "manuscript/main.aux").read_text(encoding="utf-8", errors="replace")
NUM = {m[1]: m[2] for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{(?:\{)?([^{}]*)\}", AUX)}
ITEMS = [
    ("1", "Title", "Reported", "Title names a systematic mapping"),
    ("2", "Abstract", "Reported", "Abstract gives sources, last search date, numbers of records and studies, main results, and a limitation; funding and registration are stated in the text and not in the abstract"),
    ("3", "Rationale", "Reported", "Section @sec:intro and Section @sec:related"),
    ("4", "Objectives", "Reported", "Section @sec:intro, RQ1 to RQ5"),
    ("5", "Eligibility criteria", "Reported", "Section @sec:screening, Table @tab:criteria"),
    ("6", "Information sources", "Reported", "Section @sec:search with the dates of both rounds"),
    ("7", "Search strategy", "Reported", "Section @app:search, Table @tab:queries; complete strings in data/search_queries.txt; test of the queries in Section @sec:search"),
    ("8", "Selection process", "Reported", "Section @sec:screening, Table @tab:stages; two readings by one language model, a third session, and human consensus for 75 records"),
    ("9", "Data collection process", "Reported", "Section @sec:coding and Section @sec:fulltext, Table @tab:stages"),
    ("10a", "Data items: outcomes", "Reported", "Table @tab:signals and Section @app:items"),
    ("10b", "Data items: other variables", "Reported", "Section @sec:coding; task, data source, model family, year, document type"),
    ("11", "Study risk of bias assessment", "Not applicable", "Section @sec:protocol states why no rating was given; the full-text codes describe the evaluation of each study"),
    ("12", "Effect measures", "Reported", "Section @sec:analysis; rates with intervals, odds ratios"),
    ("13a", "Synthesis: eligibility for each synthesis", "Reported", "Section @sec:analysis and Section @sec:fulltext"),
    ("13b", "Synthesis: data preparation", "Reported", "Section @sec:search (completion of missing abstracts and keywords) and Section @sec:coding"),
    ("13c", "Synthesis: display of results", "Reported", "Section @sec:results, tables and figures"),
    ("13d", "Synthesis: methods", "Reported", "Section @sec:analysis; descriptive synthesis without pooling"),
    ("13e", "Synthesis: heterogeneity", "Reported", "Section @sec:analysis; contrasts by year, firewall anchoring, and document type"),
    ("13f", "Synthesis: sensitivity analyses", "Reported", "Section @sec:analysis and Section @sec:robust"),
    ("14", "Reporting bias assessment", "Partly reported", "Section @sec:fulltext compares obtained and missing full texts; Section @sec:evidence discusses omissions of the indexed text"),
    ("15", "Certainty assessment", "Reported", "Table @tab:confidence gives the confidence for each principal finding with its main reason"),
    ("16a", "Study selection: results", "Reported", "Section @sec:screening, Fig. @fig:prisma"),
    ("16b", "Study selection: excluded studies", "Reported", "data/screening_decisions.csv lists every excluded record with its code and reason"),
    ("17", "Study characteristics", "Reported", "Section @sec:composition and Table @tab:action; all included records in data/included_records_codes.csv"),
    ("18", "Risk of bias in studies", "Not applicable", "See item 11; evaluation practices of single studies in data/fulltext_codes.csv"),
    ("19", "Results of individual studies", "Reported", "Table @tab:action; codes of all records and full texts in the data folder"),
    ("20a", "Syntheses: characteristics", "Reported", "Section @sec:composition and Section @sec:census"),
    ("20b", "Syntheses: statistical results", "Reported", "Section @sec:practices to Section @sec:census, Table @tab:rates"),
    ("20c", "Syntheses: heterogeneity", "Reported", "Section @sec:time and Section @sec:fwindexed, Fig. @fig:contrasts"),
    ("20d", "Syntheses: sensitivity analyses", "Reported", "Section @sec:robust, Table @tab:rates"),
    ("21", "Reporting biases", "Partly reported", "Section @sec:fulltext and Section @sec:limitations"),
    ("22", "Certainty of evidence", "Reported", "Table @tab:confidence"),
    ("23a", "Discussion: interpretation", "Reported", "Section @sec:meaning to Section @sec:relation"),
    ("23b", "Discussion: limitations of the evidence", "Reported", "Section @sec:fwdisc and Section @sec:evidence"),
    ("23c", "Discussion: limitations of the review process", "Reported", "Section @sec:limitations"),
    ("23d", "Discussion: implications", "Reported", "Section @sec:checklist and Section @sec:conclusion"),
    ("24a", "Registration", "Reported", "Section @sec:protocol states that the review was not registered"),
    ("24b", "Protocol", "Reported", "protocol/review_protocol.md"),
    ("24c", "Amendments", "Reported", "Section @sec:screening and protocol/protocol_changes.md"),
    ("25", "Support", "Reported", "Funding statement"),
    ("26", "Competing interests", "Reported", "Declaration of competing interest"),
    ("27", "Availability of data, code, and other materials", "Reported", "Data and code availability statement"),
]


def main():
    out = ["# PRISMA 2020 checklist", "", "Items follow Page et al. (2021), https://doi.org/10.1136/bmj.n71. Section, table, and figure numbers refer to the manuscript;",
           "file names refer to this repository.", "", "| Item | Topic | Status | Location |", "|---|---|---|---|"]
    for n, a, s, w in ITEMS:
        w = re.sub(r"@([a-z]+:[A-Za-z]+)", lambda m: NUM[m[1]], w)
        out.append(f"| {n} | {a} | {s} | {w} |")
    f = p.ROOT / "supplementary/prisma_2020_checklist.md"
    f.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(len(ITEMS), "madde ->", f.name)


if __name__ == "__main__":
    main()
