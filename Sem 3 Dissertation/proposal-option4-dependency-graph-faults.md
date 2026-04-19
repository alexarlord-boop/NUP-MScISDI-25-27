# Thesis Proposal: Dependency Graph Topology as a Predictor of Software Fault Proneness

**Programme:** MSc Information Systems Design and Innovation
**Proposed Title:** Graph-Theoretic Analysis of Software Dependency Structures as Fault Predictors: An Empirical Study of Python and Kotlin Open-Source Systems
**Research Paradigm:** Post-positivism, Deductive, Quantitative Archival

---

## 1. Background and Motivation

Software quality research has long sought predictors of fault-prone modules. The dominant approach uses code-level metrics — lines of code, cyclomatic complexity, Halstead volume — derived from the Chidamber and Kemerer suite (1994). These metrics measure *within-module* properties. They do not capture how a module sits inside the broader system structure.

A dependency graph treats a software system as a network: nodes are modules (classes, packages, or services), and directed edges represent import or call dependencies. Graph-theoretic properties — betweenness centrality, degree, clustering coefficient — describe structural position, not internal complexity. A module with high betweenness centrality sits on many shortest paths between other modules; changes to it propagate widely, and failures in it block many execution paths.

The research gap is specific. Existing empirical studies test coupling *counts* (Afferent/Efferent coupling, Ce/Ca). They do not test whether the *topological position* of a module in the dependency network — independent of raw coupling count — predicts fault density. This distinction matters: two modules can have identical coupling counts but radically different centrality scores depending on where they sit in the graph.

---

## 2. Research Questions

RQ1: Does betweenness centrality of a module in its project's dependency graph correlate with the module's bug-fix commit density?

RQ2: Do additional graph metrics (degree centrality, local clustering coefficient, PageRank) add independent predictive power beyond betweenness centrality alone?

RQ3: Does the predictive relationship hold consistently across different project types (libraries, applications, frameworks)?

---

## 3. Research Philosophy and Design

Ontology: Critical realism. The dependency structure of a software system is an objective artifact — it exists independently of any observer's interpretation. Bug-fix commits are observable, timestamped records.

Epistemology: Post-positivism. We hypothesize a relationship between measurable structural properties and observable fault outcomes, test it statistically, and accept probabilistic rather than certain conclusions.

Research strategy: Archival quantitative study. No human participants. Data is mined entirely from publicly available source code repositories and version control histories.

---

## 4. Data Collection

Source: GitHub repositories selected via the GHTorrent dataset or direct GitHub API.

Inclusion criteria:
- Written in Python or Kotlin (mature AST tooling available for both; TypeScript-only repos considered as optional extension)
- Minimum 1,000 commits and 3 years of history
- Minimum 50 modules at package/class level
- Active maintenance (last commit within 12 months)
- At least 50 identified bug-fix commits (identifiable via commit message keywords: "fix", "bug", "error", "issue" + issue tracker cross-reference)

Language rationale: Python covers data science and backend libraries — a well-studied ecosystem with clean import semantics and mature AST tooling (`ast`, `modulefinder`). Kotlin covers Android applications and JVM backend services, representing modern MVVM/Clean Architecture patterns; dependency extraction uses the `depends` tool or `kotlin-compiler-embeddable`. Together they yield two architecturally distinct subgroups for RQ3 analysis. TypeScript repositories may be included as a secondary cohort using `ts-morph`, restricted to TypeScript-only codebases to avoid dynamic import ambiguity in mixed JS/TS projects; results from TS repos are reported separately and treated as exploratory.

Target sample: 40–60 repositories (20–30 Python, 20–30 Kotlin). This follows the precedent of Zimmermann et al. (2008) and Nagappan et al. (2006), who used 10–30 projects; a larger and linguistically diverse sample strengthens generalisability.

Ethical considerations: All repositories are public under open-source licences. No personal data is processed. No GDPR implications. Commit author metadata is not collected — only commit-to-file mappings.

---

## 5. Operationalisation of Variables

Independent variables (graph metrics per module):
- Betweenness centrality (BC): fraction of shortest paths between all node pairs passing through the module
- In-degree / Out-degree: raw import fan-in and fan-out
- Local clustering coefficient (LCC): density of connections among a node's direct neighbours
- PageRank: iterative authority score based on incoming dependency weight

Dependent variable:
- Bug-fix commit density (BFD): number of commits modifying the module that are classified as bug-fixing, normalised by total commits touching the module

Control variables:
- Module size (LOC)
- Cyclomatic complexity (to partial out known code-level effects)
- Project age and total commit count

---

## 6. Analysis Method

Step 1 — Dependency graph extraction: Use AST parsing (Python: `ast` + `modulefinder`; Kotlin: `depends` or `kotlin-compiler-embeddable`; TypeScript if included: `ts-morph` restricted to TypeScript-only repos) to build directed dependency graphs per project.

Step 2 — Graph metric computation: NetworkX (Python) computes BC, degree, LCC, PageRank per node. Runtime on M4 Pro: estimated under 2 hours per 60 repositories.

Step 3 — Bug-fix commit mining: PyDriller iterates commit history, classifies commits via keyword regex and linked issue labels, maps commits to modified files/modules.

Step 4 — Statistical analysis:
- Spearman rank correlation between each graph metric and BFD (non-parametric; BFD is not normally distributed)
- Multiple logistic regression: binary outcome (fault-prone / not fault-prone, thresholded at 75th percentile BFD)
- Variance Inflation Factor (VIF) to detect multicollinearity among graph metrics
- Subgroup analysis by project type (library vs. application vs. framework)

Step 5 — Effect size reporting: Cohen's d or r for each significant correlation. p < 0.05 threshold with Bonferroni correction for multiple comparisons.

---

## 7. Expected Contribution

Theoretical: A graph-topology-based fault prediction model that extends classic coupling metrics with network centrality measures. The model is grounded in complex network theory (Barabási-Albert scale-free networks) applied to software dependency structures.

Practical: A Python CLI tool — run in a CI pipeline — that computes per-module centrality scores and flags high-risk modules before release. Open-sourced as part of the thesis.

Future AI extension: The empirical findings directly enable an agentic refactoring assistant. An agent reads the dependency graph, identifies the top-N highest-betweenness nodes, and generates interface extraction or dependency inversion proposals to reduce centrality. Success is measurable: did the proposed change reduce betweenness centrality by a target percentage without introducing new edges? The thesis metric becomes the agent's reward signal — a precise reinforcement loop, not a vague integration. A second extension trains a Graph Neural Network (GNN) on the labelled dependency graphs produced by this study, using the M4 Pro's compute, to predict fault-prone modules from graph structure alone without hand-crafted centrality features.

---

## 8. Limitations

Repository selection introduces survivorship bias: abandoned projects with high fault rates may be under-represented. Keyword-based bug classification introduces measurement noise; mitigation is cross-referencing with linked GitHub Issues labelled "bug". TypeScript/JavaScript repositories are excluded from the primary cohort due to dynamic import resolution ambiguity in mixed JS/TS codebases; TypeScript-only repos are treated as an exploratory secondary cohort with separately reported results. Kotlin dependency extraction via `depends` handles most JVM patterns but may miss reflection-based or annotation-processor-generated dependencies — this is a documented threat to construct validity. Results from Python and Kotlin subgroups are reported separately before aggregation to surface any language-specific effects.

---

## 9. Preliminary Literature

- Chidamber, S.R. & Kemerer, C.F. (1994). A metrics suite for object-oriented design. IEEE Transactions on Software Engineering, 20(6), 476–493. https://doi.org/10.1109/32.295895
- Zimmermann, T., Nagappan, N. (2008). Predicting defects using network analysis on dependency graphs. ICSE 2008. https://doi.org/10.1145/1368088.1368161
- Nagappan, N., Ball, T., Zeller, A. (2006). Mining metrics to predict component failures. ICSE 2006. https://doi.org/10.1145/1134285.1134349
- Bavota, G. et al. (2013). How the Apache community upgrades dependencies: an evolutionary study. Empirical Software Engineering. https://doi.org/10.1007/s10664-012-9214-z
- Myers, C.R. (2003). Software systems as complex networks. Physical Review E, 68. https://doi.org/10.1103/PhysRevE.68.046116

---

## 10. Timeline

Months 1–2: Repository selection, data pipeline construction (AST parser, PyDriller integration)
Months 3–4: Graph metric computation, bug-fix commit classification, dataset assembly
Month 5: Statistical analysis, model building
Month 6: Results interpretation, threat-to-validity analysis
Months 7–8: Thesis writing, revision, submission
