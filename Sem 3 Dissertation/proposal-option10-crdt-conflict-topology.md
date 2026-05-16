# Thesis Proposal: Conflict Graph Topology as a Predictor of Sync Latency in Local-First CRDT Protocols

**Programme:** MSc Information Systems Design and Innovation
**Proposed Title:** Structural Properties of Concurrent Edit Graphs as Predictors of Synchronization Latency in CRDT-Based Local-First Architectures: A Comparative Benchmarking Study
**Research Paradigm:** Post-positivism, Deductive, Quantitative Experimental

---

## 1. Background and Motivation

Local-first software — applications that store data locally and synchronize peer-to-peer without a central server — represents a fundamental architectural alternative to cloud-dependent systems. The defining mechanism is the Conflict-free Replicated Data Type (CRDT): a data structure that guarantees eventual consistency across distributed peers without requiring coordination during edits. Production implementations include Yjs (used in VS Code Live Share, Jupyter collaboration), Automerge (used in Ink & Switch's local-first projects), Loro, and Diamond Types.

Existing benchmarks compare CRDT protocols on throughput under simple append workloads — sequential insertions into a shared document. This is not the hard case. The hard case is concurrent edits: multiple peers modifying overlapping regions of a shared artifact simultaneously. The structure of concurrent edits — how many peers are involved, how much their changes overlap, how deep the causal dependency chain runs — forms a graph: the concurrent edit graph. Intuitively, a star-shaped conflict (one edit conflicting with many others) should behave differently from a mesh conflict (all edits mutually overlapping), but no empirical study has tested this systematically.

The research gap is specific and actionable. CRDT protocol authors optimize for the common case of sequential edits. The relationship between *conflict graph topology* — betweenness centrality, conflict depth, branching factor of the causal tree — and synchronization latency distribution has not been empirically characterized. Without this characterization, application developers cannot make informed architectural choices when their use case involves high-conflict workloads (collaborative code editing, real-time design tools, multiplayer document co-authoring).

---

## 2. Research Questions

RQ1: Does the topological structure of a concurrent edit graph (star, chain, mesh, tree) produce measurably different synchronization latency distributions across CRDT protocols?

RQ2: Which graph-theoretic properties of a conflict workload — branching factor, conflict depth, concurrent peer count — correlate most strongly with 99th percentile merge latency?

RQ3: Do CRDT protocols differ in their sensitivity to conflict graph topology, and if so, which structural properties expose the largest inter-protocol performance divergence?

---

## 3. Research Philosophy and Design

Ontology: Critical realism. CRDT merge operations are deterministic computations on objective data structures. Latency measurements are physical phenomena — clock cycles consumed by a specific algorithm processing a specific input.

Epistemology: Post-positivism. The study manipulates conflict graph topology as an independent variable, measures latency as the dependent variable, and tests whether the relationship is statistically significant and practically meaningful.

Research strategy: Controlled quantitative experiment. No human participants. All measurements are produced by running open-source CRDT implementations on synthetic workloads generated programmatically. Fully reproducible — all code, workloads, and raw measurements are published alongside the thesis.

This is a benchmarking study with a graph-theoretic experimental design. The distinction from a standard benchmark: workloads are *systematically varied by graph topology*, not just by size. This experimental dimension is what generates the novel contribution.

---

## 4. Data Collection

Source: Synthetic conflict workloads generated programmatically. No external datasets required.

CRDT implementations under study:
- Yjs (JavaScript/TypeScript, most widely deployed)
- Automerge v2 (Rust core with JS bindings)
- Loro (Rust, newer, claims performance improvements over Automerge)
- Diamond Types (Rust, developed by Automerge author, optimized for text)

All four are open-source, actively maintained, and expose programmatic APIs for applying operations and measuring merge time.

Workload taxonomy — four conflict graph topologies:
- Star: one base revision, N peers each making independent edits to the same region. Conflict count scales with N.
- Chain: peer A edits, then peer B edits on top of A's unmerged version, then peer C on top of B's, etc. Causal depth scales linearly.
- Mesh: all N peers edit simultaneously, all edits overlap with all others. Maximum conflict density.
- Tree: binary branching — conflicts split and re-merge hierarchically.

Parameters varied per topology:
- Peer count N: 2, 4, 8, 16, 32
- Edit size: 10 chars, 100 chars, 1,000 chars per operation
- Overlap ratio: 0% (non-overlapping), 50%, 100% (fully overlapping edits)

Total experimental conditions: 4 topologies × 5 peer counts × 3 edit sizes × 3 overlap ratios × 4 protocols = 720 conditions. Each condition runs 100 iterations on the M4 Pro. Estimated runtime: under 48 hours total.

Ethical considerations: Entirely synthetic data. No human participants, no personal data, no GDPR scope.

---

## 5. Operationalisation of Variables

Independent variables (conflict graph properties):
- Topology type (categorical: star, chain, mesh, tree)
- Peer count N (ordinal: 2–32)
- Edit size in characters (ordinal: 10, 100, 1,000)
- Overlap ratio (continuous: 0.0–1.0)
- Derived graph metrics per workload: branching factor, conflict depth (longest causal chain), average degree of conflict nodes

Dependent variables:
- Merge latency: time in microseconds from receiving the last remote operation to completing merge, measured via high-resolution monotonic clock (Node.js `process.hrtime.bigint()` for JS implementations, `std::time::Instant` for Rust)
- P50, P95, P99 latency per condition
- Document size growth: bytes of CRDT state after N operations (tombstone accumulation measure)
- Memory consumption during merge: heap allocation delta

Control variables:
- Hardware fixed: all measurements on M4 Pro, single-threaded execution, thermal throttling monitored
- CRDT implementation version pinned at start of study, not updated during data collection
- Warmup: 20 iterations discarded before measurement to account for JIT compilation in JS implementations

---

## 6. Analysis Method

Step 1 — Workload generator: Python script generates CRDT operation sequences for each topology/parameter combination. Operations serialized to JSON for reproducibility and cross-implementation replay.

Step 2 — Benchmark harness: Separate harness per implementation (Node.js for Yjs, Node.js with WASM for Automerge/Loro, native Rust binary for Diamond Types). Each harness applies the operation sequence, measures merge latency per operation, and writes results to CSV.

Step 3 — Statistical analysis:
- Kruskal-Wallis H test: non-parametric comparison of latency distributions across topology types (non-normal distributions expected)
- Post-hoc Dunn test with Bonferroni correction: pairwise topology comparisons per protocol
- Spearman correlation: between derived graph metrics (conflict depth, branching factor) and P99 latency
- Mixed ANOVA equivalent (non-parametric): protocol × topology interaction to address RQ3
- Effect size: eta-squared for topology effect, r for correlation findings

Step 4 — Document size analysis: linear regression of document byte size on operation count, segmented by topology and protocol. Slope difference indicates tombstone accumulation rate.

Step 5 — Visualization: heatmaps of P99 latency across topology × peer count for each protocol; enables direct visual comparison for the thesis.

---

## 7. Expected Contribution

Theoretical: The first empirical characterization of conflict graph topology as a predictor of CRDT merge latency, extending distributed systems performance theory with a graph-theoretic experimental framework. Establishes which topological properties are the critical performance determinants — branching factor vs. conflict depth vs. overlap ratio.

Practical: A public benchmark dataset and harness that protocol implementers and application developers can use to evaluate CRDT performance under their specific workload topology. Directly informs architectural decisions for collaborative editor design and real-time sync infrastructure.

Design guidelines: The thesis produces a decision matrix — given a predicted conflict topology in your application, which CRDT protocol produces acceptable P99 latency? This is the engineering artifact practitioners need and currently lack.

Future AI extension: A workload-topology classifier that monitors live edit streams, identifies emerging conflict graph patterns in real time, and switches between CRDT backends or triggers merge scheduling strategies to avoid latency spikes before they occur. The thesis data provides the training signal — which topologies, at which thresholds, cause latency exceedances in which protocols.

---

## 8. Limitations

Synthetic workloads do not capture the full complexity of real collaborative editing patterns — user behavior produces irregular operation timing, variable edit sizes, and non-uniform conflict distributions. Mitigation: the taxonomy is derived from analysis of real edit traces from the Automerge paper's dataset (Martin & Kleppmann, 2022); topology parameters are calibrated to real-world ranges. Measurements are hardware-specific to the M4 Pro; absolute latency numbers will differ on other hardware, but relative protocol rankings and topology sensitivity patterns are expected to generalize. JavaScript implementations are subject to V8 JIT variability; warmup iterations and median-of-100 measurement strategy mitigate but do not eliminate this noise.

---

## 9. Preliminary Literature

- Shapiro, M. et al. (2011). Conflict-free replicated data types. SSS 2011. https://doi.org/10.1007/978-3-642-24550-3_29
- Kleppmann, M. et al. (2019). Local-first software: you own your data, in spite of the cloud. Onward! 2019. https://doi.org/10.1145/3359591.3359737
- Martin, S., Kleppmann, M. (2022). Editing traces dataset. https://github.com/automerge/automerge-perf
- Weidner, M. et al. (2022). CRDTs for mortals. PaPoC 2022. https://doi.org/10.1145/3517209.3524082
- van der Linde, A. et al. (2016). Δ-CRDTs: making δ-CRDTs delta-based. PaPoC 2016. https://doi.org/10.1145/2911151.2911163
- Barabási, A.L., Albert, R. (1999). Emergence of scaling in random networks. Science, 286(5439). https://doi.org/10.1126/science.286.5439.509

---

## 10. Timeline

Month 1: Literature review, CRDT implementation survey, workload generator construction
Month 2: Benchmark harness development for all four implementations, calibration runs
Month 3: Full 720-condition data collection on M4 Pro
Month 4: Statistical analysis — Kruskal-Wallis, Dunn tests, Spearman correlations
Month 5: Protocol interaction analysis (RQ3), document size regression, visualization
Month 6: Results interpretation, threats to validity, benchmark dataset packaging and publication
Months 7–8: Thesis writing, revision, submission
