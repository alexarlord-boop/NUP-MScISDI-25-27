# Adversarial Peer-Review Simulation — CauSE 2027 submission

**Paper:** "Do AI Coding Assistants Improve Software Delivery? A Pre-Registered Interrupted
Time Series Analysis of DORA Metrics in Open-Source Repositories"
**Artefact reviewed:** `paper-draft/main.tex` (6pp, anonymized build, 2026-10-18), grounded
against `mart_its_dataset.sql`, `int_monthly_dora.sql`, `mart_ai_adoption.sql`,
`analyses/dora_explorer.ipynb` (cells 87/90/93/94), `analyses/its_clustered_se.csv`,
`claims.yaml`, `citations.yaml`, `scripts/detect_ai_signals.py`, `scripts/validate_gt.py`,
`docs/DECISIONS.md` (D-42/D-43/D-45), `dissertation.tex` §Sample.
**Simulation only.** No analysis was re-run; no paper or pipeline file was modified.

---

## Reviewer 1 — Methods (causal inference / econometrics)

### MAJOR-1. The "causal design" has no comparison group, and the paper never says so.
`mart_its_dataset.sql` computes `its_eligible` as `pre_months >= 12 AND post_months >= 12`,
where `post_months = sum(treated = 1)`. `treated` can only be 1 if `adoption_date IS NOT
NULL`. The notebook then fits on `its_df[its_eligible]` (cell 87). **The 160 non-adopting
repositories are structurally absent from the estimation sample.** The ITS is a pooled
single-group pre/post segmented regression on 49 adopters — not a difference-in-differences,
and not what "repository fixed effects" connotes to this audience. The paper's own language
("comparing each repository only to its own pre-adoption trend", "the causal ITS design")
is literally accurate but will be read as a control-group design by most readers, and the
Goodman-Bacon framing in §IV-C actively encourages that reading. Required fix: state
explicitly that the design is a single-group ITS, that never-treated repositories are not
used, and justify why (or use them — they are sitting right there in the panel).

### MAJOR-2. No calendar-time controls, so any 2024–2025 common shock is the estimate.
The fitted spec is `Y_dm ~ time_repo_dm + treated_dm + time_after_dm` (cells 87, 93).
`month_abs` is selected in the query and then never used. With adopters only, no period
effects, and 87% of adoptions concentrated after the primary window, `treated` is close to
"is it late 2024 or later". Anything that moved OSS delivery metrics in that period —
platform changes, the post-2022 contribution-volume shift, maintainer attrition, the
general AI-era change in PR inflow — is absorbed by β2 rather than differenced out. For a
*null* this cuts both ways (a true effect could be masked by an offsetting secular trend),
which makes it worse, not better, as a defence. This is the single largest identification
gap and it is not mentioned anywhere in the paper.

### MAJOR-3. The MDE is reported in units that make the design look far more powerful than it is.
This is probe (c). The MDE in the notebook (cell 93) is
`MDE = (z_{.975}+z_{.8}) * SE_cluster(treated)`, then divided by `res_hc3.resid.std()` —
the **residual SD of the repo-FE-demeaned monthly panel**. The notebook comment is explicit:
"NOT a population-level two-group Cohen's d". The paper reports only
"Minimum Detectable Effect \ItsMdeDMin--\ItsMdeDMax SD" = **0.110–0.338 SD**, with no
statement of which SD. A reader will interpret 0.11 SD as a very well-powered design, which
directly contradicts the Discussion's "cannot confirm the ITS null with high power". The
native-unit MDEs from `its_clustered_se.csv` tell the real story and are far more useful:

| Outcome | MDE (clustered, native) | Context |
|---|---|---|
| Lead Time | **66.9 h** | sample median LT is 15 h (`LtMedianH`) — the MDE is >4× the median level |
| Deployment Frequency | **5.60 releases/month** | vs. a β2 of −1.63 |
| Change Failure Rate | **0.0188** (1.9 pp of hotfix share) | |
| MTTR | **2,408 h** (~100 days) | residual SD 7,125 h |

Both `\ItsMdeLtNative` (66.9) and `\ItsMdeCfrNative` (0.019) already exist as macros in
`claims.tex` and are **never used in the paper**. Put them in. The honest sentence is: this
design can detect a lead-time shift of roughly three days or more, and nothing smaller —
which means a METR-scale 19% slowdown on a 15 h median (≈3 h) is invisible by two orders of
magnitude. Note also the forward reference is broken: §IV-C says "see Threats to Validity
below", and the Threats paragraph contains no MDE discussion at all (D-43 collapsed it into
a cross-reference, leaving the pointer dangling).

### MAJOR-4. The headline LT estimate is reported with the SEs the paper itself says are wrong.
Table I, Fig. 1, the abstract, and the Discussion all use HC3: +34.2 h, CI [−3.9, +72.4],
p = 0.079. §IV-C then concedes that HC3 "do[es] not address the panel's dominant
error-structure concern" and that clustered SEs are the right ones — under which LT is
SE 23.87, p = 0.1518, and the CI is roughly [−12.6, +81.0]. The paper nonetheless builds an
entire mechanism narrative ("the most informative pattern", "its strongest ITS point estimate
runs the other way", the volume-mechanism paragraph, a sentence in the abstract) on a
coefficient whose preferred-specification interval spans −13 to +81 hours. This is exactly
the over-reading-a-weak-association behaviour the paper's own thesis warns against. Fix:
report clustered SEs as the primary specification in Table I (HC3 as the secondary column),
and soften the LT narrative to "directionally suggestive, statistically indistinguishable
from zero, and below the design's MDE".

### MAJOR-5. The event-study check is not "balanced by construction", and its specification is weaker than the main one.
This is probe (b). Cell 94 does `quarter = floor(rel_month/3)` then
`quarter_capped = quarter.clip(-4, 3)`. `rel_month` ranges −54..+48, so **q = −4 and q = +3
are catch-all bins** that pool everything beyond ±4 quarters, with composition varying by
adoption timing. Two consequences the paper does not acknowledge: (i) "balanced by
construction, since ITS eligibility already requires ≥12 months on each side" is wrong twice
over — eligibility counts *rows* in an activity-conditioned spine (see MAJOR-8), and
per-outcome `dropna` changes the sample again; (ii) the only two nominal hits are at q = +2
and q = +3, and q = +3 is precisely the contaminated catch-all bin. Separately, the
event-study spec is `Y_dm ~ relative-quarter dummies` with **no time trend** — strictly less
structure than the main spec, which includes `time_repo`. So any repo-level secular drift
loads onto the relative-time dummies, and since adoption sits late in every series, the
dummies are near-collinear with calendar time within repo.

Would a methods reviewer still push for Callaway–Sant'Anna / Sun–Abraham? **Yes, but the
more pointed objection is that those estimators are inapplicable as the design currently
stands** — CS/SA require a never-treated or not-yet-treated comparison group, which MAJOR-1
shows this sample does not use. So the right paper response is not "we ran the event study
instead"; it is either (a) bring the 160 non-adopters in and run CS, or (b) state plainly
that with no control group the relevant literature is single-group ITS (Bernal 2017), drop
the Goodman-Bacon framing to a single sentence of "not applicable because…", and stop
implying a TWFE-DiD lineage. The current §IV-C invites the CS/SA question and then answers a
different one. Note too that the paper cites the *diagnosis* (Goodman-Bacon 2021) but not the
*remedies* — Callaway & Sant'Anna 2021 and Sun & Abraham 2021 are cited in the notebook
comment and absent from `citations.yaml` and the bibliography. A reviewer will read that
asymmetry as avoidance.

### MAJOR-6. Pre-trend flatness is presented as evidence for an assumption it cannot support.
"Pre-adoption coefficients are statistically indistinguishable from the reference quarter for
every dimension, consistent with the parallel-pre-trends assumption the pooled design relies
on". Two problems. First, a single-group ITS has no parallel-trends assumption — it has a
counterfactual-continuation assumption; there is nothing to be parallel *to*. Second, with
49 clusters, no trend term, and the residual SDs in `its_clustered_se.csv` (LT 390 h,
MTTR 7,125 h), failing to reject flat pre-trends is near-guaranteed. This is the textbook
underpowered-pre-trend-test fallacy, and in a paper whose contribution is methodological
rigour it will be flagged immediately. Reframe as "we find no evidence of differential
pre-trends, but the test's power to detect them is low (see MDE)".

### MAJOR-7. Treatment timing is measured with known, documented, directional error — and the paper is silent on it.
β2 is identified entirely off `earliest_signal_month`, which `mart_ai_adoption.sql` computes
as `min(adoption_month)` across 44 channels. The channels date differently:
- file signals → first commit touching the path (accurate);
- **PR signals → `created_at` of the earliest matching PR, not the date the bot reviewed it**;
- commit signals → committer date, within a search window hard-capped at 2022-01-01.

The notebook (cell 38) already documents the failure mode and names a confirmed instance:
`liquibase/liquibase` dates to 2021-06 from a CodeRabbit review on an old PR — CodeRabbit did
not exist in 2021. Because the repo-level date is a `min()` across channels, one artefactually
early PR date wins outright. Simultaneously, the 2022-01 search floor left-censors any genuinely
early adopter. Net: the running variable for the whole causal design has measurement error in
both directions, with at least one verified case, and the paper does not mention adoption-date
accuracy once. Non-classical error in treatment timing attenuates β2 toward zero — again, the
direction that manufactures the headline null.

### MAJOR-8. Heavily skewed outcomes in raw units, no transformation, no weighting.
LT and MTTR enter the regression as raw hours. Residual SDs after FE demeaning are 390 h and
7,125 h. No log transform, no winsorisation, no volume weighting. CFR is a monthly ratio
(`hotfix PRs / merged PRs`) computed at whatever denominator the month happened to have —
a repo-month with 3 merged PRs contributes a 0/0.33/0.67 observation with the same weight as a
repo-month with 300. A reviewer will read a null on untransformed, unweighted, extreme-tailed
outcomes as substantially a statement about variance rather than about effects, and will ask
for log-LT / log-MTTR and PR-count-weighted CFR as the primary spec.

### MINOR-9. PSM balance is reported over a denominator that doesn't match the covariate list.
§III-D lists **eight** matching covariates; the Discussion says "eight observable confounders";
but balance is reported as "|SMD|<0.1 achieved on three of five covariates post-match". Where
are the other three? And the two that fail (repository age 0.13, PR velocity 0.12) include
PR velocity — arguably the most outcome-relevant covariate for DF and LT, i.e. the one whose
imbalance most undermines the claim that matching "explains away" DF.

### MINOR-10. Matched sample loss is undiscussed.
58 pairs from 181 treated repositories: ~68% of adopters are unmatched. The matched estimand is
therefore some narrow, unspecified subpopulation, not an ATT over adopters. One sentence
characterising who gets matched would close this.

### MINOR-11. The placebo p-values are not p-values, and the paper half-knows it.
§IV-C reports "each real estimate's one-sided permutation p-value (LT 17.4%, DF 74.2%, CFR 36.2%,
MTTR 38.2%)". 74.2% is not a p-value; it is an upper-tail share, and `claims.yaml` itself flags
that "DF's actual estimate is negative, so this corresponds to a ~25.8% LOWER-tail share in DF's
own observed direction, not 74.2%". Report two-sided permutation p-values, or label these
"upper-tail percentile" and stop calling them one-sided p-values. Separately, the permutation
(cell 90) draws `t0` uniformly from `[3, n-3]`, whereas real adoptions cluster near the end of
each series — so the placebo null is generated from a different region of the design space than
the actual estimate, which weakens it as a calibration check.

### MINOR-12. Two citations are doing work they can't support.
- `penfold2013` is invoked as "\ItsN is well above the eight-observations-per-side minimum for
  reliable trend estimation". `\ItsN` = 49 *repositories*; the rule of thumb is about *time points
  per segment*. The design does satisfy the rule (≥12 months per side), but the sentence compares
  the wrong two quantities and a methods reviewer will notice in one read.
- `rosenbaum1983` (Rosenbaum & Rubin, *Biometrika*, the propensity-score paper) is cited for the
  **Rosenbaum Γ sensitivity analysis**. That method is Rosenbaum 1987/2002, not 1983. Real
  mis-citation, cheap to fix.

### MINOR-13. Table I's N is wrong for one of four rows.
Caption: "N = 49 repositories". `its_clustered_se.csv`: DF n_repos = 49, LT = 49, CFR = 49,
**MTTR = 42** (n_obs 2,756 / 2,744 / 2,744 / **1,637**). Likewise `\ItsEligibleObsN` = 2,756 is
described in §III-D as "the estimation sample" when it holds only for DF. Add a per-row N column.

---

## Reviewer 2 — MSR / empirical software engineering

### MAJOR-14. The monthly spine is conditioned on activity, which makes DF endogenous to the treatment.
`int_monthly_dora.sql` builds its spine as "all repo × month combinations with at least one event"
(merged PR or release). A repo-month with no merged PRs *and* no releases produces **no row at
all** — so `df_monthly = coalesce(releases, 0)` only ever records a zero for months that had PR
activity. Genuine zero-deployment, zero-PR months are missing rather than zero. That matters
specifically here: the paper's own proposed mechanism is that AI adoption *raises contribution
volume*. If adoption changes PR activity, it changes which months exist in the panel, which
changes the DF series by construction — and `pre_months`/`post_months`, hence ITS eligibility
itself, are activity-conditioned too. Not disclosed anywhere. At minimum this needs a stated
assumption and ideally a re-run on a dense calendar spine.

### MAJOR-15. The sample is not the sample the paper describes. (probe (d))
§III-A: "We selected \SampleN active repositories across Go, Java, JavaScript, Python, Rust, and
TypeScript by stars and activity floors." The dissertation's own §Sample says something materially
different, and says it explicitly: the pre-registered draw was *n* = 300 stratified-random; **115
of those 300 (38%) were replaced by researcher judgement**, bundling three distinct operations —
removals after manual inspection (research-paper code, tutorials, malware, deprecated projects),
backfill with "a hand-curated supplement of well-known, actively-maintained OSS projects meeting
the same activity criteria **by inspection rather than by the automated filter**", and 10 further
swaps on 2026-06-22 "after proving low-signal in practice". Only 185/300 (62%) survive as drawn.
The sample was then extended 300 → 341 "by an undocumented process after the initial freeze". Four
named repositories were excluded a priori. The dissertation concludes: "This is a deliberate
popularity/maturity skew with external-validity consequences (the sample is not representative of
typical OSS activity levels)."

**None of this appears in the paper.** The probe's hypothesis was that the disclosure bundles
different categories of judgement call; the finding is stronger — there is no disclosure to bundle.
The three categories genuinely differ in severity, and the third is the worst: swapping repositories
*for being low-signal* is selection on a variable adjacent to the outcome. This is the finding most
likely to turn a weak accept into a reject if a reviewer locates the dissertation (it is cited as
the companion), and it is the finding I would fix first. Minimum acceptable text: the 185/300 figure,
the three categories named separately, the 300 → 341 extension, and one sentence on the direction of
the resulting external-validity limit.

### MAJOR-16. "Pre-registered" is in the title; the paper discloses one of three deviations.
The dissertation lists three pre-registration deviations. The paper discloses only the panel
extension. The other two are the ones above. Worse for the ITS specifically: the pre-registered
fallback rule (notebook cell 38) was *"If fewer than 30 repos have ≥12 pre-adoption monthly
observations within the DORA window (2022-01–2024-12), RQ4 is demoted from ITS-inferential to
cross-sectional."* That condition fired — the paper itself states 0 repositories qualify in-window.
Instead of invoking the pre-registered fallback, the measurement window was extended until the gate
passed. The paper is admirably frank that it extended the window "specifically to reach it, a
disclosed deviation", but it never mentions that a pre-specified fallback existed and was overridden.
With "Pre-Registered" as the second line of the title, that omission is the difference between a
credible methodological paper and one a reviewer feels misled by.

### MAJOR-17. Recall is never estimated, and recall is the quantity that threatens a null. (probe (a), measurement side)
§III-C reports "Manual validation of 17 repositories across confidence strata confirmed 82%
precision". Precision bounds contamination of the *treatment* group. For a null result the binding
quantity is **recall** — contamination of the control group with undetected adopters. The paper
reports no recall figure. The underlying artefact is weaker than even that implies:
`validate_gt.py` actually covers 25 repositories across five strata (so "17" is the detected subset,
not the validation effort), the confusion matrix rests on **3 confirmed true negatives plus 1
ambiguous**, and the notebook's own "Estimated FN rate: 0/4 in this sample" is an *n* = 4 estimate.
Also note the GT sample is purposive and includes extreme cases (`OpenHands/OpenHands` is an
AI-agent project; `liquibase/liquibase` carries a Claude trailer on 99 of its last 100 commits) —
good for confirming precision, useless for estimating recall.

**Structural point:** all 44 detection channels and all 5 GT channels require a committed artefact,
a bot account, a commit trailer, a workflow API key, or README text. **No channel can observe
IDE-only use** — Copilot inline completions, Cursor tab-completion, a chat window with copy-paste.
So the validation design cannot, even in principle, estimate the false-negative rate that matters.
That limitation should be stated in one sentence rather than left for a reviewer to infer from the
signal list.

### MAJOR-18. The observability-gap benchmark is a unit mismatch that understates the gap.
The paper's bound is "detected \AiRatePct% vs. ~62% self-reported use [stackoverflow2024]" — 53.1%
vs 62%, a 9 pp gap, which reads reassuringly small. But 62% is a **developer-level** rate and 53.1%
is a **repository-level** rate. A repository is coded an adopter if *any one* contributor leaves a
trace, so under 62% developer-level adoption the repo-level rate should be far *above* 62%, not
below it. The notebook's own §19 uses the right comparator and gets a much larger number: "51% of
repos detected vs 73% Octoverse 2024 estimate → 22 pp gap". The paper picked the smaller, less
appropriate benchmark. This is the single most load-bearing citation in the paper's defence of its
null, and it is the one being asked to do work it cannot support.

### MINOR-19. DF's known construct boundary is quantified in the repo and not in the paper.
The paper discusses vscode qualitatively ("publishes no GitHub Releases"). The notebook §26b
quantifies it *inside the sample*: 26/341 (7.6%) repos are releases-blind but tag-active —
django, netty, rust-lang/cargo, apache/flink, eclipse-vertx/vert.x — plus a further 31/341 (9.1%)
with neither signal, and the tag-vs-release DF rank correlation is ρ = 0.754 (`\TagDfSpearman`).
"26 of 341 repositories have DF = 0 despite active tagged versioning" is one clause and converts a
hand-wave into a measured bound. It is also *favourable* to the paper — ρ = 0.754 is decent
convergent validity. Underselling.

### MINOR-20. MTTR is 30.5% structurally missing, MNAR, and the paper says only "structurally missing for 30%".
The notebook documents the mechanism (stable libraries not using GitHub Issues as a bug tracker),
the MNAR direction (median imputation understates their MTTR performance, so MTTR effects are
conservative), and a separate 6-repo external-tracker artefact (Django/Jira etc.) whose GitHub-Issues
MTTR is near-zero for reasons unrelated to performance. The paper reports the 30% and none of the
reasoning. Given MTTR is also the dimension where the event study found its two nominal hits — in a
sample of 42, not 49 — this deserves two sentences rather than a parenthetical.

### MINOR-21. A vendor blog corroborates a result in a paper whose thesis is that vendor evidence is unreliable.
`gitclear2024` (a code-analytics vendor's marketing blog, not peer-reviewed, 2023 data) is used
twice to corroborate the CFR direction. The paper opens by discounting vendor-run evidence. Using a
vendor blog as confirmation of your own finding while discounting vendor evidence that disagrees is
the kind of asymmetry a reviewer enjoys pointing out. Either drop it or label it explicitly as
non-peer-reviewed industry reporting.

### MINOR-22. Replication-package hygiene.
`scripts/validate_gt.py` hardcodes an absolute path under the author's home directory
(`/Users/alex.petrunin/...`). D-45 reports that `--anon` mode greps clean for the author name, so the
path string specifically may survive. Worth one grep before shipping. Also the Data Availability
section still carries `% TODO: mint archival DOI (Zenodo) before submission` — CauSE reviewers will
check for an artefact link.

---

## Reviewer 3 — Skeptical practitioner

### MAJOR-23. The paper cannot distinguish "no effect" from "no sensitivity", and the numbers show it's the latter.
This is probe (c) from the user side. Once the native-unit MDEs are on the table (MAJOR-3), the
practitioner reading is unavoidable: this design can detect a lead-time change of **≥67 hours**
against a sample median lead time of **15 hours**; a change-failure-rate change of **≥1.9
percentage points**; a deployment-frequency change of **≥5.6 releases/month**; an MTTR change of
**≥100 days**. Every effect size any practitioner would actually care about — a 10% lead-time
improvement, half a percentage point of change-failure rate, one extra release a month — is below
the floor. The paper's "no significant effect on any of the four DORA metrics" is therefore
compatible with a large, real, economically meaningful effect. The Discussion does concede "the
study cannot confirm the ITS null with high power", but it concedes it in one hedged clause while
the title, abstract, and conclusion all read as a finding about AI tools. **The paper is currently
honest in the fine print and overclaiming in the headline.** Fix: state the native MDEs in the
abstract or at the top of the Discussion, and reframe the contribution as "a design that is
adequately powered for the methodological comparison and inadequately powered for the substantive
question" — which is both true and still publishable.

### MAJOR-24. The advertised "dissociation" is mostly matching's doing, not the ITS's.
The framing — naive methods find something, the causally credible design finds nothing — does not
survive the paper's own numbers:
- Composite: p = 0.0274, which `claims.yaml` explicitly notes is **no longer Bonferroni-significant**
  at α = 0.010. So one of the two "real-looking associations" was never significant under the paper's
  own stated multiplicity policy.
- DF: fully explained away by matching (p = 0.2353). Matching did that, not the ITS.
- CFR: survives matching only nominally (p = 0.0411, not Bonferroni), and **not at all** under the
  paired test the Rosenbaum analysis requires.

By the time the ITS runs, there is essentially nothing left to dissociate from. The paper's own
Discussion heading concedes it — "Matching mostly works, and the causal design still finds nothing"
— yet the abstract ("matching on observable confounders is not a reliable substitute for a design
that also accounts for each repository's own pre-adoption trend"), the Conclusion ("The gap between
the cross-sectional and causal answers is itself the paper's central result"), and the contribution
list all still sell the ITS as the pivotal step. On the evidence presented, the honest headline is
weaker and more useful: *matching on eight observables removes almost all of the apparent
association; the single residual signal is test-dependent; and the within-repository design, though
underpowered, adds no support for it.* That is a real, publishable methodological lesson. The
current framing claims more than the numbers deliver, which is ironic given the paper's subject.

### MAJOR-25. Results §A's heading says the opposite of Results §A's content.
"**A. Matched Associations Survive Confounder Control**" — the section then reports that Composite,
Lead Time, and Deployment Frequency all attenuate to non-significance and only CFR survives
nominally. The heading appears to be editorial residue from a pre-D-37 version of the analysis (D-37
is the recompute that flipped DF). Any reviewer skimming headings — which is how most reviewers form
a first impression — takes away the wrong conclusion. Trivial to fix, disproportionately damaging if
left.

### MAJOR-26. The disclosure of detection noise names the right risk and then argues it the wrong way round. (probe (a))
The Threats paragraph does disclose the gap and does cite the 41-repo backfill with its 71% adoption
rate. Two problems with how it argues.

First, the 41-repo backfill is **evidence about a process bug, not about the detection method**. Per
`claims.yaml`, those 41 repositories "were never run through AI-signal detection at all — raw.ai_signals
had zero rows for them; they were silently coded has_ai_signal=false". Finding 29/41 adopters when you
finally scan them tells you the coverage *gap* was differential. It says nothing about the false-negative
rate of the detection method *as applied*, which is the quantity at issue for IDE-only use. Presenting it
as "confirming this gap under-counts rather than over-counts adoption" conflates two different gaps, and
a careful reviewer will separate them.

Second — and this is the sentence the paper is missing — **the paper never states that this bias pushes
its own estimate toward the null it reports.** It says the gap "biases the treatment group toward
artefact-producing adopters", which is a composition statement. The notebook (§19) gets it right and
says it plainly: *"Undetected AI use creates non-differential misclassification... All H5 effect sizes
are attenuated toward null and should be interpreted as lower bounds of the true association."* That
reasoning is in the notebook and not in the paper. For a paper whose entire contribution is a null, the
single most important sentence is the one acknowledging that its dominant measurement bias manufactures
exactly that null. There is a second, sharper channel the paper misses entirely: for the ITS specifically,
undisclosed use corrupts the *adoption date*, not just group membership. A team using Copilot in the IDE
from 2023 that commits `AGENTS.md` in 2025 is coded as adopting in 2025 — so its "pre-adoption" baseline
is already treated, and β2 is mechanically driven toward zero. Combined with the documented date errors
in MAJOR-7, treatment timing is the weakest link in the design and it is not discussed at all.

**Verdict on the existing disclosure:** it exists, it is more than most papers offer, and it is not
convincing as written. It needs (a) the attenuation direction stated explicitly, (b) the backfill
reframed as a coverage-bug finding rather than a method-validity finding, (c) the IDE-only channel named
as structurally unobservable by both detection and ground truth, and (d) the adoption-date-contamination
mechanism added.

### MINOR-27. What should a practitioner actually do differently on Monday?
The paper's practitioner-facing content is a single sentence of external-validity scoping. A reader
evaluating AI-tool adoption at their own org gets: nothing measurable happened at repository level in
OSS, within a detection floor the paper doesn't quantify in usable units. The genuinely transferable
lessons are present in the evidence but never addressed to the reader: (i) do not evaluate AI adoption
by comparing adopting teams to non-adopting teams, because selection on size and velocity produces
real-looking gaps that eight observables largely explain away; (ii) if you run a before/after on your
own repos, you need either a control group or enough post-adoption months, and here is the effect size
your *n* can see; (iii) release-mediated deployment-frequency proxies are blind to ~8% of actively
versioning projects, so check how your own tooling counts deployments before trusting a DF dashboard.
Three sentences in the Discussion would convert this from a methods note into a paper a practitioner
can cite internally.

### MINOR-28. Presentation and budget.
- 332-word abstract, dense with p-values — over the usual IEEE 250-word guidance, and it reads
  defensively. The hedging ("only suggestive", "not surviving Bonferroni", "not significant under a
  stricter paired test") is honest but, stacked four deep in one sentence, signals a weaker result
  than the paper actually has.
- Figure budget is inverted: the event study (a robustness check that found nothing) gets a full-width
  `figure*`; the main result gets a single column. On a 6-page paper with ~2pp of slack, the space is
  better spent on a descriptive table of the ITS sample — adoption-date distribution, pre/post window
  lengths, per-outcome N — which is the first thing a reviewer wants for a staggered design and is
  currently absent.
- "Threats to Validity" is a bold run-in paragraph inside Discussion, but §IV-C forward-references it as
  though it were a section, and the Threats paragraph back-references "Section IV-C" with a hardcoded
  number rather than a `\ref`. Promote it to a subsection.
- The abstract describes the composite result as "significantly higher" and tags only CFR as
  "Bonferroni-significant", while Results says "both Bonferroni survivors" in a parenthesis attached to
  CFR (apparently meaning DF and CFR). Three statements, three different accounts of which tests survive
  correction. Pick one and state it in a sentence.

---

## Overall verdict

**Most likely outcome at CauSE 2027: reject after review, with a plausible path to weak accept if the
framing and power reporting are fixed.** Not a desk reject — the paper is well-built, the provenance
discipline is genuinely unusual (claims registry, citation registry, machine-checked numbers, a
replication package that was actually reproduced in a clean room), and the robustness battery from D-42
is more than most workshop submissions carry. But the venue is specifically *causal methods in SE*, so
the reviewers who show up are precisely the ones who will find MAJOR-1 (no comparison group, 160
non-adopters unused), MAJOR-2 (no calendar-time controls), and MAJOR-5 (the event study answers a
different question from the one Goodman-Bacon raises) — and three identification problems in the
headline specification is normally fatal at a methods venue, even for a careful paper.

What saves it as a revision is that most of the gap is between the paper and its own repository rather
than between the paper and reality. The attenuation argument, the recall limitation, the 26-repo DF
blindness bound, the MNAR MTTR reasoning, the native-unit MDEs, and the sample-construction disclosure
all already exist in the notebook, `claims.yaml`, or `dissertation.tex`. Several of them are *favourable*
to the paper and are being left on the floor. That is a writing problem, which is fixable in a week; the
missing control group is a design problem, which is fixable with one more regression since the data is
already in the panel.

**If I could fix only one thing: report the Minimum Detectable Effect in native units, in the abstract,
and reframe the contribution around it.** `\ItsMdeLtNative` (66.9 h) and `\ItsMdeCfrNative` (0.019)
already exist as unused macros. "This design can detect a lead-time change of 67 hours or more against
a 15-hour sample median; it cannot detect anything smaller" changes the paper from *we found no effect*
— which it cannot support, and which MAJOR-26's measurement biases independently manufacture — to *here
is a causally credible design, here is exactly what it could and could not have seen, and here is why
matching on observables was doing more of the work than it appeared*. That version is honest, is what
the evidence actually supports, and is a better fit for a causal-methods workshop than the current
framing. It also pre-empts probe (a)'s whole line of attack, because a paper that states its own
detection floor is no longer vulnerable to "you just couldn't see it" — it has already said so.

Runner-up, and the one most likely to cause real damage if a reviewer finds the companion dissertation:
disclose the sample construction (MAJOR-15/16). 185 of 300 repositories selected as drawn, 38% replaced
by researcher judgement including 10 swapped for being low-signal, extended to 341 by an undocumented
process — with "Pre-Registered" in the title.
