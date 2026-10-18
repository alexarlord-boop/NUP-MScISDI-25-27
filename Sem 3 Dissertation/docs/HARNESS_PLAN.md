# Harness plan — conference submission

Originally proposal-only (nothing implemented, approval pending). **Status as
of 2026-10-08: items 1 (number gate) and 2 (citation gate) are built and
running — see each section's status line below.** Items 3–7 remain proposals;
do not implement those without a separate go-ahead.

## Phase 0 result: the timeline changes the plan

All three venues have **live, fetchable 2027 CFPs with real dates** — no
guessing was needed. But the dates themselves are the headline finding:

| Venue | What it is | Paper deadline | Page limit | From today (2026-10-06) |
|---|---|---|---|---|
| **MSR 2027 Technical Papers** | Full technical track, ICSE-co-located, Dublin | **Thu 23 Oct 2026 AoE** | 10pp + 2 refs-only, IEEE | **17 days** |
| **CauSE 2027** | Workshop ("Causal Methods in SE"), ICSE-co-located | **Fri 13 Nov 2026 AoE** | 8pp full paper, ICSE format | **38 days** |
| **EASE 2027 Research Papers** | Full research track, Hanoi | **Fri 22 Jan 2027 AoE** | 10pp + 2 refs-only, ACM `acmart` | **108 days** |

**MSR 2027 Technical Track is not realistically reachable.** 17 days doesn't
fit a citation-integrity pass, an adversarial review round, a new
staggered-adoption robustness estimate, a manual adopter-detection audit, an
anonymization pass, and a replication package — each of those is real work,
not a checkbox. Flagging this now because it changes what "must-do before
the deadline" means for the rest of this document; I'm not picking a venue
for you, but the backlog at the end is only honest if it's priced against a
real deadline.

**CauSE 2027 is the best thematic fit** — a causal-methods workshop is
exactly where "naive comparison finds an effect, the causally credible
design finds a calibrated null" lands hardest, and its 8pp limit is closer
to what this story needs than a full empirical paper's apparatus (RQ1–RQ3's
instrument-validation material). 38 days is tight but not impossible if the
new-analysis items (4a/4b below) are scoped down to what the paper's central
claim actually needs, not the dissertation's full battery.

**EASE 2027 is the safer runway** — 108 days is close to the "few months"
you originally asked for, a full research-track venue carries more weight
than a workshop, and it leaves room to do the staggered-adoption check and
the adopter-detection audit properly rather than rushed.

Everything below (items 1–7) is designed to work for either target; where a
parameter differs (page limit, AE requirements, AI-disclosure wording) I've
marked it per-venue. The backlog at the end prices out both.

Other findings, noted for completeness:
- **CauSE is a workshop, not a track** — confirm this doesn't change your
  framing of "paper for [VENUE]" before committing; workshop papers carry
  different weight than technical-track papers in most CS program contexts.
- **MSR has a Registered Reports track** (initial report 13 Nov 2026) — not
  evaluated here since the study already has results and Registered Reports
  is normally for pre-registering a design before analysis; flagging only in
  case the fit is less bad than it looks at a glance.
- MSR's **Open Science Policy** explicitly requires data/code archived on
  Zenodo, Software Heritage, or OSF — "GitHub alone" is not accepted. This
  shapes item 5 below regardless of which venue you pick, since EASE/CauSE
  reviewers will expect the same good practice even without a formal AE
  track.
- MSR's AI-disclosure policy is the most concrete of the three — quoted
  directly in item 7.

---

## 1. Number gate — ✅ BUILT 2026-10-08 (D-43)

Running against the current (pre-compression) `paper-draft/main.tex`: 5 FAIL,
99 WARN. This is expected, not alarming — this draft predates Tier 3's
scope/compression pass and was never macro-disciplined the way the
dissertation has been across 40+ rounds. The FAIL tier needed one real
calibration fix during build: naive exact-value matching flagged "100" as
drift because it coincidentally equals some unrelated claim's value, when the
text actually says "Fortune 100 firm" (an external reference, not this
project's own data) — added a distinctiveness filter (thousands-separators,
3+ digit integers, or 2+ decimal digits) so short/round numbers downgrade to
WARN instead of blocking the gate. Full detail: DECISIONS.md D-43.

**What it is.** The same discipline `claims.yaml` + `check_thesis.py claims`
already enforces for the dissertation, applied to `paper-draft/main.tex`.
Good news: the paper already `\input`s `claims.tex`, so most numbers are
already macro-sourced. The gate's job is catching the ones that aren't.

**Design.** A new script, `scripts/check_paper_numbers.py`, mirroring
`check_thesis.py`'s structure: regex-scan `paper-draft/main.tex` for bare
numeric literals not immediately preceded by a `\` macro call. Any match
must be either (a) a `claims.yaml` macro reference, or (b) explicitly
whitelisted inline with a comment tag (`% ORPHAN-OK: <reason>`) for the rare
legitimate bare number (a model hyperparameter like "100 trees," a table
column index, a section number). Everything else fails the gate.

**Where it lives.** `scripts/check_paper_numbers.py` + a new mise task
`paper-numbers` (same pattern as `thesis-claims`), folded into a new
composite `paper-done` task alongside items 2 and 6 below. Also exposed as
`.claude/commands/number-gate.md` — a short slash command so it's one
keystroke to run mid-session, since (unlike the dissertation) a paper draft
will likely be edited in many short bursts under deadline pressure.

**How it fails loudly.** Non-zero exit, prints every orphan number with
file:line, same style as `check_thesis.py`'s `FAIL` lines.

## 2. Citation gate — ✅ BUILT 2026-10-08 (D-43)

Bootstrapped `citations.yaml` for all 24 `\bibitem` entries in
`paper-draft/main.tex` (not 23 — miscounted in this document's original
planning pass). All 24 verified clean against live sources (Crossref API,
arXiv, publisher pages, organisation sites) — zero fabricated, zero
unlocatable, zero misattributed. One entry (`vasilescu2015`) needed a
second, independent Crossref confirmation after the first verification pass
flagged its DOI as found only via search aggregation, not a direct resolver
query. The `--online` liveness check itself needed one real fix: it
originally hit publisher pages (doi.org → ACM/IEEE/Oxford Academic) directly
and got HTTP 403 on 12 of 24 — not broken DOIs, but publisher bot-walls
blocking anonymous scripts; switched to querying the Crossref API instead
(which is what this document's own original design said to do), leaving one
genuine, confirmed-harmless exception (`gitclear2024`, documented in its
`citations.yaml` notes). Full detail: DECISIONS.md D-43.

**Why this is the highest-priority item.** This isn't hypothetical risk
management. `PROGRESS.md`'s own log (the 2026-08-09 Examiner Session #1
entry) records that this exact project already had **one fabricated
bibliography entry and two unlocatable references** in the dissertation —
caught by a human examiner reading closely, not by any tool, because no tool
existed to catch it. A paper submission under deadline pressure, revised in
more, faster passes, is a higher-risk environment for exactly this failure
mode to recur, not a lower one.

**The actual gap.** There is no `.bib` file. All 35 references are
hand-typed `\bibitem` entries directly inside `dissertation.tex`, with no
DOI, URL, or any machine-checkable field. `check_thesis.py build` currently
only confirms every `\cite{key}` resolves to *some* `\bibitem{key}` in the
document — it has no way to know whether that `\bibitem` correctly describes
a real paper.

**Design.** A new `citations.yaml`, same spirit and shape as `claims.yaml`:
one entry per reference, with `key`, `authors`, `year`, `title`, `venue`,
and a verified `doi` or `arxiv_id` or `url`, plus `verified_on` (date) and
`verified_via` (e.g. "Crossref API title match," "manual — DOI page
confirmed"). A new script, `scripts/check_citations.py`:
1. **Offline check (always runs):** every `\bibitem{key}` in the paper has a
   matching `citations.yaml` entry; every `citations.yaml` entry has a
   non-empty DOI/arXiv-ID/URL. Anything missing → `[VERIFY]`, gate fails.
2. **Online check (`--online` flag, run before submission, not every
   session):** re-queries Crossref/Semantic Scholar/arXiv for each DOI/ID,
   confirms it still resolves and the returned title fuzzy-matches the
   `citations.yaml` title (catches both outright fabrication and a citation
   that's subtly wrong — the "misattributed statistic" and
   "misattributed finding" categories from the 2026-08-09 audit, which a
   DOI-exists check alone wouldn't catch).

**Bootstrap cost, named honestly.** This isn't free — all 35 existing
references need a first pass to populate `citations.yaml` with verified
DOIs/URLs. That's real work (roughly 1–2 hours of lookups), not a
one-line migration. Scoping it down to only the ~10–15 references that
survive the paper's compression (item 3) cuts this substantially.

**Where it lives.** `citations.yaml` (repo root of `dora-oss-dbt/`, next to
`claims.yaml`) + `scripts/check_citations.py` + mise tasks `check-citations`
and `check-citations-online` + `.claude/commands/citation-gate.md`.

**How it fails loudly.** Non-zero exit; prints every unverified `\bibitem`,
every `citations.yaml` entry still tagged `[VERIFY]`, and (online mode)
every DOI that fails to resolve or title-mismatches.

## 3. Scope / compression

**Current size vs. target.** The dissertation body is 18,667 words (post
D-40/D-41 cuts). A 10pp IEEE double-column paper (MSR/EASE) runs roughly
6,000–7,500 words of body text including figures/tables' visual space; an
8pp CauSE paper is tighter still, likely 5,000–6,000 words. This is a
~60–70% cut from the dissertation body, not a trim — the paper is a
different document, not a shortened dissertation.

**Proposed spine-and-cut map** (proposal only — I'm not applying this):

| Dissertation content | Paper treatment |
|---|---|
| Ch1 Motivation + RQs | Compressed to ~0.5pp: one framing paragraph (the naive-vs-causal dissociation, stated up front per this session's own Phase-1 exposition finding) + the single RQ4-focused research question. RQ1–RQ3 become one sentence of context, not a section. |
| Ch2 Literature Review (35 refs) | Cut to ~15 refs directly supporting RQ4's design choices (DORA origin, ITS/DiD methodology, AI-productivity studies, PSM). Ecosystem-level/OSS-quality-measurement citations move to a "full related work" pointer in the replication package or an extended-version note. |
| Ch3–Ch4 Methodology + Pipeline | Compressed to a method paragraph per design (cross-sectional, PSM, ITS) with the full pipeline detail (dbt models, ingest mechanics) pointed at the replication package, not reproduced in-paper. |
| Ch5 Results (RQ1–RQ3: proxy validation, tiers, predictors) | Becomes a short "instrument validation" subsection (2–3 sentences: proxies are computable, anchor-validated, continuous not tiered) — supporting material for RQ4's credibility, not a co-equal finding. Full tables move to the replication package / an extended technical report. |
| Ch5 Results (RQ4: the causal analysis) | **This is the paper.** Cross-sectional → PSM → ITS, in full, as the paper's central results section. |
| Ch6/§6.6 + Ch7/§7.2 Limitations (already compressed this session, D-40/D-41) | Compress further to a Threats to Validity section matching the venue's expected categories (construct/internal/external/statistical conclusion), 0.5–0.75pp. The full defect-history detail (now in the dissertation's Appendix F) stays out of the paper entirely — it's dissertation-specific provenance, not paper content. |
| Appendices A–F | None go in the paper. All become replication-package contents (item 5). |

**Tooling (measurement only, not a cutting tool).** `scripts/check_paper_scope.py`:
measures `paper-draft/main.tex`'s current word/page count (same
`texcount`/`detex` dual-method discipline as the dissertation) against a
venue-parameterized limit (`--venue msr27|cause27|ease27`), reports overage.
It reports; it does not decide what to cut — that's an editorial call for
you and your supervisor, consistent with the rule that cuts are proposed,
not applied.

**Where it lives.** `scripts/check_paper_scope.py` + mise task
`paper-scope`. The cut-map above lives in this document as the actual
proposal; there's no tooling equivalent for an editorial decision.

## 4. Adversarial reviewer agent

**What it is.** The first actual `.claude/agents/` subagent in this repo —
nothing like this exists today (confirmed in the Phase 1 audit). A
persona-based review simulation grounded in this project's own
`DECISIONS.md` and `claims.yaml`, not a generic "critique my paper" prompt.

**Design.** `.claude/agents/adversarial-reviewer.md`, defining three review
personas run in sequence against `paper-draft/main.tex`:
1. **Methods expert** — causal inference / econometrics background. Probes
   estimator choice, identification assumptions, robustness.
2. **MSR / empirical-SE expert** — probes measurement validity (are the
   DORA proxies defensible), mining methodology, generalisability within
   the OSS-GitHub ecosystem.
3. **Skeptical practitioner** — probes "so what" — does the null result
   mean AI tools don't help, or does it mean the study couldn't detect it,
   and would a practitioner reading this change anything about how they
   evaluate AI tooling adoption.

Each persona is instructed to read `DECISIONS.md` and the relevant mart SQL
before critiquing — a review grounded in what the pipeline actually does,
not assumptions about what a typical paper like this would do. The four
specific probes you named are built into the agent's required checklist,
not left to chance:

**(a) Adopter-detection noise.** The agent must check: does undisclosed
AI use (IDE-only usage leaving no repo artefact) bias the estimate toward
zero? This is the central threat to a *null* result specifically — it's the
one failure mode that would make "we found nothing" look like "there's
nothing to find" when actually "we couldn't see it." *Proposed validation
(new analysis, not yet run):* a manual audit of a stratified sample (e.g.
20 detected adopters + 20 detected non-adopters) — inspect commit history,
PR descriptions, and contributor profiles by hand for AI-tool evidence the
automated detector missed, estimate a false-negative rate, and report it as
an explicit sensitivity bound on the null ("even under an X% undetected-adoption
rate among controls, the estimated effect would need to be at least Y to
survive"). This is new analysis — per the rules, it follows the existing
discipline: logged as D-42+, recomputed end-to-end, `claims.yaml` updated,
direction-of-result reported honestly either way. Not run in this phase.

**(b) Staggered adoption / estimator check.** Already checked directly in
Phase 1 (not deferred to the agent) — I read `mart_its_dataset.sql` and
dissertation.tex §3.x myself: the model is

```
Y_it = β0 + β1·t + β2·Treated_it + β3·(t-T0_i)·Treated_it + α_i + ε_it
```

a single segmented-regression coefficient (β2 level, β3 slope) pooled
across all 49 ITS-eligible repositories via repository fixed effects only
(OLS on the within-group-demeaned panel). There is **no calendar-time or
adoption-cohort heterogeneity term** — every repo's treatment effect is
assumed identical regardless of when it adopted or what else was happening
in the broader AI-tooling landscape at that calendar date. This is exactly
the structure the recent staggered-DiD literature (Goodman-Bacon 2021,
Callaway & Sant'Anna 2021, Sun & Abraham 2021) flags as potentially biased
when treatment effects are heterogeneous across adoption timing — and given
this dissertation's own finding that 87% of adoptions post-date the primary
window and adoption accelerated through 2024–2025, timing heterogeneity is
not a remote possibility here, it's already evidenced in the data.
*Proposed robustness check (new analysis):* an event-study specification
with relative-time dummies (τ = months since adoption, one coefficient per
τ) is the lower-risk first step — it reuses the existing panel structure
and estimation code, just changes the specification, and directly shows
whether the null is flat across the whole post-adoption window or hides
cohort-specific effects. If reviewers push further, Callaway–Sant'Anna
(via the `csdid` R package or a Python equivalent) is the more rigorous
fallback, at the cost of a new toolchain dependency. Recommend starting
with the event-study version given the timeline. Not run in this phase.

**(c) Power / MDE.** The dissertation already discloses this informally
("detects d≈0.45–0.5"). *Proposed for the paper:* formalize it into an
explicit, reportable Minimum Detectable Effect statistic computed from the
achieved N=49, the model's actual residual variance, and standard power
formulas (e.g. via `statsmodels.stats.power` or an explicit closed-form
calculation) — stated as "this design can detect effects of d≥X with 80%
power; the absence of a significant result should be read as 'no effect
larger than X was found,' not 'no effect exists.'" This reframing is cheap
(a calculation, not new data) and directly defuses the "underpowered null"
objection every reviewer will raise.

**(d) Manual ecosystem labels as external-validity threat.** Already
disclosed in the dissertation (38% researcher-judgement). For the paper,
the agent should check whether the disclosure is specific enough for a
methods-sophisticated reviewer — currently "38%" bundles together three
distinct judgment-call categories (noise-filtering replacements, the
ecosystem-Unknown backfill, and the 300→341 extension) that a careful
reviewer might want disaggregated. Proposed: a one-sentence breakdown in
the paper's Threats to Validity, not a new analysis — just more precise
disclosure of what's already known.

**Output.** A dated review-simulation report
(`REVIEW_SIM_<date>.md`), each persona's findings tagged MAJOR/MINOR, ending
with an honest "would this likely desk-reject, get a weak/strong accept,
or get rejected at this venue" read. Run via a slash command,
`.claude/commands/review-sim.md`, since this is a judgment tool to run
before a submission push, not a CI-style pass/fail gate.

## 5. Replication package — ✅ BUILT 2026-10-18 (D-45)

Built exactly as designed, with one addition: `INCLUDE_DATA_DIR` ships the
whole `data/` directory, not just `warehouse.duckdb`, after a clean-room
test (extract to `/tmp`, fresh venv, run `REPRODUCE.md`'s fast path for
real) found the notebook also reads `data/tags_raw.csv` directly. Four more
bugs caught the same way: missing `analyses/` dir, a wrong `nbconvert`
output path in the generated `REPRODUCE.md`, missing `requirements.txt`
packages (scipy/statsmodels/scikit-learn/PyYAML/pypdf — fixed at the
source), and an unstated Python 3.10+ requirement (macOS's default
`python3` is 3.9 and silently breaks this codebase's PEP 604 syntax). Final
state: 58/58 claims verified from a genuinely clean extraction with zero
network access. Zenodo/Software Heritage deposit still needs a human
account action near submission time, as this document always said.
Full detail: DECISIONS.md D-45.

**What's already in good shape.** `data/warehouse.duckdb` is small (32MB)
and already gitignored (confirmed: `dora-oss-dbt/.gitignore` excludes both
`.env` and `data/`) — no secrets-leak risk, but also nothing packaged yet.

**Design.** `scripts/package_replication.py`: assembles exactly
`scripts/` + `models/` + `requirements.txt` + `mise.toml` (the pipeline
code) + a frozen `data/warehouse.duckdb` snapshot + `claims.yaml` +
`citations.yaml` + a generated `REPRODUCE.md` with exact, tested commands —
into a zip, excluding `.env`, `.venv/`, and anything git-ignored. Two
modes: `--anon` (strips author name, university, repo URL, any
self-identifying string — reuses item 6's detection list) for the
double-blind submission period, and a full version for post-acceptance.

**Archiving.** MSR's Open Science Policy explicitly requires Zenodo,
Software Heritage, or OSF — not GitHub alone — regardless of which venue
you end up targeting, this is worth doing anyway as it's the field's
actual best practice. Propose a Zenodo deposit with a DOI, created once
near submission time (not automatable — needs a human Zenodo account
action), referenced from the paper via the DOI, not a GitHub link.

**One-command reproduce, honestly scoped.** A *full* fresh-clone-to-PDF
reproduction needs a `GITHUB_TOKEN` and real wall-clock time (GitHub API
rate limits on 341 repos × multiple event types is not fast). Propose
`REPRODUCE.md` document two paths clearly: (1) **fast path** — use the
shipped `warehouse.duckdb` snapshot, run `dbt run` → `notebook-execute` →
`thesis-build` (minutes, no token needed, this is what an AE reviewer
should actually be told to do); (2) **full path** — `mise run pipeline`
from an empty warehouse (hours, needs a token, documented but not the
expected AE reviewer path).

**Where it lives.** `scripts/package_replication.py` + mise task
`package-replication`.

## 6. Double-blind hygiene — ✅ BUILT 2026-10-18 (D-45)

Built with one design change from the original plan: the authoritative
check is the compiled PDF's extracted text (via `pypdf`), not a raw-source
grep. A source-only scan couldn't tell `paper-draft/main.tex`'s active
`\ifattributed` branch from the inactive `\else` branch and flagged the
safe placeholder text as a leak. `main.tex` now compiles anonymized by
default (`\attributedfalse`). Verified both directions: a deliberately
re-attributed test build correctly fails the gate (4 FAIL, exit 1); the
real default build passes clean (exit 0). Full detail: DECISIONS.md D-45.

**What needs checking.** (a) Self-identifying text in `paper-draft/main.tex`
— author name, "Neapolis University Pafos," supervisor mentions,
first-person self-citation ("our prior work," "as shown in our pipeline").
(b) Repo URLs pointing to this specific (presumably non-anonymous) GitHub
repo. (c) **PDF metadata** — `pdflatex` commonly embeds the OS username or
`\author{}` content into the PDF's `/Author` or `/Creator` XMP fields even
when the visible, typeset author block is blanked for submission; this is a
well-known deanonymization leak reviewers do sometimes check. (d) file names
inside the replication package (e.g. a path containing `petrunin` or
`Aleksandr`).

**Design.** `scripts/check_anonymization.py`: greps
`paper-draft/main.tex` and the replication-package file tree against a
configurable denylist (name, university, GitHub username, email, any
known self-citation phrasing), and inspects the compiled PDF's metadata via
`pypdf` (already in `.venv`) for leaked identity in `/Author`/`/Creator`/`/Producer`.

**Where it lives.** `scripts/check_anonymization.py` + mise task
`check-anon`, folded into `paper-done`.

**How it fails loudly.** Non-zero exit, prints every match with
file:line (or, for PDF metadata, the offending field and its value).

## 7. AI-use disclosure — ✅ BUILT 2026-10-18 (D-45)

Added as a new "AI-Assistance Disclosure" section in `paper-draft/main.tex`,
shown unconditionally (not behind the double-blind toggle, since disclosing
AI assistance doesn't reveal identity). Updated the text below to describe
what's actually built and true now rather than hypothetically.

**Venue positions, factually, from Phase 0.** MSR 2027 has the only
concrete stated policy of the three: generative AI use "is permitted but
must be fully disclosed," with explicit desk-reject risk named for
"unverified AI-generated text" or "fabricated references." EASE points to
the general ACM Policy on Authorship without venue-specific wording. CauSE's
CFP states no AI policy at all.

**The honest framing, given this project's actual history.** This entire
pipeline, dissertation, and defense-prep process was built through
extensive Claude Code sessions (documented across 41 `DECISIONS.md`
entries). Given MSR's explicit named risk is *unverified* AI-generated
text and *fabricated* references — and given this project already had one
real fabricated-citation incident caught by a human, not a tool — the
actual risk here is under-disclosure, not over-disclosure. A vague or
minimal disclosure statement is the wrong instinct.

**Proposed draft statement** (for your and your supervisor's edit, not
final text):

> *AI-assistance disclosure.* Portions of this project's data pipeline,
> analysis code, and manuscript drafting were developed with the assistance
> of an AI coding assistant (Claude Code, Anthropic), used interactively
> under the authors' direction and review throughout. All statistical
> results reported in this paper were independently verified against their
> source data via an automated provenance-checking script
> (`claims.yaml`/`check_thesis.py`, described in the replication package)
> before inclusion; all cited references were verified to resolve to real,
> correctly-attributed sources via DOI/arXiv lookup
> (`citations.yaml`/`check_citations.py`, same package). No AI-generated
> text, citation, or statistic appears in this paper without this
> verification having been applied. The authors take full responsibility
> for all content.

This statement is itself a claim this harness should be able to back up —
which is exactly why items 1 and 2 need to actually exist and pass before
submission, not just be proposed.

**Where it lives.** Plain text, inserted into `paper-draft/main.tex`'s
front matter or acknowledgments per venue convention — no tooling needed
beyond items 1/2 existing to make the statement true.

---

## Prioritized backlog

Priced against the two realistic targets. MSR 2027 Technical Track (17
days) is excluded as infeasible — listed for completeness, not planned
against.

### Must-do before either realistic deadline (CauSE: 38 days / EASE: 108 days)

| Item | Effort | Why it's must-do |
|---|---|---|
| Citation gate (2) — bootstrap `citations.yaml`, run offline + online check | 1–2 days | Highest-priority given the project's own fabricated-citation history; must be clean before any submission |
| Number gate (1) | 0.5 day | Cheap, extends an already-working pattern, catches drift as the paper is cut from the dissertation |
| Scope/compression (3) — apply the cut-map, hit the page limit | 3–5 days | Can't submit over the page limit; this is the actual paper-writing work |
| Staggered-adoption check (4b) — event-study version | 2–3 days | This is the single most likely "reject" reason a methods reviewer would cite at either venue; cheap relative to its risk |
| Power/MDE statement (4c) | 0.5 day | Cheap, directly defuses the most predictable reviewer pushback |
| Double-blind hygiene (6) | 0.5–1 day | Both venues require double-anonymous review; a deanonymization leak is a clean desk-reject |
| AI-use disclosure (7) | 0.5 day, after 1/2 exist | Required or strongly expected at both venues |
| Replication package (5) — fast-path version | 1–2 days | MSR's Open Science Policy is a norm worth meeting regardless of final venue; reviewers at both venues will expect *something* reproducible |

### Nice-to-have, do if time remains

| Item | Effort | Why it can wait |
|---|---|---|
| Adversarial reviewer agent (4, full persona simulation) | 1–2 days to build + 1 day to run and address findings | Valuable, but items 4b/4c/6 already capture its highest-value specific probes directly; the full 3-persona simulation adds breadth, not the most load-bearing fixes |
| Adopter-detection manual audit (4a) | 2–4 days | Real, valuable work, but only decisive if a reviewer specifically presses on it; with EASE's 108-day runway this fits, with CauSE's 38 days it likely doesn't without cutting something else |
| Callaway–Sant'Anna estimator (4b, full version) | 3–5 days (new toolchain) | Only pursue if the event-study version (must-do) reveals cohort heterogeneity worth chasing further, or a reviewer specifically demands it |
| Online citation re-verification automation (2, `--online` mode as a recurring check vs. one-time) | 0.5 day | One-time manual-triggered run before submission is sufficient; doesn't need to be a standing check |

### Rough total

- **CauSE 2027 (38 days):** must-do list alone is ~10–15 days of work,
  leaving a real but thin margin for revision rounds and supervisor
  feedback. Tight; achievable only by keeping nice-to-haves off the table
  entirely.
- **EASE 2027 (108 days):** must-do list (~10–15 days) plus most of
  nice-to-have (~6–11 days) fits comfortably, with margin for a full
  review-simulation round and at least one supervisor revision cycle.

Waiting for your call on venue and go-ahead before any of this is built.
