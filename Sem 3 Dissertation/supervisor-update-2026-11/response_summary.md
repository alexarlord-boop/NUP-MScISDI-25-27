# Response to 1st Revision Feedback — November 2026

**Candidate:** Aleksandr Petrunin (1251114137)
**Title:** Measuring DevOps Performance in Open-Source Software: A DORA Proxy Pipeline with an Interrupted Time Series Analysis of AI Tool Adoption
**Status:** All 42 comments from your two emails and annotated PDFs addressed. Dissertation now 98pp; CauSE paper unchanged at 8pp.

This responds point-by-point to your review of the dissertation draft and the CauSE paper. Full detail — every number traced to its source script and CSV — is in the attached draft and replication package; this note summarises what changed and why.

---

## 1. Wording, framing, and factual corrections

All of these are applied in both documents where relevant:

- **Pre-registration.** The proposal citation year was wrong (2025, should be 2026 — a stale placeholder, no earlier protocol exists). Fixed everywhere it's cited; "pre-registered" now reads as "registered, with disclosed later amendments" rather than an unqualified claim, with the three deviations listed explicitly (sample extension, window extension, the two post-hoc causal designs).
- **Clustered standard errors** are now the primary ITS specification throughout both documents (your note that the Lead Time p-value is "about 0.152, not 0.079" was correct — HC3 is now reported as the secondary check, not the headline).
- **Overclaims softened**: the GMM/H3 continuity conclusion, the release-cadence "practical recommendation," the "stable null" and "independent designs" language, the placebo-test interpretation — all reworded to the more restrained framing you suggested, in most cases close to your own wording.
- **Structural fixes**: the paired test (not the unpaired one) is now the headline result for the matched Change Failure Rate comparison in §5.14; the post-selection-inference caveat is now cross-referenced at the point the LASSO results are actually used, not just stated once in Methods; the 181-vs-179 AI-signal/datable-date gap is explained (both repos match only on a file-presence signal whose date lookup failed).

## 2. The new analyses you asked for

Six genuinely new empirical checks, beyond wording:

| Check | Result |
|---|---|
| **300 (original) vs. 341 (final) sample** | Deploy Frequency, Change Failure Rate, Lead Time, MTTR, GMM structure, and LASSO predictor set all robust. The composite-score cross-sectional association is **not**: p=0.052 at N=300 vs. p=0.027 at N=341. |
| **List + rationale for the 41 added repositories** | Exact list recoverable (new appendix); selection rationale genuinely is not — disclosed as a gap, not guessed. |
| **Exclusion of Jan-2023 criterion violators + low-activity repos** (60 repos, N=281) | Same robust/fragile split as above; composite-score association fails significance a **third** way (p=0.136). LASSO selects 18 of 18 predictors here (not 10 of 18) — shown to be an artefact of which penalty the full sample's own cross-validation happens to choose, not a stable finding; predictor *importance* itself is unaffected. |
| **GMM k=1 baseline** | BIC decisively rejects a single population (2,746 vs. 1,280 at k=2) without contradicting the weak-Silhouette-separation reading — the two criteria answer different questions. |
| **RQ3 predictor-exclusion re-runs** | Removing `has_releases`/`release_regularity` drops Deploy Frequency's R² from 0.64 to 0.30; removing `lead_time_cv` drops Lead Time's from 0.31 to 0.09 — a cleaner refutation of H2 than before. |
| **MTTR/missing-data imputation sensitivity** | 16 of 341 repositories (4.7%) get a *higher* quartile tier under the current neutral-imputation design than a stricter alternative would give them; 2 get a *lower* tier. A direct, quantified answer to your "should not unintentionally advantage a repository" concern. |
| **Tier-1-only (high-confidence) adoption timing** | The real finding here is upstream of the ITS itself: the adoption *month* field is computed independently of the adoption *tier* — so a meaningful minority of "high-confidence" repositories have their recorded date set by an earlier, lower-confidence signal (42 of the 82 with a datable Tier-1-only month). Restricting the ITS to a genuinely-recomputed Tier-1-only timing drops the eligible sample from 49 to 23 repositories; Deploy Frequency, Change Failure Rate, and MTTR stay null, and Lead Time's sign flips again — now agreeing with the TWFE/Callaway-Sant'Anna designs rather than the original ITS. Added as a fourth data point to the existing sign-instability discussion.

## 3. A correction, in the interest of transparency

The Tier-1 timing figure above was originally computed as 60 of 100 repositories, not 42 of 82. A code review of the analysis scripts (run after the fact, as a deliberate check on this round's own work) caught a comparison bug: repositories with no datable Tier-1-only signal at all were being miscounted alongside genuine date mismatches. Corrected before it went anywhere beyond the working draft — the qualitative finding is unchanged (a large minority of high-confidence repositories have contaminated timing), but the number is smaller than first reported. Flagging this directly rather than letting it sit quietly.

One related, smaller finding surfaced during that check: a single repository (`react-component/tooltip`) has a genuine high-confidence AI signal that was never propagated to its tier classification in the underlying pipeline — a stale-aggregation bug in the detection step, not in any analysis script. Not yet corrected (it would mean writing to the frozen data warehouse); noted as a follow-up item, and its likely impact is one repository out of 341.

## 4. The CauSE paper

Same clustered-SE, wording, and framing fixes as above, plus the 300-vs-341 composite-score caveat (trimmed elsewhere to stay within the 8-page limit). Also closed the novelty-claim check you asked for: a literature search found no existing paper combining a DORA-metric framing with multi-design causal triangulation for AI-adoption questions, so the narrowed claim holds — but the search surfaced two directly relevant, previously uncited 2024/2026 papers running adjacent causal designs on AI-tool adoption in GitHub repositories (Copilot via difference-in-differences and propensity-score matching; Cursor via a matched-control difference-in-differences, accepted at MSR 2026). Both report a similar velocity/quality tension to this paper's own Lead Time findings. Added as citations with a short positioning paragraph, since a Causal-Methods-in-SE audience is likely to know this work.

## 5. What's still open

Everything substantive from your feedback is now addressed. What remains needs information only I can supply, not further analysis:

- The exact semester-3 registration date (for the title page, currently a placeholder).
- Scheduling our next conversation, whenever suits — happy to walk through any of the above, especially the sample-composition findings or the Tier-1 timing result.

---

**Attachments:** updated dissertation draft; CauSE 2027 paper (attributed copy, for your review only — the actual submission is double-anonymous); replication package (frozen data warehouse, all analysis scripts including the five new sensitivity checks, reproducible build instructions).
