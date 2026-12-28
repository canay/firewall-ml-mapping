# firewall-ml-mapping

Data, protocol, and code of the systematic mapping

> **Beyond Accuracy in Machine Learning for Firewall and Security Logs: A Systematic Mapping of Explainability, Class Imbalance, and Operational Validity.**
> Özkan Canay, Halil Arslan, Sinan İlyas, Hüseyin Alp Erdem.

The mapping covers records from 2021 to 2026 in Web of Science, Scopus, and IEEE Xplore (last search 27 December 2026).
It identified 1,065 unique records, included 793, and coded the full texts of 112 firewall-anchored records.

## Contents

| Path | Content |
|---|---|
| `data/identified_records.csv` | All 1,065 identified records with search round, databases, year, DOI, title, venue, and document type |
| `data/screening_decisions.csv` | Decision, exclusion code, and deciding step for every record, with the labels and reasons of both readings |
| `data/reference_sample_human_screening.csv` | Independent decisions of two authors for 75 records and their consensus |
| `data/included_records_codes.csv` | Tasks, data sources, models, metrics, and reporting signals of the 793 included records |
| `data/rare_signal_codes.csv` | First reading, second reading, and final code of the rare signals, with the quoted passage |
| `data/rare_signal_agreement.json` | Agreement of the readings and the settlement of differences |
| `data/fulltext_status.csv` | The 132 firewall-anchored records and whether the full text was read |
| `data/fulltext_codes.csv` | Final codes of the 112 full texts |
| `data/fulltext_codes_coder1.json`, `data/fulltext_codes_coder2.json` | Independent codes of the two coders with quotations |
| `data/fulltext_disagreements.json`, `data/fulltext_agreement.json`, `data/fulltext_corrections.json` | Differences, agreement per item, and corrections made after the check of the enforced-action studies |
| `data/numbers.json`, `data/census.json` | Every count, rate, interval, and test reported in the paper |
| `data/search_queries.txt` | Complete queries of both search rounds |
| `data/search_test.tsv`, `data/search_test.json` | Test of the queries: works that cite two source papers of firewall log classification, the code of each work, and the share that the queries had returned |
| `data/model_check.json` | Check of a random sample of decisions and codes by models that had not made them |
| `data/author_review.csv` | The 29 items on which the check differed and their settlement by the authors |
| `protocol/` | Review protocol, screening protocol, full-text codebook, changes to the protocol with their reasons, and the instructions given to the language models |
| `raw_answers/` | Raw answers of the language models (identifiers, codes, short reasons, and quotations) |
| `analysis/` | Code of the analysis, the tables, and the figures |
| `prisma_2020_checklist.md` | Completed PRISMA 2020 checklist |
| `SHA256SUMS` | Checksums of all files |

## Signals

`explainability`, `minority_aware_metric`, `validity_check` (leakage, time order, other source, or drift), and `shared_code_or_data` were coded in two passes over every record.
`accuracy`, `imbalance_handling_signal`, and `security_operations` come from a pattern dictionary. Definitions are in `protocol/model_instructions.md` and in the paper.

## What is not here

Abstracts, database exports, and full texts are not redistributed because the terms of the providers do not allow it.
With the queries in `data/search_queries.txt` and institutional access, the exports can be repeated. The scripts then expect the abstracts in the column `abstract` of the record files.

## License

Code: MIT License (see `LICENSE`). Data and documentation: CC BY 4.0. Titles, DOIs, and venue names are bibliographic facts and remain the property of their publishers where applicable.
