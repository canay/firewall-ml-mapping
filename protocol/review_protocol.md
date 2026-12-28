# Review protocol, version 0.1

Published as written on 17 May 2026 and edited until 29 May 2026; only one internal file path was removed. Later changes: `protocol_changes.md`.

Title: Firewall and Security Log Machine Learning Beyond Accuracy: Action Prediction, Explainability, Class Imbalance, and Operational Validity.

Protocol version: v0.1 (draft).
Last update: 2026-05-17.
Lead reviewer: O. Canay.
Status: planning. No screening decisions are finalized in this version.

## 1. Background and rationale

Firewall, security event, and intrusion detection logs are the operational backbone of perimeter and east-west defense. The 2021-2026 indexed literature contains a large volume of machine learning studies that report high headline accuracy on public benchmarks (UNSW-NB15, CIC-IDS, NSL-KDD, etc.), yet preliminary indexed-search counts on the WoS + Scopus screening pool (2095 unique records after deduplication, 1284 broad candidates) suggest that the joint reporting of direct firewall/action learning, explainability, imbalance-aware metrics, and analyst-facing operational validity is sparse. Intersection counts in the screening pool: Firewall log/action learning ∩ XAI for IDS/cybersecurity = 1; ∩ Imbalance and metric choice = 3; ∩ SOC/analyst support = 4. These intersection signals motivate the gap-oriented framing of this review.

This protocol governs the systematic identification, screening, coding, and synthesis of indexed studies that address machine learning over firewall logs, security event logs, and intrusion detection logs, with emphasis on explainability, class imbalance, and operational validity.

## 2. Objectives

The review has three coordinated objectives.

Objective 1. Map the 2021-2026 indexed literature on machine learning for firewall and security logs by task, data source, model family, and evaluation design.

Objective 2. Characterize how often included studies jointly report explainability practice, imbalance-aware metric choice, and operational validity dimensions (leakage and proxy variables, temporal validation, external validation, deployability, analyst-facing artifacts).

Objective 3. Translate observed gaps into a reporting checklist that a future firewall/security-log ML study can adopt to improve scientific credibility and operational relevance.

## 3. Research questions

RQ1. Tasks. Which cybersecurity log-learning tasks are studied in 2021-2026 indexed literature, and what fraction involve direct firewall log/action learning rather than generic intrusion detection on public benchmarks?

RQ2. Data and context. Which data sources are used (public IDS benchmarks, firewall logs, traffic logs, SOC alert logs, SIEM event logs, real or enterprise or industrial logs), and how is data provenance reported?

RQ3. Models. Which model families dominate (Random Forest, XGBoost, LightGBM, CatBoost, deep learning, graph models, federated learning, GAN-based augmentation, transformer or BERT-style), and how are they selected?

RQ4. Explainability. How are SHAP, LIME, and other XAI methods used, and how often are explanations tied to analyst or SOC workflows rather than only to feature-importance plots?

RQ5. Class imbalance and metrics. How often do studies address imbalance through macro-F1, balanced accuracy, per-class recall, MCC, PR-AUC, or explicit minority-class reporting, instead of accuracy or weighted-F1 only?

RQ6. Operational validity. How often do studies discuss leakage, proxy variables, temporal validation, external validation, dataset shift, reproducibility artifacts, latency, and deployability?

## 4. Reporting standard

The review follows PRISMA 2020. Search counts, deduplication, screening decisions, full-text assessment results, and inclusion outcomes are reported through the standard four-stage PRISMA 2020 flow (Identification, Screening, Eligibility, Inclusion). Item-level adherence is recorded against the PRISMA 2020 checklist in the manuscript appendix.

The protocol and codebook are registered on the Open Science
Framework before the synthesis is finalised. Registration is
retrospective relative to the pilot calibration sample, and this
timing is disclosed in the manuscript and in
`PROTOCOL_DEVIATIONS.md`. The registration identifier is inserted
at submission.

## 5. Eligibility criteria

The criteria apply at three levels: query-level filters embedded in the database queries, title or abstract screening, and full-text assessment.

Inclusion.

1. Indexed in Web of Science Core Collection or Scopus.
2. Publication year 2021 to 2026.
3. Language: English.
4. Document type: Article, Review, or Proceedings Paper (Scopus: ar, re, cp).
5. Topic: machine learning, deep learning, or related data-driven classification or prediction applied to firewall logs, security event logs, IDS or NIDS data, SIEM alerts, SOC analyst workflows, or directly related cybersecurity log streams.
6. Reports at least one of: model results, evaluation metrics, explainability artifacts, imbalance handling, or operational deployment discussion.

Exclusion.

E1. Non-cybersecurity application domain.
E2. No machine learning, deep learning, or data-driven analytic component.
E3. Editorials, posters, abstracts only, retracted records, errata.
E4. Non-English text.
E5. Inaccessible metadata or missing abstract that prevents topical assessment, and no retrievable full text.
E6. Duplicate record after WoS or Scopus DOI and title harmonization.
E7. Studies on firewall device configuration, policy verification, or formal methods without a learning component.
E8. Pure survey or review without primary methodological extraction relevant to the coding schema, unless it directly addresses Objective 1 or 2.

## 6. Information sources

Two indexed databases are searched: Web of Science Core Collection
and Scopus. The raw exports are stored under
`data/raw_exports/` with a manifest that records the export date and
the sha256 of each file. The export format target is tab-separated
plain text where the database UI supports it (Web of Science offers
this directly); where the database UI does not support tab-separated
export the records are downloaded in comma-separated CSV with the
abstract field included, and a downstream script normalises the
file to a tab-separated form before merge.

Discovery aids were used privately during scoping. Every reference
they surfaced was independently verified by DOI before use and is
cited as an ordinary reference. They are not counted as an indexed
database, are not reported as an information source, and do not enter
the PRISMA flow.

IEEE Xplore and the ACM Digital Library are not searched in version
0.1 of the protocol. Scopus indexes a substantial share of in-scope
IEEE conference and journal content, which partially mitigates the
IEEE omission. A drafted IEEE Xplore query is retained in
`docs/SEARCH_QUERIES_v2.md` Section 3 for a possible revision round.
Both restrictions are recorded as limitations in Section 17.

## 7. Search strategy

The strategy is built around three thematic blocks that are combined with Boolean OR at the outer level: firewall and security log learning, XAI applied to IDS or cybersecurity, and imbalance or metric reporting in network intrusion detection or security log domains.

Web of Science query.

```
TS=(
  (
    ("firewall log*" OR "firewall traffic" OR "network security log*"
     OR "security event log*" OR "threat log*")
    AND
    ("machine learning" OR "deep learning" OR classification
     OR prediction OR "action prediction")
  )
  OR
  (
    ("network intrusion detection" OR "intrusion detection system*"
     OR NIDS OR cybersecurity)
    AND
    ("explainable artificial intelligence" OR "explainable AI"
     OR XAI OR SHAP OR LIME)
  )
  OR
  (
    ("network intrusion detection" OR "security log*" OR "firewall log*")
    AND
    ("class imbalance" OR "imbalanced classification"
     OR "macro-F1" OR "balanced accuracy")
  )
)
AND PY=(2021-2026)
AND LA=(English)
AND DT=(Article OR Review OR "Proceedings Paper")
```

Scopus query.

```
TITLE-ABS-KEY (
  (
    ("firewall log*" OR "firewall traffic" OR "network security log*"
     OR "security event log*" OR "threat log*")
    AND
    ("machine learning" OR "deep learning" OR classification
     OR prediction OR "action prediction")
  )
  OR
  (
    ("network intrusion detection" OR "intrusion detection system*"
     OR NIDS OR cybersecurity)
    AND
    ("explainable artificial intelligence" OR "explainable AI"
     OR XAI OR SHAP OR LIME)
  )
  OR
  (
    ("network intrusion detection" OR "security log*" OR "firewall log*")
    AND
    ("class imbalance" OR "imbalanced classification"
     OR "macro-F1" OR "balanced accuracy")
  )
)
AND PUBYEAR > 2020 AND PUBYEAR < 2027
AND LANGUAGE (english)
AND ( DOCTYPE (ar) OR DOCTYPE (re) OR DOCTYPE (cp) )
```

A drafted IEEE Xplore query in the Command Search syntax is retained
in `docs/SEARCH_QUERIES_v2.md` Section 3 but was not executed in this
version of the protocol. The rationale for not searching IEEE Xplore
is given in Section 6, and the restriction is recorded as a
limitation in Section 17.

The complete cleaning recipe and per-database export settings
(field selection, abstract inclusion, tab-separated where available,
CSV otherwise) are documented in `docs/SEARCH_QUERIES_v2.md`.

After the included set is finalised, forward and backward citation
searching (snowballing) is applied to every included study. Backward
snowballing scans reference lists; forward snowballing uses Crossref
and Scopus citation links. Records surfaced this way re-enter
screening through the same eligibility criteria and the same
two-layer Stage 2 procedure, and they are reported in the PRISMA
2020 other-methods identification arm, separately from the database
records.

## 8. Records and deduplication

Identified records.

- WoS raw records: 1066.
- Scopus raw records: 2006.
- Raw total: 3072.
- Unique records after DOI and title normalization: 2095.
- Records present in both databases: 975.
- Records with broad-relevance flag from the keyword screening rule: 1284.

Deduplication rule: lowercased title token normalization, DOI canonicalization, exact match on DOI or title takes precedence; ambiguous cases resolved manually during eligibility screening.

Indexed counts have already been reproduced and stored in an internal file and re-verified for v0.1 of this protocol.

## 9. Screening process

Stage 1. Identification. WoS and Scopus exports are imported, harmonized to a single schema, deduplicated by DOI and normalized title. Output: `data/processed/identified_records.csv` (placeholder, to be produced).

Stage 2. Title and abstract screening. Each record is scored against the inclusion and exclusion criteria using title, abstract, and keyword fields. Two layers are applied. Layer 2A is a rule-based pre-screen that auto-excludes only high-confidence cases (doctype invalid, retracted or editorial markers, missing abstract, configuration-only without any ML term). Layer 2B is an LLM-assisted classification of the remaining records into `include`, `exclude`, or `unclear` with a structured rationale, an evidence snippet, and the closest matching exclusion code (E1 to E8) when applicable. A human reviewer audits a stratified random 10 percent sample of the LLM decisions plus all `unclear` records; agreement is measured with Cohen's kappa against a 0.70 minimum threshold. Disagreements are adjudicated by the human reviewer and fed back into a revised prompt or codebook update. Output: `data/processed/screened_records.csv` with `auto_decision`, `auto_reason`, `llm_decision`, `llm_reason`, `llm_rationale`, `llm_evidence`, `audit_decision`, `audit_reason`, and the final `screen_decision`.

Stage 3. Full-text assessment. For records advanced from screening, full text is retrieved where possible. Records flagged `unclear` are also assessed at this stage. Output: `data/processed/fulltext_assessment.csv` with reason codes (E1–E8 above).

Stage 4. Inclusion. Final included studies are recorded in `data/processed/included_studies.csv` and coded using the codebook in `screening/CODEBOOK.md`.

Reviewer count and LLM assistance. For v0.1 the review uses LLM-assisted title and abstract screening (Stage 2 Layer 2B) with single-human audit on a stratified 10 percent random sample plus all `unclear` LLM decisions. Cohen's kappa is computed on the audited sample with a 0.70 minimum threshold. If kappa falls below the threshold the prompt is revised, the LLM pass is rerun, and the audit is repeated. The manuscript will explicitly disclose LLM model, prompt, deterministic settings, and audit outcomes. Full procedure is in `docs/LLM_SCREENING_PROTOCOL.md`.

## 10. Data extraction and coding

Extraction is performed in two passes. Pass 1 captures bibliographic metadata. Pass 2 captures methodological coding aligned with the codebook (`screening/CODEBOOK.md`). Each pass writes to `data/processed/coded_studies.csv`. Fields, value sets, and coder rules are defined in the codebook.

## 11. Risk of bias and validity

Because this review synthesizes methodological practice rather than treatment effects, traditional ROB tools (Cochrane, ROBINS) do not apply. Instead, each included study is appraised on the operational-validity dimensions in RQ6, which together form a study-level credibility profile. The profile is descriptive and is not used to exclude studies.

## 12. Synthesis approach

The synthesis is structured around the six RQs.

RQ1 to RQ3 are reported through descriptive frequency, proportion, and cross-tabulation. RQ4 to RQ6 are reported through count-and-proportion summaries plus intersection maps that show how often two or three reporting dimensions co-occur. No meta-analysis of effect sizes is performed because the unit of synthesis is methodological practice, not a homogeneous outcome. Where applicable, indicative ranges of reported metrics are quoted only to characterize the literature, not to claim comparative performance.

## 13. Outputs

Figures: see `figures/FIGURE_PLAN.md`.
Tables: see `tables/TABLE_PLAN.md`.
Coded study tables: `data/processed/coded_studies.csv`.
PRISMA flow diagram: `figures/fig_prisma_flow.*`.

## 14. Reproducibility

All scripts that perform deduplication, screening, coding aggregation, and figure or table generation are placed in `analysis/` and are versioned together with the protocol. Each script writes to a versioned output directory and emits a short manifest with input hashes, software versions, and a timestamp.

## 15. Deviations from the protocol

Any deviation from this protocol after data extraction begins is logged in `screening/PROTOCOL_DEVIATIONS.md` with date, scope, rationale, and impact on the affected RQ.

## 16. Ethics and data

No human subjects. All records are bibliographic metadata. Where full text is restricted, only metadata are used. Raw firewall data under `data/raw/` are out of scope for this review.

## 17. Limitations to declare in the manuscript

L1. Two databases (WoS, Scopus). IEEE Xplore, the ACM Digital Library, and arXiv are not searched in this version of the protocol. Scopus indexes a substantial share of in-scope IEEE conference and journal content, which partially mitigates the IEEE omission; a targeted IEEE Xplore search is deferred to a revision round if requested.
L2. English-only language filter.
L3. LLM-assisted Stage 2 screening with single-human audit on a stratified 10 percent sample and on all `unclear` LLM decisions. The LLM is treated as a non-independent reviewer; agreement metrics are reported but inter-rater claims are limited to human-vs-LLM kappa, not human-vs-human.
L4. Time window 2021-2026; older foundational works are cited narratively, not coded.
L5. Heterogeneous reporting in primary studies may force conservative coding for several RQ6 items.
L6. Stage 4 coding remains human only in v0.1; LLM assistance at Stage 4 would require a separate protocol amendment.

## 18. Timeline and milestones

M1. Protocol, codebook, figure plan, table plan: 2026-05-17 (this version).
M2. PRISMA Identification and Screening counts locked: target +2 weeks.
M3. Full-text assessment completed for advanced records: target +5 weeks.
M4. Coded studies CSV finalized: target +7 weeks.
M5. Manuscript draft v0.1: target +10 weeks.

Milestone dates are working targets, not contractual commitments.
