# Sovereign cloud and vendor exit: approaches and tools compared (as of 2026-11-30)

> **General information, not legal advice.** Legend as in `research.md`: ✅ verified on primary page/law/our own run, 🟡 vendor claim,
> 🟠 secondary (or primary known through a search summary), ❌ unverified, 🧪 measured in our workshop, 🔮 forecast.
> We **ran** only: moto (AWS S3 emulator), SeaweedFS 4.56, Garage v2.6.0, Ollama 0.40.19 with Gemma 4 E2B, three OpenRouter free models, and our own scripts.
> Everything else is described from public documentation and marked as not tested. No real provider is rated here.

## 1. Five questions, five toolboxes

| Question the client really asks | Toolbox | What the texts actually ask |
|---|---|---|
| Who can legally reach or switch off our data and services? | Sovereignty assessment (EC framework, SEAL, CADA levels) | public buyers: SEAL minimums in the EC tender ✅; CADA levels proposed ❌ |
| How locked-in are we today? | Lock-in map of IaC + code (ex1) | Data Act Art. 23 obliges *providers* to remove obstacles ✅; your own code is your problem |
| Can our data leave intact? | Copy + verify drills, feature probes (ex2) | exportable data list, structured machine-readable export (Data Act Art. 25(2)(e), 30(5)) ✅ |
| Can our AI features leave a model provider? | Provider-agnostic client + portable prompt + eval (ex3) | nothing specific; SOV-3 asks about "autonomy customers retain over AI capabilities" ✅ |
| Is the exit plan real? | Exit plan as data + clock + test (ex4) | DORA Art. 28(8), RTS 2024/1773 Art. 10 (financial entities) ✅; Data Act Art. 25 periods ✅ |

## 2. Where to run: deployment patterns against the EC framework's objectives

Our qualitative reading of *typical* positions (not ratings of any provider; a real assessment needs the 48 criteria and evidence ❌):

| Pattern | SOV-1 strategic | SOV-2 legal | SOV-3 data & AI | SOV-4 operational | SOV-5 supply chain | SOV-6 technology | Exit effort *from* it |
|---|---|---|---|---|---|---|---|
| US hyperscaler, standard EU region | low | low (CLOUD Act reach ✅) | medium (residency, BYOK) | low-medium | low | low (proprietary services) | high if you used T2/T3 services |
| US hyperscaler, separate EU-operated partition (e.g. AWS ESC 🟡) | low (same parent) | **disputed** ❌ | medium-high | medium-high (EU-resident ops 🟡) | low | low | same APIs as the parent: high if T2/T3 |
| EU-controlled partner running licensed US tech (S3NS, Bleu, Delos 🟠) | high | high (SecNumCloud immunity for S3NS 🟠) | high | medium (vendor updates) | low | low-medium | medium (familiar APIs, partner catalogue) |
| EU provider, own stack (tender: three at SEAL-3 ✅) | high | high | high | high | medium | medium-high (open source heavy 🟠) | low-medium (open interfaces) |
| Self-run on open source (colo/on-prem) | high | high | high | depends on your team | medium (hardware is still imported) | high | low |

Takeaway: **SOV-5 (20 %) and SOV-6 (15 %) are where almost everyone is weak**, because chips and much of the software stack are non-EU; nobody we read claims SEAL-4 for general cloud 🟠.

## 3. Object storage: S3 API implementations (exit targets)

| Option | Licence / origin | Our probe 🧪 | Notes |
|---|---|---|---|
| **AWS S3** (source, via moto emulator) | proprietary, US | moto 14/14 | moto is an emulator; real AWS behaviour assumed equal but not tested ❌ |
| **SeaweedFS** 4.56 | Apache-2.0 | 13/14 (SSE-S3 flag returned HTTP 500) | tags, versioning, object lock and conditional writes behaved; single binary |
| **Garage** v2.6.0 | AGPL-3.0, Deuxfleurs (France) | 8/14: tagging, versioning, bucket policy **501**; object lock headers **accepted but not enforced**; `If-None-Match` **ignored** | designed for geo-distributed small clusters; the silent cases are the dangerous ones |
| **Ceph RGW** | LGPL, community/IBM | not tested ❌ | broadest S3 coverage in the open-source world by reputation 🟠 |
| **MinIO** | AGPL; community edition maintenance/source-only since Dec 2025 🟠 | not tested | a reminder that your *exit target* can itself change licence or support |
| Managed S3 at EU providers | proprietary services with S3 API | not tested ❌ | ask for their compatibility matrix (Data Act Art. 26(a) "restrictions and technical limitations") ✅ |

Decision rule: write down which S3 features you **depend on** (versioning, object lock, tags, conditional writes, lifecycle classes, policies), run a
behaviour probe like ours against the target, and treat "accepted but not enforced" as a fail.

## 4. Data and state: exit paths by service type

| Service type | Portable path | Hard part | Tier |
|---|---|---|---|
| PostgreSQL / MySQL managed engine | logical replication or dump/restore | extensions, provider-specific auth (IAM DB auth) | T0 |
| Kafka-compatible streaming | MirrorMaker 2 / replicator | ACLs, schema registry | T0 |
| S3-compatible objects | parallel copy + hash verify (rclone, our script) | versions, locks, tags, archive tiers (restore first) | T1 |
| Proprietary NoSQL (DynamoDB, Cosmos DB, Firestore) | export to JSON/Parquet, load into PostgreSQL JSONB or another NoSQL | access patterns and keys designed for that engine | T2 |
| Queues / topics (SQS, SNS, Pub/Sub, Service Bus) | Kafka, RabbitMQ, NATS | delivery semantics, DLQs, code | T2 |
| Functions + event triggers | containers, Knative, KEDA | event shapes, triggers from managed streams | T2/T3 |
| Workflow engines (Step Functions, Logic Apps) | Temporal, Argo Workflows, Camunda, plain code | DSL rewrite, state of running executions | T3 |
| Managed identity (Cognito, Entra ID B2C) | Keycloak, Zitadel, Authentik (OIDC) | password hashes often not exportable 🟠, MFA re-enrolment | T2 |
| KMS with provider-generated keys | external KMS / HSM, BYOK/HYOK | decrypt + re-encrypt everything | T3 |
| Provider IAM | Kubernetes RBAC, OPA, target IAM | policy semantics differ | T3 |

## 5. LLMs: how to stay able to switch

| Approach | Switching cost | Sovereignty angle | Evidence |
|---|---|---|---|
| Call the provider's native SDK and request format (e.g. Bedrock `invoke_model` with a model-specific body) | high: request body, guardrail ids, response parsing | locked to that platform's regions | 🧪 lock-in map flags it |
| One OpenAI-compatible client, provider = config (base URL, key, model, extra params) | low for plumbing | lets you point at EU hosts or your own | 🧪 ex3: zero code changes across 3 providers |
| Router with region pinning (OpenRouter `eu.` endpoint) | low | EU-only inference endpoints; account data may stay in the US 🟡 | 🧪 free key: HTTP 403 (Business plan needed) |
| EU-hosted OpenAI-compatible APIs (Mistral, Scaleway, OVHcloud, IONOS, STACKIT) | low | EU company + EU hosting | 🟡 not tested |
| Self-hosted open weights (Ollama, vLLM, llama.cpp) | medium (ops, capacity) | you are the host; licence terms matter | 🧪 Gemma 4 E2B on CPU |

The part that does **not** move for free is behaviour. Keep: (1) closed label sets and explicit definitions in prompts, (2) structured output where the
provider supports it, schema in the prompt where it does not, (3) a labelled eval set you re-run on every switch, (4) the reasoning/"thinking" switch per
provider (OpenRouter `reasoning.enabled=false`, Ollama `reasoning.effort=none` - same intent, different knobs 🧪).

## 6. Exit planning and assurance tools

| Tool | Use | Status |
|---|---|---|
| EC Cloud Sovereignty Framework + calculator | score candidates on 8 objectives, SEAL gate | ✅ public; our `sov_score.py` reproduces the weights |
| CADA assurance levels 1-4 | future legal labels for public buyers | ❌ proposal |
| Data Act Art. 25 contract checklist | notice, transitional, retrieval, exportable data, erasure, charges | ✅ law; our `check_plan.py` computes the dates |
| DORA RTS Art. 10 | exit plan per contract, tested, scenarios | ✅ law (financial entities) |
| Commission model contract terms / SCCs for data processing services | standard switching clauses | 🟠 (Recommendation referenced by a tracker; not read) |
| Lock-in scanners for IaC | ours is a 200-line heuristic; commercial "cloud exit" assessments exist | 🧪 ours; others not tested ❌ |

## 7. Decision guide (opinion)

1. **Classify workloads** by data sensitivity and continuity need; most do not need SEAL-3+.
2. **Map lock-in** (ex1) and move T3 dependencies down a tier while you are still happy with the provider.
3. **Write the exit plan as data** (ex4) and run the clock against your real contract terms; renegotiate where it does not fit (Data Act gives you the floor).
4. **Drill**: copy + verify one real dataset; switch one LLM feature on a canary; restore into the fallback.
5. **Only then** pick a sovereign target for the workloads that need it, scored with the EC framework, and keep the same exit discipline there.
