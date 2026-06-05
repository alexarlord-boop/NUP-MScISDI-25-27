# Thesis Proposal: SchemaPipeline — Automated dbt Project Generation from Unannotated Relational Schemas

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Proposed Title:** SchemaPipeline: Automated Generation of Tested, Documented dbt Analytical Pipelines from Unannotated Relational Databases  
**Date:** June 1, 2026 | **Status:** Proposal v0.1  
**Research Paradigm:** Design Science Research, Pragmatism  
**Human Participants:** None — benchmark schemas + synthetic degraded schemas

---

## 0. Relationship to Prior Proposals

This proposal unifies two threads developed separately:

- **AutoSchemaGraph** (March 2026): pipeline that ingests a raw relational schema and constructs an annotated semantic layer enabling NL-to-SQL. Contribution: understanding *what a schema means*.
- **DBT Reproducibility** (June 2026): dbt-based analytical pipeline applied to GitHub Issues data, evaluated against ACM reproducibility criteria. Contribution: *how to build analytically rigorous pipelines*.

**The combined insight:** if AutoSchemaGraph can understand what a schema means, it can also *write the dbt models* — generating not just annotations but executable, tested analytical code. The two pipelines compose into a single artifact: a tool that takes a raw database and produces a production-grade dbt project with zero manual configuration.

This is not two theses stitched together. It is one coherent artifact with a narrower, more concrete claim than either proposal alone.

---

## 1. Background and Motivation

Every SME with a production database faces the same wall: the database holds the business's operational truth, but extracting analytical insight requires a data engineer who can model it. The barrier is not compute — DuckDB runs on a laptop. The barrier is the **configuration gap**: someone must manually write the staging models, define the joins, declare the tests, document the columns. For a 20-table schema, this is 2–4 weeks of skilled labour (Source: dbt Community Survey 2023).

Existing approaches attack halves of the problem:

- **dbt itself** provides the framework but assumes a human writes the models.
- **dbt codegen package** auto-generates boilerplate staging SQL from an existing connected database — but produces no tests, no documentation, no joins, no business logic.
- **AutoSchemaGraph / semantic layer tools** understand schema meaning but stop at annotation — they do not emit executable dbt code.
- **LLM-based text-to-dbt tools** (emerging, e.g., Delphi, evidence.dev) require clean, well-named schemas and produce unreliable output on real-world messy databases.

**The gap:** no tool composes schema profiling, relationship inference, and semantic classification into a pipeline that emits a *complete*, tested, documented dbt project from an unannotated real-world schema.

**SchemaPipeline** closes this gap. Given a Postgres/DuckDB/SQLite connection, it:
1. Profiles every column (type, cardinality, null rate, value distribution)
2. Infers undeclared relationships (FK heuristics + embedding similarity on column names)
3. Classifies semantic types (identifier, timestamp, amount, category, free-text)
4. Generates `staging/` models (type casts, renames, null handling)
5. Generates `intermediate/` models (joins on inferred relationships, deduplication)
6. Generates `schema.yml` with `not_null`, `unique`, `accepted_values` tests and LLM-produced column descriptions
7. Outputs a runnable `dbt project` that passes `dbt build` on the first attempt

The thesis evaluates how well this works, where it fails, and what the failure modes cost the user.

---

## 2. Research Questions

**RQ1 (Problem Characterisation):** What schema-level properties — missing FK declarations, cryptic column names, naming inconsistency, mixed semantic types in a single column — cause dbt model generation to fail or produce incorrect output, and what is their distribution across real-world public benchmark schemas?

**RQ2 (Design):** How can schema profiling, heuristic relationship inference, semantic type classification, and LLM-assisted column labeling be composed into a pipeline that generates syntactically correct, semantically meaningful dbt staging and intermediate models from an unannotated relational schema?

**RQ3 (Evaluation — Correctness):** To what extent do SchemaPipeline-generated dbt models pass `dbt build` without modification, and how does generated model quality — measured by test coverage, documentation completeness, and join accuracy — compare against manually authored dbt projects on the same schemas?

**RQ4 (Evaluation — Degradation):** At what level of schema disorder does automated generation fail, what types of errors dominate, and what is the minimum manual correction effort required to make generated projects production-usable?

---

## 3. Research Philosophy and Design

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | Schema disorder properties exist independently; a generated model either compiles and produces correct output or it does not |
| **Epistemology** | Pragmatism | The artifact is evaluated by whether it works — measurable via build pass rate, test coverage, documentation score |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | Primary output is an artifact; DSR formalises design, build, and evaluation cycle |
| **Strategy** | Artifact construction + controlled evaluation on benchmark schemas | No human participants; evaluation is against known-correct manually authored baselines |
| **Data** | Benchmark schemas (TPCH, AdventureWorks, Northwind, BIRD) + degraded synthetic variants | Fully reproducible; zero human participants |

**DSR Cycle:**
1. **Problem Identification** → Schema disorder taxonomy from RQ1; dbt codegen gap in existing literature
2. **Objectives** → Runnable generated project on first attempt; measurable quality vs. manual baseline
3. **Design & Develop** → SchemaPipeline (5-stage pipeline, detailed in Section 5)
4. **Demonstrate** → Run on 4 benchmark schemas clean + 3 degradation levels each
5. **Evaluate** → Build pass rate, test coverage %, documentation completeness score, join accuracy, correction effort (minutes)
6. **Communicate** → Thesis + open-source SchemaPipeline repository

---

## 4. Scope Decision: What SchemaPipeline Does NOT Do

To keep this feasible in 3 months, the following are explicitly out of scope:

| Out of scope | Reason |
|---|---|
| Mart layer generation (fact tables, aggregates) | Requires business context a schema cannot provide; this is genuinely unsolvable without human input |
| NL-to-SQL on generated models | That is AutoSchemaGraph's contribution; kept separate to avoid scope creep |
| Cloud database connectors (Snowflake, BigQuery) | DuckDB + Postgres covers the SME use case; cloud adds infrastructure complexity with no research value |
| Real SME production schemas | Requires data access agreements; benchmark schemas with controlled degradation provide cleaner evaluation |
| UI / web application | CLI tool is sufficient; a UI adds weeks of work with no academic contribution |

The thesis claim is bounded: **SchemaPipeline correctly generates staging and intermediate layers.** The mart layer is future work, explicitly stated as such.

---

## 5. Artifact Design: The SchemaPipeline Architecture

### 5.1 Pipeline stages

```
Raw DB connection (SQLite / DuckDB / Postgres)
        │
        ▼
┌─────────────────────┐
│  Stage 1: Profiler  │  Column stats: type, cardinality, null%, min/max, sample values
└─────────────────────┘
        │
        ▼
┌──────────────────────────────┐
│  Stage 2: Relationship Infer │  FK heuristics (id suffix matching, cardinality ratio,
└──────────────────────────────┘  column name embedding cosine similarity via sentence-transformers)
        │
        ▼
┌──────────────────────────────────┐
│  Stage 3: Semantic Classifier    │  Rule-based + local LLM (Ollama/llama3):
└──────────────────────────────────┘  identifier / timestamp / amount / category / free-text
        │
        ▼
┌──────────────────────────────────────┐
│  Stage 4: dbt Code Generator        │  Jinja2 templates → .sql files + schema.yml
└──────────────────────────────────────┘  staging models: type casts, renames, null coalescing
                                          intermediate models: joins on inferred relationships
                                          schema.yml: tests + LLM-generated column descriptions
        │
        ▼
┌──────────────────────────────────┐
│  Stage 5: Validation             │  dbt build (compile + run + test)
└──────────────────────────────────┘  reports: build pass/fail, test count, doc coverage %
        │
        ▼
Generated dbt project (git-ready, runnable)
```

### 5.2 Stack

| Component | Technology | Rationale |
|---|---|---|
| Schema profiling | SQLAlchemy + ydata-profiling | Mature, handles all target DB dialects |
| Relationship inference | sentence-transformers (all-MiniLM-L6-v2) + heuristics | Local inference, no API calls on real data |
| Semantic classification | Rule-based first pass + Ollama llama3 for ambiguous cases | Privacy-preserving; runs offline |
| Code generation | Jinja2 templates | Simple, auditable, no magic |
| Target DB | DuckDB (primary), Postgres (secondary) | DuckDB eliminates infrastructure; Postgres is SME standard |
| Validation | dbt Core CLI | Ground truth — if dbt build passes, the generated project is correct |

### 5.3 Generated output example

For a table `ord` with columns `o_id`, `c_id`, `amt`, `ts`, `stat`:

**`staging/stg_ord.sql`** (generated):
```sql
with source as (
    select * from {{ source('raw', 'ord') }}
),
renamed as (
    select
        o_id        as order_id,          -- inferred: identifier
        c_id        as customer_id,       -- inferred: foreign key → customers
        amt         as order_amount,      -- inferred: amount (float)
        ts          as created_at,        -- inferred: timestamp
        stat        as order_status       -- inferred: category
    from source
)
select * from renamed
```

**`schema.yml`** (generated, excerpt):
```yaml
- name: stg_ord
  description: "Staged orders table. Source: raw.ord."
  columns:
    - name: order_id
      description: "Primary identifier for each order."
      tests: [not_null, unique]
    - name: customer_id
      description: "Foreign key referencing customers."
      tests: [not_null, {relationships: {to: ref('stg_customers'), field: customer_id}}]
    - name: order_amount
      description: "Monetary value of the order."
      tests: [not_null]
    - name: order_status
      description: "Current status of the order."
      tests: [{accepted_values: {values: ['pending', 'complete', 'cancelled', 'returned']}}]
```

---

## 6. Evaluation Design

### 6.1 Benchmark schemas

| Schema | Tables | Declared FKs | Naming quality | Why included |
|---|---|---|---|---|
| TPC-H | 8 | All declared | Clean (`l_orderkey`, etc.) | Standard warehouse benchmark |
| AdventureWorks | 71 | All declared | Clean (PascalCase) | Complex real-world structure |
| Northwind | 13 | All declared | Clean | Classic SME-scale schema |
| BIRD benchmark subset | ~20 avg | Many missing | Mixed quality | Closest to real-world disorder |

### 6.2 Degradation levels (synthetic)

For each benchmark schema, three degraded variants are generated programmatically:

| Level | Degradations applied |
|---|---|
| **L1 — Mild** | Remove 50% of FK declarations; rename 30% of columns to abbreviations |
| **L2 — Moderate** | Remove all FK declarations; rename 70% of columns; add 3 mixed-type columns |
| **L3 — Severe** | L2 + remove all column type information (all VARCHAR); add 5 tables with no obvious relationships |

### 6.3 Metrics

| Metric | Definition | Target |
|---|---|---|
| **Build pass rate** | % of generated projects that pass `dbt build` without modification | ≥80% on L0 (clean), ≥50% on L2 |
| **Test coverage** | Avg tests per column in generated `schema.yml` | ≥1.5 on clean schemas |
| **Documentation completeness** | % of columns with non-empty description | ≥90% on clean schemas |
| **Relationship recall** | % of true FK relationships correctly inferred | ≥70% on L0, measured vs. ground truth |
| **Correction effort** | Minutes of manual editing to reach `dbt build` pass on failed projects | Measured and reported per degradation level |

### 6.4 Baseline

Manual dbt projects are authored by the researcher for each benchmark schema (clean version only), following dbt best practices. These serve as the quality ceiling. Generated projects are scored as a percentage of manual baseline quality.

---

## 7. Honest Feasibility Assessment

### What makes this achievable in 3 months

- Stages 1–2 (profiling + relationship inference) have mature library support — not built from scratch
- Stage 4 (code generation) is Jinja2 template filling — not ML, not complex
- Evaluation on benchmark schemas is entirely offline and self-contained
- dbt build is a binary pass/fail — no ambiguous human evaluation required

### What could go wrong

| Risk | Likelihood | Mitigation |
|---|---|---|
| Relationship inference recall too low on L2/L3 | Medium | Scope the thesis claim to L0/L1 only; report L2/L3 as boundary findings |
| LLM column descriptions are inconsistent | Low | Fall back to rule-based descriptions for all columns; LLM is enhancement only |
| dbt intermediate model generation requires business logic that can't be inferred | High for complex schemas | Scope intermediate layer to join-only models; no aggregations in generated code |
| 3-month timeline too tight | Medium | Drop AdventureWorks (71 tables) if profiling phase runs long; 3 schemas still sufficient |

### Scope comparison vs. AutoSchemaGraph alone

| | AutoSchemaGraph (original) | SchemaPipeline (this proposal) |
|---|---|---|
| Output | Knowledge graph + NL-to-SQL | Runnable dbt project |
| NL-to-SQL component | Yes — core contribution | **No — explicitly out of scope** |
| Evaluation | Query accuracy on Spider/BIRD | Build pass rate, test coverage, correction effort |
| Human participants | Required for "user exploration sessions" | **None** |
| 3-month feasibility | Marginal | **Achievable** — scoped narrowly |

Removing NL-to-SQL from the scope is what makes this tractable in summer. The AutoSchemaGraph NL-to-SQL layer becomes a natural follow-on project or Chapter 9 "Future Work."

---

## 8. Commercial and Impact Potential

### Direct utility

- Any SME with a Postgres database can run `schemapipeline --db postgres://...` and receive a git-ready dbt project in minutes instead of weeks
- Your own YouTrack team: run SchemaPipeline against the YouTrack API export → get a tested analytical pipeline for sprint health, issue resolution, backlog growth — immediately usable

### Product path (post-thesis)

The CLI tool is the seed. The product trajectory:
1. **CLI (thesis output):** `schemapipeline --db <connection>` → dbt project
2. **Web wrapper:** connect DB → download generated project (no dbt expertise needed)
3. **Combined with AutoSchemaGraph:** after generating dbt marts, layer NL-to-SQL on top → full self-service analytics from a raw database with no configuration

This is the product that AutoSchemaGraph was gesturing at but couldn't quite close: the final step from "understood schema" to "running analytics" was always missing. SchemaPipeline is that step.

### Compared to LinearB / Swarmia

Those tools are SaaS dashboards. SchemaPipeline generates code the user owns, runs locally, and can modify. Different value proposition: **portability and transparency** over managed dashboards — relevant to SMEs with data sovereignty concerns.

---

## 9. Chapter Structure

| Chapter | Title | Content |
|---|---|---|
| 1 | Introduction | The SME analytics configuration gap; dbt codegen state of art; contribution overview |
| 2 | Literature Review | dbt in industry; semantic layer tools; schema reverse engineering; LLM code generation; DSR methodology |
| 3 | Research Design | DSR cycle, RQ operationalisation, benchmark schema selection, degradation protocol, evaluation metrics |
| 4 | SchemaPipeline Architecture | All 5 stages in detail; design decisions; technology choices; scope boundaries |
| 5 | Implementation | Profiler, relationship inference (heuristics + embeddings), semantic classifier, code generator, validator |
| 6 | Evaluation — Correctness | Build pass rates across schemas and degradation levels; relationship recall; test/doc coverage |
| 7 | Evaluation — Failure Analysis | Error taxonomy; which schema disorders cause which failure modes; correction effort data |
| 8 | Discussion | Boundary conditions; overhead vs. manual authoring; commercial path; AutoSchemaGraph NL-to-SQL as future work |
| 9 | Conclusion | Contributions, limitations, recommendations for SME adoption |

---

## 10. Timeline (June – August 2026)

| Week | Milestone |
|---|---|
| 1–2 | Literature review; finalise RQ operationalisation; set up benchmark schemas in DuckDB |
| 3 | Stage 1: Schema profiler (SQLAlchemy + ydata-profiling); column stats extraction |
| 4 | Stage 2: Relationship inference (FK heuristics + sentence-transformers); recall measurement on clean schemas |
| 5 | Stage 3: Semantic type classifier (rule-based + Ollama); validate on benchmark column samples |
| 6–7 | Stage 4: dbt code generator (Jinja2 templates); staging model generation; schema.yml generation |
| 8 | Stage 4 continued: intermediate model generation (join logic from inferred relationships) |
| 9 | Stage 5: Validation loop (dbt build integration); error reporting |
| 10 | Generate degraded schema variants (L1–L3); run full evaluation battery |
| 11 | Manual baseline dbt projects for each benchmark; score generated vs. manual |
| 12 | Write Chapters 1–3 |
| 13 | Write Chapters 4–5 |
| 14 | Write Chapters 6–8 |
| 15 | Write Chapter 9; revisions |
| 16 | Final submission |

---

## 11. Key References (Indicative)

- Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly*, 28(1), 75–105.
- Peffers, K., et al. (2007). A design science research methodology for information systems research. *JMIS*, 24(3), 45–77.
- Xiao, G., et al. (2018). Ontop: Answering SPARQL queries over relational databases. *Semantic Web*, 11(5).
- Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using siamese BERT-networks. *EMNLP 2019*.
- dbt Labs. (2026). dbt Core documentation. https://docs.getdbt.com
- Transaction Processing Performance Council. (2023). TPC-H benchmark specification.
- Li, J., et al. (2023). Can LLM already serve as a database interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs. *NeurIPS 2023*. [BIRD benchmark]
- Profiling library: ydata-profiling. https://github.com/ydataai/ydata-profiling
