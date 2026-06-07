# Thesis Proposal: DORA Metrics at Scale — Empirical Delivery Performance Patterns in Open-Source Software

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Proposed Title:** Do Elite Performers Actually Cluster? Empirical Testing of DORA Performance Tiers and AI-Development Signals Across 150 Open-Source Repositories  
**Date:** June 6, 2026 | **Status:** Proposal v0.3  
**Research Paradigm:** Post-positivism, Deductive-Quantitative, Archival  
**Human Participants:** None — entirely public archival data

---

## 1. Background and Motivation

Forsgren, Humble, and Kim (2018) established the four DORA metrics in *Accelerate* as the empirical foundation for measuring software delivery performance: Deployment Frequency, Lead Time for Changes, Change Failure Rate, and Time to Restore Service. Replicated across six years of the State of DevOps Report and more than 32,000 survey respondents, the findings are the most cited empirical result in software engineering management research. The four-tier cluster model — Elite, High, Medium, Low — is used by thousands of engineering organisations as the benchmark against which they measure themselves.

**Automating DORA measurement from repository data is an active research area — but large-scale, cross-sectional validation of the tier model itself has not been done.**

Wilkes, Milani, and Storey (2023) demonstrated that GitHub behavioral event data can be used to compute DORA proxies automatically, and explicitly noted that survey-based collection is *"known to show bias and produce inaccurate results."* Rüegger et al. (2024) extended this with a fully automated measurement framework and confirmed that objective behavioral data is *"less prone to response biases, subjectivity"* than self-report. Critically, Sánchez Ruiz et al. (2023) found that *"the DORA benchmark cannot be applied to OSS projects"* without adaptation — the original tier thresholds assume continuous deployment to production, which most OSS projects do not practice. Their study proposed adapted proxies and demonstrated feasibility on exactly four repositories (Angular, Kubernetes, TensorFlow, VS Code).

These studies collectively establish three things: surveys are a weak instrument for DORA data; behavioral proxies are preferable; and OSS-specific adaptations are necessary. What none of them do is apply those adapted proxies at scale and test whether the four-tier cluster structure — Elite, High, Medium, Low — actually emerges from behavioral data across a large, stratified sample. Every commercial tool (Apache DevLake, LinearB, Swarmia, GitLab Value Streams) measures a single team against the survey-derived tier thresholds. No published study has validated whether those thresholds describe a real clustering in objective behavioral records, or whether they are a survey artifact. That is the gap this thesis closes.

A second, related gap is specific to 2025–2026. The DORA team's 2025 report — titled *State of AI-Assisted Software Development* and published in early 2026 — is the first DORA publication to fundamentally reorient analysis around AI adoption rather than the traditional four metrics alone. Its central finding is that *"AI's primary role is as an amplifier, magnifying an organization's existing strengths and weaknesses"* (DORA, 2026). The report documents that AI adoption can improve throughput while simultaneously increasing delivery instability — a tension that the survey instrument can identify at an aggregate level but cannot explain mechanistically. What drives that tension in specific team contexts is not captured in a self-report survey. Whether the AI-associated instability signal is detectable in objective repository behavioral data — through commit attribution, bot-assisted review activity, and PR pattern analysis — and whether it correlates with DORA proxy trajectories across repositories, is a question this study is positioned to address alongside the cluster validation analysis. Both gaps draw on the same GH Archive dataset and the same analytical pipeline; no additional data collection is required to pursue them together.

## 1c. Problem Statement

Engineering organisations attempting to improve software delivery performance face a predictor gap: DORA benchmarks identify what elite performance looks like but do not explain which observable team practices produce it. Existing predictor research (Kumar et al., 2023; Ramaswamy, 2020; Blinde, 2022) addresses this question from self-reported survey data — an instrument that Wilkes et al. (2023) and Rüegger et al. (2024) have demonstrated is biased and insufficiently granular for causal analysis. GitHub behavioral event data provides an objective, fine-grained alternative, but no study has applied it at scale to identify which repository-level behavioral signals predict DORA performance tier membership. The 2025 DORA report introduces a further dimension: AI-assisted development is now documented to amplify existing performance patterns, yet no behavioral study has established whether this amplification is detectable in repository signals or which teams it affects most.

This thesis addresses the predictor gap directly, using behavioral data from 150 open-source repositories. The methodological choice — GitHub event proxies over surveys — is both a pragmatic necessity and an epistemological contribution: it tests whether predictor claims derived from self-report survive contact with objective behavioral records.

---

## 1b. Significance Justification

### Magnitude

The *Accelerate* findings reach a large and consequential audience. The State of DevOps Report has surveyed more than 36,000 professionals across its publication history, and *Accelerate* itself has been cited more than 800 times in academic literature (Google Scholar, 2026) — a high citation count for an industry-academic crossover book. Forsgren et al. (2018) established that elite-performing software teams are twice as likely to exceed organisational targets for profitability, market share, and productivity, and show 7× lower change failure rates than low performers. Engineering teams and technology executives in thousands of organisations use these benchmarks to justify investment in DevOps tooling, CI/CD infrastructure, and staffing decisions. If the four-tier model is a survey convention rather than an empirical clustering, the scale of misdirected benchmarking decisions is substantial.

On the AI adoption side: GitHub Copilot reached 1.8 million paying subscribers and more than 50,000 enterprise customers by the start of 2025 (Gaidhane, 2026). GitHub's Octoverse 2024 report documents that 73% of open-source respondents already use AI tools for coding or documentation (GitHub, 2024). Song, Agarwal, and Wen (2024) found that GitHub Copilot adoption is associated with a 5.9% increase in project completion rate in open-source settings — a productivity signal at the individual level. What remains unmeasured is whether that individual-level productivity signal translates to delivery performance improvement at the team/repository level, as captured by DORA proxies.

### Urgency

The 2025 DORA report is the first to document AI's delivery instability effect, published in early 2026. The window for studying pre/post AI adoption transitions from behavioral data is shrinking: as AI-assisted development becomes ubiquitous across ecosystems, the contrast between AI-adopting and non-adopting repositories — which this study requires for its difference-in-differences analysis — will disappear. The GH Archive data from 2022–2024 captures precisely the transitional period when adoption was partial and heterogeneous. This study is time-sensitive in a specific and defensible sense.

### Impact

Three audiences benefit from the findings:

1. **Engineering managers and DevOps practitioners** — empirical evidence on which behavioral signals actually predict DORA tier membership gives them an objective basis for prioritising process improvements, rather than targeting arbitrary tier thresholds from a survey instrument.

2. **DORA tooling vendors and the DORA research program** — a cross-sectional behavioral validation either confirms the tier model (strengthening the framework's scientific standing) or challenges it (providing specific feedback on how the framework should evolve). Either outcome is useful to the field.

3. **IS researchers** — the published behavioral DORA proxy dataset for 150 repositories is a citable, reusable data artifact. Valiulla (2025) notes that DORA framework research currently lacks cross-sectional empirical grounding; this study provides the first dataset suited for such analysis.

---

## 2. Research Questions

| Priority | RQ | Type |
|---|---|---|
| **Primary** | RQ3 — Predictors | Explanatory |
| **Foundation** | RQ1 — Operationalisation | Methodological |
| **Descriptive** | RQ2 — Cluster Validation | Descriptive / validating |
| **Extension** | RQ4 — AI Signal | Exploratory |
| **Boundary** | RQ5 — Proxy Validity | Methodological |

**RQ3 (Predictors) — Primary:** Which repository structural properties — size, age, contributor count, language ecosystem — and behavioral signals — PR cycle time, review depth, revert rate, CI failure rate, issue response time — independently predict DORA performance tier in multivariate analysis?

**RQ1 (Operationalisation) — Foundation:** How can the four DORA metrics be operationalised as reproducible, computable proxies from public GitHub event data, and what are the explicit validity boundaries of each proxy?

**RQ2 (Cluster Validation) — Descriptive:** Does the four-tier Elite/High/Medium/Low performance cluster structure identified in *Accelerate* survey research manifest in objective behavioral data across 150 active open-source repositories — or does the empirical distribution contradict the tier model?

**RQ4 (AI Signal) — Extension:** Do repositories with detectable AI-assisted development signals — Copilot commit attribution, AI-generated PR body patterns, automated review bot activity — show statistically different DORA proxy trajectories than matched repositories without such signals, controlling for team size, repository age, and ecosystem?

**RQ5 (Boundary) — Methodological:** Under what data-density conditions do GitHub-based DORA proxies produce unreliable estimates, and what minimum event volume per repository is required for each proxy to stabilise?

---

## 3. Research Philosophy and Design

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | Software delivery performance exists as a real property of a development team's practice; GitHub events are observable traces of that practice |
| **Epistemology** | Post-positivism | The study hypothesizes relationships between measurable behavioral signals and performance tiers; statistical tests adjudicate the claims |
| **Methodology** | Archival quantitative study | No human participants; all data is public behavioral records from GitHub |
| **Strategy** | Explanatory (primary) + Descriptive + Exploratory | RQ3 is primary — which behavioral signals predict tier membership; RQ2 describes the distribution; RQ4 explores AI signals |
| **Analysis** | Clustering + multivariate regression | K-means / Gaussian mixture model for tier detection; logistic regression for predictor identification |

**No Design Science framing.** The thesis makes empirical claims about observable phenomena — it does not construct an artifact as the primary contribution. The dbt project is infrastructure, not the subject of study. This is a cleaner epistemological position than DSR for an archival quantitative study.

---

## 4. DORA Proxy Operationalisation

This is the most consequential methodological contribution of the thesis. Each proxy requires an explicit validity argument — what it measures, what it misses, and under what conditions it degrades.

### 4.1 Deployment Frequency

**Conceptual definition:** How often an organisation successfully releases to production.

**GitHub proxy:** Release event frequency — count of `ReleaseEvent` (published, not pre-release) per calendar month per repository.

**Secondary proxy (where releases are sparse):** Default branch merge frequency — count of PRs merged to `main`/`master` per month, as a proxy for "shippable increment delivered."

**Validity boundary:** Repositories that deploy continuously via CI but do not tag GitHub releases will be undercounted. This is flagged and filtered: repositories with zero releases and >50 merged PRs/month are classified as "CI-deploy" and handled as a subgroup.

### 4.2 Lead Time for Changes

**Conceptual definition:** Time from code committed to that code running in production.

**GitHub proxy:** PR cycle time — median elapsed time from first commit in a PR to merge into the default branch.

**Validity argument:** PR merge is the closest observable event to "code entering the deployment pipeline." Post-merge CI/CD time is not observable from GitHub events for most repositories. The proxy therefore measures the human-controlled portion of lead time (review + iteration) rather than the automated deployment portion. This distinction is explicitly stated in the thesis as a validity boundary, not hidden.

### 4.3 Change Failure Rate

**Conceptual definition:** Percentage of deployments causing a failure in production.

**GitHub proxy:** Revert commit rate — proportion of commits to the default branch that are revert commits (identifiable by `Revert "..."` commit message prefix) per month.

**Secondary proxy:** Hotfix PR rate — PRs merged to the default branch with labels `hotfix`, `fix`, `bug` within 24 hours of a release event.

**Validity boundary:** Not all reverts are production failures; some are development-time corrections. Conversely, not all production failures result in reverts. The proxy captures a lower bound on failure rate and is treated as an ordinal indicator rather than an absolute percentage.

### 4.4 Time to Restore Service

**Conceptual definition:** How long it takes to recover from a failure in production.

**GitHub proxy:** Bug issue resolution time — median elapsed time from `bug`-labelled issue opened to issue closed, for issues opened within 48 hours of a release event.

**Validity boundary:** This is the weakest proxy. Not all repositories use GitHub Issues for incident tracking; many teams use PagerDuty, Jira, or Slack. Repositories with fewer than 10 qualifying incidents in the observation window are excluded from RQ3 analysis for this metric.

---

## 5. Data Collection

### 5.1 Source

**GH Archive** (gharchive.org): complete event stream for all public GitHub repositories from 2011 to present, available as hourly NDJSON files. BigQuery public dataset provides free SQL access (1 TB/month free tier). Estimated data volume for the 2022–2024 window across 150 repositories: 5–10 million events.

**GitHub REST API**: supplementary metadata — repository language, star count, contributor count, creation date, default branch name — for the sampled repositories.

### 5.2 Repository sampling

**Inclusion criteria:**

| Criterion | Value | Rationale |
|---|---|---|
| Minimum stars | ≥500 | Filters toy/abandoned projects |
| Minimum age | ≥3 years (created before 2022) | Ensures longitudinal stability |
| Minimum merged PRs | ≥200 in 2022–2024 window | Ensures sufficient event density for metric estimation |
| Active maintenance | Last commit within 6 months of June 2026 | Ensures ongoing practice, not archive |
| Release discipline | ≥5 GitHub releases in 2022–2024 | Required for Deployment Frequency proxy |

**Stratified sampling by ecosystem:**

| Ecosystem | Repositories | Rationale |
|---|---|---|
| Python (data/ML libraries) | 30 | High volume, diverse team sizes |
| TypeScript (frontend frameworks) | 30 | Fast-moving ecosystem, CI-heavy |
| Rust (systems/infra) | 25 | Known for rigorous review culture |
| Go (cloud/backend) | 25 | Enterprise-adjacent, DORA-relevant context |
| Java (enterprise) | 20 | Traditional delivery model, slower cadence |
| Mixed/Other | 20 | Buffer for coverage |
| **Total** | **150** | |

**Ethical considerations:** All repositories are public under open-source licences. No personal data is collected — contributor identities are pseudonymised at ingestion (SHA-256 hash of login); only aggregated per-repository metrics enter the analysis layer. No GDPR implications.

---

## 6. Analytical Infrastructure

The analysis requires transforming raw GitHub NDJSON event logs into clean, tested, per-repository metric tables before any statistical analysis can run. dbt Core with DuckDB handles this correctly — every transformation is a named SQL file with declared dependencies, tests enforce data contracts at each layer, and `dbt build` from a fresh clone produces identical tables on any machine. This is not a thesis contribution; it is the right tool for the job, chosen for the same reason a carpenter uses a plane rather than sandpaper to level a board.

### 6.1 Stack

| Component | Technology |
|---|---|
| Raw data store | DuckDB (local) |
| Transformation layer | dbt Core |
| Analysis layer | Python (pandas, scipy, sklearn) consuming dbt mart tables |
| Visualisation | matplotlib / seaborn |

### 6.2 Model layer structure

```
models/
├── staging/
│   ├── stg_push_events.sql           -- commits to default branch
│   ├── stg_pull_request_events.sql   -- PR open, review, merge, check_run events
│   ├── stg_release_events.sql        -- published releases
│   ├── stg_issues_events.sql         -- issue open/close/label events
│   └── stg_repositories.sql         -- repo metadata from API
│
├── intermediate/
│   ├── int_pr_lifecycle.sql          -- per-PR: opened_at, first_review_at, merged_at, cycle_hours
│   ├── int_pr_ai_signals.sql         -- per-PR: copilot attribution flag, bot reviewer flag, ai_body_score
│   ├── int_release_cadence.sql       -- per-repo per-month: release count, days_between_releases
│   ├── int_revert_commits.sql        -- per-repo per-month: revert commit count, revert rate
│   ├── int_bug_resolution.sql        -- per-repo: bug issue open→close times, filtered to post-release
│   └── int_contributor_cohorts.sql   -- contributor tenure classification (new/returning/core)
│
└── marts/
    ├── mart_dora_proxies.sql         -- per-repo per-month: all 4 DORA proxy scores, normalised
    ├── mart_repo_profile.sql         -- per-repo: structural properties (age, size, language, team_size)
    ├── mart_ai_adoption.sql          -- per-repo: AI signal composite score and adoption timeline
    ├── mart_performance_index.sql    -- per-repo: composite score, performance tier classification
    └── mart_predictor_features.sql   -- wide feature table for RQ3 + RQ4 regression
```

All models pass `dbt build` at 100% before any analysis runs. The published repository is the reproducibility artifact — not a thesis contribution, but a methodological guarantee.

---

## 7. Analysis Plan

### 7.1 RQ2 — Distribution analysis

1. Compute DORA proxy scores for all 150 repositories across the 36-month observation window
2. Aggregate to per-repository medians for each of the four proxies
3. Normalise each proxy to a [0, 1] scale (log-transform Deployment Frequency and Lead Time, which are right-skewed)
4. Apply Gaussian Mixture Model (k=2,3,4) to the four-dimensional proxy space; select k by BIC
5. Compare cluster structure to the Elite/High/Medium/Low four-tier model from *Accelerate*
6. Report: does a four-tier structure emerge from behavioral data, or does the data suggest a different clustering?

### 7.2 RQ3 — Predictor analysis

**Dependent variable:** Performance tier (from RQ2 clustering, treated as ordinal)

**Independent variables (candidate predictors):**

*Structural (from `mart_repo_profile`):*
- Repository age (months)
- Total contributor count in observation window
- Median team size (active contributors per month)
- Primary language ecosystem

*Behavioral (from `mart_predictor_features`):*
- Median PR review cycle time (hours)
- PR review comment density (comments per PR)
- Revert rate (reverts per 100 commits)
- CI check failure rate (where visible via `check_run` events)
- First response time to bug issues (hours)
- Contributor churn rate (% new contributors per quarter)
- PR size (median lines changed)

**Method:** Ordinal logistic regression with stepwise variable selection. Report odds ratios, 95% confidence intervals, and variance inflation factors (multicollinearity check). Secondary: random forest feature importance as a non-parametric cross-check.

### 7.3 RQ4 — AI signal analysis

**What constitutes a detectable AI development signal in public GitHub data:**

| Signal | Source | Detection method |
|---|---|---|
| GitHub Copilot attribution | Commit metadata | `co-authored-by: GitHub Copilot` trailer in commit message (present when Copilot suggestions are accepted via VS Code extension) |
| AI-generated PR body | PR body text | Regex + lightweight classifier trained on known Copilot/GPT PR description patterns (formulaic structure, specific phrase cadence) |
| Automated review bot activity | PR review events | Reviewer login matches known bot patterns: `copilot-review[bot]`, `coderabbitai[bot]`, `sourcery-ai[bot]`, `codeclimate[bot]` |
| AI-labelled commits | Commit message | Presence of `[ai]`, `[copilot]`, `[gpt]` tags — a minority but detectable subset |

**AI adoption timeline:** For each repository, the earliest detectable AI signal defines `ai_adoption_month`. The analysis compares DORA proxy trajectories in the 6-month window before and after `ai_adoption_month`, using a difference-in-differences approach where repositories without AI signals serve as the control group.

**Validity caveat stated explicitly:** Copilot commit attribution is opt-in and inconsistently applied. The signal is a lower bound on AI adoption — absence of signal does not mean absence of AI use. This limitation is reported in the thesis and the effect size estimates are interpreted conservatively.

### 7.4 RQ5 — Validity boundary analysis

For each proxy, identify the minimum data density (events per month) at which the metric estimate stabilises — defined as <5% change in score when window is extended by 3 months. Report as a minimum observable data requirement recommendation for practitioners applying these proxies to their own repositories.

---

## 8. Honest Feasibility Assessment

### What is straightforward

- GH Archive data is well-documented, well-structured JSON — the staging models are mechanical
- PR cycle time and release frequency computation are solved problems — dbt intermediate models are standard SQL window functions
- 150 repositories fit in DuckDB on a laptop with room to spare
- The analysis layer (clustering + regression) is undergraduate-level statistics — no novel algorithms

### What requires care

| Challenge | Mitigation |
|---|---|
| Revert commit identification is noisy | Use strict regex pattern `^Revert "` plus manual spot-check of 50 cases; report false positive rate estimate |
| CI failure rate proxy is incomplete (not all repos use GitHub Actions) | Use as optional predictor; flag missing-data repositories |
| Some repositories use trunk-based development with no PRs | Exclude from Lead Time analysis; report as subgroup |
| Bug resolution proxy requires issue labeling discipline | Filter to repos with ≥10% of issues carrying labels; sensitivity analysis on this threshold |

### Timeline risk

The highest-risk phase is data collection (Weeks 3–4) — GH Archive data volume can surprise. Mitigation: start with 30 repositories for piloting, scale to 150 only after pipeline is validated. If 150 proves too slow on DuckDB, reduce to 100 — still statistically sufficient.

---

## 9. Expected Findings (Falsifiable Hypotheses)

Stated in advance as falsifiable predictions — a post-positivist requirement. The thesis reports whether the data confirms or refutes them.

**H1:** Repositories in the Rust and Go ecosystems will show statistically higher Deployment Frequency scores than Java repositories (expected from community practice norms).

**H2:** PR review cycle time will be the single strongest behavioral predictor of overall performance tier (expected from practitioner experience and Forsgren et al.'s qualitative findings).

**H3:** A four-tier cluster structure will emerge from behavioral data, consistent with the *Accelerate* survey model.

**H4:** Team size (contributor count) will have weaker predictive power than behavioral metrics, controlling for repository age (expected: practice drives performance, not headcount).

**H5:** Repositories with detectable AI-assisted development signals will show a statistically significant improvement in Lead Time for Changes in the 6 months following AI adoption, compared to matched control repositories — but no significant change in Change Failure Rate (expected: AI accelerates throughput, does not reduce defect rate).

H3 is the highest-stakes hypothesis. If behavioral data shows a continuous distribution with no natural tier breaks, that is a significant finding in its own right: it suggests the four-tier model is a survey artifact rather than an objective property of software teams. The thesis is designed to detect and report that outcome, not to avoid it.

---

## 10. Chapter Structure

| Chapter | Title | Content |
|---|---|---|
| 1 | Introduction | DORA metrics, the tooling saturation problem, the survey validation gap, AI signal opportunity, contribution overview |
| 2 | Literature Review | *Accelerate* and DORA (Forsgren et al.); State of DevOps 2023–2026; mining software repositories (MSR) field; prior GitHub analytics studies; AI-assisted development research; software delivery performance predictors |
| 3 | Research Design | Post-positivist archival strategy; DORA proxy operationalisation (core methodological contribution); AI signal detection methodology; sampling strategy; ethical considerations |
| 4 | Data Pipeline | GH Archive ingestion; dbt model layer design; AI signal models; test strategy; `dbt build` reproducibility guarantee |
| 5 | Descriptive Results | DORA proxy score distributions (RQ2); GMM clustering results; comparison to *Accelerate* four-tier model; H3 adjudication |
| 6 | Predictor Analysis | RQ3 regression results; feature importance ranking; H1, H2, H4 adjudication |
| 7 | AI Signal Analysis | RQ4 difference-in-differences results; H5 adjudication; AI signal prevalence across ecosystems |
| 8 | Discussion | All hypotheses adjudicated; proxy validity boundaries (RQ5); implications for teams self-measuring DORA; limitations |
| 9 | Conclusion | Empirical contributions, recommendations, future work |

---

## 11. Timeline (June – August 2026)

| Week | Milestone |
|---|---|
| 1–2 | Literature review: *Accelerate*, MSR field, prior GitHub analytics studies, AI-assisted development literature; finalise proxy operationalisation and AI signal detection approach |
| 3 | Repository sampling: apply inclusion criteria via GitHub API; identify AI-signal-positive subset; produce final list of 150 repos |
| 4 | Data collection: GH Archive download/BigQuery export for sampled repos; load into DuckDB |
| 5 | Staging layer: `stg_*` models; validate event counts against expected ranges |
| 6 | Intermediate layer: PR lifecycle, release cadence, revert commits, bug resolution models |
| 7 | Marts layer: `mart_dora_proxies`, `mart_repo_profile`, `mart_performance_index` |
| 8 | Validity boundary analysis (RQ4); spot-check proxy accuracy on 10 repos manually |
| 9 | RQ2 analysis: distribution plots, GMM clustering, comparison to *Accelerate* tiers |
| 10 | RQ3 analysis: predictor feature engineering, logistic regression, random forest cross-check |
| 11 | Write Chapters 1–3 |
| 12 | Write Chapters 4–5 |
| 13 | Write Chapters 6–7 |
| 14 | Write Chapter 8; revisions |
| 15 | Internal review with supervisor |
| 16 | Final submission |

---

## 12. Deliverables

| Deliverable | Description |
|---|---|
| Thesis document | ~15,000–18,000 words across 9 chapters |
| `dora-oss-dbt` GitHub repository | Full dbt project; documented, tested, reproducible from `dbt build` |
| DORA proxy + AI signal dataset | CSV of per-repository scores for 150 repositories — publishable as a standalone dataset |
| Reproducible analysis scripts | Python scripts consuming dbt mart tables; parameterised to run on any sampled repository set |

The published dataset is an independent contribution: the first publicly available behavioral DORA proxy dataset with AI development signal annotations. A search of Kaggle and Hugging Face Datasets (June 2026) returns zero results for DORA proxy metrics computed over GitHub repositories. The raw GH Archive event logs are public, but the computed, validated, annotated analytical layer — per-repository DORA proxies, normalised scores, and AI signal flags, ready for immediate statistical analysis — does not exist in any open dataset repository. Researchers extending or replicating this work currently face 3–4 weeks of pipeline engineering before analysis can begin; the published dataset collapses that to a single download.

---

## 13. Key References (Indicative)

- Forsgren, N., Humble, J., & Kim, G. (2018). *Accelerate: The Science of Lean Software and DevOps*. IT Revolution Press.
- DORA / Google Cloud. (2026). *State of AI-Assisted Software Development 2025*. Google. https://dora.dev/research/2025/dora-report/
- Google Cloud / DORA. (2023). *State of DevOps Report 2023*. Google.
- Wilkes, B., Milani, A. M. P., & Storey, M. A. (2023). A framework for automating the measurement of DevOps research and assessment (DORA) metrics. *IEEE ICSME 2023*. https://ieeexplore.ieee.org/document/10336287
- Rüegger, J., Kropp, M., Graf, S., & Anslow, C. (2024). Fully automated DORA metrics measurement for continuous improvement. *ACM EASE 2024*. https://dl.acm.org/doi/10.1145/3666015.3666020
- Sánchez Ruiz, J. M., Domínguez Mayo, F. J., Oriol, X., Crespo, J. F., Benavides, D., & Teniente, E. (2023). A benchmarking proposal for DevOps practices on open source software projects. *arXiv:2304.14790*. https://arxiv.org/abs/2304.14790
- Valiulla, A. (2025). An empirical study of measurement framework adoption — DORA and SPACE: How organizational context shapes success and failure. *SSRN 5344643*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5344643
- Song, F., Agarwal, A., & Wen, W. (2024). The impact of generative AI on collaborative open-source software development: Evidence from GitHub Copilot. *arXiv:2410.02091*. https://arxiv.org/abs/2410.02091
- Becker, J., Rush, N., Barnes, E., & Rein, D. (2025). Measuring the impact of early-2025 AI on experienced open-source developer productivity. *arXiv:2507.09089*. https://arxiv.org/abs/2507.09089
- Gaidhane, S. (2026). Introduction of Generative AI on Software Development. *SSRN 6628118*. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6628118
- GitHub. (2024). *Octoverse 2024: AI leads Python to top language as the number of global developers surges*. https://github.blog/news-insights/octoverse/octoverse-2024/
- Gousios, G., & Spinellis, D. (2012). GHTorrent: GitHub's data from a firehose. *MSR 2012*.
- Kalliamvakou, E., et al. (2014). The promises and perils of mining GitHub. *MSR 2014*. [Critical baseline for GitHub proxy validity]
- Dyer, R., et al. (2013). Boa: A language and infrastructure for analyzing ultra-large-scale software repositories. *ICSE 2013*.
- Vasilescu, B., et al. (2015). Quality and productivity outcomes relating to continuous integration in GitHub. *FSE 2015*. [Direct precedent for behavioral delivery metrics]
- Guzman, E., et al. (2014). Sentiment analysis of commit comments in GitHub. *MSR 2014*.
- Zimmermann, T., & Nagappan, N. (2008). Predicting defects using network analysis on dependency graphs. *ICSE 2008*. [Methodology precedent for graph-based behavioral predictors]
- GH Archive. (2026). GitHub event data archive. https://www.gharchive.org
- dbt Labs. (2026). dbt Core documentation. https://docs.getdbt.com
