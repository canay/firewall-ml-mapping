# Title and abstract screening protocol: machine learning for firewall and security logs, 2021 to 2026

Status: revision 2, 27 December 2026 (amendments in Section 6). The eligibility criteria and the exclusion codes are those of the review protocol (`screening/REVIEW_PROTOCOL.md`, Section 5) as applied in June 2026 and reported in the manuscript. The boundary rules in Section 4 are those given to both human coders before the June 2026 consensus session, or they restate how the June 2026 screening applied a code. No criterion was changed for the December 2026 update search.

## 1. Review question

How do studies published from 2021 to 2026 that apply machine learning to firewall logs, security event logs, and related cybersecurity log streams report explainability, class imbalance and metric choice, and operational validity?

## 2. Include when all of the following hold

- I1, topic (core). Machine learning, deep learning, or a related data-driven analytic method is applied to, or validated on, at least one of: firewall logs, firewall traffic, or firewall rule data; security event logs or SIEM logs; intrusion detection (IDS or NIDS) data, including network traffic analyzed for attacks; security operations center (SOC) alerts; system or application logs analyzed for security or for anomalies (rule B5); or a directly related cybersecurity log stream.
- I2, codable content (core). The record reports at least one of: model results, evaluation metrics, explainability artifacts, imbalance handling, or operational deployment or implementation detail.
- I3. Published 2021 to 2026, in English, as an article, a review, or a proceedings paper. The database filters already enforce this; do not exclude on I3 unless the record itself contradicts it.

Explainability, imbalance handling, minority-aware metrics, and operational validity are outcomes that the review measures. Their absence is never a reason to exclude a record.

## 3. Exclusion codes, in checking order

- E1. Application domain outside the review: the task is not cybersecurity, or it is security-related but does not concern log, alert, network traffic, intrusion, or firewall data.
- E2. No machine learning, deep learning, or data-driven analytic component (for example only policy, architecture, tool installation, questionnaire, or theory).
- E3. Editorial, poster, preface, abstract-only item, retracted record, or erratum.
- E4. Non-English text.
- E5. Inaccessible metadata or missing abstract that prevents topical assessment.
- E6. Duplicate record (handled before screening).
- E7. Firewall device configuration, policy verification, or formal methods without a learning component.
- E8. General review, survey, or overview without codable methodological detail.

## 4. Boundary rules

- B1, tool integration. When a tool-integration, platform, or architecture study concretely runs a data-driven detection or analysis component and reports it, include the record. When it only presents the product, the tool chain, or the architecture, exclude it with E2.
- B2, reviews. A review or survey that reports method, metric, or implementation detail is included. A general review without such detail is excluded with E8.
- B3, false matches. A record that matches the search only through a homonym (for example an unrelated SIEM acronym, or "security log-in") is excluded with E1. Networking, operating-system, or computing-performance work without a security purpose is excluded with E1, also when it uses eBPF or a packet filter.
- B4, other security data. A cybersecurity record on another data type (for example source code, hardware, malware binaries, phishing messages, or vulnerability text) meets I1 only when the record links the method to a log, alert, SIEM, SOC, intrusion detection, network traffic, or firewall stream. When that link is plausible but not stated, choose "unclear".

- B5, log anomaly detection. The search frame names log-based anomaly detection as a domain term. A study that detects anomalies in system, application, or service logs (for example HDFS, BGL, Thunderbird, OpenStack, or microservice logs) is inside the review domain even when the record motivates the task by reliability, maintenance, or diagnosis and not by security. Include it when I2 holds, and start `why` with "REL:" when the record states no security purpose, so that a sensitivity analysis can set these records apart.
- B6, thin abstracts and proposals. Decide by what the study itself contributes. When a learning-based or data-driven detection or analysis method for data under I1 is the stated contribution in the title or the abstract, include the record even if the abstract gives no numbers. When learning is only mentioned as one ingredient, an aim, or future work of a platform, a tool chain, or an architecture, exclude the record with E2. When the record stays at the level of a concept, a general discussion, or an overview, exclude it with E8.

## 5. Use of "unclear"

This stage has no full-text stage behind it for every record. "unclear" sends the record to a third reading and to the human author, so it is reserved for records whose own text leaves I1 or I2 open after rules B1 to B6 have been applied, and for records without an abstract whose title suggests I1.

## 6. Amendments

| Date | Rule | Change | Reason |
|---|---|---|---|
| 2026-12-27 | B5, I1 | Log anomaly detection is stated to be inside the domain, with a REL marker | In the first pilot one blinded reader excluded 14 and the other 13 records on anomaly detection in system logs that the June 2026 human consensus had included; the search frame contains "log-based anomaly detection" |
| 2026-12-27 | B6 | Records with thin abstracts are decided by the study's own contribution | In the first pilot, six records that the human consensus had excluded as architecture or concept papers were marked unclear; the rule restates the reasons written in the June 2026 consensus sheet |

Both rules restate how the human coders had applied the criteria. They were derived from the 75 pilot records, so agreement in the second pilot checks their application and is not an independent validation; the author audit of the update records serves that purpose.
