# Thesis summary & defense Q&A

Prepared 2026-09-12, the night before the 2026-09-13 defense, as a fast-read
state-of-the-thesis summary: what the dissertation actually says, in plain
English, and the hard-question rehearsal built from this project's own
documented history (`DECISIONS.md` D-30 through D-39). Kept here as a
standing reference — useful again for a viva, a supervisor meeting, or
re-orienting a future session fast without re-deriving context from scratch.

Every number below traces back to `dora-oss-dbt/claims.yaml`. If a number
here ever looks off against the current dissertation, trust the dissertation
(and `claims.yaml`) and update this file — this is a summary, not a source
of truth.

---

## Part 1 — The dissertation in plain English

**The setup.** Imagine every open-source project on GitHub as a patient, and
you want a "vitals check" — like blood pressure and heart rate, but for how
well the project ships software. That vitals check already exists for
companies (DORA — four numbers), but nobody had properly built it for
open-source projects using only public GitHub activity. That's job #1:
build the instrument.

**The four vitals (DORA metrics):**
- **Deployment Frequency** — how often the project actually ships something.
- **Lead Time** — how long a change takes from "someone proposes it" to "it's shipped."
- **Change Failure Rate** — how often a shipped change breaks something and needs a fix.
- **Time to Restore** — how fast the project recovers when something breaks.

**Building the instrument.** You can't buy this data — you have to build
it: pull raw GitHub activity for 341 real projects → dump it in a database
→ clean and shape it → compute the four vitals → combine them into one
overall "health score" per project. That's the pipeline. It took most of
this project's effort, and most of the bugs that got found and fixed along
the way.

**The actual question.** Everyone's using AI coding tools now (Copilot,
Claude Code, etc.) and vendors claim big productivity gains. Does that
actually show up in a project's vitals? To test this, you first have to
figure out *which* of the 341 projects show signs of using AI tools at all
(by scanning commit messages, PR text, etc. for tells) — then compare.

**The twist — and this is the whole thesis in one idea.** There are two
ways to compare:

1. **The lazy way:** split projects into "uses AI" vs "doesn't," and compare
   their vitals directly. This is like noticing that kids who wear glasses
   tend to get better grades and concluding glasses make you smarter — you're
   not accounting for *why* those two groups already differ.
2. **The honest way:** watch the *same* project's vitals before it started
   using AI tools, then after — the project is compared only to its own
   past self, so "these are just different kinds of projects" stops being
   a possible excuse.

**What happened when both were tried.** The lazy way found a mixed signal —
AI-using projects looked like they shipped more often, but also broke
things more often. The honest way — the one that actually rules out
"different kind of project" as an explanation — found *nothing*. No
measurable effect, in either direction, on any of the four vitals.

**The actual finding.** That gap — lazy comparison sees something, honest
comparison sees nothing — *is* the finding. Not "AI tools don't work." The
finding is: the popular, easy way of checking whether a tool "worked"
(comparing adopters to non-adopters) is unreliable, and this is a live
demonstration of that with real data.

**Three bonus discoveries, free of charge:**
- What actually predicts a good project isn't fast code review — it's
  whether the project regularly *publishes releases at all*. Discipline
  beats speed.
- There's no clean line between "elite" and "bad" projects — it's a smooth
  spectrum, not two separate species.
- Most AI adoption happened later than expected, which is why a longer time
  window than originally planned was needed to even test this properly.

---

## Part 2 — Hard-question rehearsal

**On the central finding**

**Q: What did you actually find, in one breath?**
A: "A surface-level comparison finds AI-using repos ship more often but fail
more often. Once you match them to similar non-AI repos, the shipping
difference disappears entirely and only a weak, borderline signal on
failure rate survives. And the strongest test — comparing each repo to its
own history — finds nothing at all, on any metric. That dissociation
between the weak/matched result and the causal result is the finding
itself."

**Q: Isn't a null result just a weak result — maybe you're underpowered?**
A: "Disclosed directly: this design can only reliably detect a moderately
large effect, not a small one. But it's not just an underpowered shrug —
placebo tests (pretending adoption happened on a random earlier date) show
the real result isn't any more extreme than a fake one, and sensitivity
analysis shows the borderline failure-rate signal would flip with only a
small amount of unmeasured bias. So it's a *calibrated* null, not a
hand-wave."

**On the CFR slope-change finding**

**Q: You say the causal design finds no effect, but isn't Change Failure
Rate's slope significant? Which is it?**
A: "Both, and they're not contradictory. The *level* change — an immediate
jump right after adoption — is null on all four DORA dimensions, no
exceptions. The *slope* change — whether the post-adoption trend itself
shifts over time — is null on three dimensions (Deploy Frequency, Lead
Time, MTTR) but significant for Change Failure Rate: $p$=0.0001 under
repository-clustered SEs, which survives an 8-test Bonferroni correction
(0.05/8=0.00625) across all four outcomes' level and slope estimates
combined. So the headline 'no detectable level effect' stands; the slope
result is a separate, narrower, honestly-disclosed exception, not a
walk-back."

**Q: Doesn't that single significant slope undercut your whole null
result?**
A: "No, for two reasons. First, it's one test out of eight, explicitly
corrected for — finding exactly one nominal exception out of eight tests is
close to what you'd expect even under a true null, and it's the only one
that survives correction (DF and MTTR are nominal under naive HC3 SEs only,
not under the clustered SEs this project treats as primary). Second, even
taking it at face value, a significant slope is not causal evidence that AI
adoption caused the trend — the single-group ITS design has no comparison
group for the slope term any more than it does for the level term, so this
doesn't license a causal claim either way. It's reported as a signal for
future investigation, not a reversed finding."

**Q: Why trust this number — wasn't the slope coefficient never checked
before?**
A: "Correct, and that's disclosed, not hidden. The slope coefficient's
standard error had never been registered anywhere in the pipeline before
this was found — only the level coefficient was. Once found, it was
re-derived with the exact same regression already used elsewhere in the
analysis, registered with full provenance, and the blanket 'no significant
level or slope change' claim that had been asserting a false null was
corrected everywhere it appeared, in both documents, in both languages. The
direction of the fix — disclosing a result that complicates the clean
'nothing happened' story — is the same self-correcting pattern as every
other fix in this project's history."

**Q: Why single out Change Failure Rate specifically — is there a reason
to doubt it more than the others?**
A: "Yes, and that's exactly why it's not over-claimed as evidence of a real
effect. CFR is a labelling-derived proxy — it comes from GitHub issue/PR
labels, not an observed deployment failure — and it's zero for most
repository-months, a known construct limitation already disclosed
elsewhere in Threats to Validity. A labelling-derived proxy showing a
trend change is a weaker form of evidence than a directly observed metric
would be, which is precisely why this is framed as 'a signal worth further
investigation,' not 'proof AI adoption increases failures.'"

**On process / self-correction**

**Q: You found and fixed a long string of pipeline defects across many
sessions — doesn't that undermine confidence in the result?**
A: "It's the opposite of hidden — every fix is logged, dated, and
independently re-verified, and each one recomputed the whole analysis
end-to-end rather than patching around it. And notice the direction the
fixes moved the finding: *more* conservative each time, not more
favorable — an early version had the shipping-frequency gap surviving
matching; the corrected version shows it's fully explained by matching. If
I were massaging this toward a result I wanted, it would have moved the
other way."

**Q: Why does the sample rely on manual judgment calls for over a third of
the ecosystem labels?**
A: "GitHub's automatic language detection is unreliable for polyglot repos,
so roughly 38% needed manual correction after inspection. That's disclosed
as an external-validity limitation, not swept under the rug — the honest
answer is: some human judgment went into sample construction, and that's
worth being skeptical of."

**On scope**

**Q: The document is now over its target word count — why?**
A: "Because fixing real defects properly means writing an honest account of
what changed and why, and that accumulated over many verification rounds.
It's a known, logged open item — the fix is a scoping decision (what to
trim), not something to rush the night before a defense."

**Q: What would you cut if you had to?**
A: "Honestly, not much from Results without losing real coverage — most of
its length is the robustness-check battery itself (sensitivity analyses,
matching diagnostics, the Tier-1 timing checks), which is the thing that
makes the null result credible rather than a shrug. If I had to cut, I'd
move some of that forensic detail into an appendix rather than deleting it
— the same compression already applied to the Methodological Limitations
section — and accept that the target itself may need renegotiating given
how much the robustness work has grown since it was first set."

**On the "so what"**

**Q: Should teams stop using AI coding tools based on this?**
A: "No — this doesn't say AI tools don't help. It says the common way
people try to prove they help (compare adopters to non-adopters) is
unreliable. If you want to know whether AI tooling helped *your* team, you
need your own before/after data, not a comparison to other teams."

**Q: What's the follow-up study?**
A: "A longer observation window — most adopters have only ~15 months of
post-adoption data, which may just be too short. And a dedicated test of
whether that one borderline failure-rate signal survives further scrutiny,
since the other half of the original puzzle is already resolved."

**On specific results (only if they dig in)**

**Q: Why does release discipline beat PR speed as a predictor?**
A: "Having any regular release activity raises the odds of landing in a
higher performance tier about 6-fold — more than any speed-based feature
tested. Publishing something is a more direct signal than how fast an
individual review moved."

**Q: Doesn't finding two performance clusters (GMM) contradict your
'spectrum, not tiers' claim?**
A: "The algorithm can technically draw a line, but the two groups' average
scores are close (0.47 vs 0.42) and their profiles cross on three of the
four metrics. It's a weak, forced cut through a continuum, not a real
cliff — that's exactly why it's called 'partially supported,' not
confirmed."

---

*Don't memorize Part 2 verbatim — know the first answer (the one-breath
summary) cold, and treat the rest as "if they push on X, here's the shape
of the honest answer."*
