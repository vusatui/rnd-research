# Sovereign cloud and vendor-exit strategies - research notes

> **General information, not legal advice.** Engineering-oriented reading of public sources as of **2026-11-30**. Whether a law applies to you,
> whether a provider is "sovereign enough" and what your contracts allow are questions for counsel, procurement and your supervisor.
> Nothing here is an assessment of any real provider.

Question behind the topic (typical client ask): *"Give us an exit plan from our US hyperscaler, and EU-hosted LLMs - what is real, what do the
official documents say, and what can we build and measure today?"*

Legend (same as the other topics):
- ✅ **verified**: read on the primary page (law text on EUR-Lex / US Code, authority page/PDF, our own tool output).
- 🟡 **vendor-claim**: a vendor or product describing itself.
- 🟠 **secondary**: law-firm/blog/press/tracker, or a primary page known to us only through a search-result summary.
- ❌ **unpublished / unverified / disputed**.
- 🧪 **measured by us** in the workshop (`workshop/`, raw results in `workshop/results/`).
- 🔮 **forecast / expectation**, not a fact.

## TL;DR (key findings)

1. **"Sovereign" now has official, graded definitions - and they are about control, not location.** The European Commission's
   *Cloud Sovereignty Framework* v1.2.1 (Oct 2025) scores providers on **8 objectives** (strategic, legal/jurisdictional, data & AI, operational,
   supply chain, technology, security & compliance, environment) with **SEAL-0 to SEAL-4** assurance levels and a weighted score where
   **supply chain weighs most (20 %)** ✅ ([PDF](https://commission.europa.eu/document/download/09579818-64a6-4dd5-9577-446ab6219113_en?filename=Cloud-Sovereignty-Framework.pdf)).
   The Commission used it in a **EUR 180 million** tender awarded on 17 April 2026 to four providers (Post Telecom with OVHcloud and Clever Cloud,
   STACKIT, Scaleway, and Proximus with S3NS, Clarence and Mistral); the minimum was SEAL-2, three reached SEAL-3, Proximus/S3NS reached SEAL-2 ✅
   ([EC news](https://commission.europa.eu/news-and-media/news/commission-advances-cloud-sovereignty-through-strategic-procurement-2026-04-17_en)).
   The proposed **Cloud and AI Development Act** (CADA, proposal 3 June 2026) would add four legal "assurance levels" from "data stored and processed in
   the Union" (level 1) to "full control of the software supply chain, no third-country interference" (level 4) ✅ ([EC page](https://digital-strategy.ec.europa.eu/en/policies/cloud-and-ai-development-act)) - a **proposal**, not law ❌.
2. **Data residency does not answer the US-law question.** 18 U.S.C. § 2713 (CLOUD Act) obliges a US provider to disclose data in its
   "possession, custody, or control, **regardless of whether** [it] is located within or outside of the United States" ✅ ([US Code](https://www.law.cornell.edu/uscode/text/18/2713)).
   Under oath in the French Senate (June 2025), Microsoft France's legal director said he **could not guarantee** that French data would never be handed
   to US authorities without French consent, while adding that it had never happened 🟠 ([The Register](https://www.theregister.com/off-prem/2025/07/25/microsoft-exec-admits-it-cannot-guarantee-data-sovereignty/458553)).
   FISA Section 702 was **repealed by sunset on 12 June 2026**, but the March 2026 FISC certifications keep it running until they expire (reported as March 2027) ✅ ([CRS LSB11444](https://www.congress.gov/crs-product/LSB11444)) 🟠 for the March 2027 date.
   The EU-US Data Privacy Framework survived the General Court (*Latombe*, Sept 2025); the appeal **C-703/25 P** is pending 🟠.
3. **The EU Data Act already gives you exit rights against cloud providers** (Chapter VI, applying since **12 Sep 2025**) ✅: a written contract with a
   **notice period of at most 2 months**, a **transitional period of at most 30 days** (up to 7 months if the provider justifies technical unfeasibility
   within 14 working days, extendable once by the customer), **at least 30 days** for data retrieval, full erasure afterwards, and an **exhaustive list of
   exportable data** (Art. 25) ✅. **Switching charges, including egress, must be zero from 12 January 2027**; until then only the provider's direct costs (Art. 29) ✅.
   Parallel multi-cloud egress may still be charged at cost (Art. 34(2)) ✅. The Digital Omnibus (COM(2025) 837) would relieve some older custom/SME contracts
   but keeps Art. 29 - still a proposal (Council mandate 21 Oct 2026) 🟠.
4. **For financial entities an exit plan is mandatory and must be tested.** DORA Art. 28(8) (applying since 17 Jan 2025): "for ICT services supporting
   critical or important functions, financial entities shall put in place exit strategies", able to exit "without disruption", identifying alternatives ✅;
   Delegated Regulation (EU) 2024/1773 Art. 10: a **documented exit plan per contractual arrangement**, periodically **reviewed and tested**, covering
   persistent interruptions, failed delivery and unexpected termination, with a schedule "compatible with the exit and termination terms" ✅.
   On 18 Nov 2025 the ESAs designated **19 critical ICT third-party providers**, including AWS, Google Cloud and Microsoft ✅ ([ESMA list](https://www.esma.europa.eu/sites/default/files/2025-11/List_of_designated_CTPPs.pdf)).
5. **Hyperscalers answered with separate "sovereign" partitions, which move them up some objectives but not others.** AWS European Sovereign Cloud GA on
   14 Jan 2026 (Brandenburg, separate partition, new IAM identities, operated by EU residents, moving to EU citizens) 🟡 ([AWS](https://aws.amazon.com/blogs/aws/opening-the-aws-european-sovereign-cloud/));
   Microsoft EU Data Boundary completed Feb 2025 and "European digital commitments" (Apr 2025) 🟠; S3NS (Thales-controlled, Google technology) got
   **SecNumCloud 3.2** on 17 Dec 2025 🟠. Ownership (SOV-1) and technology/supply chain (SOV-5, SOV-6) stay where they are - that is our reading of the
   framework, not an official rating ❌.
6. **The money signal is real but it is a forecast.** Gartner: sovereign cloud IaaS spending **USD 80 bn in 2026** (+35.6 %), Europe from USD 12.6 bn
   (2026) to USD 23.1 bn (2027), overtaking North America in 2027; "20 % of current workloads" shift from global to local providers 🔮 ([Gartner, 9 Feb 2026](https://www.gartner.com/en/newsroom/press-releases/2026-02-09-gartner-says-worldwide-sovereign-cloud-iaas-spending-will-total-us-dollars-80-billion-in-2026)).
7. **Exit risk is not only legal: licence and pricing shocks are the exits people actually execute.** Broadcom's VMware changes (CISPE reports price rises
   "often exceeding 10x", court case pending) 🟠; Terraform's move to BUSL (Aug 2023) and the OpenTofu fork 🟠; MinIO community edition in maintenance,
   source-only since Dec 2025 🟠; the ICC moving ~1,800 workstations from Microsoft 365 to openDesk after sanctions-related access fears 🟠.
8. **What we measured** 🧪 (30 Nov 2026, one Linux box, fictional "parcelhub"): a lock-in map of 31 Terraform resources + 9 SDK clients scores
   **45.7 % "openness"**, with 9 resources in the hardest tier (IAM, KMS with non-exportable keys, workflow DSL, stream triggers, object lock); five
   refactors done *before* exit lift it to 66.4 %. "S3-compatible" is not one thing: of 14 behaviour probes the AWS emulator passed 14, SeaweedFS 13 and
   Garage 8 - Garage **accepted object-lock headers and then let us delete the locked version**, and silently ignored `If-None-Match`. Copying 300 photos
   verified 300/300 by SHA-256 on both targets, but **all 30 older versions stayed behind** and on Garage **all 300 tag sets were lost**. Switching the LLM
   provider needed zero code changes, but the prompt "as written" got **0 % fully-correct answers on all three providers** (invented labels, "English" instead of "en");
   a portable prompt with closed labels and a schema reached 63-79 %. A Data Act clock shows the realistic plan (20 weeks) does not
   fit a 30-day transitional period unless ~14 weeks of decoupling happen **before** notice.

## 1. Words first: residency, sovereignty, exit

| Term | What it answers | Example evidence |
|---|---|---|
| **Data residency** | *Where* are bytes stored and processed? | region choice, EU Data Boundary, CADA level 1 ("infrastructure located in the Union") ✅ |
| **Jurisdictional / legal sovereignty** | *Whose law* can compel access or a shutdown? | ownership and HQ of the provider, CLOUD Act exposure (SOV-2 names it explicitly) ✅ |
| **Operational sovereignty** | *Who* runs it day to day and could keep it running if a vendor withdraws? | EU-resident operators, support from the EU, "ability to sustain secure operations against requests to cease or suspend the service" (SOV-1 factor) ✅ |
| **Technology / supply-chain sovereignty** | *Whose* code, chips and updates is it built on? | open licences, source access, hardware origin (SOV-5, SOV-6) ✅ |
| **Exit readiness** (our term) | *How fast and at what cost* could we leave? | tested exit plan, portable interfaces, exportable data and keys, contract terms (Data Act Art. 25, DORA Art. 28(8)) ✅ |

The EC framework's **SEAL** ladder (verbatim summaries ✅): SEAL-0 no sovereignty (exclusive non-EU control); SEAL-1 jurisdictional (EU law applies, limited
enforceability); SEAL-2 data sovereignty (EU law enforceable, material non-EU dependencies, indirect non-EU control); SEAL-3 digital resilience
(meaningful but not full EU influence, marginal non-EU control); SEAL-4 full digital sovereignty (complete EU control, only EU law, no critical non-EU dependencies).
The EC June 2026 explainer adds that the overall score uses **48 criteria** in the 8 categories ✅ ([EC, 1 Jun 2026](https://commission.europa.eu/news-and-media/news/sovereign-cloud-framework-explained-2026-06-01_en)),
and a public **assessment calculator** spreadsheet exists ✅ (we read its summary, not every cell 🟠).

Weights for the score (framework section 5) ✅: SOV-1 15 %, SOV-2 10 %, SOV-3 10 %, SOV-4 15 %, SOV-5 **20 %**, SOV-6 15 %, SOV-7 10 %, SOV-8 5 %.
The framework says SOV-2 and SOV-7 weigh less because the procurement already contains safeguards there ✅.

**Our practical reading** (opinion, not an official interpretation): most client asks are really two different projects that get mixed up:
(a) *sovereignty posture* - choose where new or sensitive workloads run, using a graded framework; and (b) *exit readiness* - make sure any workload can
leave a provider in a bounded time. (b) is useful even if you never leave, and it is what DORA and the Data Act actually require.

## 2. Why now: demand signals (dated)

| Date | Signal | Marker |
|---|---|---|
| 5 Mar 2024 | AWS waives data-transfer-out charges for customers moving off AWS, "following the direction set by the European Data Act"; Google (Jan 2024) and Microsoft (Mar 2024) announced similar programmes | 🟡 ([AWS](https://aws.amazon.com/blogs/aws/free-data-transfer-out-to-internet-when-moving-out-of-aws/)); 🟠 Google/Microsoft |
| 17 Jan 2025 | DORA applies, exit strategies mandatory for ICT services supporting critical or important functions | ✅ |
| 26 Feb 2025 | Microsoft says its EU Data Boundary is complete (EU/EFTA storage and processing, incl. support data) | 🟠 |
| 30 Apr 2025 | Microsoft "European digital commitments": will contest government orders to suspend European cloud operations, continuity arrangements with European partners | 🟠 |
| Jun 2025 | Microsoft France tells the French Senate it cannot guarantee data will never reach US authorities | 🟠 |
| Jul 2025 | CISPE challenges the Commission's approval of Broadcom/VMware at the General Court | 🟠 |
| 12 Sep 2025 | Data Act applies, including cloud switching (Chapter VI) | ✅ |
| Oct 2025 | ICC to replace Microsoft Office with openDesk (~1,800 workstations) after sanctions on its prosecutor | 🟠 ([The Register](https://www.theregister.com/software/2025/10/31/international-criminal-court-dumps-microsoft-office/680564)) |
| Oct 2025 | EC Cloud Sovereignty Framework v1.2.1 and EUR 180 m tender launched | ✅ |
| 18 Nov 2025 | 19 critical ICT third-party providers designated under DORA | ✅ |
| Dec 2025 | MinIO community edition: maintenance mode, no more binaries or images | 🟠 ([InfoQ](https://www.infoq.com/news/2025/12/minio-s3-api-alternatives/)) |
| 17 Dec 2025 | S3NS PREMI3NS SecNumCloud 3.2 qualification | 🟠 ([S3NS](https://www.s3ns.io/en/news/premi3ns-secnumcloud-qualification)) |
| 14 Jan 2026 | AWS European Sovereign Cloud generally available | 🟡 |
| 9 Feb 2026 | Gartner forecast: USD 80 bn sovereign cloud IaaS in 2026 | 🔮 |
| 17 Apr 2026 | EC awards the EUR 180 m sovereign cloud tender to four European providers | ✅ |
| 3 Jun 2026 | CADA proposal with four sovereignty assurance levels | ✅ (proposal) |
| 12 Jun 2026 | FISA Title VII (incl. Section 702) sunsets; existing certifications continue | ✅ |
| 21 Oct 2026 | Council mandate on the Digital Omnibus (Data Act switching relief for some old contracts) | 🟠 |
| **12 Jan 2027** | **Data Act: no switching charges (incl. egress) for switching** | ✅ |

## 3. The legal map an engineer needs (EU customer, US provider)

### 3.1 EU Data Act, Chapter VI (switching) - read on EUR-Lex ✅
Regulation (EU) 2023/2854 ([EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32023R2854)), applies from 12 Sep 2025 (Art. 50).
- **Art. 23**: providers "shall not impose and shall remove pre-commercial, commercial, technical, contractual and organisational obstacles" to terminating,
  contracting a new provider, porting "exportable data and digital assets", achieving "functional equivalence" (IaaS) and unbundling.
- **Art. 25(2)** minimum contract content: switch or port to on-premises "without undue delay and in any event not after the mandatory maximum transitional
  period of 30 calendar days" (a), with reasonable assistance, continuity and security during it; support for "the customer's exit strategy" (b);
  **maximum notice period two months** (d); exhaustive list of exportable data (e) and of exempted provider-internal data (f); **data retrieval at least
  30 calendar days** (g); full erasure afterwards (h); switching charges per Art. 29 (i).
- **Art. 25(4)-(5)**: if 30 days is technically unfeasible the provider must say so **within 14 working days** and propose an alternative of **at most seven months**;
  the customer may extend the transitional period **once**.
- **Art. 26**: information on switching methods, formats, known limitations, and an online register of data structures and formats.
- **Art. 28**: providers publish the jurisdiction of their infrastructure and their measures against unlawful international governmental access.
- **Art. 29**: **from 12 January 2027 no switching charges**; from 11 Jan 2024 to 12 Jan 2027 only "reduced" charges not exceeding the provider's direct costs.
  Egress is part of switching charges (Art. 2(35)-(36)); early-termination penalties and standard fees are not.
- **Art. 30**: IaaS providers must help achieve functional equivalence; others must offer open interfaces free of charge; where no common specs exist,
  export "in a structured, commonly used and machine-readable format" (Art. 30(5)). Providers need not develop new technology or hand over IP (Art. 30(6)).
- **Art. 31**: custom-built services and non-production test services are partly exempt.
- **Art. 32**: providers must take measures against third-country governmental access to **non-personal** data that conflicts with EU law, and inform the
  customer before complying (unless law-enforcement secrecy applies).

What the Data Act does **not** do: it does not make the target provider equivalent, does not give you the source provider's proprietary features, and
does not make your own code portable. Our measurement (§6) is about exactly that gap. Amending proposal: Digital Omnibus COM(2025) 837 - Council text keeps
Art. 29 for all, exempts some pre-12 Sep 2025 custom-made or SME/SMC non-IaaS contracts from the rest of Chapter VI, allows proportionate early-termination
penalties in fixed-term contracts 🟠 ([Council ST 14756/26 via tracker](https://research.eutechreg.com/trackers/digital-omnibus/articles/regulation-eu-2023-2854.article-31/)). Not law ❌.

### 3.2 DORA exit strategies (financial entities) ✅
Regulation (EU) 2022/2554 ([EUR-Lex](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng)), applies from 17 Jan 2025.
- **Art. 28(8)**: exit strategies for ICT services supporting critical or important functions, taking into account provider failure, quality deterioration,
  business disruption, material risks to continuous deployment, or termination; ability to exit "without disruption to their business activities", without
  limiting compliance, without detriment to clients; plans "comprehensive, documented and ... sufficiently tested and reviewed periodically"; identify alternatives.
- **Art. 30(3)(f)**: contracts must include exit strategies with a **mandatory adequate transition period**.
- **Delegated Regulation (EU) 2024/1773 Art. 10** (read in the adopted text C(2024) 1531 ✅): documented exit plan **per contractual arrangement**, periodic
  review and testing; scenarios (a) unforeseen and persistent interruptions, (b) inappropriate or failed delivery, (c) unexpected termination; "realistic,
  feasible, based on plausible scenarios and reasonable assumptions" with a schedule compatible with the contract's exit terms.
- **CTPP oversight**: 19 providers designated on 18 Nov 2025 ✅. Oversight does not move responsibility from the financial entity (Art. 28(1)) ✅.

### 3.3 US law exposure ✅ / 🟠
- **CLOUD Act**, 18 U.S.C. § 2713: disclosure duty applies to data in the provider's "possession, custody, or control" wherever stored ✅.
  Applies to US providers and, depending on control, to their subsidiaries - how far "control" reaches for an EU-incorporated, EU-operated partition of a
  US group is **contested** and untested in court ❌.
- **FISA Section 702**: repealed by sunset on 12 June 2026; orders and directives issued before continue until they expire; Congress may reinstate it ✅ (CRS).
  Reported date for the last certification expiry: 17 March 2027 🟠 ([Brennan Center one-pager](https://www.brennancenter.org/media/16217/download/bcj-702-march-2027-deadline-one-pager-9.22.26.pdf)).
- **EU-US Data Privacy Framework**: in force; General Court dismissed *Latombe* (3 Sep 2025); appeal C-703/25 P pending, no AG opinion yet 🟠. A future
  invalidation would hit personal-data transfers, not the CLOUD Act question.
- **Sanctions / forced suspension**: not a data-access question but a continuity one. The EC framework lists "ability to sustain secure operations against
  requests to cease or suspend the service" under SOV-1 ✅. The ICC case is the usual example 🟠 (details of what was cut off are disputed ❌).

### 3.4 Certification and other schemes
- **EUCS** (EU cloud certification scheme under the Cybersecurity Act): still not adopted; the last known drafts dropped the strict sovereignty/immunity
  requirements 🟠. So "EUCS high+" cannot be asked for today ❌.
- **France SecNumCloud 3.2** (ANSSI) includes immunity from non-EU law requirements; S3NS (Google technology, Thales-controlled) and Bleu (Microsoft technology,
  Orange/Capgemini) are the "trusted cloud" examples 🟠. **Germany C5** is a security attestation, not a sovereignty label 🟠.

## 4. The market (what is offered, as claimed)

### 4.1 Infrastructure
| Pattern | Examples | What changes vs. a standard region | Marker |
|---|---|---|---|
| Standard hyperscaler region in the EU | any EU region | residency only | ✅ (definition) |
| Hyperscaler "sovereign" partition | AWS European Sovereign Cloud (GA 14 Jan 2026, Brandenburg; separate partition and IAM; EU-resident operations) | operations, residency, separate control plane; same parent company and technology | 🟡 |
| Hyperscaler data boundary + commitments | Microsoft EU Data Boundary (Feb 2025), European digital commitments (Apr 2025) | residency incl. support data, contractual promises | 🟠 |
| EU-controlled partner running licensed US tech | S3NS (Thales + Google Cloud technology, SecNumCloud), Bleu (Orange + Capgemini, Microsoft), Delos (SAP, Microsoft) | EU ownership and operation; technology and updates still from the US vendor | 🟠 |
| EU provider, own stack | OVHcloud, Scaleway, STACKIT, IONOS, Clever Cloud, Exoscale, UpCloud, Hetzner ... | EU ownership and stack; smaller managed-service catalogue | 🟠 (tender: three reached SEAL-3 ✅) |
| Self-run (colo/on-prem) on open source | Kubernetes, Ceph/Garage/SeaweedFS, PostgreSQL, Keycloak, OpenBao | full control; you carry operations | ✅ (definition) |

### 4.2 LLMs
| Option | What it is | Marker |
|---|---|---|
| EU in-region routing of a model router | OpenRouter `eu.openrouter.ai` routes only to EU/EEA/UK/CH endpoints and fails otherwise; Business/Enterprise plans; account and billing records may stay in the US | 🟡 ([docs](https://openrouter.ai/docs/guides/features/in-region-routing)); 🧪 free key gets HTTP 403 |
| Hyperscaler EU data zones | Azure "Data Zone" deployments process within the EU Data Boundary (EU + EFTA) | 🟠 ([MS Learn](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types)) |
| EU providers with OpenAI-compatible APIs | Mistral (La Plateforme), Scaleway Generative APIs, OVHcloud AI Endpoints, IONOS AI Model Hub, STACKIT AI Model Serving | 🟡 (Scaleway docs read ✅, others via search 🟠) |
| Open-weight models you host yourself | e.g. Gemma 4 (Apache 2.0 per Google), Mistral open-weight models, many others | 🟡 licence claims; 🧪 Gemma 4 E2B on a laptop-class CPU |

Two things the LLM row hides: the **model's origin** (who trained it, under which licence) and the **host's jurisdiction** (who runs inference) are
independent questions. Our `who_serves.py` lab shows that the same router lists free models served by NVIDIA (US), Google AI Studio (US) and Baidu (CN) 🧪.

## 5. Engineering an exit: patterns

1. **Make the exit a property of the architecture, not a project.** Portability tiers (our heuristic, `workshop/ex1_lockin_map/catalog.yaml`): T0 open
   standards (containers, Kubernetes, PostgreSQL, Kafka, Valkey), T1 de-facto APIs with several implementations (S3, OIDC, DNS zone files, OpenAI-style chat),
   T2 proprietary APIs with equivalents (queues, NoSQL, functions, managed IdP), T3 proprietary semantics (IAM policy language, workflow DSLs, non-exportable
   keys, stream triggers, managed guardrails).
2. **Decouple before notice.** The Data Act's 30 days start after the notice period. Anything that needs a rewrite (T2/T3) must be done while you are still
   a happy customer. 🧪 our plan check: 14 of 20 weeks must be done before notice.
3. **Keys decide more than bytes.** Provider-generated keys cannot be exported; data encrypted under them must be decrypted and re-encrypted. BYOK/HYOK or an
   external KMS/HSM keeps that step short. (General fact about managed KMS designs; check your provider's docs ❌ not verified per provider here.)
4. **Identity is the hidden T3.** User pools rarely export password hashes 🟠; plan a reset or lazy migration. Workload IAM must be re-modelled.
5. **"Compatible" APIs must be probed for behaviour.** Our S3 probes show silent acceptance without enforcement (object lock, conditional writes) 🧪.
6. **For LLMs, own the interface and the eval.** One OpenAI-compatible client behind config, a portable prompt with closed label sets and a schema, and a
   small labelled eval you re-run on every provider switch 🧪.
7. **Contract is part of the architecture.** Notice/transitional/retrieval periods, exportable-data list, egress terms, fixed-term penalties (Data Act Art. 25, 29) ✅.
8. **Test the exit** (DORA RTS Art. 10): a drill that copies a real bucket and verifies hashes, a provider switch on a canary, a restore on the fallback.

Multi-cloud active-active is **not** required for any of this; it doubles operations and still pays parallel egress (Art. 34(2)). "Exit-ready" single cloud
is the default recommendation in most guidance we read 🟠 and in our opinion.

## 6. What we measured 🧪 (30 Nov 2026)

Setup: one Linux box (8 vCPU, 15 GB RAM, no GPU), Python 3.13, moto 5.2.6 (AWS S3 emulator), SeaweedFS 4.56, Garage v2.6.0, Ollama 0.40.19 with
Gemma 4 E2B (Q4_K_M GGUF), OpenRouter free models. Fictional product "parcelhub" (`workshop/sample_infra/`). Raw outputs in `workshop/results/`.

### 6.1 Lock-in map (ex1)
31 Terraform resources: T0 5, T1 6, T2 11, T3 9; 9 boto3 clients in app code (1 T1, 6 T2, 2 T3); 4 hard-coded provider identifiers (ARNs, queue URL, pool id).
Effort points 192, "openness" 45.7 %. Hypothetical refactors before exit (queues/topics to the existing Kafka, DynamoDB to PostgreSQL, OpenAI-compatible
LLM client, external KMS, plain OIDC, portable secrets): 134 points, 66.4 %. T3 that remain: IAM (4), workflow, object lock, guardrail.
The numbers are our heuristic (catalog weights), useful for ranking, not for estimating person-days.

### 6.2 Object storage exit (ex2)
| Probe (behaviour) | moto (AWS emulator) | SeaweedFS 4.56 | Garage v2.6.0 |
|---|---|---|---|
| put/get + metadata, multipart, list v2 pagination, presigned GET, server-side copy, lifecycle round-trip, CORS, SHA-256 checksum | ok | ok | ok |
| object tagging | ok | ok | NotImplemented (501) |
| bucket versioning | ok | ok | NotImplemented (501) |
| object lock (locked version must not be deletable) | ok | ok | **headers accepted, locked version deleted** |
| bucket policy | ok | ok | NotImplemented (501) |
| conditional write `If-None-Match: *` | ok | ok | **ignored, object overwritten** |
| SSE-S3 flag | ok | InternalError (500) | accepted, not reported |
| **fully working** | **14/14** | **13/14** | **8/14** |

Migration drill: 300 photos (versioned, tagged, metadata) -> each target: 300/300 SHA-256, metadata and content type verified; **30 older versions left
behind** (a plain "latest" copy never moves history); tags 300/300 on SeaweedFS, **0/300 on Garage**. Cut-over: the sample app's `storage.py` wrote and
read on both targets with **zero code changes**, only 5 environment variables (endpoint, bucket, credentials, region) - but boto3 caches credentials per
process, so a real cut-over is a restart. Throughput on localhost (~50 MiB/s) says nothing about the internet.
Caveats: moto is an emulator, not AWS; versions tested are the ones above; Garage documents its S3 compatibility gaps itself (we did not compare line by line ❌).

### 6.3 LLM provider switch (ex3)
Same code, same 24 tickets (8 languages), only the provider entry changes; 2 prompt variants; temperature 0; 144 requests (96 free remote + 48 local).

| Provider / prompt | strict JSON | labels outside the allowed set | category | priority | language | personal data | all 4 right | p50 latency |
|---|---|---|---|---|---|---|---|---|
| NVIDIA Nemotron 3.5 Lightning (free) / v1 "as written" | 100 % | 42 | 0 % | 54 % | 29 % | 71 % | **0 %** | 0.45 s |
| same / v2 portable | 100 % | 0 | 96 % | 71 % | 100 % | 96 % | **71 %** | 0.36 s |
| Baidu ERNIE 5.5 Flash preview (free) / v1 | **0 %** (code fences) | 29 | 0 % | 50 % | 96 % | 63 % | **0 %** | 1.9 s |
| same / v2 portable + JSON schema | 100 % | 0 | 96 % | 83 % | 100 % | 100 % | **79 %** | 1.6 s |
| Gemma 4 E2B local (Ollama, CPU) / v1 | 0 % (code fences) | 55 | 0 % | 42 % | 0 % | 0 % | **0 %** | 5.9 s |
| same / v2 portable + JSON schema | 100 % | 0 | 100 % | 71 % | 92 % | 100 % | **63 %** | 1.3 s |

What broke with the prompt "as written": every model invented its own category names (15+ variants such as "Damage/Loss", "Delivery Issue"), languages came back
as "English"/"German" instead of codes, and `personal_data` was read as "extract the personal data" (objects instead of a boolean) - **all 4 fields right: 0 % on
every provider**. Closed label lists + definitions + schema brought all three to 63-79 %; priority (a judgement call) stays the weakest field. The switch itself
needed **zero code changes** (config only), but one knob differed: turning reasoning off is `reasoning.enabled=false` on OpenRouter and `reasoning.effort=none`
on Ollama (with "enabled: false" the local model spent its token budget thinking). Latency p95 on the free tier includes upstream rate-limit waits.
One free model (Gemma 4 26B via Google AI Studio) was rate-limited upstream (HTTP 429) during the run and was dropped - a free-tier reality, not a quality signal.
`who_serves.py`: the three free models are served by NVIDIA, Google AI Studio and Baidu; `eu.openrouter.ai` refused our free key with HTTP 403 ("Regional routing requires a Business or Enterprise plan").

### 6.4 Exit plan and clock (ex4)
For a notice on 1 Dec 2026 with 60-day notice and 30-day transitional terms: switching starts 30 Jan 2027, transitional period ends 1 Mar 2027,
alternative transitional maximum 30 Aug 2027, retrieval at least until 31 Mar 2027, **no switching charges** (switch after 12 Jan 2027). 6,680 GB of data
copy in about 1 day at 1 Gbit/s x 0.6 - bandwidth is not the bottleneck; the 20-week runbook is. The SEAL/score calculator reproduces the framework's
weights; the candidates in the lab are fictional.

## 7. Consensus vs disputed

| Claim | Status |
|---|---|
| EU data residency alone does not remove US legal reach over a US provider | broad consensus among EU authorities and lawyers 🟠; CLOUD Act text ✅ |
| A US hyperscaler's EU-operated partition removes CLOUD Act exposure | **disputed**: vendors say their legal and technical controls make access practically impossible 🟡; critics point to group control ❌ |
| Sovereign cloud means EU-only technology | **no**: the EC framework grades it; the 2026 tender awarded a contract to an EU partner running Google technology at SEAL-2 ✅ |
| Multi-cloud is the way to avoid lock-in | **disputed**; exit-readiness plus a tested plan is the cheaper common recommendation 🟠 |
| Egress fees are the main barrier to switching | weaker after 2027 for EU customers (Art. 29) ✅; our lab says re-architecture of T2/T3 services dominates 🧪 |
| Open-weight models are the sovereignty answer for AI | partly: they remove the inference host question but not training-data origin, licence terms or the hardware supply chain (SOV-5/SOV-6) 🔮 |

## 8. Open items / not verified here ❌

- Full text of the EC framework's 48 criteria (the tender questionnaire) - we used the public framework PDF and the calculator summary.
- Whether a CLOUD Act order can reach an EU-incorporated subsidiary that runs a separate partition - no court decision found.
- CADA's final text and timeline; Digital Omnibus final text.
- Each provider's actual exportable-data register (Data Act Art. 26(b)) - not inspected.
- Bedrock / Vertex EU-only inference guarantees - not read in primary docs for this run.
- Real AWS S3 behaviour for every probe (we used moto, an emulator).

## Sources (checked 2026-11-30)

Primary ✅: [EC Cloud Sovereignty Framework v1.2.1](https://commission.europa.eu/document/download/09579818-64a6-4dd5-9577-446ab6219113_en?filename=Cloud-Sovereignty-Framework.pdf) ·
[EC tender award 17 Apr 2026](https://commission.europa.eu/news-and-media/news/commission-advances-cloud-sovereignty-through-strategic-procurement-2026-04-17_en) ·
[EC framework explained 1 Jun 2026](https://commission.europa.eu/news-and-media/news/sovereign-cloud-framework-explained-2026-06-01_en) ·
[CADA policy page](https://digital-strategy.ec.europa.eu/en/policies/cloud-and-ai-development-act) ·
[Data Act (EU) 2023/2854](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32023R2854) ·
[DORA (EU) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng) ·
[RTS C(2024) 1531 = Delegated Regulation (EU) 2024/1773](https://ec.europa.eu/finance/docs/level-2-measures/dora-regulation-rts--2024-1531_en.pdf) ·
[ESAs CTPP list](https://www.esma.europa.eu/sites/default/files/2025-11/List_of_designated_CTPPs.pdf) ·
[18 U.S.C. § 2713](https://www.law.cornell.edu/uscode/text/18/2713) · [CRS LSB11444](https://www.congress.gov/crs-product/LSB11444) ·
[Gartner 9 Feb 2026](https://www.gartner.com/en/newsroom/press-releases/2026-02-09-gartner-says-worldwide-sovereign-cloud-iaas-spending-will-total-us-dollars-80-billion-in-2026).

Vendor 🟡: [AWS European Sovereign Cloud GA](https://aws.amazon.com/blogs/aws/opening-the-aws-european-sovereign-cloud/) ·
[AWS free DTO when moving out](https://aws.amazon.com/blogs/aws/free-data-transfer-out-to-internet-when-moving-out-of-aws/) ·
[OpenRouter in-region routing](https://openrouter.ai/docs/guides/features/in-region-routing) ·
[Scaleway OpenAI compatibility](https://www.scaleway.com/en/docs/generative-apis/reference-content/openai-compatibility/) ·
[Microsoft European digital commitments](https://blogs.microsoft.com/on-the-issues/2025/04/30/european-digital-commitments/) ·
[Microsoft EU Data Boundary complete](https://blogs.microsoft.com/on-the-issues/2025/02/26/microsoft-completes-landmark-eu-data-boundary-offering-enhanced-data-residency-and-transparency/) ·
[S3NS SecNumCloud](https://www.s3ns.io/en/news/premi3ns-secnumcloud-qualification) · [Gemma 4 Apache 2.0](https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html).

Secondary 🟠: [The Register on Microsoft France testimony](https://www.theregister.com/off-prem/2025/07/25/microsoft-exec-admits-it-cannot-guarantee-data-sovereignty/458553) ·
[The Register on ICC and openDesk](https://www.theregister.com/software/2025/10/31/international-criminal-court-dumps-microsoft-office/680564) ·
[InfoQ on MinIO](https://www.infoq.com/news/2025/12/minio-s3-api-alternatives/) · [CISPE on VMware](https://www.cispe.cloud/cispe-takes-european-commission-to-court-to-annul-approval-of-broadcoms-acquisition-of-vmware/) ·
[Data Act amendments tracker](https://eudataact.net/regulation/amendments/) · [Brennan Center on 702](https://www.brennancenter.org/media/16217/download/bcj-702-march-2027-deadline-one-pager-9.22.26.pdf) ·
[OpenTofu / Linux Foundation](https://www.linuxfoundation.org/press/announcing-opentofu) · [Latombe appeal tracker](https://captaincompliance.com/education/eu-us-data-privacy-framework-litigation-status-2026/).
