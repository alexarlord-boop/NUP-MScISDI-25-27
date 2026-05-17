# Thesis Proposal: A Telegram-Native LMS with On-Chain Credential Verification

**Programme:** MSc Information Systems Design and Innovation
**Proposed Title:** Designing and Evaluating a Telegram Mini App Learning Management System with Blockchain-Issued Academic Credentials on the TON Network
**Research Paradigm:** Design Science Research (Hevner et al., 2004), Pragmatist, Mixed Technical-Evaluative

---

## 1. Background and Motivation

Learning Management Systems are infrastructure. Moodle, Canvas, and Google Classroom serve hundreds of millions of learners but share a structural constraint: they require students to context-switch — to leave the communication environment they already inhabit and navigate to a separate platform. The cognitive overhead is measurable. Research consistently shows that LMS engagement drops sharply after the first week of a course when students must actively choose to open a separate application (Coates et al., 2005).

Messaging platforms have emerged as informal substitutes. Discord — originally designed for gaming communities — is now used by a growing number of CS programs and bootcamps as a course delivery environment: channels per module, bots for assignment reminders, role-based access for cohort separation. Discord demonstrates genuine demand for communication-platform-native academic workflows. It fails, however, as a structured LMS substitute for a precise technical reason: Discord has no equivalent of an embedded web application. Its interface is limited to slash commands, message embeds, and bot interactions. A gradebook with per-assignment feedback, a structured assignment submission form, a course catalog with enrollment logic, or a certificate with verifiable metadata cannot be built inside Discord's UI at any level of richness. Students using Discord as an LMS are working around a platform not designed for the task.

Telegram has 900 million monthly active users as of 2024, with dominant penetration in Eastern Europe, the Middle East, Central Asia, and Southeast Asia — regions where the majority of the world's university students are located. Its Mini App platform (TWA — Telegram Web Apps) allows full web applications to run inside Telegram's WebView, with access to the user's identity, notification infrastructure, and social graph — without requiring a separate app install or login. A student already in Telegram for peer communication can access course materials, check grades, and receive exam reminders without leaving the application. This is not a marginal convenience improvement; it eliminates the context switch entirely, and it enables the full structured UI richness that Discord's model cannot provide.

The second architectural problem with traditional LMS platforms is credential portability. Certificates issued by Moodle or Canvas are PDFs or platform-specific badges. They are trivially forgeable, not machine-verifiable, and dependent on the issuing institution's server remaining online. The TON blockchain, native to the Telegram ecosystem, supports Soulbound Tokens (SBTs) — non-transferable NFTs that represent permanent, on-chain credentials tied to a wallet address. A TON-issued course certificate is verifiable by anyone, forever, without contacting the issuing institution.

The research gap is specific. No peer-reviewed study has designed, implemented, and evaluated an LMS delivered natively inside a messaging platform with blockchain-issued credentials. Existing work on mobile LMS focuses on responsive web design or dedicated native apps — not platform-embedded Mini Apps that leverage existing social and notification infrastructure. The design knowledge produced by this study — what works, what the TWA SDK constrains, what TON's actor model enables, and how this approach compares to both traditional LMS and communication-platform workarounds like Discord — does not exist in the literature.

---

## 2. Research Questions

RQ1: Can the core academic workflow of an LMS — course enrollment, materials access, grade visibility, and credential issuance — be implemented as a Telegram Mini App that satisfies defined functional and performance design requirements?

RQ2: How does the Telegram-native LMS compare to a traditional web LMS (Moodle) on interaction efficiency metrics — task completion steps, navigation depth, and time-on-task for core workflows?

RQ3: What design trade-offs and constraints does the TWA platform impose on LMS architecture, and how are they resolved in the implemented system?

---

## 3. Research Philosophy and Design

Ontology: Pragmatist. The system is real — it either performs to specification or it does not. Design decisions have observable consequences.

Epistemology: Pragmatism. Design Science Research is the appropriate paradigm because the primary output is an artifact (the system) plus design knowledge (what was learned building and evaluating it). Truth is evaluated by utility: does the artifact solve the stated problem better than existing alternatives?

Research strategy: Design Science Research following Hevner et al.'s (2004) seven guidelines:
1. Design as an artifact
2. Problem relevance
3. Design evaluation
4. Research contributions
5. Research rigor
6. Design as a search process
7. Communication of research

The study proceeds in three phases: (1) requirements elicitation from literature and existing LMS analysis, (2) iterative system design and implementation, (3) evaluation against design requirements and usability assessment.

---

## 4. System Scope and Features

The artifact implements the following feature set, deliberately scoped to exclude features where Telegram's native capabilities already provide a superior solution:

Core LMS features (built):
- Course catalog: browse and enroll in available courses
- Materials delivery: lecture slides, PDFs, video links organized by week/module
- Assignment submission: file upload and text submission within the Mini App
- Gradebook: student-facing grade and feedback view
- Exam schedule: upcoming assessments with bot-push reminders 24h before
- Progress tracking: per-course completion percentage

Credential layer (built on TON):
- On-chain SBT certificate issued automatically upon course completion
- TON Connect wallet integration for certificate receipt
- Public verification URL: anyone can verify a certificate by wallet address or certificate ID without a Telegram account

Deliberately excluded (using Telegram native):
- Peer and lecturer messaging: handled by Telegram group chats linked per course — no custom chat system built
- Push notifications: handled by Telegram Bot API — no separate notification service

---

## 5. Technical Architecture

### 5.1 Deployment Model

The system is self-hosted per institution. Each university or educational provider deploys their own independent instance — their data never leaves their infrastructure, satisfying GDPR data sovereignty requirements without additional engineering. White-labeling is achieved through a single `config.yml` file containing institution name, logo URL, primary brand color, and the institution's TON wallet address for certificate issuance. Deployment is a single command: `docker-compose up`.

This model is deliberately chosen over multi-tenant SaaS. Multi-tenancy introduces tenant isolation, cross-institution security boundaries, and billing infrastructure that are out of scope for a thesis build. The self-hosted model is architecturally simpler, operationally more trustworthy for institutions handling student data, and more realistic for university IT procurement.

### 5.2 System Components

The system comprises five distinct subsystems:

**1. Student Mini App (Telegram WebApp)**
React + TypeScript frontend, Telegram WebApp SDK (`@twa-dev/sdk`). Runs inside Telegram's WebView — no separate app install. Authenticated automatically via Telegram user identity (`initData` verification on the backend). Hosted as a static web app (Vercel free tier or institution's own web server).

Screens: course catalog, course detail, enrolled courses, module materials, assignment submission, gradebook, exam schedule, my certificates.

**2. Lecturer Web Dashboard**
Separate React web application, accessible via standard browser. Not a Mini App — lecturers use it on desktop. Authentication via Telegram Login Widget (same identity provider as the student app, zero extra accounts).

Features: create and manage courses, upload materials per module, view enrolled students, post grades and feedback per assignment, manually trigger or confirm certificate issuance.

**3. Telegram Bot**
Handles all push communication. Students interact with the bot at enrollment — the bot sends: enrollment confirmation, exam reminders (24h and 1h before), grade posted notifications, certificate issued notification with verification link. Built with `grammy.js` (Node.js) or `python-telegram-bot`. Communicates with the backend API via internal webhook.

**4. Backend API + Database**
Node.js (Express) or Python (FastAPI) REST API. PostgreSQL database. Handles: authentication (Telegram `initData` verification, JWT issuance), course and enrollment data, assignment storage, grade records, certificate records.

File storage: assignments and lecture materials stored in an S3-compatible bucket (MinIO for self-hosted, or AWS S3 for institutions preferring managed storage). File references stored in PostgreSQL.

**5. TON Certificate Contract**
Tact-language smart contract deployed on TON mainnet (or testnet for evaluation). One contract deployment per institution — the institution's TON wallet is the contract owner and certificate issuer. Contract type: SBT (Soulbound Token) per TEP-85 standard. Non-transferable by design.

Certificate metadata stored on-chain: course ID, completion date, issuing institution hash, student wallet address. Public verification endpoint: any person can verify a certificate at `verify.yourinstitution.com/<cert-id>` or directly via TON blockchain explorer. TON Connect 2.0 handles student wallet connection for certificate receipt.

### 5.3 Infrastructure and Hosting

All five components run via Docker Compose on a single VPS. Minimum spec for a real institutional deployment: 2 vCPU, 4GB RAM, 20GB storage. For the thesis evaluation cohort (5–30 users), a free-tier Railway or Render instance is sufficient. Estimated monthly cost for thesis evaluation: $0–15.

```
Institution VPS
├── nginx (reverse proxy + SSL)
├── backend-api (Node.js / FastAPI)
├── postgresql
├── minio (file storage, optional)
└── telegram-bot

Vercel (free)
├── student-mini-app (static)
└── lecturer-dashboard (static)

TON Blockchain (mainnet/testnet)
└── SBT certificate contract (Tact)
```

### 5.4 Actor Summary

| Actor | Interface | Auth Method |
|---|---|---|
| Student | Telegram Mini App | Telegram identity (automatic) |
| Lecturer | Web dashboard | Telegram Login Widget |
| Institution admin | config.yml + Docker | Server access |
| Certificate verifier | Public URL or TON explorer | None required |

---

## 6. Evaluation Design

The evaluation has two components: primary technical evaluation and supplementary usability assessment.

### 6.1 Primary: Technical Evaluation Against Design Requirements

Design requirements are defined before implementation (Month 1) and tested after implementation (Month 5). Requirements are drawn from the LMS literature and TWA platform constraints.

Performance requirements:
- DR1: Course materials page loads in under 2 seconds on a 4G connection
- DR2: Grade fetch completes in under 1.5 seconds
- DR3: TON SBT certificate issued within 60 seconds of course completion confirmation
- DR4: Certificate verification response (on-chain query) completes in under 5 seconds
- DR5: Bot exam reminder delivered within 30 seconds of scheduled trigger time

Functional requirements:
- DR6: Full enrollment-to-certificate workflow completable without leaving Telegram
- DR7: Assignment submission supports PDF, DOCX, and plain text
- DR8: Gradebook displays all module grades with lecturer feedback inline
- DR9: Certificate SBT is non-transferable and permanently on-chain
- DR10: System handles 50 concurrent users without response time degradation beyond 20%

Interaction efficiency comparison (RQ2):
- Define 5 core tasks: enroll in a course, download a lecture PDF, check a grade, submit an assignment, view a certificate
- Count minimum click/tap steps to complete each task in the Telegram Mini App
- Count the same tasks in Moodle (standard installation, documented analytically — no users required)
- Compute step-count ratio per task

### 6.2 Supplementary: Usability Assessment (n=5)

Five participants recruited from the MSc cohort at NUP complete a 15-minute structured task session using the system, then complete the System Usability Scale (SUS) — a validated 10-item questionnaire.

SUS scoring: each item scored 1–5, final score computed on 0–100 scale. Score above 68 is considered above-average usability (Bangor et al., 2008). Scores reported descriptively — no inferential statistics claimed from n=5.

Ethical considerations: voluntary participation, no sensitive data collected, participants use a test course with dummy content. No personal academic data processed. Low-risk classification; standard NUP ethics exemption applies. Participants' Telegram IDs are used only within the test environment and deleted after evaluation.

---

## 7. Expected Contribution

Design artifact: A fully functional, open-source Telegram Mini App LMS with on-chain credential issuance. Published on GitHub with deployment documentation.

Design knowledge: A documented set of design principles and architectural constraints for platform-embedded LMS delivery via TWA — what the SDK enables, what it prohibits, and how those constraints shaped design decisions. This is the transferable academic contribution: other designers building educational tools on messaging platforms can apply these principles.

Theoretical contribution: An extension of Design Science Research methodology into the domain of blockchain-integrated educational systems, demonstrating how on-chain credentials can be integrated into a zero-friction UX without requiring students to understand blockchain technology.

Practical contribution: A deployable open-source system any educational institution can adapt for Telegram-based course delivery. Directly relevant to institutions in regions where Telegram is the dominant communication platform.

---

## 8. Limitations

The evaluation cohort (n=5 for usability) is insufficient for statistical generalization. Results are indicative only and scoped to early-stage design validation — explicitly framed as such in the thesis. The comparison with Moodle on interaction steps is analytic, not empirical; actual user time-on-task differences are not measured. TON testnet is used for most development; mainnet deployment for the evaluation introduces gas costs (minimal for SBTs, but a documented constraint). The system does not implement an administrative interface for course creation — course content is seeded directly to the database for the evaluation, acknowledged as a scope boundary for future work.

---

## 9. Preliminary Literature

- Hevner, A.R. et al. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75–105. https://doi.org/10.2307/25148625
- Coates, H., James, R., Baldwin, G. (2005). A critical examination of the effects of learning management systems on university teaching and learning. Tertiary Education and Management, 11(1). https://doi.org/10.1080/13583883.2005.9967137
- Bangor, A., Kortum, P., Miller, J. (2008). An empirical evaluation of the system usability scale. International Journal of Human-Computer Interaction, 24(6). https://doi.org/10.1080/10447310802205776
- Alario-Hoyos, C. et al. (2013). Comparing the impact of using a PLE vs. a traditional LMS in an undergraduate course. IEEE Transactions on Education. https://doi.org/10.1109/TE.2012.2219054
- Wang, Q. et al. (2018). Designing messaging-app based learning environments. Computers & Education, 125. https://doi.org/10.1016/j.compedu.2018.06.014
- Dib, H., Adamo-Villani, N. (2014). Serious sustainability challenge game to promote teaching of sustainable design. Procedia Computer Science. [precedent for game/app-based educational delivery evaluation]
- TON Foundation. (2023). TON Soulbound Token standard (TEP-85). https://github.com/ton-blockchain/TEPs/blob/master/text/0085-sbt-standard.md
- Telegram. (2024). Telegram Mini Apps documentation. https://core.telegram.org/bots/webapps

---

## 10. Timeline

Month 1 (May 2026): Literature review, DSR framework formalization, design requirements definition, Figma prototype of all core screens, architecture documentation

Month 2 (June 2026): Backend API development — course catalog, enrollment, materials, grades endpoints; PostgreSQL schema; Telegram Bot setup

Month 3 (July 2026): Frontend Mini App development — React + TWA SDK integration, all core screens implemented

Month 4 (August 2026): TON smart contract development (Tact, SBT per TEP-85), TON Connect integration, end-to-end certificate issuance flow

Month 5 (September 2026): System integration, performance testing against DR1–DR10, Moodle interaction step comparison analysis

Month 6 (October 2026): SUS evaluation with n=5 participants, results analysis, design knowledge documentation

Month 7 (November 2026): Thesis writing — all chapters drafted

Month 8 (December 2026): Revision, final submission, defense preparation
