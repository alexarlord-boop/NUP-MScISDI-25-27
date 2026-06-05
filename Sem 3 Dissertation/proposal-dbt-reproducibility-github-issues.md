# Thesis Proposal: DBT-Based Reproducible Analytical Pipelines for IS Research

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Proposed Title:** Beyond Version Control: DBT-Enforced Pipeline Discipline as a Reproducibility Standard for Analytical Information Systems Research  
**Date:** June 1, 2026 | **Status:** Proposal v0.1  
**Research Paradigm:** Design Science Research, Pragmatism, Mixed Methods  
**Human Participants:** None — entirely archival public data

---

## 1. Background and Motivation

Computational reproducibility in research is in crisis. Stodden et al. (2018) attempted to reproduce 204 published computational studies and succeeded in fewer than 26% of cases — not because the science was wrong, but because the code, data, and transformation steps were insufficiently documented or structurally fragile. Pimentel et al. (2019) analysed 1.4 million public Jupyter notebooks and found only 24% could execute without errors; only 4% produced outputs consistent with what was reported. These are not failures of honesty — they are failures of tooling and convention.

The standard response in academic practice is to add version control: publish notebooks to GitHub, pin library versions, include a `requirements.txt`. This is necessary but not sufficient. The underlying structural problem is the notebook execution model itself: cells can be run out of order, intermediate state is invisible, transformations are scattered across dozens of cells, tests are optional, and documentation exists only in Markdown cells that are never kept in sync with the code.

The ML community has partially addressed this with experiment tracking tools (MLflow, Weights & Biases, DVC). These tools handle model training reproducibility well. But they leave untouched the **analytical transformation layer**: the data cleaning, metric definitions, dimensional modelling, and business logic computations that sit between raw ingested data and the numbers that appear in research papers. This layer — typically 60–80% of the analytical work in IS research — is still executed almost universally through unstructured notebooks.

**dbt (data build tool)** is a mature, open-source framework used by tens of thousands of analytics engineers in industry. It imposes software engineering discipline on the transformation layer: every transformation is a named, versioned SQL file with declared dependencies; a built-in test suite enforces data contracts; documentation is colocated with models and auto-generates a searchable, lineage-aware data catalog; execution is deterministic and order-enforced via a DAG. `dbt run` on any machine with the same source data produces identical outputs — by construction, not convention.

Yet dbt has never been evaluated or adopted as a reproducibility framework for academic IS research. The research that validates its applicability in this context does not exist. This thesis produces that evidence.

---

## 2. Research Questions

**RQ1 (Diagnosis):** What are the specific structural properties of notebook-based analytical pipelines that cause reproducibility failures, and how do they map to the reproducibility criteria established in the IS and computational science literature?

**RQ2 (Design):** How can dbt's conventions — declarative models, DAG-enforced execution, schema tests, colocated documentation, and materialisation — be composed into a reference pipeline architecture suitable for archival IS research using publicly available event data?

**RQ3 (Evaluation):** To what extent does the dbt-based pipeline architecture improve measurable reproducibility scores relative to an equivalent notebook-based implementation of the same analysis, when evaluated against the ACM reproducibility framework (Repeatability, Reproducibility, Replicability)?

**RQ4 (Boundary):** Under what conditions — data volume, schema complexity, query type — does the dbt approach impose disproportionate overhead relative to the notebook baseline, and what hybrid patterns preserve its benefits in those cases?

---

## 3. Research Philosophy and Design

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | Reproducibility failures have structural causes that exist independently of any observer; a pipeline either re-executes correctly or it does not |
| **Epistemology** | Pragmatism | The artifact is evaluated by whether it works — measurable via reproducibility scores and structural audit criteria |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | The primary output is an artifact (the dbt pipeline + template); DSR formalises its design, instantiation, and evaluation |
| **Strategy** | Artifact construction + comparative evaluation | Build dbt pipeline; build equivalent notebook pipeline; evaluate both against structured criteria |
| **Data** | Public archival (GitHub Issues via GH Archive) — zero human participants | Eliminates ethics approval overhead; fully reproducible by third parties |

**DSR Cycle:**
1. **Problem Identification** → Reproducibility literature (Stodden, Pimentel) + gap analysis of ML tooling coverage
2. **Objectives** → RQ1–4; reproducibility score improvement as primary success criterion
3. **Design & Develop** → dbt project on GitHub Issues data + equivalent Jupyter baseline
4. **Demonstrate** → Both pipelines produce identical final analytical outputs from identical source data
5. **Evaluate** → ACM reproducibility framework scoring; structural audit checklist
6. **Communicate** → Thesis + open-source dbt template repository

---

## 4. Domain: GitHub Issues as the Research Dataset

### 4.1 Why GitHub Issues data

The domain analysis applied to the pipeline must be substantively interesting — otherwise the thesis is purely methodological with no findings to discuss. GitHub Issues data satisfies every constraint:

- **Free, public, no API rate limits at scale:** GH Archive (gharchive.org) provides complete event logs for all public GitHub repositories from 2011 to present, downloadable as hourly NDJSON files. BigQuery public dataset provides free SQL access up to 1 TB/month.
- **Rich dimensional structure:** Issues as facts; repositories, users, labels, milestones as dimensions. A natural candidate for a star schema — ideal for showcasing dbt's dimensional modelling capabilities.
- **Analytically non-trivial:** Resolution time distributions, label entropy as proxy for project management maturity, contributor churn patterns, issue backlog growth — all generate genuine IS research findings.
- **IS-programme relevance:** Issue tracking is a core information systems practice. Findings about open-source project health are directly relevant to Digital Innovation coursework (IS506, IS507).
- **No GDPR implications:** All data is public user activity. No sensitive personal information. No ethics approval required.

### 4.2 Scope and scale

| Scope parameter | Value |
|---|---|
| Repositories sampled | Top 200 by issue volume across 5 language ecosystems (Python, TypeScript, Rust, Go, Java) |
| Time window | January 2022 – December 2024 (3 full years) |
| Event types | `IssuesEvent`, `IssueCommentEvent` |
| Estimated raw row count | ~15–25 million events (manageable on DuckDB local) |
| Source | GH Archive direct download or BigQuery export |

---

## 5. Artifact Design: The dbt Project

### 5.1 Stack

| Component | Technology | Rationale |
|---|---|---|
| Transformation layer | dbt Core (open-source) | Zero cost, CLI-driven, all features available |
| Database | DuckDB | Runs entirely on laptop; handles 25M rows easily; no cloud account needed |
| Source ingestion | Python script (pandas + DuckDB) | Loads GH Archive NDJSON into DuckDB staging tables |
| Documentation | dbt docs (built-in) | Auto-generates data catalog from `schema.yml` |
| Version control | Git + GitHub | Pipeline is fully reproducible from repo clone |

### 5.2 Layer structure

```
models/
├── staging/          # 1:1 with source tables; type casts, rename columns, no business logic
│   ├── stg_issues.sql
│   ├── stg_issue_comments.sql
│   └── stg_repositories.sql
│
├── intermediate/     # Joins, deduplication, derived fields
│   ├── int_issue_lifecycle.sql       # Open time, close time, resolution_days, first_response_hours
│   ├── int_contributor_activity.sql  # Per-user issue open/close/comment counts per month
│   └── int_label_taxonomy.sql        # Label normalisation (bug/feature/question taxonomy)
│
└── marts/            # Final analytical tables; consumed by analysis layer
    ├── mart_issue_resolution.sql     # Resolution time by repo, label, contributor tier
    ├── mart_project_health.sql       # Monthly health score: backlog growth, response rate, label entropy
    └── mart_contributor_churn.sql    # Cohort-based contributor retention per repository
```

### 5.3 Tests (built-in dbt schema tests)

Every mart model includes at minimum:
- `not_null` on all primary key and foreign key columns
- `unique` on surrogate keys
- `accepted_values` on categorical fields (e.g., issue state: `open`, `closed`)
- `relationships` referencing dimension tables
- At least two custom singular tests (e.g., resolution_days must be non-negative; first_response cannot precede opened_at)

Target: **100% test pass rate** on clean source data, documented degradation behaviour on corrupted data.

### 5.4 Documentation

Every model and every column in `schema.yml` carries a description. The auto-generated `dbt docs` site (served locally via `dbt docs serve`) constitutes the artifact's "front end" — a browsable data catalog with full lineage graph visualization.

---

## 6. Baseline: The Notebook Pipeline

To evaluate RQ3, a functionally equivalent analysis is implemented as a Jupyter notebook (`baseline_analysis.ipynb`):
- Same source data (identical DuckDB database)
- Same analytical outputs (resolution time distribution, health score time series, contributor churn cohorts)
- Implemented in pandas + matplotlib — representative of typical IS research practice
- Committed to Git with `requirements.txt`

This is not a strawman. The notebook is written carefully and version-controlled. The comparison is honest.

---

## 7. Evaluation Framework

### 7.1 ACM Reproducibility Criteria

The ACM badges framework (2020) defines three levels:

| Level | Definition | Operationalisation in this study |
|---|---|---|
| **Repeatability** | Same team, same environment, same result | Scored by: running both pipelines on the same machine 72 hours after initial run |
| **Reproducibility** | Different team, same experimental setup, same result | Scored by: providing both pipelines to a peer (classmate/supervisor) with only the README; recording success/failure on 10 defined output checks |
| **Replicability** | Different team, different setup, same finding | Scored by: running on a different OS (Linux VM) and a different data subset (2023 only) |

### 7.2 Structural Audit Checklist (RQ1 operationalisation)

A 20-item binary checklist derived from Stodden (2018) and Wilson et al. (2017, "Good Enough Practices in Scientific Computing") covering:
- Execution order enforced (yes/no)
- All transformations named and discoverable (yes/no)
- Intermediate state inspectable without re-running pipeline (yes/no)
- Data contracts (tests) present and passing (yes/no)
- Column-level documentation present (yes/no)
- Lineage graph available (yes/no)
- etc.

Both pipelines are scored against the same checklist. The delta is the primary quantitative finding.

### 7.3 Analytical Findings (secondary contribution)

The dbt pipeline also produces substantive findings about open-source issue management:
- Do repositories with lower label entropy resolve issues faster?
- Is first-response time within 48 hours the strongest predictor of eventual issue resolution?
- Does contributor churn correlate with backlog growth rate?

These findings are reported in a dedicated chapter — they demonstrate that the pipeline produces real scientific value, not just engineering discipline.

---

## 8. Reusable Template (Generalisation Contribution)

A stripped-down version of the project is published as a separate GitHub repository: `dbt-research-template`. It contains:
- Pre-wired `staging/`, `intermediate/`, `marts/` folder structure
- Placeholder models with instructional comments
- A `schema.yml` template with all required fields
- Pre-configured `dbt_project.yml` with DuckDB adapter
- A `RESEARCH_REPRODUCIBILITY.md` guide explaining how to adapt the template to any archival dataset
- A GitHub Actions workflow that runs `dbt build` on every commit (CI for data pipelines)

This template is the generalisation claim: it can be adopted by IS researchers working on any public archival dataset, not just GitHub Issues.

---

## 9. Chapter Structure

| Chapter | Title | Content |
|---|---|---|
| 1 | Introduction | Reproducibility crisis, notebook failure modes, the dbt gap, contribution overview |
| 2 | Literature Review | Reproducibility frameworks (Stodden, ACM, Wilson); ML tooling landscape (MLflow, DVC); dbt in industry; IS research methodology; GitHub as a research data source |
| 3 | Research Design | DSR methodology, RQ operationalisation, evaluation framework design, ethical considerations |
| 4 | Dataset and Pipeline Architecture | GH Archive data characteristics, dbt stack design, model layer rationale, test strategy, documentation approach |
| 5 | Baseline Implementation | Notebook pipeline design, equivalence verification with dbt outputs |
| 6 | Analytical Findings | Issue resolution patterns, health scoring results, contributor churn cohorts — substantive IS findings |
| 7 | Reproducibility Evaluation | ACM framework scoring for both pipelines, structural audit results, RQ3 answer |
| 8 | Discussion | Boundary conditions (RQ4), overhead analysis, template generalisation, implications for IS research practice |
| 9 | Conclusion | Contributions, limitations, future work |

---

## 10. Timeline (June – August 2026)

| Week | Milestone |
|---|---|
| 1–2 | Literature review (reproducibility, DBT, GH Archive studies); finalize RQ operationalisation |
| 3–4 | Data collection: download GH Archive events, load into DuckDB, verify completeness |
| 5–6 | Build staging + intermediate layers; write all schema tests; pass 100% |
| 7–8 | Build marts layer; run dbt docs; verify lineage graph |
| 9 | Build equivalent notebook baseline |
| 10 | Run reproducibility evaluation (ACM criteria scoring, structural audit) |
| 11 | Produce analytical findings chapter (Chapter 6) |
| 12 | Write Chapters 1–3 (Introduction, Literature Review, Research Design) |
| 13 | Write Chapters 4–5 (Pipeline Architecture, Baseline) |
| 14 | Write Chapters 7–9 (Evaluation, Discussion, Conclusion) |
| 15 | Internal review, revisions |
| 16 | Final submission |

---

## 11. Deliverables

| Deliverable | Description |
|---|---|
| Thesis document | ~15,000–20,000 words across 9 chapters |
| `dbt-github-issues` repo | Full dbt project on GitHub Issues data; documented, tested, reproducible |
| `dbt-research-template` repo | Stripped, reusable template for IS researchers |
| Reproducibility evaluation data | Structured scoring tables for both pipelines against ACM + audit checklist |
| `dbt docs` site | Auto-generated data catalog with lineage graph (HTML, deployable to GitHub Pages) |

---

## 12. Key References (Indicative)

- Stodden, V., Seiler, J., & Ma, Z. (2018). An empirical analysis of journal policy effectiveness for computational reproducibility. *PNAS*, 115(11), 2584–2589.
- Pimentel, J. F., Murta, L., Braganholo, V., & Freire, J. (2019). A large-scale study about quality and reproducibility of Jupyter notebooks. *MSR 2019*.
- Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly*, 28(1), 75–105.
- Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *JMIS*, 24(3), 45–77.
- Wilson, G., et al. (2017). Good enough practices in scientific computing. *PLOS Computational Biology*, 13(6).
- ACM. (2020). Artifact Review and Badging. Version 1.1. Association for Computing Machinery.
- Perkel, J. M. (2021). Ten computer codes that transformed science. *Nature*, 589, 344–348.
- Kleppmann, M. (2017). *Designing Data-Intensive Applications*. O'Reilly. [Background on data pipeline architecture]
- GH Archive. (2026). GitHub event data archive. https://www.gharchive.org
