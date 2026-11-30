# R&D Research

A collection of R&D research. Each topic lives in its own folder and includes an overview, comparisons, talk/presentation materials and, where relevant, a workshop with ready-to-run code.

## Topics

| Folder | Topic | Status |
|---|---|---|
| [`sandboxes-and-remote-desktops/`](./sandboxes-and-remote-desktops/) | Sandboxes and remote desktops for AI agents: why they matter, threat model, isolation technologies, platform comparison (E2B, Daytona, Modal, etc.), talk script, HTML slides and workshop; plus a light 30-min version for a general audience in `presentation/` (Excalidraw) | Draft |
| [`system-one-models/`](./system-one-models/) | System One / decision models: TypeSafe Jev, OpenAI Decisions API, Cloudflare Clef, Unsloth recipe; System 1 vs System 2, classifiers, rerankers, routers, guardrails; talk script, HTML slides and workshop; plus a light 30-min version for a general audience in `presentation/` (Excalidraw) | Draft |
| [`legacy-modernization/`](./legacy-modernization/) | AI-assisted legacy modernization (COBOL, mainframe, old Java/.NET): client demand, AWS Transform / IBM Bob for Z / Google MAT + Dual Run / Microsoft / Mechanical Orchard / deterministic converters, why verification (the "diamond") is the product; workshop on AWS CardDemo with GnuCOBOL + free LLMs | Done |
| [`agents-pilot-to-prod/`](./agents-pilot-to-prod/) | AI agents from pilot to production: why pilots stall, governance by autonomy level, OpenTelemetry GenAI tracing, evals with a regression gate, LLM-as-judge pitfalls, guardrails at the tool boundary, cost/latency budgets, EU AI Act hooks; tool comparison (Langfuse, Phoenix, LangSmith, Braintrust, Promptfoo, Inspect, NeMo Guardrails, AgentCore...); workshop with tracing, evals, red team and budgets on free models | Done |
| [`ai-finops/`](./ai-finops/) | AI cost control (FinOps for AI, token cost engineering): why AI bills surprise, FinOps Foundation guidance, FOCUS 1.4/1.5 for AI, $ per successful task, levers (output control, context trimming, routing/cascades, prompt and semantic caching, batch, distillation, self-host break-even), attribution and budgets via gateways; comparison (LiteLLM, Portkey/Prisma AIRS, Cloudflare, OpenRouter, Azure APIM, Bedrock, Kong, Envoy, Langfuse); workshop with a lever lab, cache probe, LiteLLM team budgets and FOCUS-shaped chargeback on free models; talk script, HTML slides and participant guide | Done |
| [`ai-act-art50-transparency/`](./ai-act-art50-transparency/) | EU AI Act Article 50 (transparency): telling people they talk to AI, marking AI-generated content, provider vs deployer duties, the Digital Omnibus changes and dates, Code of Practice and Guidelines; comparison of C2PA content credentials, watermarks, metadata and fingerprints; workshop with chatbot disclosure red-team, C2PA signing and survival test, text watermark attacks on free models; talk script, Excalidraw deck and participant guide. General information, not legal advice | Done |
| [`cra-sbom-pqc/`](./cra-sbom-pqc/) | EU Cyber Resilience Act, SBOM and post-quantum crypto migration: the Art. 14 reporting clock (24 h / 72 h / 14 days, applying since 11 Sep 2026), what an SBOM must and should contain (CRA Annex I, BSI TR-03183-2, CISA 2026 minimum elements), scanners, KEV and VEX, crypto inventory (CBOM) and Mosca ranking, NIST FIPS 203/204/205 and IR 8547 dates, EU PQC roadmap, hybrid ML-KEM in TLS; comparison of SBOM generators, scanners and PQC options; workshop with syft, grype, osv-scanner, OpenVEX, a deadline clock, a CBOM scanner and OpenSSL 3.5 hybrid handshakes (one optional free-model step); talk script, Excalidraw deck and participant guide. General information, not legal advice | Done |
| [`sovereign-cloud-exit/`](./sovereign-cloud-exit/) | Sovereign cloud and vendor-exit strategies: what "sovereign" officially means (EC Cloud Sovereignty Framework, SEAL levels, the EUR 180 m tender, CADA proposal), what US law still reaches (CLOUD Act, FISA 702), exit rights under the EU Data Act (2-month notice, 30-day switch, zero switching charges from 12 Jan 2027) and DORA's tested exit plans, hyperscaler sovereign offers vs EU providers, EU-hosted and self-hosted LLMs; comparison of deployment patterns, S3-compatible stores and LLM portability options; workshop with a Terraform lock-in map, S3 behaviour probes and verified migration (moto, SeaweedFS, Garage), an LLM provider switch on free + local models, and an exit plan as code with the Data Act clock and SEAL scoring; talk script, Excalidraw deck with presenter view and participant guide. General information, not legal advice | Done |

## Rules

- One topic = one top-level folder with its own `README.md`.
- Never commit secrets: use `.env` (it is in `.gitignore`) with `.env.example` as a template.

## Backlog

The single source of truth for topics and their status is the [R&D Research project board](https://github.com/users/vusatui/projects/3).
