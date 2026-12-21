# EU Digital Identity (EUDI) Wallet integration - research notes

> Engineering-oriented reading of public sources as of **2026-12-21** (all links accessed 2026-12-21 unless a date is given).
> The regulatory parts are **general information, not legal advice**. Vendor claims change fast; nothing here rates a vendor.

Question behind the topic (the typical ask): *"Accept EUDI Wallet for login and KYC."* What is actually in force, what is due when,
what a relying party (RP) has to build (protocols, two credential formats, trust lists, revocation, registration), how login differs
from KYC, and what we can build and measure today with free, local, deterministic code.

Legend (same idea as the other topics, with the bracket tags asked for this topic):
- ✅ **[Verified]**: read on the primary page (law text, Official Journal, standard or spec text, standards-body page, project repository, our own tool output).
- 🟡 **[Vendor claim]**: a vendor describing its own product or results.
- 🟠 **[Secondary source]**: press, blog, tracker, law-firm or analyst summary, or a primary page known to us only through a search-result excerpt.
- 🔮 **[Forecast]**: a projection, plan or announced date that has not happened yet.
- ❌ **[Unverified]**: we could not confirm it directly; treat as an open question.
- 🧪 **[Measured]**: measured by us in the workshop (`workshop/`, raw results in `workshop/results/`).

A note on sources: EUR-Lex answered our automated fetches of the full consolidated eIDAS text with a bot challenge. We read the
amending regulation's articles on [eidas.pt](https://eidas.pt/en/article-5f/), an unofficial site that reproduces the EUR-Lex text
(and says so), and read the implementing regulations directly on EUR-Lex. Article numbers are quoted from the consolidated text.

## TL;DR (key findings)

1. **The wallet deadline is this week; the RP deadline is a year away.** Each Member State must provide at least one wallet "within 24 months
   of the date of entry into force of the implementing acts referred to in" Art. 5a(23) and Art. 5c(6) ✅ ([Art. 5a(1)](https://eidas.pt/en/article-5a/)).
   The core implementing acts are dated 28 Nov 2024 and were published on 4 Dec 2024 ✅ ([CIR 2024/2982 on EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202402982)),
   which puts the wallet deadline at **24 Dec 2026** and the private-RP acceptance deadline (36 months, Art. 5f(2)) at **24 Dec 2027**
   (our arithmetic from the 20-day entry-into-force rule; the same dates appear in trackers 🟠).
2. **Who must accept, and how.** Private RPs that are required by law or contract to use *strong user authentication* for online identification
   (the article names transport, energy, banking, financial services, social security, health, drinking water, postal services, digital
   infrastructure, education, telecommunications) must accept the wallet "only upon the voluntary request of the user"; micro and small
   enterprises are exempt; very large online platforms must accept it for user authentication "in respect of the minimum data necessary" ✅
   ([Art. 5f](https://eidas.pt/en/article-5f/)). It is an *additional* option, not a replacement for your existing login or KYC.
3. **Rollout is uneven.** As of 14 Dec 2026, Denmark (AltID, since June) and Italy (IT-Wallet in the IO app, since November) run national
   wallets *before* EUDI certification; Germany plans its launch for **2 Jan 2027** 🔮; several others only have sandboxes 🟠
   ([eID Easy snapshot](https://www.eideasy.com/blog/eu-digital-identity-wallets-december-2026)). Trackers show **0 of 27** Member States with a
   certified wallet on the Commission's list 🟠 ([EUDI-Wallet Tracker](https://eudi-tracker.eu/en), [Biometric Update, 18 Nov 2026](https://www.biometricupdate.com/202611/eudi-wallets-on-track-for-uneven-launch-and-hesitant-relying-parties)).
4. **The protocol stack has settled.** OpenID4VP 1.0 has been an OpenID Final Specification since 10 Jul 2025 ✅ ([OIDF](https://openid.net/openid-for-verifiable-presentations-1-0-final-specification-approved/));
   the HAIP 1.0 profile since 29 Dec 2025 ✅ ([OIDF](https://openid.net/openid4vc-high-assurance-interoperability-profile-haip-1-0-final-specification-approved/));
   SD-JWT is **RFC 9901** (Nov 2025) ✅ ([RFC Editor](https://www.rfc-editor.org/info/rfc9901/)); SD-JWT VC (draft -28) and Token Status List (draft -22)
   are approved and sitting in the **RFC Editor queue**, with no RFC numbers yet ✅ ([SD-JWT VC](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/), [TSL](https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/)).
   The July 2026 amending act (CIR **2026/1731**) writes HAIP, ISO/IEC 18013-5 and ISO/IEC 18013-7:2025 Annex C into law ✅
   ([EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731)).
5. **Two formats are the RP's burden.** The ARF keeps requirement PID_01: "A PID Provider SHALL issue any PID in both the formats" (SD-JWT VC and
   ISO mdoc) ✅ ([ARF discussion topic V](https://eu-digital-identity-wallet.github.io/eudi-doc-architecture-and-reference-framework/1.7.0/discussion-topics/v-pid-rulebook/)),
   and wallets must offer both presentation profiles. An RP that wants every wallet to work has to verify both, and the claim names differ
   (`birthdate` vs `birth_date`, `nationalities` vs `nationality`). In our lab, the same 2-claim login is 2,929 bytes as SD-JWT VC + KB-JWT and 1,801 bytes
   as an mdoc DeviceResponse (2,402 as base64url) 🧪.
6. **The crypto is cheap; the trust plumbing and the process are the work.** On one 8-vCPU box, verifying a 2-claim presentation takes a median
   **0.38 ms** (SD-JWT VC) and **0.33 ms** (mdoc), and a full in-process OpenID4VP round trip (signed request, wallet, encrypted response,
   verification) takes **1.7-1.9 ms** 🧪. A 1-million-entry status list with 1 % revoked is **13,950 bytes** compressed 🧪.
   What takes months is RP registration, access certificates, trusted lists, two formats, revocation in two flavours, and testing against
   real wallets.
7. **Login and KYC are different products.** Login needs a stable key with the fewest attributes; KYC needs AML attributes and evidence.
   The PID has **no universal stable identifier** (`personal_administrative_number` is optional) ✅ ([PID Rulebook](https://github.com/eu-digital-identity-wallet/eudi-doc-attestation-rulebooks-catalog/blob/main/rulebooks/pid/pid-rulebook.md)),
   and you may only request what you registered for that intended use ✅ ([Art. 5b(3)](https://eidas.pt/en/article-5b/)). In our lab,
   the evidence record we keep after KYC is 903 bytes against a 5,205-byte encrypted presentation that we don't store 🧪.

## 1. Words first

| Term | Meaning (short) | Where defined |
|---|---|---|
| **EUDI Wallet / Wallet Unit** | The app (plus its secure key storage) a person uses to hold and present attestations | eIDAS Art. 5a ✅; ARF |
| **PID** | Person identification data, issued by a PID Provider (Member State or mandated party) at assurance level high | CIR 2024/2977 ✅; [PID Rulebook](https://github.com/eu-digital-identity-wallet/eudi-doc-attestation-rulebooks-catalog/blob/main/rulebooks/pid/pid-rulebook.md) ✅ |
| **EAA / QEAA / PuB-EAA** | Electronic attestation of attributes; *qualified* EAA from a qualified trust service provider; EAA issued by or for a public body responsible for an authentic source | eIDAS Art. 3 and 45b-45f; CIR 2024/2977 |
| **WSCA / WSCD** | Wallet secure cryptographic application / device: where the holder's private keys live (secure element, eSE, HSM-backed remote) | ARF; amended CIR 2024/2977 says the PID `cnf` key comes from "a private key stored in the WSCD" ✅ |
| **WIA / WUA, KA** | Wallet instance (unit) attestation and key attestation: the wallet provider vouches for the app and for the key storage during *issuance* | CIR 2026/1731: WIA per OpenID4VCI Appendix E, KA per Appendix D ✅ |
| **Relying Party (RP) / Verifier** | The service that requests and verifies attributes; intermediaries acting for an RP *are* RPs and "shall not store data about the content of the transaction" | [Art. 5b(10)](https://eidas.pt/en/article-5b/) ✅ |
| **WRPAC** | Wallet-relying party **access certificate**: X.509 certificate the RP uses to authenticate itself to wallets | CIR 2025/848 ✅ |
| **WRPRC** | Wallet-relying party **registration certificate**: signed statement of what the RP registered (intended use, attributes); issued "where available" | CIR 2025/848 recitals ✅; ETSI TS 119 475 |
| **Trusted List / LoTE** | ETSI TS 119 612 Trusted Lists and ETSI TS 119 602 Lists of Trusted Entities: where trust anchors for PID providers, WRPAC providers, etc. are published | ARF v3.0.0 requires support for both ✅ |
| **OpenID4VP** | OAuth-based protocol for requesting and returning presentations | [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) ✅ |
| **DCQL** | Digital Credentials Query Language: the JSON query in an OpenID4VP request | OpenID4VP 1.0 section 6 ✅ |
| **HAIP** | OpenID4VC High Assurance Interoperability Profile: narrows OpenID4VCI/VP choices | [HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html) ✅ |
| **SD-JWT VC** | JWT-based credential with salted-hash selective disclosure | RFC 9901 + draft-ietf-oauth-sd-jwt-vc ✅ |
| **mdoc** | ISO/IEC 18013-5 mobile document: CBOR data, COSE signatures, a Mobile Security Object (MSO) with per-element digests | ISO/IEC 18013-5; 18013-7:2025 for online presentation |
| **KB-JWT / DeviceAuth** | Holder binding: proof that the presenter controls the key the issuer bound into the credential | RFC 9901 section 4.3 ✅; ISO/IEC 18013-5 |

## 2. Why now: the legal timeline (dated)

| Date | What | Status |
|---|---|---|
| 11 Apr 2024 | Regulation (EU) **2024/1183** (eIDAS 2.0, "European Digital Identity Framework") adopted, amending Regulation (EU) No 910/2014 | ✅ [Publications Office](https://op.europa.eu/en/publication-detail/-/publication/459993a1-068e-11ef-a251-01aa75ed71a1/) |
| 30 Apr / 20 May 2024 | Published in the OJ / entered into force | 🟠 [secondary summary](https://nhimg.org/eidas-2-european-digital-identity-guide), consistent with the 20-day rule |
| 28 Nov 2024 (OJ 4 Dec 2024) | Core implementing regulations: **2024/2977** (PID and EAA), **2024/2979** (integrity and core functionalities), **2024/2980** (notifications), **2024/2982** (protocols and interfaces) | ✅ [CIR 2024/2982](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202402982) lists the four; 2024/2981 (certification, the Art. 5c(6) act) 🟠 |
| 24 Dec 2024 | Those acts enter into force (20th day after publication) | derived from the OJ date |
| 6 May 2025 (OJ 7 May 2025) | Second batch, including **2025/846** (cross-border identity matching), **2025/847** (security breaches), **2025/848** (registration of wallet-relying parties), **2025/849** (list of certified wallets) | ✅ [2025/848](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500848), [2025/846](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500846), [2025/847](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500847), [2025/849](https://op.europa.eu/en/publication-detail/-/publication/6cc3a1f7-2adb-11f0-8a44-01aa75ed71a1/language-en) |
| 10 Jul 2025 | OpenID4VP 1.0 Final (79 approve, 2 object, 17 abstain) | ✅ [OIDF](https://openid.net/openid-for-verifiable-presentations-1-0-final-specification-approved/) |
| Nov 2025 | RFC 9901 (SD-JWT) published | ✅ [RFC Editor](https://www.rfc-editor.org/info/rfc9901/) |
| 29 Dec 2025 | HAIP 1.0 Final | ✅ [OIDF](https://openid.net/openid4vc-high-assurance-interoperability-profile-haip-1-0-final-specification-approved/) |
| 15 Jul 2026 (OJ 22 Jul 2026) | **CIR 2026/1731** amends 2024/2977, 2979, 2980 and 2982 "as regards applicable standards and specifications"; 2026/1730 and 2026/1735 amend other acts in the same package | ✅ [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731), [ARF v3.0.0 release notes](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases) |
| 23 Jul 2026 | **ARF v3.0.0** released (aligned with the amending acts; adds LoTE support, Relying Party Services, a Functional Conformance Assessment Framework at conformance.eudi.dev) | ✅ [GitHub release](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases) |
| 1 Oct 2026 | Keycloak 26.8.0 ships an experimental OpenID4VP verifier (`oid4vc-vp`) | ✅ [release notes](https://github.com/keycloak/keycloak/blob/main/docs/documentation/release_notes/topics/26_8_0.adoc); date 🟠 |
| 4 Dec 2026 | W3C Digital Credentials API: still a **Working Draft** (Federated Identity WG) | ✅ [W3C](https://www.w3.org/TR/digital-credentials/) |
| 15 Dec 2026 | Token Status List draft -22; IESG state "RFC Ed Queue" | ✅ [datatracker](https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/) |
| **24 Dec 2026** | Every Member State must provide at least one wallet (Art. 5a(1)) | ✅ rule; date derived |
| 2 Jan 2027 | Germany's planned wallet launch | 🔮 🟠 [eID Easy](https://www.eideasy.com/blog/eu-digital-identity-wallets-december-2026) |
| 10 Jul 2027 | AMLR (Regulation (EU) 2024/1624) applies: single EU customer-due-diligence rulebook | 🟠 [summary](https://stackgo.io/regulations/eu-aml-package/amlr-customer-due-diligence/) |
| **24 Dec 2027** | Private RPs under Art. 5f(2) must accept wallets on the user's request | ✅ rule; date derived |
| within 24 months after deployment | Commission assesses demand, availability and usability (Art. 5f(5)) | ✅ rule; 🔮 outcome |

**What an RP must do, by law, today.** Nothing technical is due before 24 Dec 2027 for most private RPs. But Art. 5b says an RP that
*intends* to rely on wallets "shall register in the Member State where it is established", giving at least its identity, contact details
and "the intended use ... including an indication of the data to be requested", and "shall not request users to provide any data other than"
that ✅ ([Art. 5b(1)-(3)](https://eidas.pt/en/article-5b/)). RPs must identify themselves to the user (5b(8)), are responsible for authenticating
and validating the PID/EAA they request (5b(9)), and "shall not refuse the use of pseudonyms, where the identification of the user is not
required by Union or national law" ✅. The wallet itself must let the user ask an RP for erasure under GDPR Art. 17 and report an RP to the
data protection authority for "an allegedly unlawful or suspicious request for data" ✅ (Art. 5a(5)(a)(ix)-(x), read on
[EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401183)).

**Why the ask lands now.** Banks, payment providers, telcos, insurers, mobility and health providers fall under Art. 5f(2) whenever SCA or
strong authentication is required by law or contract; VLOPs fall under 5f(3). Budget cycles for 2027 are being set now, two Member States
already have wallets in production (pre-certification), and the Large Scale Pilots already test payments and SCA (WE BUILD) ✅
([EC LSP page](https://ec.europa.eu/digital-building-blocks/sites/spaces/EUDIGITALIDENTITYWALLET/pages/694487808/What+are+the+Large+Scale+Pilot+Projects)).
Under AMLR, identity can be verified with electronic identification means at assurance level "substantial" or "high" ✅
([AMLR Art. 22(6)(b)](https://amlr.eu/article-22-identification-and-verification-of-the-identity-of-customers-and-beneficial-owners/)), and the
wallet is provided at assurance level high ✅ (Art. 5a(11)). That's the KYC angle.

**Member State rollout (secondary, 14 Dec 2026).** In production before certification: Denmark (AltID; added the health card on 3 Dec),
Italy (IT-Wallet). Public sandbox: France, Germany, Poland, Romania. Existing app being upgraded: Austria, Belgium, Croatia, Cyprus,
Greece, Hungary, Luxembourg, Portugal, Slovakia. Announced, restricted testing: the rest, including Spain, Netherlands, Ireland 🟠
([eID Easy](https://www.eideasy.com/blog/eu-digital-identity-wallets-december-2026)). Another tracker counts at least nine Member States with
a published date after 24 Dec 2026 🟠 ([eIDAS Pro, Oct 2026](https://eidas-pro.com/blog/eu-27-eudi-wallet-wrpac-status-october-2026)).
RP registrars: of 14 tracked Member States, 2 (Finland, Italy) had a registrar confirmed in an adopted national act 🟠
([EUDI Wallet RP Knowledge Base](https://eudiwalletrp.com/national-trackers/member-states/)).

**Large Scale Pilots.** Six in total; four have concluded (POTENTIAL, EWC, NOBID, DC4EU) and two started in 2025: APTITUDE (travel,
mobile vehicle registration) and WE BUILD (business and payments); about 550 companies and authorities in 26 Member States plus Norway,
Iceland and Ukraine ✅ ([EC](https://ec.europa.eu/digital-building-blocks/sites/spaces/EUDIGITALIDENTITYWALLET/pages/694487808/What+are+the+Large+Scale+Pilot+Projects),
[RIA](https://www.ria.ee/en/state-information-system/electronic-identity-eid-and-trust-services/eudi-wallet-projects)).

## 3. Architecture and roles

```
   PID Provider / (Q)EAA Provider                         Wallet Provider
   (signs credentials, runs status list)                 (certifies app + WSCD; WIA/KA at issuance)
            | OpenID4VCI (issuance)                              |
            v                                                    v
   +--------------------------------  Wallet Unit  ---------------------------------+
   |  PID: SD-JWT VC + mdoc, each bound to a WSCD key (cnf / deviceKey)              |
   +---------------------------------------------------------------------------------+
            ^  OpenID4VP request (signed with WRPAC, DCQL, nonce)     |  vp_token (encrypted)
            |                                                         v
   Relying Party / Verifier  ----registers with---->  National Registrar (WRPRC, public register)
            |                                          WRPAC Provider (access certificate)
            +--trusts--> Trusted Lists / LoTEs (PID providers, WRPAC providers, registrars, ...)
```

- **Issuer side.** PID Providers issue at assurance level high. Under the amended CIR 2024/2977, an SD-JWT VC PID must make "all claims ...
  selectively disclosable individually", use `nbf`/`exp` for technical validity, carry `cnf` with a key from the WSCD, and sign with
  `x5u` and `x5t#S256` in the protected header ✅ ([CIR 2026/1731](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731)).
  HAIP instead resolves issuer keys via `x5c` ✅ ([HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html)),
  so a robust verifier should handle both header styles (our lab implements `x5c` only).
- **Wallet / holder.** Keys live in a WSCA/WSCD. The wallet provider proves the app and key storage to *issuers* with a WIA (OpenID4VCI
  Appendix E) and key attestation (Appendix D), and must revoke those via Token Status Lists ✅ (CIR 2026/1731). An RP normally does *not* see the
  WIA in a presentation; it trusts the PID Provider, which checked the WIA before issuing.
  The amended CIR also obliges wallets to warn users when an RP requests the **portrait** (biometric data) ✅.
- **Relying Party.** Registers (Art. 5b), gets a WRPAC from a WRPAC provider, optionally a WRPRC, signs each request, verifies every
  credential (signature, trusted issuer, validity, holder binding, status), and keeps to its registered intended use.
- **Trust framework.** Member States notify PID providers, WRPAC providers, registrars and so on; the Commission compiles lists
  (for example the [compiled list of wallet providers](https://eidas.ec.europa.eu/efda/wallet/lists-of-trusted-entities/wallet-providers) on the
  eIDAS Dashboard ✅). ARF v3.0.0 requires wallets, RPs and issuers to retrieve trust anchors from both Trusted Lists (ETSI TS 119 612)
  and LoTEs (ETSI TS 119 602) ✅.

## 4. Protocols and credential formats

### 4.1 OpenID4VP 1.0 and HAIP

- **Request.** `response_type=vp_token`, a `dcql_query`, a `nonce`, and for signed requests a JAR with `typ` = `oauth-authz-req+jwt`
  ("Wallets MUST NOT process Request Objects where the typ ... is not present") ✅. Client identifier prefixes include `x509_san_dns`,
  `x509_hash`, `verifier_attestation`, `redirect_uri` and others ✅. **HAIP requires `x509_hash`**; the trust anchor "MUST NOT be included in the
  `x5c`" and the signing certificate "MUST NOT be self-signed" ✅.
- **Response.** `direct_post` or `direct_post.jwt` (encrypted) to a `response_uri`; over the browser API, `dc_api` / `dc_api.jwt` ✅.
  HAIP requires encryption with ECDH-ES on P-256; verifiers must support A128GCM and A256GCM ✅. The `vp_token` is a JSON object keyed by
  the DCQL credential query id, each with an array of presentations ✅.
- **Same-device, cross-device, browser API.** Same-device redirects to the wallet app; cross-device shows a QR code with `client_id` and
  `request_uri` and the wallet POSTs to `response_uri`; the W3C Digital Credentials API lets the browser/OS mediate. Over the DC API,
  the audience is the web origin: "The audience for the response (for example, the aud value in a Key Binding JWT) MUST be the Origin,
  prefixed with origin:" ✅. The CIR requires wallets to support a mediating API with *both* the HAIP DC API profile and ISO/IEC 18013-7
  Annex C, and notes that where the device's OS or browser doesn't support both "this requirement cannot be met" ✅
  ([CIR 2026/1731](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731)). Server retrieval from ISO 18013-5 is excluded ✅.
- **transaction_data** binds a presentation to a specific transaction (payments, SCA-style dynamic linking); wallets that don't
  support it MUST reject the request ✅. Ping Identity documents using it for PSD2/PSD3 dynamic linking 🟡
  ([Ping developer blog](https://developer.pingidentity.com/blog/dynamic-linking-for-eudi-wallet-payments-a-developer-guide-to-openid4vp/)).
- **verifier_info** carries "attestations about the Verifier", for example a registration certificate ✅. Whether a wallet uses it is up to the
  ecosystem profile.

### 4.2 DCQL vs Presentation Exchange

DCQL is the query language of OpenID4VP 1.0: `credentials` (each with `id`, `format`, `meta` such as `vct_values` or `doctype_value`,
`claims` with `path` and optional `values`, optional `claim_sets`) and optional `credential_sets` to express alternatives ✅. DIF Presentation
Exchange was used by earlier drafts; the final text doesn't mention it (0 occurrences in our fetch of the spec) ✅, and HAIP says
"The DCQL query and response MUST be used" ✅. HAIP also requires the `trusted_authorities` query by Authority Key Identifier (`aki`) ✅,
which lets an RP say "only credentials chaining to these anchors". **Practical upshot:** if your vendor or library still speaks Presentation
Exchange, it predates the final spec.

### 4.3 SD-JWT VC vs ISO/IEC 18013-5 mdoc

| | SD-JWT VC | ISO/IEC 18013-5 mdoc |
|---|---|---|
| Status | RFC 9901 (SD-JWT, Nov 2025) ✅ + draft-ietf-oauth-sd-jwt-vc-28, in RFC Editor queue ✅ | ISO/IEC 18013-5 (mDL); online presentation in ISO/IEC 18013-7:2025, referenced by the CIR ✅ |
| Encoding | JSON / JWS (base64url text) | CBOR / COSE (binary) |
| Selective disclosure | salted hashes of disclosures in `_sd` arrays, decoys allowed | salted per-element digests in the MSO `valueDigests` |
| Holder binding | `cnf.jwk` + KB-JWT (`typ` kb+jwt, `aud`, `nonce`, `iat`, `sd_hash`) ✅ | `deviceKeyInfo` + DeviceAuth signature over the SessionTranscript |
| Session binding in OpenID4VP | KB-JWT `aud` = client_id (or `origin:` over DC API), `nonce` | `OpenID4VPHandover` = SHA-256 of CBOR [client_id, nonce, jwkThumbprint or null, response_uri] ✅ |
| Type identifier | `vct`, for PID `urn:eudi:pid:1` (national extensions such as `urn:eudi:pid:de:1`) ✅ | docType / namespace `eu.europa.ec.eudi.pid.1` ✅ |
| Strength | web-native, easy to debug, many JSON libraries | proximity (NFC/BLE) heritage, compact, platform wallets support it |
| Weakness | larger on the wire; issuer header style varies | binary tooling, CBOR tags, fewer web developers know it |

**Dual-format burden for verifiers.** PID_01 requires PID Providers to issue both formats ✅; Italy's IT-Wallet spec says the PID "MUST be
provided in both SD-JWT VC and mdoc-CBOR data format" ✅ ([IT-Wallet docs](https://italia.github.io/eid-wallet-it-docs/versione-corrente/en/credential-data-model-pid.html)).
An RP may request either, but a browser or platform may only route one (see 4.6). So you implement two parsers, two holder-binding checks,
two status encodings and **one** internal vocabulary. The PID Rulebook says "the data identifiers in these tables are not necessarily the same as"
the attribute identifiers in mdoc or the claim names in SD-JWT VC ✅. In lab 5, the same person logs in once with each format and lands on the same
account only because we normalise both to one vocabulary 🧪.

**Measured (lab 2, same PID, same claims):** 🧪

| subset | SD-JWT VC + KB-JWT | mdoc DeviceResponse (CBOR) | mdoc as base64url |
|---|---|---|---|
| 2 claims (login) | 2,929 B | 1,801 B | 2,402 B |
| 7 claims (KYC) | 3,355 B | 2,305 B | 3,074 B |
| all 11 claims | 3,670 B | 2,699 B | 3,599 B |

Both include one ~500-byte DER issuer certificate. Verifying 2 claims: median 0.376 ms (SD-JWT VC) vs 0.334 ms (mdoc) on our box 🧪.

### 4.4 Holder binding: KB-JWT and DeviceAuth

Without holder binding, a copied credential is as good as the original. In SD-JWT, the KB-JWT "MUST" have `typ` `kb+jwt` and carries an
`sd_hash` over the issuer-signed JWT and the selected disclosures ✅ (RFC 9901 section 4.3), so a disclosure can't be added after signing
(lab 1 shows it rejected 🧪). OpenID4VP says that when `require_cryptographic_holder_binding` is true, "the Wallet MUST return an SD-JWT ... with a
Key Binding JWT" ✅. In mdoc, DeviceAuth signs `DeviceAuthentication` = ["DeviceAuthentication", SessionTranscript, DocType, DeviceNameSpacesBytes];
the OpenID4VP handover puts client_id, nonce and response_uri into that transcript ✅, so a response replayed into another session fails
(lab 2 and lab 3 🧪).

### 4.5 Revocation and status

- **What the law now says.** Short-lived attestations with validity of 24 hours or less need no revocation; otherwise PID and (Q)EAA providers
  use an *attestation status list* (Token Status List; the CIR cites draft -20) or an *attestation revocation list* (an identifier list) ✅.
  And: "Where a wallet-relying party needs to be able to verify the revocation status ... it shall support **both**" ✅
  ([CIR 2026/1731](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731)).
- **Token Status List.** The credential carries `status.status_list` = {`idx`, `uri`}; the verifier fetches a signed list
  (`typ` `statuslist+jwt`) with `bits` and a zlib-compressed `lst`; values 0x00 VALID, 0x01 INVALID, 0x02 SUSPENDED ✅
  ([draft -22](https://www.ietf.org/archive/id/draft-ietf-oauth-status-list-22.html)). Fetching the whole list gives **herd privacy**: the issuer does
  not learn which credential is checked ✅. Issuers are "RECOMMENDED to choose non-sequential, pseudo-random or random indices" and use decoy
  entries ✅. HAIP: the `status` claim, if present, "MUST contain `status_list`" ✅.
- **Certificates.** Issuer and RP certificates are revoked the X.509 way (CRL/OCSP) and by removal from trusted lists; a revoked issuer key
  invalidates everything it signed (lab 4 🧪).
- **Size (lab 4, random revocations, zlib level 9)** 🧪: 100,000 credentials at 1 % revoked = 1,420 B; 1,000,000 at 1 % = 13,950 B; at 5 % = 45,066 B;
  decode plus lookup under 1 ms. Our lab reproduces both spec test vectors (`eNrbuRgAAhcBXQ` -> b9a3, `eNo76fITAAPfAgc` -> c944f9) 🧪.

### 4.6 Browsers and platforms (Digital Credentials API)

- W3C Digital Credentials: Working Draft, 4 Dec 2026 ✅ ([W3C](https://www.w3.org/TR/digital-credentials/)).
- Chrome: presentation "shipped in Chrome 141"; issuance enabled by default in Chrome 155; on Android the request goes to Credential Manager ✅
  ([Chrome blog, 23 Oct 2026](https://developer.chrome.com/blog/digital-credentials-api-issuance)).
- Safari: "Starting in Safari 26 on macOS 26, iOS 26, and iPadOS 26" websites can request mobile IDs from Apple Wallet and third-party wallets ✅
  ([WebKit](https://webkit.org/blog/17431/online-identity-verification-with-the-digital-credentials-api/)); reported as mdoc-only (`org-iso-mdoc`),
  with OpenID4VP behind a disabled flag 🟠 ([Corbado](https://www.corbado.com/blog/digital-credentials-api)).
- Firefox: Mozilla's standards position regards the proposal as **negative** ✅ ([mozilla/standards-positions#1003](https://github.com/mozilla/standards-positions/issues/1003)).
- MATTR says its web SDK offers `org-iso-mdoc` and `openid4vp-v1-unsigned` so Android and iOS wallets can answer the same request 🟡
  ([MATTR Learn](https://learn.mattr.global/docs/verification/remote-web-verifiers/dc-api/overview)).

**Upshot:** for a web RP in 2027, "one protocol, one format" won't reach every user. Plan for OpenID4VP + SD-JWT VC, OpenID4VP + mdoc, and
ISO 18013-7 Annex C over the DC API, with a QR cross-device fallback.

### 4.7 Unlinkability, selective disclosure, ZKP

Selective disclosure hides *values*, not *the credential*: the same issuer signature, salts and holder key appear every time, so two RPs
can correlate the same user. The ARF answers with batch issuance (several copies with different keys, each shown to one RP) and
once-only / short-lived attestations ✅ ([ARF privacy discussion](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/main/docs/discussion-topics/a-privacy-risks-and-mitigations.md),
[Topic B batch issuance](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/discussions/354)). Zero-knowledge proofs
are a separate ARF discussion topic (Topic G) ✅ ([eudi.dev](https://eudi.dev/1.6.0/discussion-topics/g-zero-knowledge-proof/)), not a requirement
an RP must support today ❌ [Unverified for the final legal text]. Our labs show why decoys and random status indices matter but do not
implement ZKP.

## 5. Login vs KYC: architecture patterns

| | Login ("sign in with my wallet") | KYC / onboarding ("prove who you are") |
|---|---|---|
| Legal hook | Art. 5f(2) if SCA/strong auth is required; 5f(3) for VLOPs | AMLR Art. 22 identification; eID at LoA substantial/high accepted (22(6)(b)) ✅ |
| Attributes | as few as give a stable key: issuing country + PAN if present, else name + birth date | names, date and place of birth, nationality, address (lab 5 set) |
| Output to the app | an OIDC ID token with a pairwise `sub`, `acr`, `amr` - no PID attributes | a KYC evidence record + verified attributes in your customer master |
| Frequency | every session (or step-up) | once, plus refresh on expiry or risk |
| Hard parts | account linking, recovery, weak keys, phishing-resistant fallback | evidence retention vs data minimisation, mapping to CDD fields, liability |

**Broker pattern (most teams).** Put the OpenID4VP verifier behind your IdP as an external identity provider: Keycloak 26.8.0 can "act as an
OID4VP verifier" (experimental, disabled by default) ✅ ([release notes](https://github.com/keycloak/keycloak/blob/main/docs/documentation/release_notes/topics/26_8_0.adoc));
for Auth0/Okta and Amazon Cognito we found no first-party OpenID4VP verifier, so you federate them with a verifier service over OIDC
❌ [Unverified: absence of first-party support]. Apps keep speaking OIDC; only the broker knows about wallets.

**Account key.** The PID has no universal identifier; `personal_administrative_number` is optional and Member-State specific ✅
([PID Rulebook](https://github.com/eu-digital-identity-wallet/eudi-doc-attestation-rulebooks-catalog/blob/main/rulebooks/pid/pid-rulebook.md)), and the
rulebook says a user "is allowed to refuse to present a mandatory attribute" ✅. Lab 5 derives a pairwise, salted HMAC: strong when PAN is
present, weak (names + birth date + country) otherwise, and asks for a step-up on a weak match 🧪. Names change (marriage), transliterations
differ, and twins share birth dates; link once, then use your own long-lived authenticator (passkey) or issue your own account EAA.
CIR 2025/846 (cross-border identity matching) addresses *public sector* matching ✅ (title), not your customer database.

**Recovery.** Losing the phone means losing the wallet keys. A wallet is a great *re-proofing* tool for account recovery, but don't make
it the only way into an account (and Art. 5f(2) only obliges acceptance "upon the voluntary request of the user" ✅).

**KYC evidence vs data minimisation.** GDPR wants the minimum; AMLR Art. 77 wants obliged entities to retain "a copy of the documents and
information obtained in the performance of customer due diligence ..., including information obtained through electronic identification means"
✅ ([Art. 77 text](https://www.springlex.eu/en/packages/aml/amlr-regulation/article-77/)), normally for five years after the end of the business
relationship 🟠 (same page's summary). Lab 5 keeps the AML attribute set plus proof metadata (issuer certificate fingerprint, format, status at
verification time, SHA-256 of the presentation) and does **not** store the raw presentation: 903 B kept vs 5,205 B received 🧪. Whether a hash
plus attributes is "a copy" for your supervisor is a legal question ❌ [Unverified]; decide it with compliance before you build.

## 6. Relying Party onboarding and governance

1. **Register** with the registrar of your Member State of establishment (Art. 5b(1)) ✅. CIR 2025/848 asks Member States to run national
   registers with human- and machine-readable interfaces and publish registration policies ✅; RPs declare entitlements and whether they intend
   to rely on electronic identification of natural persons ✅ (recitals 5-6).
2. **Declare intended use and attributes**; you "shall not request ... any data other than" that ✅ (Art. 5b(3)). Plan one intended use per purpose
   (login, KYC, age check) because the wallet compares requests with the registration.
3. **Access certificate (WRPAC).** Required to identify to wallet units; common requirements in the Annex of CIR 2025/848 ✅. This is the X.509
   certificate behind `x509_hash`.
4. **Registration certificate (WRPRC).** Issued "where available" ✅; the consolidated Annex V references ETSI TS 119 475 V1.2.1 (2026-03) 🟠
   ([LawPlayer consolidated text](https://lawplayer.com/eu/article/32025R0848/anx_V)). If your Member State issues them, wallets can check
   over-asking locally; if not, they check against the public register.
5. **Intermediaries.** A SaaS verifier or IDV vendor acting for you is itself an RP and "shall not store data about the content of the
   transaction" ✅ (Art. 5b(10)). Read your vendor's data processing terms with that sentence in mind.
6. **Sandbox and conformance.** Germany runs a public sandbox with a registrar issuing access and registration certificates ✅
   ([EUDI DE developer guide](https://bmi.usercontent.opencode.de/eudi-wallet/developer-guide/rp/guide/presentation/registrar_certificate_usage/));
   the ARF's Functional Conformance Assessment Framework publishes test cases at conformance.eudi.dev ✅ (ARF v3.0.0 notes).

## 7. Pitfalls, risks and open gaps (late 2026)

- **No certified wallets yet** on the Commission list 🟠; early production wallets are pre-certification 🟠. Design for "national wallet X
  behaves slightly differently" for 2027.
- **Dual format, dual revocation, dual header style.** Two credential formats ✅, status list *and* identifier list ✅, `x5c` (HAIP) *and*
  `x5u`/`x5t#S256` (CIR for PID) ✅. Each pair doubles your test matrix.
- **Browser/OS fragmentation.** Chrome ships the DC API, Safari ships an mdoc path, Firefox is negative ✅; the CIR itself foresees
  non-conformity when the OS can't support both protocols ✅.
- **Registrar readiness.** Few national registrars confirmed in law by late 2026 🟠; production WRPACs may lag your project plan 🔮.
- **Interoperability.** Lissi reports 289 tests (200 as verifier with 28 wallets) in an interop event 🟡
  ([Lissi](https://www.lissi.id/blog/eudi-wallet-interoperability-launchpad)); treat vendor interop claims as a starting point and run your own
  matrix against national sandboxes.
- **Spec churn.** SD-JWT VC and Token Status List are in the RFC Editor queue ✅ (stable, but numbers pending); the CIR cites a specific TSL draft
  (-20) ✅ while the IETF is at -22 ✅. Pin versions and watch the consolidated CIRs.
- **Over-asking.** The easiest way to get your request refused by a wallet (lab 3) or reported to a DPA (Art. 5a) is to ask for more than you
  registered.
- **Replay and phishing.** Nonce, state, `aud`/origin binding and response encryption are mandatory in practice; lab 3 shows two replay
  variants failing 🧪. Cross-device QR flows remain exposed to relay phishing; the DC API's origin binding helps.
- **Treating the wallet as login only.** The value is in KYC, age and attribute proofs; the cost is in governance.

## 8. What we measured 🧪 (21 Dec 2026)

Environment: Python 3.13.5, cryptography 51.0.1, cbor2 6.3.0, pytest 9.2.0, Linux x86_64, 8 vCPU (Intel Xeon), no network; numbers from
`workshop/results/summary.json` (fresh venv via `run_all.sh`). All keys and certificates are demo values; timings are single-process medians.

| Lab | What | Result |
|---|---|---|
| 1 SD-JWT VC | issue / present / verify (2 claims) / verify (all) | 0.152 / 0.120 / 0.376 / 0.412 ms median; credential 3,375 B, 11 disclosures |
| 1 | attacks rejected | tampered disclosure, foreign KB key, stripped KB, wrong aud, wrong nonce, appended disclosure, rogue issuer: 7 of 7 |
| 2 mdoc | issue / present / verify (2) / verify (all) | 0.100 / 0.051 / 0.334 / 0.361 ms; credential 2,491 B CBOR |
| 2 | attacks rejected | tampered element, replay into another session, cloned key, rogue issuer: 4 of 4 |
| 3 OpenID4VP | JAR / encrypted response | 5,258 B JAR; response 4,727 B (SD-JWT VC) / 4,133 B (mdoc) |
| 3 | round trip (request + wallet + verify) | 1.838 ms (SD-JWT VC) / 1.728 ms (mdoc) median of 100 |
| 3 | rejected | double post, old vp_token in new transaction, over-asking, unknown WRPAC CA, foreign registration cert, DCQL no-match: 6 of 6 |
| 4 trust + status | chain validation | 0.084 ms median of 500; rogue, expired and CRL-revoked issuer rejected |
| 4 | status list | 1 M entries at 1 % revoked: 13,950 B; at 0.1 %: 2,221 B; decode+lookup <= 0.78 ms; 0 extra fetches in 50 checks within ttl |
| 5 login/KYC | login round trip incl. status + gate | 1.853 ms median; same account across formats; evidence 903 B vs 5,205 B presentation |
| tests | pytest | 40 passed in 2.01 s |

## 9. Consensus vs disputed

- **Consensus:** OpenID4VP 1.0 + DCQL + HAIP; SD-JWT VC and mdoc both stay; X.509-based trust for issuers and RPs; Token Status Lists;
  RP registration with declared intended use.
- **Disputed or moving:** how much the browser/OS layer should mediate (Mozilla negative ✅); whether ZKP becomes mandatory ❌; whether
  registration certificates will be universal (optional "where available" ✅); how fast certified wallets appear 🔮; how AML supervisors
  will treat wallet-based evidence ❌.

## 10. Open items / not verified here ❌

- Exact OJ publication and entry-into-force dates of CIR 2024/2981 (certification) - we rely on secondary summaries.
- Whether every national PID Provider issues both formats in production (ARF PID_01 requires it ✅; actual deployments ❌).
- Final ETSI TS 119 475 wire format of registration certificates (our lab uses a simplified, clearly labelled JWT).
- First-party OpenID4VP support in Auth0/Okta, Amazon Cognito, Microsoft Entra.
- Fee levels and lead times of national registrars and WRPAC providers.

## Sources (accessed 2026-12-21)

Law and Commission ✅:
[Regulation (EU) 2024/1183 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401183) ·
[Publications Office record](https://op.europa.eu/en/publication-detail/-/publication/459993a1-068e-11ef-a251-01aa75ed71a1/) ·
[Art. 5a](https://eidas.pt/en/article-5a/) · [Art. 5b](https://eidas.pt/en/article-5b/) · [Art. 5f](https://eidas.pt/en/article-5f/) (unofficial EUR-Lex text mirror) ·
[CIR 2024/2982](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202402982) ·
[CIR 2024/2977 (PDF)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202402977) ·
[CIR 2025/846](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500846) ·
[CIR 2025/847](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500847) ·
[CIR 2025/848](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202500848) ·
[CIR 2025/849](https://op.europa.eu/en/publication-detail/-/publication/6cc3a1f7-2adb-11f0-8a44-01aa75ed71a1/language-en) ·
[CIR 2026/1731](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601731) ·
[EC: EUDI Regulation](https://digital-strategy.ec.europa.eu/en/policies/eudi-regulation) ·
[EC: Large Scale Pilots](https://ec.europa.eu/digital-building-blocks/sites/spaces/EUDIGITALIDENTITYWALLET/pages/694487808/What+are+the+Large+Scale+Pilot+Projects) ·
[eIDAS Dashboard: wallet providers list](https://eidas.ec.europa.eu/efda/wallet/lists-of-trusted-entities/wallet-providers) ·
[AMLR Art. 22](https://amlr.eu/article-22-identification-and-verification-of-the-identity-of-customers-and-beneficial-owners/) ·
[AMLR Art. 77](https://www.springlex.eu/en/packages/aml/amlr-regulation/article-77/)

ARF and reference implementation ✅:
[ARF releases (v3.0.0, 23 Jul 2026)](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases) ·
[ARF site v3.0.0](https://eu-digital-identity-wallet.github.io/eudi-doc-architecture-and-reference-framework/3.0.0/) ·
[PID Rulebook](https://github.com/eu-digital-identity-wallet/eudi-doc-attestation-rulebooks-catalog/blob/main/rulebooks/pid/pid-rulebook.md) ·
[Discussion topic V (PID_01)](https://eu-digital-identity-wallet.github.io/eudi-doc-architecture-and-reference-framework/1.7.0/discussion-topics/v-pid-rulebook/) ·
[Discussion topic A (privacy)](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/main/docs/discussion-topics/a-privacy-risks-and-mitigations.md) ·
[Topic G (ZKP)](https://eudi.dev/1.6.0/discussion-topics/g-zero-knowledge-proof/) ·
[eudi-srv-web-verifier-endpoint-23220-4-kt](https://github.com/eu-digital-identity-wallet/eudi-srv-web-verifier-endpoint-23220-4-kt) ·
[eudi-web-verifier](https://github.com/eu-digital-identity-wallet/eudi-web-verifier) ·
[EUDI DE developer guide](https://bmi.usercontent.opencode.de/eudi-wallet/developer-guide/rp/guide/presentation/registrar_certificate_usage/) ·
[IT-Wallet PID data model](https://italia.github.io/eid-wallet-it-docs/versione-corrente/en/credential-data-model-pid.html)

Standards ✅:
[OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) ·
[OpenID4VP final approval](https://openid.net/openid-for-verifiable-presentations-1-0-final-specification-approved/) ·
[HAIP 1.0](https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html) ·
[HAIP final approval](https://openid.net/openid4vc-high-assurance-interoperability-profile-haip-1-0-final-specification-approved/) ·
[RFC 9901](https://www.rfc-editor.org/rfc/rfc9901.html) ·
[draft-ietf-oauth-sd-jwt-vc](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) ·
[draft-ietf-oauth-status-list-22](https://www.ietf.org/archive/id/draft-ietf-oauth-status-list-22.html) ·
[W3C Digital Credentials](https://www.w3.org/TR/digital-credentials/) ·
[Chrome: DC API issuance](https://developer.chrome.com/blog/digital-credentials-api-issuance) ·
[WebKit: DC API](https://webkit.org/blog/17431/online-identity-verification-with-the-digital-credentials-api/) ·
[Mozilla standards position #1003](https://github.com/mozilla/standards-positions/issues/1003) ·
[Keycloak 26.8.0 release notes](https://github.com/keycloak/keycloak/blob/main/docs/documentation/release_notes/topics/26_8_0.adoc)

Secondary 🟠: [eID Easy, 14 Dec 2026](https://www.eideasy.com/blog/eu-digital-identity-wallets-december-2026) ·
[EUDI-Wallet Tracker](https://eudi-tracker.eu/en) · [EUDI Wallet RP Knowledge Base](https://eudiwalletrp.com/national-trackers/member-states/) ·
[eIDAS Pro, Oct 2026](https://eidas-pro.com/blog/eu-27-eudi-wallet-wrpac-status-october-2026) ·
[Biometric Update, 18 Nov 2026](https://www.biometricupdate.com/202611/eudi-wallets-on-track-for-uneven-launch-and-hesitant-relying-parties) ·
[Corbado: DC API support](https://www.corbado.com/blog/digital-credentials-api) ·
[LawPlayer: CIR 2025/848 Annex V](https://lawplayer.com/eu/article/32025R0848/anx_V) ·
[nhimg eIDAS 2.0 guide](https://nhimg.org/eidas-2-european-digital-identity-guide) ·
[stackgo AMLR CDD](https://stackgo.io/regulations/eu-aml-package/amlr-customer-due-diligence/) ·
[RIA: EUDI wallet projects](https://www.ria.ee/en/state-information-system/electronic-identity-eid-and-trust-services/eudi-wallet-projects)

Vendor 🟡: see `comparison.md` section 3 for each vendor page.
