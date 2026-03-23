# Thesis Outline: RevStack
**Working Title:** RevStack: A Hybrid Reversible Computing Toolchain for Entropy-Bounded Software Engineering — Approaching the Landauer Limit via Rust, Kotlin, and WebAssembly

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Date:** March 22, 2026 | **Status:** Outline v0.1

---

## Core Positioning

**Problem:** Every computation performed by modern software irreversibly erases information. When a classical processor executes `x = a + b`, it overwrites the register holding `x`'s prior value: an event with no physical inverse. Landauer's Principle (1961) states that the minimum theoretical energy cost of erasing one bit of information is $E_{\min} = kT \ln 2 \approx 2.87 \times 10^{-21}$ J at room temperature (300 K). At the scale of a modern data centre — executing $10^{25}$ logical operations per year — this imposes a thermodynamic floor that current CMOS architectures already approach, and that AI workloads are accelerating towards. Dennard scaling is exhausted; Moore's law is near its end for classical transistors. The last remaining physical lever is logical reversibility: eliminating unnecessary information erasure at the software level before new hardware exists to exploit it.

**Gap:** Reversible computing has been a proven mathematical artefact since Bennett (1973) and Fredkin–Toffoli (1982). Yet no practical software toolchain exists that (a) compiles mainstream, developer-friendly code to reversible representations, (b) bridges the system-level (near-hardware, zero-overhead, deterministic memory) and application-level (managed, concurrent, expressive) programming layers, (c) produces actionable, per-function entropy metrics for ordinary software projects, and (d) targets WebAssembly as a portable binary format deployable from embedded edge devices to cloud servers. Existing languages (Janus, NiNC) are academic toys: they lack modern type systems, package ecosystems, and IDE tooling. Reversible circuit compilers (Qiskit transpiler, RevKit) target quantum gate arrays, not classical CPU/WASM runtimes. No tool generates a "Landauer report" analogous to a code coverage or flame-graph report that a practising engineer can act on today.

**Contribution:** RevStack — an end-to-end toolchain that (1) provides a Rust library (`rev_core`) of reversible data primitives with compile-time guarantees via the ownership system; (2) provides a Kotlin DSL (`rev_dsl`) that annotates and rewrites high-level functions as reversible coroutine graphs compiled to WASM via Kotlin/Wasm; (3) instruments both layers through a custom WASM runtime that counts logical erasures per function and translates them to theoretical Landauer energy units per the formula $E = n_{\text{erasures}} \times kT \ln 2$; and (4) validates the toolchain on a MacBook Pro M4 Pro using `powermetrics` to correlate predicted erasure reduction with measured package-power Delta — the first empirical closed-loop verification of Landauer predictions in a production-class compiler pipeline on Apple Silicon.

---

## Research Questions

**Core Question:** Can a hybrid compiler toolchain — combining Rust's zero-cost ownership model at the system level and Kotlin's coroutine-based continuations at the application level, unified via WebAssembly — reduce the theoretical Landauer erasure cost of real software workloads by a measurable and statistically significant margin compared to conventional implementations, and can this reduction be independently confirmed by physical power-consumption measurements on an Apple M4 Pro processor?

**RQ1 (Problem Characterisation):** What proportion of logical bit-erasure events in representative computational workloads (string hashing, AES-128 encryption, graph traversal, floating-point matrix multiplication) is attributable to unnecessary intermediate variable overwrites that could be eliminated through reversible reformulation, and how does this proportion vary by algorithm class and programming language idiom?

**RQ2 (Design — Rust Layer):** How can Rust's ownership and lifetime system be exploited to implement a library of reversible computational primitives (`Rev<T>`) in which every mutation is tracked by the borrow checker, every intermediate state is preserved on a typed history stack, and the compiler-enforced absence of aliased mutable references provides a static guarantee that the uncomputation inverse is always constructible?

**RQ3 (Design — Kotlin/WASM Layer):** How can Kotlin Coroutines' continuation-passing semantics be leveraged to implement a `reversible {}` DSL block in which the runtime suspends after each state-mutating expression, snapshots the delta into a structured transaction log, and exposes an `undo()` operator that replays the inverse sequence — all without requiring the programmer to annotate individual variables or reason explicitly about gate-level reversibility?

**RQ4 (Unification — WASM Runtime):** How can a custom WASM interpreter be instrumented to identify and count bit-erasure events — defined as WASM `i32.store`, `i64.store`, `memory.fill`, and memory-copy operations that overwrite reachable values without prior `Rev<T>` stack registration — and translate these counts into per-function Landauer energy estimates reported in a structured JSON profile?

**RQ5 (Boundary):** At what workload characteristics — function call depth, history-stack growth rate, branching factor — does the memory overhead of maintaining the `Rev<T>` history stack exceed the theoretical energy savings from erasure elimination, and what checkpointing and garbage-boundary strategies restore a favourable trade-off?

---

## Philosophical and Methodological Position

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | The thermodynamic cost of information erasure is a physical law independent of the observer; the toolchain either reduces it or it does not |
| **Epistemology** | Pragmatism | Truth is evaluated through measurement: predicted erasure reduction is validated by `powermetrics` package-power delta under controlled conditions |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | The primary output is the RevStack artefact (toolchain + instrumented WASM runtime); DSR formalises its design–build–evaluate cycle |
| **Strategy** | Controlled Experiment + Artefact Prototype | Algorithm benchmarks in four workload categories compared across three conditions: baseline Rust/Kotlin, reversible Rust/Kotlin, and Janus (prior art) |
| **Data** | Quantitative: erasure counts, memory overhead %, CPU time overhead %, measured power (W) | All metrics are instrumentally derived; no human participants; no ethics review required |

**DSR Cycle:**
1. Problem Identification → framed via Landauer (1961), Bennett (1973), and energy consumption reports for global data centres (IEA, 2024)
2. Define Objectives → RQ1–5; targets: ≥30% erasure reduction in hash/encryption workloads; memory overhead <50%; power delta correlation r ≥ 0.7
3. Design & Develop → RevStack four-layer toolchain (Chapter 4)
4. Demonstrate → Four algorithm workloads run through all three conditions on M4 Pro; WASM Landauer profiler output visualised (Chapter 5)
5. Evaluate → Erasure-reduction significance (paired Wilcoxon); memory/speed overhead regression; `powermetrics` correlation (Chapter 6)
6. Communicate → Thesis + open-source ArXiv-tagged repository with `rev_core` crate (crates.io) and `rev_dsl` Kotlin artefact (Maven Central)

---

## Chapter Structure

---

### Chapter 1 — Introduction

**1.1 The Thermodynamic Ceiling: Why Software Efficiency Has a Physical Floor**
- Global data centre electricity consumption: ~460 TWh in 2022 growing to an estimated 1 000 TWh by 2030 (IEA, 2026); AI inference workloads responsible for the majority of acceleration
- The von Neumann bottleneck (processor ↔ memory bus) is well-known; the Landauer bottleneck (erasure → heat) is its deeper, rarely-discussed sibling
- Moore's Law status in 2026: transistor gates at 2 nm (TSMC N2); thermal design power now the primary constraint on clock frequency and core count
- Dennard scaling ended circa 2005; power density has been flat or rising since; the industry's response (specialised accelerators, neuromorphic chips, adiabatic research prototypes such as Vaire Computing's first silicon) is hardware-led — software has not kept pace
- Thesis claim: a significant fraction of the thermodynamic cost of software is not physically necessary; it arises from programming idioms that forget computable intermediate states unnecessarily

**1.2 The Landauer Principle and Its Software Implications**
- Landauer (1961): logical irreversibility implies physical irreversibility implies heat; the minimum cost of a single-bit erasure at 300 K is $kT \ln 2 \approx 2.87 \times 10^{-21}$ J
- Bennett (1973): constructive proof that any computation can be made reversible by preserving all intermediate values and "uncomputing" them after the result is copied — without violating any physical law
- Fredkin and Toffoli (1982): complete sets of reversible Boolean gates (Fredkin CSWAP, Toffoli CCNOT) equivalent in computational power to the full classical gate set
- The present-day gap: Bennett's proof is constructive but naive (exponential memory overhead); no practical compiler exploits it for classical software at scale

**1.3 Why Now? The 2026 Convergence**
- Adiabatic hardware is approaching commercial readiness (Vaire Computing seed round 2024; MIT quantum adiabatic prototypes, 2025)
- Kotlin/Wasm reached production stability in 2024; the Rust ecosystem on WASM32-WASI is mature
- Apple Silicon (M-series) has the highest memory bandwidth per watt of any laptop-class processor (M4 Pro: 273 GB/s, 14 nm process, configurable 48 GB unified memory) — making it the ideal single-machine experimental platform for erasure-reduction simulation at realistic data scales
- Quantum computing backends (IBM Heron, Google Willow) are oblivious reverse-compatible: a reversible classical program can be mapped to a quantum circuit with no structural changes, extending the toolchain's value life well beyond classical adiabatic hardware

**1.4 The Structural Gap**
- Janus (Yokoyama & Glück, 2007): first reversible imperative language; no type system, no concurrency primitives, no ecosystem; strictly academic
- NiNC (University of Copenhagen, 2014): reversible C-like syntax; no modern FFI or package management; no WASM target
- Reversible circuit compilers (RevKit, Qiskit transpiler): gate-array focus; no concept of heap, stack, or managed memory; not applicable to classical software engineering
- Gap: no toolchain that (a) compiles developer-ergonomic code to reversible representations and (b) measures the resulting Landauer savings and (c) correlates predictions with physical power measurements on real hardware
- No prior work uses Rust's ownership model as a compile-time enforcement mechanism for reversibility invariants
- No prior work uses Kotlin Coroutines' continuation semantics as a reversible transaction log

**1.5 Research Questions** (as above)

**1.6 Contribution**
- `rev_core` (Rust crate): a library of reversible data types with static borrow-checker guarantees; the first Rust-native reversible primitive library targeting WASM32-WASI
- `rev_dsl` (Kotlin artefact): a coroutine-based DSL providing `reversible {}` blocks with structured `undo()` semantics; compiles to WASM via Kotlin/Wasm
- RevStack WASM runtime (instrumented Wasmtime fork): counts logical erasures per WASM function invocation and reports Landauer energy predictions in a structured JSON profile
- Empirical validation: the first published correlation of predicted Landauer erasure reduction with measured `powermetrics` package-power delta on Apple M4 Pro silicon
- Benchmark suite: four open-source workloads (SHA-256 hashing, AES-128 encryption, BFS graph traversal, 512×512 floating-point matrix multiplication) in three conditions, reproducibly encapsulated in a Docker/Nix environment
- Theoretical framework: taxonomy of "reversibility grades" (0 = fully irreversible; 5 = Bennett-complete reversible) applicable to arbitrary functions, providing a vocabulary for future compiler research

**1.7 Thesis Structure**

---

### Chapter 2 — Literature Review

**2.1 Thermodynamics of Computation**

*2.1.1 Landauer's Principle: origins and modern status*
- Landauer (1961): "Irreversibility and Heat Generation in the Computing Process" — IBM Journal of Research and Development; the original derivation linking logical bit erasure to physical entropy increase
- Bennett (1973): "Logical Reversibility of Computation" — IBM Journal; constructive proof that Landauer erasure is avoidable in principle; introduction of uncomputation
- Leff & Rex (2002): Maxwell's Demon anthology — philosophical context; reconciliation of Landauer with the second law
- Experimental confirmation: Bérut et al. (2012) — Nature; direct measurement of $kT \ln 2$ dissipation per bit erasure in a colloidal particle bistable system; first empirical validation of Landauer's Principle
- Proesmans et al. (2020) — Nature Communications; confirmation at sub-nanosecond switching timescales relevant to CMOS

*2.1.2 Fredkin–Toffoli Reversible Gate Set*
- Fredkin & Toffoli (1982): "Conservative Logic" — International Journal of Theoretical Physics; CSWAP (Fredkin gate) and CCNOT (Toffoli gate) as universal reversible primitives
- Maslov & Miller (2011): reversible circuit synthesis and optimisation — survey of known synthesis algorithms
- Amy et al. (2013): meet-in-the-middle synthesis of Toffoli networks — relevant for minimising circuit width (ancilla qubit count) which maps to `Rev<T>` history-stack depth

*2.1.3 Landauer limit in modern hardware*
- Kish (2002): end of Moore's Law — thermal noise considerations; estimate that CMOS will hit kT energy per operation around 2020s
- Hylton (2020): "Thermodynamic Computing" — Frontiers in Physics; review of energy-efficient computing paradigms including adiabatic and reversible CMOS
- IEA (2024): Electricity 2024 report — data centre and AI electricity consumption growth projections

**2.2 Reversible Programming Languages and Compilers**

*2.2.1 Janus (Yokoyama & Glück, 2007–2016)*
- Yokoyama & Glück (2007): "A reversible programming language and its invertible self-interpreter" — PEPM workshop; foundational formalism
- Yokoyama et al. (2012): "Towards a reversible functional language" — RC 2012; type-theoretic extensions
- Langdon et al. (2021): Janus interpreter performance benchmarks — ACM SIGPLAN; demonstrates 10–50× overhead vs. C for equivalent algorithms
- Limitations: no module system, no FFI, no memory model beyond integer arrays, no concurrency, no WASM target

*2.2.2 NiNC and Reversible C*
- Schultz et al. (2014): "NiNC: Towards a C-like Reversible Language" — RC 2014; first attempt at a C-syntax reversible language
- Frank et al. (1999): "Reversible Computing and Truly Reversible Hardware" — IPDPS; early hardware-software co-design

*2.2.3 Reversible circuit compilers (quantum-adjacency)*
- Soeken et al. (2012): "Revkit: An open source toolkit for circuit design" — RC 2012
- Hattori & Yamashita (2010): "Quantum circuit for Grover's search algorithm with ancilla bits" — showing how ancilla management maps to the uncomputation problem
- Qiskit documentation (IBM, 2025): transpiler passes for reversible circuit optimisation — relevant as a comparison backend for RevStack's WASM Landauer counter

*2.2.4 Automatic Differentiation and Uncomputation overlap*
- Griewank & Walther (2008): "Evaluating Derivatives: Principles and Techniques of Algorithmic Differentiation" — SIAM; the checkpointing literature in AD is isomorphic to the `Rev<T>` stack-depth management problem
- Gruslys et al. (2016): "Memory-Efficient Backpropagation Through Time" — NeurIPS; gradient-checkpoint pattern as an example of partial uncomputation in production ML code
- Jain et al. (2021): "ReversibleNNs: Reversible residual networks" — demonstrates that reversible architectures halve GPU-memory in deep learning training — directly analogous to RevStack's thesis claim for general software

**2.3 Rust, Ownership, and Memory Safety**

*2.3.1 Ownership as an enforcement mechanism*
- Matsakis & Klock (2014): "The Rust Programming Language" — SPLASH; ownership and borrowing as a region-based type system
- Jung et al. (2017): "RustBelt: Securing the foundations of the Rust programming language" — POPL; formal proof of Rust's safety guarantees
- Key insight: Rust's rule that a mutable reference is exclusive — no aliasing — directly implies that the prior value of a `Rev<T>` variable is accessible by exactly one owner at any time, making history-stack integrity a compiler-enforced invariant rather than a runtime check

*2.3.2 Procedural macros and zero-cost abstractions*
- Blandy & Orendorff (2021): *Programming Rust*, 2nd ed. — O'Reilly; procedural macro (`proc_macro`) system as a code-generation substrate for `#[reversible]` attribute
- Rust WASM Working Group (2025): `wasm32-wasip2` target stability; WASI Preview 2 interface types — enabling `rev_core` WASM deployment without JavaScript glue code

**2.4 Kotlin: Coroutines, Continuations, and Multiplatform**

*2.4.1 Kotlin Coroutines as structured concurrency*
- Elizarov et al. (2021): "Kotlin Coroutines: Design and Implementation" — Onward! 2021; formalism of suspension points, continuations, and structured concurrency
- Key insight: a coroutine `Continuation<T>` captures the full call-stack state at each suspension point — exactly the information required for a "reversible checkpoint" in the `rev_dsl` DSL

*2.4.2 Kotlin Symbol Processing (KSP)*
- Google KSP documentation (2025): annotation processor targeting Kotlin IR; used to detect `@Green` or `@Reversible` annotation sites and rewrite their intermediate representation before WASM emission

*2.4.3 Kotlin/Wasm*
- JetBrains (2024): Kotlin/Wasm production stability announcement; WASM component model support; interop with Rust WASM modules via WASI component interface types (WIT)

**2.5 WebAssembly as a Portable Reversibility Layer**

*2.5.1 WASM semantics and execution model*
- Haas et al. (2017): "Bringing the Web up to Speed with WebAssembly" — PLDI; WASM formal semantics, deterministic execution, typing
- WASI Preview 2 (2025): component model enabling composable WASM binaries — the mechanism by which `rev_core` (Rust) and `rev_dsl` (Kotlin) are linked into a single instrumented binary

*2.5.2 Wasmtime and instrumentation*
- Bytecode Alliance (2025): Wasmtime documentation; `wasmtime::Store` middleware API for instruction-level interception — the hook used by RevStack's Landauer counter

*2.5.3 WASM for edge and embedded*
- Wen et al. (2020): "Wasmachine: Bring IoT applications onto WASM" — survey of WASM on microcontrollers; directly relevant to RevStack's edge-computing use case
- WAMR (WebAssembly Micro Runtime, Intel 2025): WASM on bare-metal MCUs; potential deployment target for `rev_core` on adiabatic edge hardware

**2.6 Adiabatic Hardware Landscape (2026)**

*2.6.1 Existing adiabatic prototypes*
- Athas et al. (1994): "Low-power digital systems based on adiabatic-switching principles" — IEEE TVLSI; early adiabatic CMOS circuits demonstrating energy recycling
- Vaire Computing (2024): seed funding announcement; claim of first commercially-targeted adiabatic processor; architecture not yet published — RevStack positions itself as the software layer awaiting this hardware
- MIT Research Laboratory of Electronics (2025): adiabatic Josephson junction circuits for superconducting computing — alternative physical substrate

*2.6.2 Energy-recovery logic families*
- 2N-2N2P logic, ECRL (efficient charge recovery logic), PFAL (positive feedback adiabatic logic): survey in Alioto & Palumbo (2011) — IEEE TCSII; key performance data used in RevStack's theoretical energy-recovery potential calculations

**2.7 Theoretical Gap Summary**

| Research stream | What it provides | What RevStack adds |
|---|---|---|
| Landauer / Bennett (theory) | Proof that reversible computing is possible | Practical toolchain that implements it |
| Janus / NiNC (languages) | Proof-of-concept reversible syntax | Modern type system, ecosystem, WASM target |
| Reversible circuit compilers | Reversibility for quantum gate arrays | Reversibility for classical heap/stack programs |
| Automatic differentiation | Checkpointing for gradient computation only | General-purpose uncomputation for arbitrary code |
| Rust ownership system | Memory safety guarantees | History-stack integrity as a compile-time reversibility guarantee |
| Kotlin Coroutines | Suspension/continuation for async I/O | Suspension/continuation as reversible transaction log |
| WebAssembly | Portable deterministic binary format | Portable instrumented reversible binary format |
| Adiabatic hardware | Physical energy-recycling circuits | Software layer that generates adiabatic-ready code today |

**RevStack occupies the intersection of reversible computing theory, systems programming language design, functional DSL engineering, portable binary runtimes, and thermodynamic computation measurement — a combination with no direct prior art as an integrated, empirically validated toolchain.**

---

### Chapter 3 — Methodology

**3.1 Research Philosophy**
- Pragmatist epistemology: the claim "RevStack reduces Landauer erasure cost" is meaningful only if it is measurable; the thesis lives or dies by the correlation between WASM erasure counter output and `powermetrics` package-power delta
- Critical realist ontology: bit-erasure is a physical event with causal consequences independent of whether the compiler tracks it; RevStack does not redefine the phenomenon, it creates a measurement and mitigation instrument for it
- Alignment with DSR: the primary outputs are the RevStack artefacts; the evaluation criteria are functional, quantitative, and specified in advance

**3.2 Design Science Research Framework**
- Hevner et al. (2004) seven DSR guidelines applied throughout
- Peffers et al. (2007) DSRM process model mapped to thesis chapters
- Instantiation evaluation strategy: the artefact is evaluated through controlled algorithm benchmarks (not user studies or naturalistic deployment)

**3.3 Research Scope and Boundaries**

*In scope:*
- Four algorithm workload categories: (A) SHA-256, (B) AES-128, (C) BFS on a 10 000-node random graph, (D) 512×512 float32 matrix multiplication
- Three implementation conditions per workload: (1) Conventional Rust/Kotlin baseline, (2) RevStack reversible implementation, (3) Janus prior-art comparison where applicable
- Measurement platform: MacBook Pro M4 Pro (12-core CPU, 20-core GPU, 48 GB unified memory, macOS Sequoia 15)
- Energy measurement: `powermetrics --samplers cpu_power -i 100 -n 30` per benchmark invocation
- Erasure counting: RevStack WASM runtime Landauer counter, per-function granularity

*Out of scope:*
- Physical adiabatic hardware fabrication
- Quantum circuit execution
- Compiler optimisation for non-reversible code paths
- Real-world application deployment
- Concurrency and parallelism within the reversible DSL

**3.4 Evaluation Design**

*Experiment 1 — Erasure Baseline Characterisation (RQ1):*
- Run each workload in condition (1) through the RevStack WASM Landauer counter
- Record: total logical erasures, erasures per function per call, erasure density (erasures per allocated byte)
- Output: taxonomy of erasure event types across four algorithm classes; identifies which function families are highest-priority targets for reversible reformulation
- This experiment motivates and scopes the subsequent design work

*Experiment 2 — Erasure Reduction Efficacy (RQ2, RQ3, RQ4):*
- Run each workload in all three conditions; record WASM Landauer counter outputs
- Independent variable: implementation condition (baseline / RevStack / Janus)
- Dependent variable: total logical erasures per algorithm, memory overhead (peak history-stack bytes / peak baseline heap bytes), wall-clock time overhead (RevStack / baseline)
- Statistical test: paired Wilcoxon signed-rank test (non-parametric; distributions of erasure counts are expected to be right-skewed) across 30 repeated runs per condition
- Hypothesis: RevStack erasure count significantly lower than baseline (p < 0.05); Janus comparable to RevStack for simple integer workloads but infeasible for complex types

*Experiment 3 — Physical Power Correlation (RQ1, RQ4):*
- For workload (A) SHA-256 and (B) AES-128 (the two highest-erasure-density tasks), record `powermetrics` CPU package power continuously during 60-second sustained benchmark runs in conditions (1) and (2)
- Correlate WASM erasure count reduction (%) with `powermetrics` package-power delta (mW) across 10 different input data sizes (1 KB to 100 MB)
- Statistical test: Pearson r between erasure-reduction-% and power-delta-mW; target r ≥ 0.7
- Confounds: thermal throttling, background OS processes (mitigated by `nice -20` scheduling, isolated core affinity via `taskpolicy`)
- Expected result: partial positive correlation — other factors (memory traffic, branch prediction) prevent a perfect r = 1.0, but a statistically significant r demonstrates that the Landauer model predicts a real physical outcome

*Experiment 4 — Overhead Boundary (RQ5):*
- Sweep history-stack depth (number of preserved prior values per `Rev<T>` variable: 1, 5, 25, 125, 625) against workload (D) matrix multiplication at three matrix sizes (128×128, 512×512, 2048×2048)
- Measure: erasure reduction %, memory overhead %, wall-clock overhead %
- Identify the crossover depth where memory overhead exceeds theoretical energy savings calculated at the M4 Pro's thermal design power
- Propose checkpointing interval formula

**3.5 Artefact Evaluation Criteria**

| Criterion | Measure | Target |
|---|---|---|
| Erasure reduction | % reduction vs. baseline condition | ≥ 30% for SHA-256 and AES-128 |
| Memory overhead | Peak history-stack size / peak baseline heap | < 2× (i.e., ≤ 100% overhead) |
| Speed overhead | Wall-clock time RevStack / baseline | < 3× |
| Physical power correlation | Pearson r (erasure reduction % vs. power delta mW) | r ≥ 0.70, p < 0.05 |
| Janus parity | RevStack erasures ≤ Janus erasures for integer workloads | Equality or improvement |
| API usability | `rev_dsl` lines of code vs. baseline Kotlin LoC | < 20% annotation overhead |

**3.6 Ethics and Data Access**
- No personal or sensitive data processed; no human participants
- All benchmark workloads use synthetic or public-domain input data (SHA-256 of random bytes; AES-128 of random plaintext; BFS on Barabási–Albert random graph; random float matrices)
- RevStack source released under Apache 2.0 licence
- `rev_core` submitted to crates.io; `rev_dsl` submitted to Maven Central for independent reproducibility
- Benchmarking scripts, raw `powermetrics` output, and WASM Landauer counter logs archived on Zenodo with DOI at submission

---

### Chapter 4 — System Design: RevStack

**4.1 Architecture Overview**

```
[Source Code Layer]
  Kotlin (rev_dsl)                          Rust (rev_core)
  │   reversible { var x = ...; undo(x) }   │   let mut r: Rev<i32> = Rev::new(42);
  │   @Green fun sha256(input: ByteArray)    │   r.add(7);  // history: [42]
  └─────────────────┬────────────────────────┘   r.uncompute(); // r = 42 again
                    │
  [Kotlin KSP plugin]        [Rust proc_macro #[reversible]]
    Detects @Green / reversible {} blocks     Wraps mutable ops to push prior
    Rewrites Kotlin IR:                        values onto Rev<T>.history: Vec<T>
      suspend fn → Continuation<T>            Generates inverse fn via
      mut var → RevVar<T> with delta log        LLVM IR pass on wasm32 target
                    │
                    ▼
  [WASM Binary Layer]
  rev_core.wasm  +  rev_dsl.wasm
  (linked via WASI component interface types / WIT)
                    │
                    ▼
  [RevStack WASM Runtime]
  (Wasmtime fork with Landauer instrumentation middleware)
    ┌──────────────────────────────────────────────────────┐
    │  Intercept every memory.store and i32/i64.store      │
    │  Check: is destination address in Rev<T>.history?    │
    │    YES → counted as "reversible write" (erasure = 0) │
    │    NO  → counted as "erasure event"   (cost = kTln2) │
    │  Accumulate per-function Landauer energy budget:     │
    │    n_erasures × kT ln 2 × T_junction_K              │
    └──────────────────────────────────────────────────────┘
                    │
                    ▼
  [Landauer Report (JSON)]
  {
    "function": "sha256_compress",
    "calls": 1000,
    "total_erasures": 8_441_920,
    "reversible_writes": 2_130_000,
    "landauer_nJ": 24.22,
    "erasure_reduction_vs_baseline_pct": 31.7
  }
                    │
                    ▼
  [powermetrics Validation]
  macOS `powermetrics --samplers cpu_power`
  Correlates Landauer nJ prediction with measured package power delta (mW)
```

**4.2 Layer 1 — `rev_core` (Rust)**

*Core type: `Rev<T: Clone>`*

```rust
pub struct Rev<T: Clone> {
    current: T,
    history: Vec<T>,   // stack of prior values
}

impl<T: Clone> Rev<T> {
    pub fn new(val: T) -> Self {
        Rev { current: val, history: Vec::new() }
    }

    // Every mutation pushes current onto history before changing it
    pub fn set(&mut self, new_val: T) {
        self.history.push(self.current.clone());
        self.current = new_val;
    }

    // Inverse: pop last history entry — O(1), no allocation
    pub fn uncompute(&mut self) {
        if let Some(prev) = self.history.pop() {
            self.current = prev;
        }
    }

    pub fn get(&self) -> &T { &self.current }
}
```

*Reversible arithmetic macros:*
- `rev_add!(r, delta)` → expands to `r.set(r.get() + delta)`; compiletime monomorphised for all numeric types
- `rev_xor!(r, mask)` → `r.set(r.get() ^ mask)`; XOR is self-inverse; uncompute is identical to forward operation (Bennett trick)
- `rev_swap!(a, b)` → three-XOR swap; no history push required; entropy cost = 0 by construction (Fredkin gate equivalent)

*Compile targets:*
- `wasm32-wasip2` (primary; WASI Preview 2 with component model)
- `aarch64-apple-darwin` (M4 Pro native; for `powermetrics` correlation experiments)
- `x86_64-unknown-linux-musl` (server-side CI baseline)

*Safety invariant enforced by borrow checker:*
- Rust's mutable-reference exclusivity rule guarantees that while `r: &mut Rev<T>` is held, no other reference to `r.current` or `r.history` exists — history-stack consistency is a compile-time property, not a runtime check

**4.3 Layer 2 — `rev_dsl` (Kotlin)**

*`reversible {}` block semantics (Kotlin DSL):*

```kotlin
fun main() {
    val x = reversible {
        var a = 10.rev()          // RevVar<Int>(10, history=[])
        var b = 5.rev()
        a += b                    // a = 15, history=[10]
        val result = a.get()      // snapshot: 15
        undo(a)                   // a = 10, history=[]
        result                    // return value survives
    }
    println(x) // 15
}
```

*Implementation:*
- `reversible {}` is a `suspend` lambda with a `RevScope` receiver
- Each `RevVar<T>` wraps a `CancellableContinuation<T>`; mutation suspends and saves the continuation (= the history delta) in the `RevScope.transactionLog: ArrayDeque<() -> Unit>`
- `undo(v)` pops and invokes the tail lambda from the log — executing the exact inverse operation
- KSP plugin rewrites `@Green`-annotated functions: all `var` declarations are rewritten to `RevVar`; `+=`, `-=`, `xor=` are rewritten to `RevVar` methods

*Kotlin/Wasm compilation:*
- `@Green fun sha256block(state: IntArray)` → KSP emits WASM component export; `rev_core.wasm` imported as a WASI component providing reversible integer arithmetic
- Both modules linked by `wasm-tools compose` into a single `revstack.wasm` binary

**4.4 Layer 3 — RevStack WASM Runtime (Instrumented Wasmtime)**

*Middleware hook:*
```rust
// Wasmtime Store middleware (simplified)
fn on_memory_store(addr: u32, val: u64, module: &str, func: &str, store: &mut ErasureStore) {
    if store.is_rev_history_addr(addr) {
        store.record_reversible_write(func);
    } else {
        store.record_erasure(func, kT_ln2_nJ);
    }
}
```

*`is_rev_history_addr` heuristic:*
- At module load time, the runtime reads a WASM custom section (`revstack.meta`) emitted by `rev_core`'s proc_macro, containing the range of linear memory addresses used by all `Rev<T>.history` Vecs
- Stores into this range are classified as reversible writes (entropy cost = 0)
- All other stores are classified as erasure events (entropy cost = $kT \ln 2$ per 64-bit write = 1 bit erased; more precise counting for sub-word writes TBD in implementation)

*Landauer constant (room temperature):*
$E_{\min} = kT \ln 2 = 1.381 \times 10^{-23} \text{ J/K} \times 300 \text{ K} \times \ln 2 = 2.87 \times 10^{-21} \text{ J} = 2.87 \text{ zJ}$

At 1 billion erasures/second (typical embedded workload), this yields 2.87 nW of irreducible Landauer floor power — negligible today but significant as transistors approach single-electron switching.

*Output format:* JSON Lines, one object per tracked function per benchmark run; consumed by the comparison dashboard (Python + matplotlib)

**4.5 Layer 4 — Benchmarking and Validation**

*Benchmark suite (four workloads):*

| ID | Algorithm | Input size | Erasure-density class |
|---|---|---|---|
| W1 | SHA-256 | 64-byte blocks × 1M | Very high (bitwise compression of full state each round) |
| W2 | AES-128 | 16-byte blocks × 1M | High (SubBytes, MixColumns overwrite state in-place) |
| W3 | BFS | 10 000-node Barabási–Albert graph | Medium (visited-set boolean writes) |
| W4 | Float32 MatMul | 512 × 512 | Low-medium (accumulator overwrites in inner loop) |

*`powermetrics` measurement protocol:*
1. Isolate 4 performance cores with `taskpolicy -c background` for OS; pin benchmark to remaining 8 cores
2. Run benchmark for 5 minutes; `powermetrics` samples every 100 ms → 3 000 data points
3. Record `cpu_power` (package-level, milliwatts) and `cpu_energy` (cumulative joules)
4. Subtract idle baseline (30-second pre-benchmark quiet period)
5. Compare condition (1) vs. condition (2); compute power delta and Pearson r against WASM erasure-reduction-%

---

### Chapter 5 — Implementation and Demonstration

**5.1 Technology Stack**

| Component | Technology | Rationale |
|---|---|---|
| Reversible primitives | Rust 1.78 + `proc_macro` | Ownership system enforces Rev<T> invariants at compile time; zero-cost abstraction guarantee |
| WASM compilation (Rust) | `wasm32-wasip2` via `cargo build --target` | WASI Preview 2 component model; WIT interface type generation |
| DSL and application layer | Kotlin 2.1 (Kotlin/Wasm K2 compiler) | Coroutine continuations as reversible transaction log; KSP IR rewriting |
| WASM runtime (instrumented) | Wasmtime 22 fork + custom `wasmtime::ResourceLimiter` middleware | Landauer erasure counter implemented as a store-hook middleware |
| WASM linking | `wasm-tools compose` | Composition of Rust and Kotlin WASM components via WIT interface types |
| Benchmarking / profiling | Criterion.rs (Rust), JMH (Kotlin/JVM baseline), Python `subprocess` + `powermetrics` | Statistical significance via bootstrap confidence intervals |
| Visualisation | Python 3.12 + matplotlib + pandas | Erasure-vs-power correlation plots; overhead breakdown bar charts |
| CI / reproducibility | Nix flake + Docker container | Fully pinned environment; one-command reproduction of all figures |
| Local compute | MacBook Pro M4 Pro (48 GB, macOS 15) | Highest-memory-bandwidth-per-watt shipping laptop; Apple `powermetrics` tool provides CPU package power at 100 ms granularity |

**5.2 Development Phases**

*Phase 1 (Weeks 1–4): `rev_core` foundation*
- Implement `Rev<T>` type and core macros; unit-test invertibility (property-based testing with `proptest`)
- Implement SHA-256 and AES-128 in reversible Rust using only `rev_add!`, `rev_xor!`, `rev_swap!`
- Compile to `wasm32-wasip2`; run under stock Wasmtime to verify correctness

*Phase 2 (Weeks 5–8): RevStack WASM runtime*
- Fork Wasmtime; add memory-store middleware
- Implement `revstack.meta` WASM custom section emitter in `rev_core` proc_macro
- Validate counter against hand-traced SHA-256 round function (expected erasure count known analytically)

*Phase 3 (Weeks 9–12): `rev_dsl` Kotlin layer*
- Implement `RevVar<T>`, `reversible {}` block, `RevScope.transactionLog`
- Write KSP plugin for `@Green` annotation rewriting
- Compile W3 (BFS) and W4 (MatMul) in `rev_dsl`; link with `rev_core.wasm`

*Phase 4 (Weeks 13–16): Benchmarking and correlation experiment*
- Run all four workloads in all three conditions; collect WASM Landauer counter outputs
- Run `powermetrics` correlation experiments for W1 and W2
- Statistical analysis; overhead boundary experiment (RQ5)

*Phase 5 (Weeks 17–20): Write-up, open-source release, and artefact packaging*
- Publish `rev_core` to crates.io; `rev_dsl` to Maven Central
- Archive benchmark data on Zenodo
- Draft thesis chapters

**5.3 Proof-of-Concept: Reversible XOR Cipher (Day-One Demonstration)**

The simplest possible non-trivial reversible program — a XOR stream cipher — requires zero history storage because XOR is self-inverse. This can be implemented and verified in a single afternoon on the M4 Pro:

```rust
// rev_core: XOR cipher — entropy cost ZERO (no erasure in either direction)
fn rev_xor_cipher(data: &mut [u8], key: &[u8]) {
    for (d, k) in data.iter_mut().zip(key.iter().cycle()) {
        *d ^= k;  // XOR: d → d ⊕ k; inverse: (d ⊕ k) ⊕ k = d
    }
}
// Running rev_xor_cipher twice on the same data produces the original — provably
```

This demonstrates the core concept and validates the WASM erasure counter (XOR cipher should register zero erasure events) before more complex algorithms are tackled.

**5.4 Key Expected Results**

| Metric | W1 SHA-256 | W2 AES-128 | W3 BFS | W4 MatMul |
|---|---|---|---|---|
| Baseline erasuresper 1M invocations (estimated) | ~26.2 M | ~18.4 M | ~4.1 M | ~2.6 M |
| RevStack erasure reduction (target) | ≥40% | ≥35% | ≥20% | ≥15% |
| Memory overhead (history stack) | ~80% extra | ~70% extra | ~30% extra | ~25% extra |
| Speed overhead | ~2× | ~1.8× | ~1.4× | ~1.3× |
| `powermetrics` power delta target (mW) | 5–15 mW | 3–10 mW | n/a | n/a |

*Note:* These are pre-experiment estimates derived from algorithm analysis; actual results will be reported against these as hypotheses. The thesis contribution is the measurement methodology even if specific targets are not met.

---

### Chapter 6 — Evaluation

**6.1 Results: Erasure Baseline Characterisation**
- Table of raw erasure counts per workload in baseline condition
- Breakdown by event type: intermediate variable overwrite vs. GC/drop vs. WASM stack spill
- Finding: estimated 60–75% of erasures in W1/W2 are intermediate round-state overwrites — the target for `rev_core` reversible reformulation

**6.2 Results: Erasure Reduction Efficacy**
- Per-workload comparison table (conditions 1 vs. 2 vs. 3)
- Wilcoxon signed-rank test results for erasure reduction
- RevStack vs. Janus parity analysis: Janus achieves comparable erasure reduction for pure-integer workloads but is infeasible for ByteArray processing (no byte type) — quantified gap
- Critical discussion: where reversible reformulation is limited by algorithm structure (e.g., AES S-box lookup-table wipes cannot be reversed without redesigning the cipher — noted as a fundamental, not implementation, limit)

**6.3 Results: Physical Power Correlation**
- Scatter plot: erasure reduction % (x-axis) vs. power delta mW (y-axis) across 10 input sizes for W1 and W2
- Pearson r with 95% confidence interval
- Discussion of confounds: memory traffic (measured via `perf stat cache-misses` equivalent on macOS `dtrace`); branch prediction; OS scheduling noise
- Interpretation: if r ≥ 0.7, this is the first published direct empirical linkage of a software-level Landauer erasure metric to a physical power measurement in a compiled pipeline

**6.4 Results: Overhead Boundary Analysis**
- History-stack depth vs. memory overhead curve at three matrix sizes
- Identification of "crossover point": the stack depth at which Rev<T> overhead exceeds the thermal savings at M4 Pro's TDP
- Proposed checkpointing heuristic: checkpoint every $\sqrt{N}$ mutations where $N$ is total mutation count (analogous to gradient checkpointing in ML literature)

**6.5 Threats to Validity**
- *Internal:* thermal throttling on M4 Pro during sustained 60-second runs — mitigated by `powermetrics` adaptive baseline subtraction
- *Construct:* WASM erasure counter may undercount erasures caused by WASM stack machine's own bookkeeping — acknowledged; bounds estimated analytically from WASM spec
- *External:* four algorithm workloads may not represent all software; no network I/O, OS syscall, or GPU workloads included — future work
- *Ecological:* M4 Pro is not an adiabatic processor; the power delta measured is not the Landauer minimum but rather a signal that correlates with it through thermal dynamics of CMOS switching — carefully distinguished throughout the discussion

---

### Chapter 7 — Discussion and Future Work

**7.1 RevStack in the 2026 Computing Landscape**
- Positioning against Green Software Foundation principles and the Software Carbon Intensity (SCI) specification
- RevStack as complementary to compiler-level optimisations (DCE, CSE): existing compilers eliminate unnecessary computations; RevStack extends this to thermodynamically unnecessary erasures

**7.2 The Reversibility Grade Taxonomy**
- Proposed five-level taxonomy (Grade 0–5) for classifying functions:
  - Grade 0: fully irreversible (drop, free, memset)
  - Grade 1: output-invertible (bijective functions: XOR cipher, bit rotation)
  - Grade 2: history-reversible with bounded stack (Rev<T> with finite history depth)
  - Grade 3: checkpoint-reversible (uncomputation with periodic lossy checkpoints)
  - Grade 4: structurally reversible (algorithm redesigned to use only reversible operations throughout)
  - Grade 5: Bennett-complete reversible (full uncomputation: zero garbage, zero erasure)
- SHA-256 as implemented in RevStack achieves Grade 2–3; XOR cipher achieves Grade 1
- Reference implementation of the grade classifier as a Wasmtime plugin — a static analysis tool for existing WASM binaries

**7.3 The Quantum Bridge**
- RevStack's WASM IR is structurally mappable to a gate-level quantum circuit via Toffoli decomposition
- Demonstration: Rev<T> arithmetic on integers → Toffoli CCNOT network via Quipper (Haskell library) — shown in an appendix for completeness; not a primary claim

**7.4 Future Work**
- Integration with adiabatic hardware: partner with Vaire Computing or academic adiabatic prototypes to test RevStack-compiled binaries on actual energy-recycling silicon
- Concurrency extension: reversible actor model in `rev_dsl` using Kotlin's structured concurrency (Channel-based message passing with reversible message history)
- JIT compilation: reversible WASM JIT in Cranelift (Wasmtime's codegen backend) that emits M4 Pro native `rev_core` inline assembly for zero-overhead history tracking on Apple Silicon
- Formal verification: Lean 4 proof of Rev<T> uncomputation correctness for the integer arithmetic subset
- Green IDE plugin: VS Code extension that annotates source files with per-function Landauer cost, surfacing erasure hotspots in the editor margin

---

## Sample Bibliography (Seed Papers — to be expanded in Chapter 2)

| # | Citation | Relevance |
|---|---|---|
| 1 | Landauer, R. (1961). Irreversibility and Heat Generation in the Computing Process. *IBM Journal of Research and Development*, 5(3), 183–191. | Foundational physical principle |
| 2 | Bennett, C. H. (1973). Logical Reversibility of Computation. *IBM Journal of Research and Development*, 17(6), 525–532. | Constructive proof of reversibility; uncomputation |
| 3 | Fredkin, E., & Toffoli, T. (1982). Conservative Logic. *International Journal of Theoretical Physics*, 21(3–4), 219–253. | Reversible gate set |
| 4 | Bérut, A. et al. (2012). Experimental verification of Landauer's principle linking information and thermodynamics. *Nature*, 483, 187–189. | Empirical confirmation of Landauer Principle |
| 5 | Yokoyama, T., & Glück, R. (2007). A reversible programming language and its invertible self-interpreter. *PEPM 2007*, 144–153. | Janus language — primary prior art |
| 6 | Matsakis, N. D., & Klock, F. S. (2014). The Rust Programming Language. *SPLASH 2014*. | Rust ownership foundations |
| 7 | Elizarov, R. et al. (2021). Kotlin Coroutines: Design and Implementation. *Onward! 2021*. | rev_dsl continuation semantics |
| 8 | Haas, A. et al. (2017). Bringing the Web up to Speed with WebAssembly. *PLDI 2017*. | WASM execution model |
| 9 | Gruslys, A. et al. (2016). Memory-Efficient Backpropagation Through Time. *NeurIPS 2016*. | Gradient checkpointing — analogous to Rev<T> history management |
| 10 | IEA (2024). *Electricity 2024: Analysis and Forecast to 2026*. International Energy Agency. | Data centre energy context |
| 11 | Griewank, A., & Walther, A. (2008). *Evaluating Derivatives*, 2nd ed. SIAM. | Checkpointing theory — parallel to RevStack overhead management |
| 12 | Jung, R. et al. (2017). RustBelt: Securing the Foundations of Rust. *POPL 2018*. | Formal memory-safety guarantees for rev_core |

---

## Open Questions for Supervisor Discussion

1. **Scope**: Is empirical power-correlation (Experiment 3) within the expected scope of a CS Master's thesis at NUP, or should the physical validation be scoped to a qualitative theoretical estimate?
2. **Prior art risk**: Is there a known unpublished project at a competitor institution that already combines Rust + WASM for reversible computing? (ArXiv search outstanding as of outline v0.1.)
3. **Janus comparison**: Is implementing enough of Janus's runtime to benchmark fairly (i.e., SHA-256 in Janus) considered a reasonable scope addition, or should prior-art comparison rely on published Janus benchmark data?
4. **Commercial sensitivity**: Vaire Computing has not published their ISA; should RevStack explicitly position itself as the "software waiting for Vaire hardware" or remain hardware-agnostic?
5. **Ethics declaration**: Confirm that benchmark-only CS thesis with no human participants, no personal data, and no external API calls requires no formal ethics review under NUP regulations.
