# Thesis Proposal: Smart Contract Architectural Complexity as a Predictor of Vulnerability Density

**Programme:** MSc Information Systems Design and Innovation
**Proposed Title:** Graph-Theoretic Complexity of Smart Contract Call Structures as Predictors of Security Vulnerability Density: An Empirical Study of Ethereum Contracts
**Research Paradigm:** Post-positivism, Deductive, Quantitative Archival

---

## 1. Background and Motivation

Smart contract security failures have resulted in billions of dollars of on-chain losses. The DAO hack (2016), the Parity wallet freeze (2017), and the Ronin bridge exploit (2022) share a common pattern: vulnerabilities concentrated in structurally complex, highly interconnected contract functions. Yet the field's dominant approach to vulnerability prediction is reactive — static analysers like Slither and Mythril detect known vulnerability patterns after a contract is written, but do not explain *why* certain architectural structures attract vulnerabilities in the first place.

Software engineering research has established that structural complexity — measured through graph-theoretic properties of call and dependency graphs — predicts fault density in general-purpose software (Zimmermann & Nagappan, 2008). Smart contracts present a distinct architectural context: execution is deterministic, gas constraints impose hard limits on complexity, and the immutability of deployed code means vulnerabilities cannot be patched post-deployment. These properties make pre-deployment structural analysis not just useful but operationally critical.

The research gap is precise, and it sits at the intersection of two existing bodies of work that do not overlap. The first body — Zhuang et al. (2021) and Liu et al. (2021) — applies graph neural networks to contract graphs for vulnerability detection. These are black-box classifiers: they feed graph structure into a neural network and produce a binary prediction. They do not establish which specific topological properties (betweenness centrality, PageRank, clustering coefficient) statistically drive vulnerability risk, nor for which vulnerability classes. The second body — Aufiero et al. (2024) and Ibba et al. (2024, MindTheDApp) — applies complex network analysis including betweenness centrality to Ethereum smart contract ecosystems, studying the inter-contract call network across DApps at a macro scale. Neither work operates at the intra-contract function level with the goal of statistical, interpretable correlation.

No study has established a function-level, statistically interpretable relationship between intra-contract call graph topology and specific vulnerability classes. Two functions can have identical cyclomatic complexity scores but radically different structural positions in the call graph; the one sitting at the intersection of multiple execution paths carries disproportionate risk — and that claim has not been tested empirically.

---

## 2. Research Questions

RQ1: Does betweenness centrality of a function in a smart contract's call graph correlate with the function's vulnerability classification rate as reported by static analysis tools?

RQ2: Do additional graph metrics (in-degree, out-degree, PageRank, local clustering coefficient) add independent predictive power beyond betweenness centrality alone?

RQ3: Does the predictive relationship differ across vulnerability classes (reentrancy, integer overflow, unchecked external call, access control issues)?

---

## 3. Research Philosophy and Design

Ontology: Critical realism. A smart contract's call graph is an objective artifact derivable directly from bytecode or verified source code. Vulnerability classifications produced by static analysis tools are reproducible, deterministic outputs — not interpretations.

Epistemology: Post-positivism. The study hypothesizes a measurable relationship between structural graph properties and vulnerability outcomes, tests it statistically, and reports probabilistic findings with effect sizes and confidence intervals.

Research strategy: Archival quantitative study. No human participants. All data is sourced from publicly deployed contracts on Ethereum mainnet and their verified source code on Etherscan. No GDPR implications — no personal data is processed.

---

## 4. Data Collection

Source: Etherscan verified contract database. Verified contracts expose Solidity source code, enabling direct AST-level call graph extraction rather than bytecode decompilation.

Inclusion criteria:
- Solidity contracts with verified source code on Etherscan
- Minimum 500 on-chain transactions (ensures the contract is actively used, not a test deployment)
- Minimum 5 functions in the contract to produce a meaningful call graph
- Deployed between 2020 and 2024 (post-Solidity 0.6.x, excluding legacy syntax patterns)
- Excludes proxy contracts pointing entirely to external logic (call graph would be incomplete)

Target sample: 500–1,000 contracts. Smart contract corpora are larger and more homogeneous than general software repositories; a sample of this size follows precedent from Chen et al. (2020) and Durieux et al. (2020).

Sampling strategy: Stratified by contract category — DeFi protocols, NFT contracts, DAOs, token contracts — to enable subgroup analysis in RQ3.

Ethical considerations: All contracts are publicly deployed on a public blockchain under addresses with no personally identifying information. Source code is voluntarily verified by deployers. No GDPR scope.

---

## 5. Operationalisation of Variables

Independent variables (graph metrics per function):
- Betweenness centrality (BC): fraction of shortest paths between all function pairs passing through the target function
- In-degree: number of functions that directly call the target function
- Out-degree: number of external or internal calls the target function makes
- PageRank: iterative authority score based on the weighted incoming call structure
- Local clustering coefficient (LCC): density of direct-call relationships among the function's callers and callees

Dependent variable:
- Vulnerability flag rate (VFR): binary per function — flagged as containing at least one vulnerability class by Slither's static analysis, or continuous — count of distinct vulnerability types detected

Vulnerability classes tracked (Slither detectors):
- Reentrancy (high severity)
- Integer arithmetic issues
- Unchecked low-level calls
- Access control weaknesses
- Uninitialized storage pointers

Control variables:
- Function size (instruction count / LOC)
- Cyclomatic complexity of the function body
- Contract age (deployment date)
- Contract category (DeFi, NFT, DAO, token)

---

## 6. Analysis Method

Step 1 — Call graph extraction: Parse verified Solidity source code using `slither-analyzer`'s built-in call graph export or `solidity-parser-antlr` (Python). Each function becomes a node; each internal function call and external contract call becomes a directed edge. Cross-contract calls are included as edges to external nodes but flagged as boundary-crossing.

Step 2 — Graph metric computation: NetworkX computes BC, degree, LCC, PageRank per function node. Estimated runtime on M4 Pro: under 4 hours for 1,000 contracts.

Step 3 — Vulnerability analysis: Run Slither's full detector suite on each contract's source code. Map detector output to function-level flags. Slither produces JSON output — parse programmatically to build the dependent variable dataset.

Step 4 — Statistical analysis:
- Spearman rank correlation between each graph metric and VFR
- Logistic regression: binary outcome (vulnerable / not vulnerable per function) with graph metrics and control variables as predictors
- Subgroup analysis by vulnerability class (RQ3) and contract category
- Variance Inflation Factor (VIF) to detect multicollinearity among graph metrics
- Effect size reporting: Cramér's V for categorical associations, r for continuous correlations

Step 5 — Robustness check: Replicate the analysis using Mythril's symbolic execution output as a second vulnerability classification source. If findings hold across both tools, construct validity is strengthened.

---

## 7. Expected Contribution

Theoretical: The first empirical validation of graph-topology-based vulnerability prediction for smart contracts, extending software engineering network analysis theory into the blockchain domain. Establishes betweenness centrality as a theoretically grounded risk indicator for pre-deployment contract review.

Practical: A Solidity static analysis extension — callable via CLI before deployment — that computes per-function centrality scores and highlights structural risk zones alongside existing Slither output. Open-sourced as part of the thesis.

Future AI extension: The empirical findings directly enable an agentic contract reviewer. An agent analyzes the call graph of a contract under development, identifies high-betweenness functions, and generates refactoring proposals — function decomposition, access modifier additions, reentrancy guard insertion — to reduce structural risk. The thesis metric provides the objective evaluation signal. A second extension trains a GNN on the labelled contract call graphs produced by this study to learn vulnerability-predictive graph patterns beyond hand-crafted centrality features.

---

## 8. Limitations

Slither's static analysis produces false positives; using it as ground truth for vulnerability classification introduces measurement error. Mitigation: cross-validate a random sample of 50 contracts against manually audited vulnerability reports from Immunefi or Code4rena. Verified source code on Etherscan is voluntarily submitted — contracts without verified source are excluded, introducing selection bias toward more professionally developed contracts, which may understate vulnerability rates in the broader ecosystem. Results are Solidity/EVM-specific; generalisation to Rust-based smart contracts (Solana, NEAR) requires separate study.

---

## 9. Preliminary Literature

- Zimmermann, T., Nagappan, N. (2008). Predicting defects using network analysis on dependency graphs. ICSE 2008. https://doi.org/10.1145/1368088.1368161
- Zhuang, Y. et al. (2020). Smart contract vulnerability detection using graph neural networks. IJCAI 2021. https://www.ijcai.org/Proceedings/2020/0454.pdf [557 citations — uses graph structure for ML classification; does not establish interpretable statistical correlations between topology and vulnerability class]
- Liu, Z. et al. (2021). Combining graph neural networks with expert knowledge for smart contract vulnerability detection. IEEE Transactions on Knowledge and Data Engineering. https://doi.org/10.1109/TKDE.2021.3095376 [465 citations — same black-box limitation; graph is an input feature, not the subject of statistical analysis]
- Aufiero, S. et al. (2024). DApps ecosystems: mapping the network structure of smart contract interactions. EPJ Data Science. https://doi.org/10.1140/epjds/s13688-024-00497-8 [ecosystem-level betweenness centrality; inter-contract network, not intra-contract function level]
- Ibba, G. et al. (2024). MindTheDApp: A toolchain for complex network-driven structural analysis of ethereum-based decentralized applications. IEEE Access. https://doi.org/10.1109/ACCESS.2024.3362289 [ecosystem-level complex network analysis; same scope limitation as Aufiero]
- Durieux, T. et al. (2020). Empirical review of automated analysis tools on 47,587 Ethereum smart contracts. ICSE 2020. https://doi.org/10.1145/3377811.3380364
- Feist, J., Grieco, G., Groce, A. (2019). Slither: a static analysis framework for smart contracts. WETSEB 2019. https://doi.org/10.1109/WETSEB.2019.00008
- Chen, T. et al. (2020). A survey on Ethereum systems security. ACM Computing Surveys, 53(3). https://doi.org/10.1145/3391195
- Myers, C.R. (2003). Software systems as complex networks. Physical Review E, 68. https://doi.org/10.1103/PhysRevE.68.046116
- Chidamber, S.R. & Kemerer, C.F. (1994). A metrics suite for object-oriented design. IEEE TSE, 20(6). https://doi.org/10.1109/32.295895

---

## 10. Timeline

Month 1: Literature review, Etherscan data pipeline construction, Slither integration
Month 2: Call graph extraction for full contract sample, graph metric computation
Month 3: Vulnerability classification via Slither + Mythril, dataset assembly
Month 4: Statistical analysis, logistic regression, subgroup analysis
Month 5: Robustness checks, CLI tool development
Month 6: Results interpretation, threat-to-validity analysis
Months 7–8: Thesis writing, revision, submission
