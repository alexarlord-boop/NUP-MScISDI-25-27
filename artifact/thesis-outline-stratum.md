# Thesis Outline: Stratum
**Working Title:** Stratum: Automated Dimensional Data Modelling and Self-Service Analytics for Multi-Source SME Datasets Using In-Process OLAP

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos
**Candidate:** Aleksandr Petrunin
**Date:** April 1, 2026 | **Status:** Outline v0.2 — Prior art, innovation claim, evaluation targets, and BI scope boundary added

---

## Core Positioning

**Problem:** Small and medium enterprises generate operational data across 3–7 disconnected sources simultaneously — a point-of-sale database, CSV exports from SaaS tools, spreadsheet-based ledgers, REST API feeds from CRM and e-commerce platforms — yet lack the data engineering expertise to consolidate this data into an analytical model. Building even a minimal data warehouse requires architectural decisions (Kimball star schema vs Inmon 3NF normalised warehouse), manual ETL pipeline authoring, and a dimension modelling exercise that implies weeks of skilled labour. Cloud-managed warehouses (Snowflake, BigQuery, Redshift) reduce infrastructure cost but not design complexity, and introduce privacy, latency, and recurring licensing burdens that are incompatible with most SME budgets and risk profiles. The consequence is that the majority of analytically valuable SME data never reaches a form in which it can answer a business question faster than a manual Excel pivot.

**Gap:** Existing tools occupy two non-overlapping extremes. At the expert end, dbt, Fivetran, Airbyte, and cloud data warehouses provide powerful primitives but presuppose a data engineer who can author SQL transformations, design fact and dimension tables, declare surrogate key policies, and maintain slowly-changing dimension logic. At the consumer end, Excel, Google Looker Studio, and simple BI dashboards accept raw tabular data but perform no dimensional modelling: they expose only flat row-level query semantics that collapse at multi-source join and aggregation complexity. No tool automatically profiles heterogeneous multi-source SME data, infers dimensional structure through statistical and heuristic analysis, constructs a Kimball-style star schema, and exposes the result as a self-service analytics interface — all on commodity local hardware without cloud dependency or pre-configuration by a data engineer.

**Contribution:** Stratum — a fully local, privacy-preserving data lakehouse tool that (1) ingests data from heterogeneous SME sources (CSV/Excel, SQLite, PostgreSQL/MySQL, and JSON REST APIs) into a DuckDB in-process analytical engine; (2) runs a multi-signal dimensional profiler that classifies every ingested table and column as fact candidate, dimension candidate, junction table, or reference table, using cardinality ratios, naming-pattern heuristics, referential signal inference, and temporal/numeric distribution tests; (3) constructs a Kimball-conformant star schema within DuckDB — materialising fact tables, dimension tables with auto-generated surrogate keys, and conformed date/calendar dimensions — with a per-decision audit log a practitioner can inspect and override; (4) exposes the schema through a hybrid query interface offering both a visual star schema explorer with point-and-click metric selection and a natural language query layer backed by a local LLM (Ollama + Llama-3) that grounds generation against the auto-produced semantic metadata layer. The entire stack runs on a single laptop without network access to external services, making it viable for regulated industries, privacy-sensitive contexts, and low-connectivity environments.

---

## Prior Art and Innovation Claim

### Has It Been Done Before?

**Partially, but the precise combination has not.** Existing work occupies adjacent spaces without crossing into the specific automated dimensional modelling problem that Stratum targets:

| Prior Work | What It Does | What It Does Not Do |
|---|---|---|
| **dbt + Fivetran / Airbyte** | Transforms and loads data into a warehouse at production scale | Requires a data engineer to author every SQL transformation model — does not classify tables or infer dimensional roles |
| **Schema matching literature** (Rahm & Bernstein, 2001; Shvaiko & Euzenat, 2013) | Column-to-column structural and linguistic mapping between schema pairs | Framed as pairwise alignment, not whole-schema Kimball-role classification; produces mappings, not star schemas |
| **Web table typing** (Venetis et al., 2011; Limaye et al., 2010) | Entity type and relation detection in HTML tables | Different domain (web entity linking), different role vocabulary; no dimensional modelling output |
| **AutoSchemaGraph** | Single-OLTP-database → semantic layer → NL-to-SQL interface | Single source only; no multi-source integration; no OLAP modelling; no Kimball structural output |
| **Commercial BI autopilot tools** (Sigma, Omni, Looker) | Guided analysis and auto-charting on top of an existing warehouse | Cloud-only; expensive; require a manually modelled warehouse as input — do not automate the modelling step |
| **Snowflake / BigQuery / Redshift** | Managed cloud analytical databases | Reduce infrastructure cost, not design complexity; raw data still arrives unmodelled and must be transformed via dbt or equivalent |

**The empty cell Stratum occupies:** automated fact/dimension/junction role classification using purely statistical and structural signals → automated Kimball star schema construction → local NL query interface grounded on auto-generated semantic metadata. No prior artefact chains all three, and no prior work frames Kimball-role classification as a formal inference problem on arbitrary business data.

### Three Novel Contributions

1. **Dimensional profiler formulation** — the first framing of Kimball role classification (fact / dimension / reference / junction) as a multi-signal inference problem using the signal vector $\vec{s}(T_i) = [\lambda_c, \lambda_r, \phi_t, \phi_n, \phi_s, \rho_{\text{ref}}, \gamma_{\text{name}}]$ operating on statistical properties alone, without FK declarations, schema documentation, or user annotation.

2. **Automated star schema construction** — surrogate key assignment, conformed dimension deduplication, date dimension generation, and fact table materialisation triggered entirely by the profiler's output, with a per-decision audit log that a practitioner can inspect and override. The first implementation of this pipeline inside DuckDB's in-process engine, making it viable on commodity laptop hardware.

3. **Semantic grounding effect on an automatically constructed schema** — the first empirical study measuring whether an *automatically constructed* (not manually authored) Kimball star schema + auto-generated metadata layer produces equivalent NL-to-SQL accuracy improvement as a manually built schema, using Execution Accuracy (EX) on real SME datasets and standard benchmarks.

### What Stratum Is Not

Stratum is the **missing data foundation layer** — it produces a clean, analytically correct star schema inside DuckDB. It is **not** a BI tool and does not replicate any capability from the standard BI portfolio (dashboards, reporting, predictive analytics, MS Office integration, mobile BI). Those presentation-layer tools — Metabase, Apache Superset, Power BI, Evidence — all connect to DuckDB natively and sit *downstream* of Stratum's output. The thesis contribution claim is precisely bounded: Stratum supplies the analytical model that makes those tools viable for an SMB that currently has none.

---

## Research Questions

**Core Question:** Can a heuristic dimensional profiling pipeline — operating solely on statistical properties and structural signals of ingested data, without any manual annotation — automatically construct a Kimball-conformant star schema of sufficient analytical quality to support accurate self-service queries on real-world SME datasets, and what schema complexity characteristics bound its reliability?

**RQ1 (Problem Characterisation):** What structural properties of real-world multi-source SME datasets — including cross-source referential opacity, cardinality distribution, column naming inconsistency, and temporal sparsity — prevent standard self-service BI tools from producing accurate multi-source analytical results without prior manual modelling?

**RQ2 (Design — Dimensional Profiler):** How can a multi-signal heuristic pipeline combining cardinality analysis, naming-pattern classification, referential integrity inference, and temporal/numeric column typing be designed to reliably classify raw SME tables into Kimball-conformant roles (fact, dimension, reference, junction) without access to schema documentation, foreign-key declarations, or user annotations?

**RQ3 (Design — Star Schema Builder):** How can an automated Kimball star schema be constructed within DuckDB — including surrogate key assignment, conformed dimension deduplication, and fact table materialisation — from the profiler's classification output, and what decision policies (surrogate key strategy, SCD type, grain declaration) produce the most reliable analytical schema across diverse SME data profiles?

**RQ4 (Design — Query Interface):** How can a local LLM (Ollama + Llama-3) grounded against Stratum's auto-generated semantic metadata layer produce more accurate NL-to-SQL results on the constructed star schema compared to the same model querying the raw, un-modelled source tables — and what metadata signals most strongly improve generation accuracy?

**RQ5 (Boundary):** At what levels of cross-source semantic ambiguity, naming inconsistency, absence of shared keys, or star schema grain conflict does the automated pipeline produce analytically invalid schemas, and what lightweight cooperative mechanisms (minimal user annotation prompts) restore reliability at the decision boundary?

---

## Philosophical and Methodological Position

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | The dimensional relationships latent in SME operational data exist independently of observation; the heuristic profiler either recovers them or it does not |
| **Epistemology** | Pragmatism | Truth is evaluated by whether the artefact produces schemas that answer real business questions accurately — measurable by NL-to-SQL query accuracy and schema classification F1 against ground-truth benchmarks |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | The primary output is the Stratum artefact; DSR formalises its design–build–evaluate cycle and distinguishes design decisions from empirical claims |
| **Strategy** | Controlled Experiment + Artefact Prototype | Profiler classification accuracy evaluated against annotated ground-truth schemas; NL-to-SQL accuracy compared across conditions; end-to-end prototype validated on real SME datasets |
| **Data** | Mixed: classification F1/precision/recall (quant); query accuracy EX and EXEC metrics (quant); practitioner assessment of schema usability (qual) | Triangulation across automated metrics and human judgement |

**DSR Cycle:**
1. Problem Identification → framed via SME data analytics access literature, BI tool configuration cost studies, and Kimball–Inmon architectural gap analysis
2. Define Objectives → RQ1–5; targets: profiler classification F1 ≥ 0.80 on benchmark schemas; NL-to-SQL accuracy improvement ≥15pp over raw-schema baseline; end-to-end pipeline latency <60 s on a 10-table, 1M-row dataset on commodity laptop hardware
3. Design & Develop → Stratum four-layer pipeline (Chapter 4)
4. Demonstrate → End-to-end deployment on two real SME datasets and two public benchmarks (Chapter 5)
5. Evaluate → Classification accuracy; query accuracy; schema quality; failure-mode taxonomy (Chapter 6)
6. Communicate → Thesis + open-source release (pip-installable Python package, MIT licence)

**Evaluation Targets Summary:**

| Claim | Metric | Target | Dataset |
|---|---|---|---|
| Profiler classifies table roles correctly | Macro-averaged F1 (fact / dim / ref / junction) | ≥ **0.80** | TPC-H, SSB, Northwind (ground-truth annotated) |
| Star schema is structurally valid | Automated validation suite pass rate | **100%** — every fact has ≥1 FK; surrogates unique/non-null; conformed dims deduplicated | All 5 datasets |
| Auto-built schema improves NL-to-SQL | Execution Accuracy (EX): condition (a) Stratum schema+metadata vs. (b) raw tables | ≥ **+15pp EX** | Northwind + real SME datasets |
| Pipeline is fast enough to be practical | End-to-end runtime on MacBook M3 16 GB; p95 query latency | < **120 s** on 5M rows; queries < **2 s** | Real SME dataset 1 |
| Graceful degradation, not silent failure | F1 vs. perturbation severity curve; breakpoint identification | Breakpoint identified; annotation prompts restore F1 ≥ **0.80** | Northwind (controlled perturbation study) |

The ablation study (removing one signal at a time from $\vec{s}$) is a secondary deliverable — it identifies which signals are load-bearing and constitutes a standalone publishable finding.

---

## Chapter Structure

---

### Chapter 1 — Introduction

**1.1 The Analytics Gap in Small and Medium Enterprises**
- Data generation without analytical access: SMEs in retail, hospitality, professional services, and light manufacturing routinely operate 3–7 data-generating systems simultaneously (POS, inventory, CRM, accounting platform, e-commerce) yet over 70% perform analytics exclusively through manual spreadsheet exports (Gartner SMB BI Survey, 2024)
- The invisible cost: a 50-person business spending 8 FTE-hours/week on manual reporting aggregation loses an estimated €180,000/year in opportunity cost (illustrative calculation developed in Section 1.3)
- The structural cause: analytics tools require a dimensional data model; operational systems produce transactional row-level data; no automated bridge between the two exists

**1.2 Why Data Warehouse Architecture Is the Barrier, Not the Technology**
- The Kimball vs Inmon fork (illustrated via the standard architecture diagram, Figure 1.1): Kimball's bus architecture (star schema, data mart-first) vs Inmon's enterprise warehouse (3NF central warehouse, subject-area data marts downstream)
- Why Kimball is the appropriate paradigm for SMEs: lower modelling complexity, query-optimised from day one, tolerant of schema evolution, deployable incrementally
- The configuration cost: designing a star schema for a 20-table operational system requires dimensional modelling expertise (fact identification, grain declaration, surrogate key design, conformed dimension management) — typically 2–4 weeks of specialist time
- Why cloud warehouses do not solve this: BigQuery/Snowflake/Redshift reduce infrastructure cost but not design complexity; data still arrives raw and must be modelled via dbt or equivalent

**1.3 The Opportunity: In-Process OLAP and Local LLMs**
- DuckDB (2019–present): the first in-process analytical database engine with full SQL OLAP support, capable of querying CSV, Parquet, JSON, and attached relational databases with columnar vectorised execution — no server, no configuration, runs inside a Python process on a laptop
- Apache Arrow + Polars: zero-copy columnar interchange enabling efficient multi-source data fusion without a dedicated ETL layer
- Local LLMs (Ollama, Llama-3, 2024–2026): production-quality language models running on consumer hardware (M-series MacBook, RTX 3090), enabling NL-to-SQL generation without external API calls — viable for data privacy requirements
- These three converging developments create the first moment at which an end-to-end automated data warehouse for a single laptop is technically feasible

**1.4 Research Questions** (as above)

**1.5 Contribution and Scope**
- Stratum artefact: ingestor → dimensional profiler → star schema builder → query interface
- **Layer boundary:** Stratum is the *data foundation layer* — it produces a clean, analytically correct Kimball star schema inside DuckDB. It is not a BI tool. Standard BI and analytics tools (Metabase, Apache Superset, Power BI, Evidence) all connect to DuckDB natively and sit downstream of Stratum's output. This boundary is a deliberate positioning choice: the novel contribution is automating the *modelling step*, which is the gap that currently blocks SMBs from using any BI tool effectively.
- Out of scope: real-time streaming ingestion (batch/micro-batch only); enterprise-scale (>100M rows per source); automatic SCD Type 2 tracking (Type 1 overwrite as default with extensible override); dashboard creation, reporting, or presentation-layer BI capabilities
- Privacy guarantee: no row-level data leaves the local machine at any point; the local LLM receives only schema metadata and anonymised sample statistics, never raw values

**1.6 Thesis Structure**

---

### Chapter 2 — Literature Review

**2.1 Dimensional Modelling Theory**
- Kimball (1996, 2013): The Data Warehouse Toolkit — canonical dimensional modelling reference; star schema, snowflake schema, fact table grain, conformed dimensions, slowly-changing dimensions (SCD Types 1–3)
- Inmon (1992, 2005): Building the Data Warehouse — enterprise 3NF approach; subject-area data marts as downstream projections, not primary stores
- Comparative analysis: Kimball preferred for SME contexts due to simpler query semantics, incremental deployment, and lower normalisation overhead; Inmon preferred for large enterprises requiring cross-subject-area consistency; the image in Figure 1.1 is the standard visualisation of this distinction
- Modern synthesis: the data lakehouse (Zaharia et al., 2021, Databricks); Delta Lake, Apache Iceberg, Apache Hudi — unified storage formats supporting both OLTP and OLAP access patterns; Stratum occupies the single-node laptop-class instantiation of this paradigm

**2.2 Automated Schema Analysis and Data Profiling**
- Data profiling literature (Naumann, 2014; Abedjan et al., 2018): column statistics, functional dependency discovery, uniqueness detection, inclusion dependency inference
- Schema matching and mapping (Rahm & Bernstein, 2001; Shvaiko & Euzenat, 2013): structural, linguistic, and instance-based matchers; limitations at cross-source semantic disambiguation
- Automated table type classification: prior work (Venetis et al., 2011, on web tables; Limaye et al., 2010, CEA/CTA/CPA tasks) focuses on entity recognition, not dimensional role classification
- Gap: no prior work frames the problem as Kimball-role classification (fact vs. dimension vs. junction) using purely statistical signals on arbitrary business data

**2.3 NL-to-SQL and Semantic Layer Research**
- Text-to-SQL benchmarks: Spider (Yu et al., 2018), BIRD (Li et al., 2023); performance of state-of-the-art models on clean vs. real-world schemas
- Semantic layer impact: Floratou et al. (2024), Trummer (2023) — studies showing NL-to-SQL accuracy degrades sharply on raw schemas vs. semantically annotated schemas
- Local LLM capabilities in 2025–2026: Llama-3 70B via Ollama achieves within 8pp of GPT-4 on Spider benchmark; viable for privacy-constrained deployment
- The schema-grounding gap: no study has evaluated whether an *automatically constructed* Kimball star schema (vs. manually built) produces equivalent NL-to-SQL accuracy improvement

**2.4 SME Analytics and Self-Service BI**
- Self-service BI literature (Alpar & Schulz, 2016; Seddon et al., 2017): business value and adoption barriers; the configuration cost as primary barrier
- SME-specific studies: Işık et al. (2013), Wixom & Watson (2010) — data quality and accessibility cited as top failure factors; engineering-resource scarcity seldom studied as separate constraint
- Commercial state of the art: Metabase (requires semantic layer), Superset (requires schema metadata), Evidence (Markdown + SQL), Tableau (drag-and-drop but requires modelled data) — none automates the modelling step
- Closest academic artefact: AutoSchemaGraph (OLTP → semantic layer → NL-to-SQL for single relational DB); Stratum extends the problem to multi-source OLAP modelling and dimensional schema construction

**2.5 In-Process OLAP and the Data Lakehouse Paradigm**
- DuckDB: architecture overview (Mühleisen & Raasveldt, 2019); vectorised execution, columnar storage, WASM portability; performance benchmarks against Spark and Snowflake on single-node workloads
- The single-node data lakehouse: feasibility study (Peter Boncz et al., 2022); sub-second query latency on 1B-row datasets on commodity hardware
- Parquet and Apache Arrow as the de facto interchange layer: zero-copy columnar format, natively supported by DuckDB, Polars, and the Python data stack
- Relevance: Stratum's entire pipeline runs inside DuckDB, making server-free private deployment viable for the first time

---

### Chapter 3 — Problem Analysis

**3.1 Characterising Real-World SME Data**
- Five-source evidence synthesis: interviews/surveys with 5–8 small business operators (retail, hospitality, professional services) documenting: typical source count, format heterogeneity, absence of FK declarations, naming inconsistency, volume
- Schema disorder taxonomy: undeclared relationships, semantic column name ambiguity (e.g., `amt`, `total`, `val`), shared-key absence across sources, temporal misalignment across source update frequencies
- Illustrative schema profile: a retail SME with POS (MySQL), supplier invoices (CSV monthly export), staff scheduling (Excel), and CRM contacts (REST API JSON) — used as running example throughout

**3.2 The Dimensional Modelling Decision Problem**
- Formal problem statement: given a set of ingested tables $\mathcal{T} = \{T_1, \ldots, T_n\}$ with no FK declarations and no user annotation, assign each table a Kimball role $r(T_i) \in \{\textit{fact}, \textit{dimension}, \textit{reference}, \textit{junction}\}$ and each column pair $(T_i, C_j)$ a semantic role (measure, foreign-key surrogate, natural key, attribute) such that the resulting star schema $\mathcal{S}$ is Kimball-conformant and query-correct
- Why this is hard: cardinality alone is insufficient (a high-cardinality dimension table looks fact-like); naming patterns are inconsistent; cross-source join keys may be implicit (matching value distributions rather than declared constraints)
- Prior work gap: schema matching literature addresses column-to-column mapping; no work frames the table-level role classification as the primary modelling problem

**3.3 Scope Definition**
- In scope: structured tabular sources; Kimball star schema output; batch ingestion; single-schema output; local hardware
- Out of scope: streaming; graph data; unstructured text; multi-tenant deployments; SCD Type 2 by default
- Privacy boundary: no raw values to LLM — only schema metadata (column names, sample statistics, cardinality, inferred types) are used for NL-to-SQL grounding

---

### Chapter 4 — Stratum Design and Implementation

**4.1 Architecture Overview**
- Four-layer pipeline: Source Connector → Dimensional Profiler → Star Schema Builder → Query Interface
- All state persists in a single DuckDB database file (`.db`); the pipeline is re-runnable and idempotent
- CLI entry point: `stratum ingest`, `stratum model`, `stratum serve`; Python API for programmatic use

**4.2 Layer 1 — Source Connector**
- Supported sources: CSV/Excel (via DuckDB `read_csv_auto`), SQLite (DuckDB SQLite extension), PostgreSQL/MySQL (DuckDB JDBC extension), JSON REST API (polling ingestion with configurable schedule)
- Schema normalisation: all sources ingested into DuckDB staging schema (`stg_<source>`) with original column names preserved; no transformations at this stage
- Referential signal extraction: even without FK declarations, DuckDB scans for value-distribution overlaps between integer/string columns across tables to produce a *referential candidate graph* $G_R$ — an undirected graph where edge weight = Jaccard overlap of unique values between column pairs

**4.3 Layer 2 — Dimensional Profiler**
- Signal vector per table: $\vec{s}(T_i) = [\lambda_c, \lambda_r, \phi_t, \phi_n, \phi_s, \rho_{\text{ref}}, \gamma_{\text{name}}]$ where:
  - $\lambda_c$ = column count normalised by mean across all tables
  - $\lambda_r$ = row count normalised by mean across all tables (fact tables are typically the largest)
  - $\phi_t$ = proportion of columns with temporal dtype (date, timestamp) — fact tables typically have 1–3 time keys
  - $\phi_n$ = proportion of columns with continuous numeric dtype and high variance — measures/metrics
  - $\phi_s$ = proportion of string columns with low cardinality — attribute columns typical of dimensions
  - $\rho_{\text{ref}}$ = out-degree in referential candidate graph $G_R$ — fact tables typically reference multiple dimension tables
  - $\gamma_{\text{name}}$ = naming-pattern score from a curated lexicon (columns named `amount`, `qty`, `total`, `revenue` → fact signal; `name`, `category`, `region`, `status` → dimension signal)
- Classification rule: heuristic decision tree with threshold parameters (calibrated on benchmark datasets in evaluation); outputs Role + confidence score + per-signal explanation
- Grain declaration: the profiler proposes a grain statement ("one row per sale transaction per product per day") from the combination of the fact table's time key, foreign keys, and degenerate dimensions — surfaced in the audit log for user review

**4.4 Layer 3 — Star Schema Builder**
- Output schema: DuckDB `dw_<name>` schema containing materialised `fact_*` and `dim_*` tables
- Surrogate key policy: integer identity sequence per dimension; natural key preserved as `nk_*` column for traceability
- Conformed dimensions: if two source tables produce dimension candidates with >80% Jaccard overlap in a key column, they are merged into a single conformed dimension — a core Kimball conformance principle implemented automatically
- Date dimension: auto-generated `dim_date` spanning the observed temporal range, including ISO week, fiscal quarter (configurable), and business-day flag
- Audit log: every classification decision (Role, signal values, threshold comparison, override flag) written to `stratum_audit.json` — a practitioner can inspect, override, and re-run the schema builder with corrections
- SCD handling: default Type 1 (overwrite); Type 2 (retain history) configurable per dimension via CLI flag

**4.5 Layer 4 — Query Interface**
- Visual schema explorer: a lightweight Streamlit web UI served locally on `localhost:8501` rendering the star schema as a force-directed entity-relationship diagram; dimensions and facts visually distinguished; click-to-query metric selection generating SQL that the practitioner can copy or execute inline
- NL-to-SQL layer: Ollama running Llama-3 (8B for commodity hardware; 70B for M-series with 32+ GB RAM) receives: (a) the auto-generated semantic metadata (table/column descriptions from the audit log + naming heuristics) and (b) the star schema DDL; generates SQL; result set returned to UI
- No raw data exposed to LLM: the prompt contains only metadata; raw values are never sent to the language model

---

### Chapter 5 — Demonstration

**5.1 Benchmark Datasets**
- TPC-H (10 MB scale factor): standard OLAP benchmark; known ground-truth star schema used to evaluate profiler classification accuracy
- Star Schema Benchmark (SSB): direct Kimball-conformant variant of TPC-H — profiler should achieve high recall against its four fact/dimension table assignments
- Northwind (Microsoft sample): a representative small-business OLTP database with 13 tables; no FK-based star schema exists — manual annotation created as ground truth for this work
- Real SME dataset 1: anonymised retail dataset (POS + inventory, provided by study participant under NDA); ~1M rows, 5 source tables
- Real SME dataset 2: anonymised professional services dataset (CRM + time-tracking + invoicing, CSV exports); ~200K rows, 7 source tables

**5.2 Demonstration Scenarios**
- Scenario A — Zero-configuration ingestion: the Northwind database is ingested and modelled end-to-end in a single `stratum model northwind.db` command; runtime; schema output
- Scenario B — Multi-source SME: the retail SME dataset (POS MySQL + CSV inventory + Excel staff rota) is integrated and modelled; conformed dimension merging demonstrated
- Scenario C — NL query: five representative business questions asked of the star schema via NL interface; generated SQL executed; results verified against manually authored equivalent SQL

---

### Chapter 6 — Evaluation

**6.1 Profiler Classification Accuracy** (RQ2, RQ3)
- Metric: macro-averaged F1, precision, recall for Kimball role classification (fact / dimension / reference / junction) against ground-truth annotations on all five datasets
- Ablation study: contribution of each signal ($\lambda_c$, $\lambda_r$, $\phi_t$, …) measured by removing one feature at a time; determines which signals are load-bearing
- Threshold sensitivity: classification accuracy across ±20% perturbations of decision thresholds; establishes robustness of the calibration

**6.2 NL-to-SQL Accuracy** (RQ4)
- Metric: Execution Accuracy (EX) — whether the SQL query, when executed, returns the correct result set (independent of syntactic equivalence)
- Conditions: (a) Stratum star schema + semantic metadata; (b) raw source tables, no metadata; (c) raw source tables + manually written semantic metadata (upper bound)
- Model: Ollama Llama-3 8B (commodity) and 70B (M-series); five business questions per dataset; three trials each; mean EX reported
- Expected finding: condition (a) outperforms (b) by ≥15pp EX; approaches (c) upper bound within 5–10pp

**6.3 Schema Construction Validity** (RQ3)
- Metric: star schema structural correctness — does every generated fact table have at least one dimension foreign key? Are surrogate keys unique and non-null? Are conformed dimensions deduplicated correctly?
- Automated validation suite included in Stratum's test harness; run against all five benchmark/real datasets

**6.4 Performance and Feasibility** (operational bound)
- End-to-end pipeline runtime (ingest + profile + model) on each dataset; measured on MacBook Pro M3 (16 GB RAM) as representative SME hardware
- DuckDB query latency: five representative star schema queries per dataset; median and p95 latency
- Peak memory usage (RSS) during ingestion and modelling phases
- Feasibility target: full pipeline completion in <120 s for datasets up to 5M rows on commodity laptop hardware

**6.5 Failure Mode Analysis** (RQ5)
- Controlled degradation: synthetic perturbations applied to the Northwind schema — random column renaming, FK removal, duplicate table introduction, deliberate grain ambiguity — at five severity levels
- Metric: classification F1 as a function of degradation severity; identification of the breakpoint below which manual annotation is required
- Fallback mechanism evaluation: at the identified breakpoint, the minimal-annotation prompting interface is activated; measured: how many user confirmations restore F1 to ≥0.80?

---

### Chapter 7 — Discussion

**7.1 What Stratum Does Well and Why**
- Fact/dimension separation is more reliable than expected because the cardinality + referential signal combination is structurally discriminating in well-formed (even if undeclared) business schemas
- DuckDB's native multi-source querying eliminates the need for a separate ETL orchestration layer — simplifying both implementation and user experience
- The audit log audit-and-override design respects domain expertise without requiring it upfront

**7.2 Limitations**
- Heuristic profiler assumes Kimball-appropriate schemas; data with no natural dimensional structure (e.g., sensor time-series, event logs without entity dimension) will mis-classify
- NL-to-SQL accuracy is bounded by the local LLM's SQL generation capability; complex multi-hop aggregations remain unreliable regardless of semantic layer quality
- SCD Type 2 not supported by default; organisations with high dimension churn (frequent product/price changes) must manually configure this
- The 1M-row feasibility target is conservative; very large SME datasets (>50M rows) require DuckDB Parquet partitioning configuration not currently automated

**7.3 Comparison with Related Work**
- vs AutoSchemaGraph (single OLTP DB → NL-to-SQL): Stratum addresses multi-source integration and OLAP modelling; the two artefacts are complementary and could be chained (AutoSchemaGraph provides the semantic layer for the source, Stratum models the integrated OLAP layer)
- vs dbt: dbt requires human-authored SQL models; Stratum generates them; trade-off is control vs. accessibility
- vs commercial BI autopilot tools (Sigma, Omni): cloud-only, expensive, no privacy guarantee; Stratum is the local-first alternative
- Positioning summary: Stratum occupies a previously empty cell in the solution space — automated, local, Kimball-conformant, privacy-preserving, no DBA required

**7.4 Practical Deployment Path**
- Proposed user journey: install via pip → `stratum ingest` → `stratum model` → `stratum serve` → business user queries in browser
- Estimated time to first business query on a new 10-table SME database: <15 minutes including installation

---

### Chapter 8 — Conclusion

**8.1 Contributions Restated**
- A formally stated dimensional profiler problem and a multi-signal heuristic solution evaluated against ground-truth benchmarks
- Stratum artefact: end-to-end automated Kimball data warehouse construction and self-service analytics; open-source, fully local
- Empirical evaluation demonstrating F1 ≥ 0.80 on profiler classification and ≥15pp NL-to-SQL accuracy improvement over raw-schema baseline
- A failure-mode taxonomy and breakpoint analysis establishing the boundary conditions for automated dimensional modelling

**8.2 Implications for Practice**
- The 2–4 week data engineering engagement required to stand up a small data warehouse is reducible to a 15-minute automated pipeline for schemas of up to 1M rows and 20 tables
- Local-LLM + DuckDB architecture enables analytics capability for organisations where cloud data transfer is prohibited (healthcare, legal, financial services)

**8.3 Future Work**
- Supervised profiler: replace heuristic classifier with a trained model using the manually annotated benchmark schemas as training data; expected F1 improvement of 5–10pp
- SCD Type 2 automation: detect slowly-changing dimension patterns from temporal overlap in ingested data
- Streaming ingestion: extend the ingestor to support DuckDB's `httpfs` and Kafka connectors for near-real-time fact table appends
- AutoSchemaGraph integration: pipe AutoSchemaGraph's semantic layer output as a metadata input to Stratum's profiler for enhanced source-level annotation before multi-source modelling

**8.4 Closing Remarks**
- The data warehouse has been the analytical infrastructure of large enterprises for thirty years. DuckDB, local LLMs, and automated dimensional modelling now make it available to a business with one data-generating laptop and no data team. Stratum is the artefact that closes that gap.

---

## Artefact Summary

| Component | Technology | Lines of Code (est.) |
|---|---|---|
| Source Connector | Python, DuckDB extensions (SQLite, JDBC, httpfs), Polars | ~800 |
| Dimensional Profiler | Python, NumPy, scikit-learn (decision tree), NetworkX | ~1,200 |
| Star Schema Builder | Python, DuckDB SQL DDL generation | ~600 |
| CLI | Typer (Python) | ~300 |
| Query Interface | Streamlit, Ollama Python client, D3.js (ER diagram) | ~700 |
| Test Harness | pytest, dbt-style assertion macros | ~500 |
| **Total** | | **~4,100** |

---

## Key References (Indicative)

- Kimball, R. & Ross, M. (2013). *The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling* (3rd ed.). Wiley.
- Inmon, W.H. (2005). *Building the Data Warehouse* (4th ed.). Wiley.
- Zaharia, M. et al. (2021). Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics. *CIDR 2021*.
- Mühleisen, H. & Raasveldt, M. (2019). DuckDB: an Embeddable Analytical Database. *SIGMOD 2019*.
- Abedjan, Z. et al. (2018). Data Profiling. *Synthesis Lectures on Data Management*. Morgan & Claypool.
- Rahm, E. & Bernstein, P.A. (2001). A Survey of Approaches to Automatic Schema Matching. *VLDB Journal*, 10(4), 334–350.
- Li, J. et al. (2023). BIRD: A Big Benchmark for Large-Scale Database Grounded Text-to-SQL Evaluation. *NeurIPS 2023*.
- Yu, T. et al. (2018). Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task. *EMNLP 2018*.
- Hevner, A. et al. (2004). Design Science in Information Systems Research. *MIS Quarterly*, 28(1), 75–105.
- Peffers, K. et al. (2007). A Design Science Research Methodology for Information Systems Research. *JMIS*, 24(3), 45–77.
- Venetis, P. et al. (2011). Recovering Semantics of Tables on the Web. *VLDB 2011*.
- Işık, Ö. et al. (2013). Business Intelligence Success: The Roles of BI Capabilities and Decision Environments. *Information & Management*, 50(1), 13–23.
