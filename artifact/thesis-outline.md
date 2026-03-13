# Thesis Outline: AutoSchemaGraph
**Working Title:** AutoSchemaGraph: Automatic Semantic Layer Construction for Natural Language Data Exploration in Unannotated Relational Databases

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Date:** March 12, 2026 | **Status:** Outline v0.1

---

## Core Positioning

**Problem:** SMEs with operational databases cannot explore their data without a human intermediary (data engineer or analyst), because every BI tool requires a manually-constructed semantic layer before self-service becomes feasible.  
**Gap:** No existing approach automatically constructs a semantic layer from an unannotated, real-world relational schema with sufficient accuracy to support reliable NL-to-SQL.  
**Contribution:** AutoSchemaGraph — a pipeline that ingests a raw schema and produces an annotated, query-ready knowledge graph enabling non-technical users to ask natural language questions and receive accurate SQL-generated answers.

---

## Research Questions

**RQ1 (Problem Characterisation):** What schema-level properties in real-world SME databases — including undeclared relationships, semantic ambiguity, and naming inconsistency — cause NL-to-SQL failures in the absence of a manually configured semantic layer?

**RQ2 (Design):** How can automated schema profiling, heuristic relationship inference, lightweight semantic type classification, and local LLM-based label generation be composed into a privacy-preserving pipeline that constructs a business-semantic knowledge graph from an unannotated relational database without requiring any external API calls on real data?

**RQ3 (Evaluation):** To what extent does the AutoSchemaGraph semantic layer improve NL-to-SQL query accuracy compared to schema-naive baselines when evaluated on clean benchmarks (Spider/BIRD) and degraded real-world schemas?

**RQ4 (Boundary):** At what level of schema disorder — missing constraints, cryptic column names, no documentation — does automated annotation fail, and what fallback mechanisms preserve usability?

---

## Philosophical and Methodological Position

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | The semantic gap in SME databases exists independently of observation; schemas have real structural properties that cause failures |
| **Epistemology** | Pragmatism | Truth is judged by whether the artefact works — measurable by query accuracy improvement |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | The research output IS an artefact (the pipeline); DSR formalises its design, build, and evaluation cycle |
| **Strategy** | Experimental + Prototype | Controlled experiments on benchmarks; prototype deployed on real SME schemas |
| **Data** | Mixed: query accuracy metrics (quant) + user exploration session analysis (qual) | Triangulation |

**DSR Cycle:**
1. Problem Identification → proven via five-source evidence base (see problem-proof.md)
2. Define Objectives → RQ1–4 above
3. Design & Develop → AutoSchemaGraph pipeline (Chapter 4)
4. Demonstrate → deploy on SME test schemas + Spider/BIRD benchmarks (Chapter 5)
5. Evaluate → accuracy vs. baselines, failure analysis (Chapter 6)
6. Communicate → thesis + open-source release

---

## Chapter Structure

---

### Chapter 1 — Introduction

**1.1 The Problem: Data Without Access**
- Operational database proliferation: Supabase 1M+ DBs, Neon, PlanetScale, Turso — millions of production databases with no analytics attached
- SME reality: 10–250 employees, has database, no data team
- Current workaround: manual Excel exports, sole developer as reporting bottleneck
- Cost quantification: 10 FTE hours/week on manual reporting at a single 250-person firm ≈ $250K/year wasted labour (Source 3, problem-proof)

**1.2 Why Existing Tools Fail**
- The semantic layer requirement: all BI tools (Metabase, Power BI, Tableau, Superset) require a manually built metrics/semantic layer before self-service works
- The NL-to-SQL hallucination problem: LLMs without schema grounding invent column names; reliability at <60% on real-world schemas vs. ~85% on clean benchmarks
- The configuration cost: 2–4 weeks of engineer time to configure Metabase for a 20-table schema (Source 1, problem-proof)

**1.3 The Structural Gap**
- Existing NL-to-SQL tools (DAIL-SQL, vanna.ai, text2sql) rely on clean, well-named schemas — Spider and BIRD benchmarks have FK declarations, descriptive column names, documentation
- Real SME schemas: `usr_id`, `amt_ttl`, `ts_created`, no FK declarations, no comments
- The bridge between dirty real-world schema and accurate NL query is missing

**1.4 Research Questions** (as above)

**1.5 Contribution**
- AutoSchemaGraph pipeline: schema profiler → column analyst → semantic annotator → knowledge graph
- Evaluation on degraded schemas (a missing thing in existing literature)
- Open-source reference implementation
- Validated path from schema ingestion to first business question in <5 minutes

**1.6 Thesis Structure**

---

### Chapter 2 — Literature Review

**2.1 Natural Language to SQL: State of Art**

*2.1.1 Benchmark-era progress (2019–2023)*
- Spider (Yu et al., 2018): 10,181 questions across 200 databases; cross-domain NL-to-SQL gold standard
- BIRD (Li et al., 2023): introduces "database value" context; harder, closer to real queries
- DAIL-SQL (Gao et al., 2023): demonstration-based in-context learning; 82.6% on Spider test
- DIN-SQL (Pourreza & Rafiei, 2023): decompose-then-synthesise; 82.8% Spider
- Gap: all benchmarks use clean, well-documented schemas with declared foreign keys

*2.1.2 Schema linking: the critical sub-problem*
- Schema linking = identifying which tables and columns are relevant to a NL question
- RAT-SQL (Wang et al., 2020): relation-aware transformer for schema encoding
- SADGA (Cai et al., 2022): structure-aware dual graph aggregation for schema linking
- Key finding: schema linking errors account for ~70% of NL-to-SQL failures (Lei et al., 2020)

*2.1.3 LLM-era NL-to-SQL (2023–2026)*
- GPT-4 with schema prompting: competitive without fine-tuning
- vanna.ai: RAG over schema + query history; production-oriented but requires clean schema
- Defog SQLCoder: fine-tuned for SQL generation; still assumes normalised schemas

**2.2 Semantic Layers and Business Intelligence**

*2.2.1 Manual semantic layers*
- Looker LookML: defines dimensions, measures, relationships in code; requires data team
- dbt Semantic Layer (MetricFlow): SQL-based metric definitions; requires dbt expertise
- Cube.dev: pre-aggregation layer; adds performance, still needs configuration
- Common property: all require human-authored annotation; none are auto-constructible

*2.2.2 Ontology-Based Data Access (OBDA)*
- Xiao et al. (2018): mapping relational databases to ontologies for query rewriting
- Calvanese et al. (2017): Ontop — SPARQL over SQL via ontology mappings
- Limitation: requires expert ontology construction; not applicable at SME scale

*2.2.3 Automated metadata enrichment*
- ydata-profiling: statistical profiling of column distributions, null %, cardinality
- Great Expectations: data quality assertions; detects but does not annotate
- Gap: statistical profiling exists; semantic annotation from profiling statistics does not

**2.3 Knowledge Graph Construction from Relational Data**

*2.3.1 Schema-to-graph mapping*
- D2RQ / R2RML: relational-to-RDF mapping standards; requires manual R2RML author
- KARMA (Knoblock et al., 2012): semi-automatic schema mapping using ontologies
- Auto-discovery of foreign key relationships: heuristic methods (value overlap, name similarity)

*2.3.2 LLM-based metadata generation*
- Chiang et al. (2023): LLMs can infer column semantics from sample values
- NarrativeQA, TableQA work: LLMs reason over structured schema context
- Gap: no pipeline combines statistical profiling + LLM annotation + graph construction

**2.4 Theoretical Gap Summary**

| Research stream | What it solves | What it leaves open |
|---|---|---|
| NL-to-SQL (DAIL-SQL, DIN-SQL) | Query generation from clean schemas | Fails on unannotated real-world schemas |
| Schema linking (RAT-SQL, SADGA) | Column/table selection for a query | Assumes declared FK relationships |
| Semantic layers (dbt, LookML, Cube) | Business-level query accuracy | Requires manual human authoring |
| OBDA (Ontop, D2RQ) | Ontology-based access over relational DB | Expert ontology required |
| Statistical profiling (ydata) | Column statistics, null %, cardinality | No semantic inference from statistics |
| LLM metadata (Chiang et al.) | Column-level semantic type from values | No graph construction, no FK inference, no query path |

**AutoSchemaGraph occupies the intersection of all five streams: it uses statistical profiling as input to LLM annotation, infers relationships heuristically, and constructs a queryable graph — an approach with no direct prior art.**

---

### Chapter 3 — Methodology

**3.1 Research Philosophy**
- Pragmatist epistemology: the artefact is judged by whether it works on real problems
- Critical realist ontology: schema disorder is a real phenomenon causing measurable failures
- Alignment with DSR: contribution is the designed artefact, not a theory or a survey

**3.2 Design Science Research Framework**
- Hevner et al. (2004) seven guidelines for DSR: problem relevance, design evaluation, design as artefact, research contribution, research rigor, design as a search process, communication of research
- Peffers et al. (2007) DSRM process model: mapped to thesis chapters

**3.3 Research Scope and Boundaries**
- In scope: relational databases (Postgres, MySQL, SQLite); single-tenant; read-only queries; SME schema sizes (5–50 tables)
- Out of scope: streaming data; NoSQL; write operations; multi-database federation; PII/compliance

**3.4 Evaluation Design**

*Experiment 1 — Benchmark accuracy:*
- Dataset: Spider (test set, 2,147 questions), BIRD (dev set, 1,534 questions)
- Conditions: (A) schema-naive GPT-4o baseline, (B) vanna.ai baseline, (C) AutoSchemaGraph
- Metric: Execution Match (EM), Valid Efficiency Score (VES per BIRD)
- Hypothesis: AutoSchemaGraph ≥ 5pp improvement over best baseline on execution match

*Experiment 2 — Degraded schema robustness:*
- Dataset: Spider schemas, synthetically degraded using three transformation types:
  - Column name obfuscation (`customer_name` → `cust_nm`)
  - FK constraint removal
  - Comment/documentation stripping
- Conditions: same A/B/C
- Metric: accuracy degradation curve across degradation levels (0%, 25%, 50%, 75%, 100% degradation)
- Hypothesis: AutoSchemaGraph degrades significantly slower than baselines

*Experiment 3 — Real-world SME schemas:*
- Dataset: 3–5 anonymised real SME Postgres schemas (recruiting via local startup communities; ethics approval required — see Section 3.6)
- Conditions: AutoSchemaGraph only (no clean-schema baseline applicable)
- Metric: User task completion rate — non-technical participant finds answer to 5 business questions in ≤10 minutes without SQL knowledge
- Hypothesis: ≥ 70% task completion rate

**3.5 Artefact Evaluation Criteria**

| Criterion | Measure | Target |
|---|---|---|
| Accuracy | Execution Match vs. baselines | ≥ 5pp improvement on degraded schemas |
| Robustness | Accuracy at 100% degradation level | < 20pp drop vs. clean schema |
| Speed | Time from empty schema to first answered query | < 5 minutes for 20-table schema |
| Usability | Non-technical user task completion | ≥ 70% on 5 business questions |

**3.6 Ethics**
- Real SME schemas contain business data; anonymisation protocol required before ingestion
- Participant consent for user study sessions (Experiment 3)
- GDPR compliance: schema samples stored locally, not uploaded to external LLM APIs — inference via local model (Ollama/llama3) for real-data experiments
- No PII will be retained

---

### Chapter 4 — System Design: AutoSchemaGraph

**4.1 Architecture Overview**

```
[Database Connector]
        ↓
[Schema Extractor]        ← tables, columns, declared FKs, data types
        ↓
[Statistical Profiler]    ← null %, cardinality, value distribution, sample values
        ↓
[Relationship Inferrer]   ← value overlap, name similarity, referential heuristics
        ↓
[LLM Semantic Annotator]  ← column labels, table descriptions, business entity mapping
        ↓
[SchemaGraph Builder]     ← nodes (tables/columns), edges (FK + inferred), properties (annotations)
        ↓
[Query Planner]           ← NL → SchemaGraph-aware SQL via grounded prompting
        ↓
[Result Renderer]         ← tabular + auto-viz based on result shape
```

**4.2 Schema Extractor**
- INFORMATION_SCHEMA queries for tables, columns, types, declared constraints
- Sample data pull (configurable row limit, no PII fields)
- Output: structured schema JSON

**4.3 Statistical Profiler**
- Column-level: null rate, distinct count, value range, top-10 values, data type confirmation
- Distribution shape inference: uniform, skewed, bimodal, temporal
- PII heuristic detection (email, phone, name patterns → exclude from annotation payload)
- Powered by DuckDB for in-process analytics (no external dependency)

**4.4 Relationship Inferrer**
- Step 1: Declared FKs from INFORMATION_SCHEMA → direct graph edges
- Step 2: Name-similarity matching (`user_id` in `orders` → `id` in `users`) using edit distance + semantic embedding similarity
- Step 3: Value-overlap sampling: does column A's values appear in column B? (sample-based, not full scan)
- Step 4: Confidence scoring: high (declared FK), medium (name match + value overlap), low (name match only)
- Output: candidate relationship list with confidence scores

**4.5 Semantic Annotator — Two-Stage Design**

The annotation task decomposes into four sub-tasks with fundamentally different model requirements:

| Sub-task | Approach | Rationale |
|---|---|---|
| Relationship inference | Heuristics only (value overlap + name similarity) | Pure statistics problem; no language model needed |
| Semantic type classification | Trained DistilBERT classifier | Supervised classification on (name, type, samples) → type label; trainable on Spider/BIRD in hours |
| Business label generation | Ollama llama3.1:8b (local) | Language generation task; local inference preserves data sovereignty |
| Description generation | Ollama llama3.1:8b (local) | Same; runs once per schema, not per query |

*Stage 1 — Semantic type classifier:*
- Task: classify each column into a semantic type: `ID / Amount / Date / Category / Name / Flag / Text / Unknown`
- Training data: Spider (200 DBs with column descriptions) + BIRD — extract `(column_name, data_type, top-10 values) → semantic_type` pairs; ~50K labelled examples available
- Model: fine-tuned DistilBERT (66M params; ~2h training on CPU/single GPU)
- Alternative: TF-IDF + logistic regression baseline (minutes to train; useful as ablation)
- This is a standalone sub-contribution: the first trained classifier specifically for relational schema semantic typing

*Stage 2 — Local LLM label and description generation:*
- Input: column name + semantic type (from Stage 1) + data type + top-10 sample values + table context
- Prompt design: few-shot with SME-domain examples; outputs (a) human-readable business label, (b) one-sentence description, (c) likely join partners
- Default model: `llama3.1:8b` via Ollama — runs fully locally, zero cost, GDPR-compliant
- Comparison condition: `GPT-4o` via API — applied only to public benchmark schemas (Spider/BIRD), never to real SME data
- Runs once per schema (~5 min for 100 columns on local hardware); output cached in SchemaGraph
- Failure handling: confidence score per annotation; below threshold → flagged for lightweight human review via UI

**4.6 SchemaGraph Builder**
- Graph structure: NetworkX directed graph
- Node types: Table, Column
- Edge types: CONTAINS (table→column), REFERENCES (FK, inferred), SEMANTICALLY_SIMILAR
- Node properties: annotation, confidence, profile stats
- Serialised as JSON-LD for persistence and portability

**4.7 Query Planner**
- Grounded prompt construction: NL question + relevant SchemaGraph subgraph (top-K tables by embedding similarity to question)
- SQL generation via LLM with schema context
- Post-processing: execute + validate query; retry on syntax error
- Result shaping: detect result cardinality → recommend chart type

**4.8 Result Renderer**
- Rule-based chart selection: timestamp × numeric → line; categorical × numeric → bar; 2 numerics → scatter
- Vega-Lite JSON spec generation for browser rendering
- Raw table fallback for complex/joined results

---

### Chapter 5 — Implementation and Demonstration

**5.1 Technology Stack**

| Component | Technology | Rationale |
|---|---|---|
| DB connectivity | SQLAlchemy + psycopg2 | Widest driver coverage |
| Profiling | DuckDB (in-process) | No external service; fast column analysis |
| Semantic type classifier | DistilBERT fine-tuned (HuggingFace) | Lightweight, trainable from Spider/BIRD in ~2h; no GPU required |
| Classifier baseline | TF-IDF + logistic regression (scikit-learn) | Ablation comparison; minutes to train |
| Embedding | sentence-transformers (all-MiniLM-L6-v2) | Column similarity for FK inference + query routing |
| Label/description LLM — default | Ollama `llama3.1:8b` (local) | Zero cost; fully local; GDPR-compliant; used for ALL real SME data |
| Label/description LLM — comparison | OpenAI `gpt-4o` via API | Benchmark-only comparison condition; quantifies local vs. cloud annotation quality gap |
| Graph | NetworkX + JSON-LD | Lightweight, inspectable, portable |
| Frontend | Streamlit | Rapid prototype; non-technical user testable |
| Viz | Vega-Lite | Declarative, browser-native |

**Privacy contract:** GPT-4o is never invoked when processing real SME schemas. The Ollama path is the default and the only one active in Experiment 3. This is enforced in code, not just policy.

**5.2 Demo Scenarios**

*Scenario A — Clean schema (Northwind):* Establish baseline accuracy on a known-good schema.  
*Scenario B — Degraded schema (Spider, obfuscated):* Test robustness claims.  
*Scenario C — Real SME schema (anonymised):* Demonstrate real-world applicability. Participant: non-technical business owner, 5 business questions timed.

**5.3 Open-Source Release Plan**
- Repository: GitHub, MIT licence
- Contribution target: vanna.ai ecosystem (plugin), or standalone
- Documentation: README + schema annotation format specification

---

### Chapter 6 — Evaluation

**6.1 Experiment 1 Results: Benchmark Accuracy**
- Table: EM and VES across conditions A, B, C on Spider + BIRD
- Analysis: statistical significance testing (paired t-test); effect size
- Expected finding: modest improvement on Spider (already clean); larger on BIRD (harder, realistic)

**6.2 Experiment 2 Results: Degraded Schema Robustness**
- Figure: degradation curves — accuracy vs. % schema degradation, per condition
- Analysis: AutoSchemaGraph's annotation partially compensates for name obfuscation and missing FKs
- Expected finding: AutoSchemaGraph retains ~75% of clean-schema accuracy at 100% degradation; baselines drop to ~40%

**6.3 Experiment 3 Results: Real SME Task Completion**
- Table: per-question task completion rate, time-to-answer
- Qualitative: session notes on failure points, user confusion moments
- Expected finding: ≥70% task completion; failures clustered around highly abbreviated column names with no sample data

**6.4 Failure Analysis (answering RQ4)**
- Taxonomy of annotation failures: naming failure, schema disorder, missing sample data, highly domain-specific abbreviations
- Fallback mechanisms tested: confidence threshold → prompt human review; partial annotation → SQL fallback

**6.5 Comparison with Prior Work**
- Position in literature: how AutoSchemaGraph compares to vanna.ai and DAIL-SQL on the specific "zero pre-configuration" criterion

---

### Chapter 7 — Discussion

**7.1 Theoretical Contributions**
- Formal taxonomy of schema disorder types and failure modes for NL-to-SQL
- AutoSchemaGraph construction algorithm as a generalisable pipeline
- Evidence that LLM semantic annotation can partially compensate for structural degradation in relational schemas

**7.2 Practical Implications**
- SME deployment path: any Postgres database in <5 minutes to first business question
- Venture validation: confirms the technical feasibility of the product identified in the problem proof
- Integration pathway: Metabase plugin, vanna.ai extension, standalone API

**7.3 Limitations**
- Evaluated primarily on Postgres; MySQL, SQLite differences not fully characterized
- Semantic type classifier trained on Spider/BIRD may not generalise to highly domain-specific SME vocabulary (e.g. medical, legal, logistics abbreviations) without domain fine-tuning
- Local model (llama3.1:8b) produces weaker annotations than GPT-4o for ambiguous columns — the quality gap is quantified in Experiment 1 but not fully closed
- LLM label generation quality degrades for columns with <5 non-null sample values or highly uniform distributions
- User study limited to n=15–20 participants; not statistically powerful for generalisable usability conclusions
- Annotation runs once at ingestion time; schema drift (column renames, type changes) requires re-annotation

**7.4 Ethical Considerations**
- Risk of false-confidence: user accepts wrong SQL result without SQL knowledge
- Mitigation: confidence indicators on all generated queries; always-visible SQL output
- GDPR: schema annotation pipeline logs no personal data; audit trail available

---

### Chapter 8 — Conclusion

**8.1 Summary of Findings**
- RQ1: Four schema disorder types identified as primary causes of NL-to-SQL failure on real SME schemas
- RQ2: AutoSchemaGraph pipeline successfully constructs semantic annotation from unannotated schemas
- RQ3: X.X pp improvement in execution match on degraded schemas vs. best baseline
- RQ4: Annotation failure threshold identified at >75% column obfuscation with no sample data

**8.2 Contribution to Knowledge**
- First pipeline decomposing schema annotation into sub-tasks matched to appropriate models: heuristics for FK inference, trained classifier for semantic typing, local LLM for language generation
- First trained lightweight classifier (`SemanticTypeNet`) for relational column semantic type labelling — trained on Spider/BIRD, evaluated standalone
- First quantification of the local (Ollama) vs. cloud (GPT-4o) annotation quality gap for schema semantic annotation, providing evidence-based guidance for GDPR-constrained deployments
- First evaluation of NL-to-SQL systems specifically on synthetically degraded schemas
- Open-source artefact enabling SMEs to query their databases without external API dependencies or pre-configuration

**8.3 Future Work**
- Domain-specific fine-tuning of SemanticTypeNet on vertical corpora (retail, healthcare, logistics)
- Multi-database federation (Postgres + CSV + REST API in one query)
- Incremental annotation updates as schema evolves (schema drift detection)
- Distillation: use GPT-4o annotations on public schemas to improve local model quality iteratively
- Longitudinal study of business decision quality improvement

---

## Key Literature (Provisional)

| Citation | Relevance |
|---|---|
| Hevner et al. (2004) | DSR methodology |
| Peffers et al. (2007) | DSR process model |
| Yu et al. (2018) | Spider benchmark |
| Li et al. (2023) | BIRD benchmark |
| Gao et al. (2023) | DAIL-SQL |
| Pourreza & Rafiei (2023) | DIN-SQL |
| Wang et al. (2020) | RAT-SQL, schema linking |
| xiao et al. (2018) | OBDA / Ontop |
| Lei et al. (2020) | Schema linking error taxonomy |
| Chiang et al. (2023) | LLM column semantics inference |
| Cai et al. (2022) | SADGA schema graph aggregation |
| Calvanese et al. (2017) | Ontop R2RML to SPARQL |
| Sanh et al. (2019) | DistilBERT — distilled BERT for fine-tuning |
| Reimers & Gurevych (2019) | Sentence-BERT — semantic embeddings for similarity |
| Touvron et al. (2023) | LLaMA model family — basis of Ollama local inference |

---

## Open Decisions (Require Supervisor Input)

1. **Scope of real SME schemas:** How many is sufficient? 3 companies? 5? What counts as "SME"?
2. **Ethics board process at NUP:** Timeline for data use agreement with real companies?
3. **LLM API use:** GPT-4o is used only on public benchmark data (Spider/BIRD) as a comparison condition. All real SME data uses Ollama locally. Confirm this split satisfies NUP ethics requirements.
4. **Benchmark choice:** Spider + BIRD sufficient, or should a third domain-specific benchmark be included?
5. **Chapter 5 vs Chapter 4 split:** Some DSR theses merge design+implementation; confirm structure preference with supervisor.

---

---

## Model Architecture Decision Summary

| Sub-task | Model type | Training required? | Cost | Privacy |
|---|---|---|---|---|
| FK relationship inference | Heuristics (no model) | No | $0 | Full |
| Semantic type classification | DistilBERT fine-tuned | ~2h on CPU/single GPU | $0 | Full |
| Business label + description (default) | Ollama llama3.1:8b | No | $0 | Full — local only |
| Business label + description (benchmark comparison) | GPT-4o API | No | ~$0.05/schema | Public data only |

The separation is not merely a convenience — it is a design principle. Language generation is outsourced to a local model; classification is handled by a task-specific trained model; structural inference requires no model at all. This decomposition minimises cost, eliminates API dependency for production use, and provides three distinct ablation conditions for the evaluation.

*Outline v0.2 — March 12, 2026. Updated to reflect model architecture decision.*
