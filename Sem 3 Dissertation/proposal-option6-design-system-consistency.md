# Thesis Proposal: A Computational Consistency Index for Token-Based Design Systems

**Programme:** MSc Information Systems Design and Innovation
**Proposed Title:** Measuring Design Token Adherence in Component Libraries: Defining and Validating a Computational Consistency Index
**Research Paradigm:** Pragmatist, Mixed Inductive-Deductive, Quantitative Archival

---

## 1. Background and Motivation

Design systems — collections of design tokens (spacing, colour, typography values) implemented as shared component libraries — have become the dominant approach to UI consistency at scale. Organisations from IBM (Carbon) to Google (Material) to Salesforce (Lightning) invest heavily in them precisely because inconsistent interfaces increase cognitive load for users and maintenance cost for engineers.

The problem is measurement. Design system teams assert consistency claims without a standardised way to quantify them. A component "uses the spacing scale" is verified by code review, not by automated metric. There is no equivalent of cyclomatic complexity for design coherence — no single, reproducible number a team can track over time or compare across systems.

This research proposes to define, operationalise, and validate a Design Token Adherence Index (DTAI): a computational metric that measures the degree to which a component library's implementation conforms to its own declared token schema. The gap in literature is precise — existing design system research focuses on adoption practices (surveys, case studies) or tooling ergonomics. No peer-reviewed work has formalised an artifact-based consistency metric derived directly from token files and component source code.

---

## 2. Research Questions

RQ1: Can a valid and reproducible computational index be constructed to measure design token adherence in component libraries?

RQ2: What is the measured DTAI score for a representative sample of major open-source design systems, and how do they rank?

RQ3: Does DTAI correlate with proxy indicators of design quality — such as issue density related to visual inconsistency or component adoption rate?

---

## 3. Research Philosophy and Design

Ontology: Critical realism. Token schemas and component source code are objective artifacts. The "consistency" they either achieve or fail to achieve is a real property of those artifacts, independent of any stakeholder's opinion.

Epistemology: Pragmatism, with a mixed inductive-deductive structure. The first phase is inductive — no prior theory defines DTAI, so the metric must be constructed from first principles and grounded in the artifact structure of real design systems. The second phase is deductive — once DTAI is defined, we test whether it correlates with external validity indicators. The pragmatist stance is justified because the research purpose is practical utility (a working, deployable metric) as much as theoretical contribution.

Research strategy: Archival quantitative study with an instrument-construction component. No human participants. All data is mined from public repositories.

---

## 4. Data Collection

Source: Open-source design system repositories on GitHub and npm.

Target systems (indicative list, subject to inclusion criteria):
- Material UI (Google)
- Carbon Design System (IBM)
- Ant Design (Alibaba)
- Chakra UI
- Radix UI
- Mantine
- Primer (GitHub)
- Lightning Design System (Salesforce)
- Atlaskit (Atlassian)
- Fluent UI (Microsoft)

Minimum 10 systems to allow meaningful cross-system comparison.

Inclusion criteria:
- Publicly available token schema (JSON, CSS custom properties, or Style Dictionary format)
- Component library with accessible source code (TypeScript, JavaScript, or CSS-in-JS)
- Minimum 20 components in the library
- Active maintenance (last release within 12 months)

Ethical considerations: All repositories are public under open-source licences. No personal data. No GDPR scope. Contributor identities are not collected or analysed.

---

## 5. Defining the Design Token Adherence Index (DTAI)

The DTAI for a component library is defined as:

DTAI = (Token-Conformant Value Instances) / (Total Measurable Value Instances)

A "measurable value instance" is any CSS property assignment (colour, spacing, border-radius, font-size, font-weight, line-height, shadow) found in component source files.

A "token-conformant" instance is one where the assigned value is either: (a) a direct reference to a declared token variable (e.g., `var(--color-primary-500)`), or (b) a value that resolves exactly to a token value after variable expansion.

A "non-conformant" instance is a hardcoded value (e.g., `#3B82F6`, `16px`, `0.5rem`) that does not appear in the token schema.

DTAI ranges from 0 (fully hardcoded) to 1.0 (fully token-driven). The index is computed per component and aggregated at library level via weighted mean (weighted by component file size).

Operationalisation requires:
- Token schema parser: reads JSON/CSS token files, builds a lookup dictionary of token names → resolved values
- Component source analyzer: static analysis of TSX/JSX/CSS files extracting all property-value pairs using AST traversal (TypeScript Compiler API or PostCSS)
- Value resolver: expands CSS custom property references to their resolved values for comparison

---

## 6. Analysis Method

Phase 1 — Instrument construction and validation:
- Construct the DTAI toolchain (token parser + component analyzer + resolver)
- Validate the instrument on two systems manually: independently audit 3 components per system by hand, compare hand-counted conformance rate against computed DTAI. Inter-rater reliability: Cohen's Kappa between manual and automated classification.
- If Kappa > 0.80, instrument is validated.

Phase 2 — Cross-system measurement:
- Run DTAI on all 10+ design systems. Report per-system and per-component scores.
- Compute descriptive statistics: mean, median, standard deviation, distribution shape.
- Rank systems by DTAI.

Phase 3 — Convergent validity testing (RQ3):
- For each system's GitHub repository: count issues tagged with labels related to visual inconsistency ("visual bug", "inconsistent", "wrong color", "spacing") per 1,000 open issues — call this the Visual Issue Rate (VIR).
- Test Spearman correlation between DTAI and VIR. A negative correlation (higher DTAI → lower VIR) supports convergent validity of the index.
- Secondary validity check: correlation between DTAI and npm weekly download count as a proxy for community trust.

---

## 7. Expected Contribution

Theoretical: The first peer-reviewed formalisation of a token adherence metric. Establishes DTAI as a construct with defined operationalisation, validated measurement procedure, and empirical baseline across major systems.

Practical: An open-source CLI tool — `dtai` — that any design system team runs in CI to track consistency over time. The tool outputs per-component scores and flags hardcoded values with their token schema equivalents.

Future extension: DTAI becomes the evaluation function for an agentic design reviewer — an agent that reads component source, computes DTAI, and proposes token substitutions. The thesis metric provides the objective signal the agent optimises toward.

---

## 8. Limitations

Token schema formats are not standardised across systems; the parser must handle JSON (Style Dictionary), CSS custom properties, and JS-object tokens. This creates implementation complexity but does not invalidate the metric — it is documented as a scope boundary. DTAI measures syntactic adherence, not semantic appropriateness: a component may use tokens but use the *wrong* tokens for its context. That semantic dimension is out of scope and identified as a direction for future work. The convergent validity test depends on consistent GitHub issue labelling practices, which vary across projects; this is a known threat to validity addressed through sensitivity analysis.

---

## 9. Preliminary Literature

- Saarinen, M. (2021). Design systems: a pragmatic approach to consistent UI development. ACM CHI Extended Abstracts. https://dl.acm.org/doi/10.1145/3411763.3451632
- Fessenden, T. (2021). Design systems 101. Nielsen Norman Group. [Note: validate with peer-reviewed equivalent before submission]
- Garrido, A. et al. (2011). Usability inspection of web-based applications. Journal of Web Engineering. [For consistency measurement precedent]
- Chidamber, S.R. & Kemerer, C.F. (1994). A metrics suite for object-oriented design. IEEE TSE, 20(6). https://doi.org/10.1109/32.295895 [Methodological precedent for defining software metrics]
- Mäntylä, M., Vanhanen, J., Lassenius, C. (2003). A taxonomy and an initial empirical study of bad smells in code. ICSM 2003. https://doi.org/10.1109/ICSM.2003.1235426 [Precedent for classifying non-conformant code patterns]
- Ferreira, K.A. et al. (2012). Identifying opportunities for applying design patterns. Journal of Systems and Software. https://doi.org/10.1016/j.jss.2012.07.042

*Note: A targeted literature search on Google Scholar for "design token consistency measurement" and "component library metrics" must be conducted during the proposal refinement phase to surface any 2022–2025 publications that more directly address the gap.*

---

## 10. Timeline

Month 1: Literature review — design systems, software metrics, measurement theory
Month 2: DTAI formal definition, token parser implementation
Month 3: Component analyzer and resolver implementation; manual validation (Cohen's Kappa)
Month 4: Full cross-system data collection and DTAI computation
Month 5: Convergent validity analysis (VIR correlation, npm correlation)
Month 6: Results interpretation, threats to validity, open-source tool packaging
Months 7–8: Thesis writing, revision, submission
