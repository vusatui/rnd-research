# EUDI Wallet integration: approaches and tools compared (as of 2026-12-21)

> **General information, not legal advice.** Legend as in `research.md`: ✅ [Verified] on a primary page or our own run, 🟡 [Vendor claim],
> 🟠 [Secondary source], 🔮 [Forecast], ❌ [Unverified], 🧪 [Measured] in our workshop.
> We **ran** only our own Python verifier (cryptography 51.0.1, cbor2 6.3.0). Every product and library below is described from its public
> documentation or repository and was **not tested** by us. Nothing here rates a vendor; offers and prices change.

## 1. Five questions behind "accept EUDI Wallet for login and KYC"

| Question the business really asks | What decides it | What we found |
|---|---|---|
| Do we have to? By when? | Art. 5f(2) strong-authentication trigger, 5f(3) VLOPs, size exemption | private RPs: 24 Dec 2027 (36 months after the 24 Dec 2024 acts) ✅ rule, date derived; wallets due 24 Dec 2026 ✅ |
| Can our users actually present one? | national rollout, browser/OS support | 2 national wallets in production pre-certification, 0 certified 🟠; Chrome yes, Safari mdoc path, Firefox negative ✅ |
| What do we have to build? | OpenID4VP + HAIP, two formats, trust lists, status, registration | crypto is sub-millisecond 🧪; the work is trust plumbing, two formats, registration, testing |
| Login or KYC? | stable key vs AML attribute set and evidence | no universal identifier in the PID ✅; evidence record 903 B vs 5,205 B presentation 🧪 |
| Build, broker or buy? | team skills, number of flows, regulatory exposure | section 5 |

## 2. Integration approaches

| Approach | How it works | Strengths | Weaknesses | Our evidence |
|---|---|---|---|---|
| **Build your own verifier** (EC reference implementation or open-source libraries) | you run the OpenID4VP endpoint, hold the WRPAC key, verify SD-JWT VC and mdoc, check status and trust lists | full control of data flows (Art. 5b(10) is your problem, not a vendor's); no per-check fee; deep debugging | you own two formats, two revocation mechanisms, trust-list ingestion, browser/OS quirks, conformance and upgrades | workshop labs 1-5 🧪 (a teaching verifier, not production) |
| **Identity broker / IdP plugin** (Keycloak OID4VP, a verifier behind Auth0/Cognito/Entra as external OIDC IdP) | your IdP gets an "EUDI Wallet" button; apps keep receiving OIDC tokens | apps don't change; one place for policy and account linking; fits SSO and step-up | Keycloak's verifier is experimental ✅; other IdPs need a separate verifier ❌; KYC evidence still needs a home | lab 5 shows the broker output (pairwise `sub`, `acr`, `amr`) 🧪 |
| **Managed EUDI verifier / KYC SaaS** | vendor runs the verifier (often "connector" or "gateway"), you get webhooks or OIDC | fastest start; vendor tracks specs, wallets and certificates; often bundles fallback IDV methods | vendor is an intermediary RP: "shall not store data about the content of the transaction" ✅; lock-in; per-transaction pricing; still your registration and intended use | not tested |
| **Hybrid** | SaaS for KYC onboarding, own or broker verifier for daily login | KYC complexity bought, login latency and data kept in-house | two integrations | not tested |

## 3. Managed offers and products (as claimed)

| Vendor | What it says it offers for EUDI | Source |
|---|---|---|
| Signicat | EUDI Wallet in its eID Hub, integration guides 🟡 | [docs](https://developer.signicat.com/docs/eid-hub/identity-wallets/eudi-wallet/) |
| IDnow | "connects the EU Digital Identity Wallet to the onboarding and authentication systems you already run" 🟡 | [IDnow](https://idnow.io/solutions/identity-verification/eudi-identity-wallets/) |
| Lissi | EUDI Wallet Connector (verifier and issuer); interop report: 200 verifier test cases with 28 wallets 🟡 | [connector](https://www.lissi.id/eudi-wallet-connector), [interop](https://www.lissi.id/blog/eudi-wallet-interoperability-launchpad) |
| Scytáles | Scytales Connector acting as OIDC identity provider for wallet verification; a WordPress plugin uses it 🟡 | [plugin readme](https://plugins.svn.wordpress.org/scytales-wallet-verification/trunk/readme.txt), [Scytáles](https://www.scytales.com) |
| Verimi | "EUDI Wallet Gateway" 🟡 | [Verimi](https://verimi.de/en/the-eudi-wallet-gateway-2/) |
| walt.id | Verifier (open-source community stack and enterprise); formats `dc+sd-jwt`, `mso_mdoc`, ISO/IEC 23220 🟡 | [docs](https://docs.walt.id/verifier), [repo](https://github.com/walt-id/waltid-identity) (v1.3.2, 18 Dec 2026 ✅) |
| MATTR | MATTR VII verifier and web SDK over the DC API with `org-iso-mdoc` and `openid4vp-v1-unsigned` 🟡 | [MATTR Learn](https://learn.mattr.global/docs/verification/remote-web-verifiers/dc-api/overview) |
| SpruceID | Rust OpenID4VP 1.0 library with a verifier type 🟡 | [spruceid/openid4vp](https://github.com/spruceid/openid4vp) |
| Ping Identity (incl. former ForgeRock) | developer guidance on OpenID4VP `transaction_data` for payment dynamic linking 🟡; product scope for EUDI ❌ | [Ping developer blog](https://developer.pingidentity.com/blog/dynamic-linking-for-eudi-wallet-payments-a-developer-guide-to-openid4vp/) |
| Procivis | Procivis One: verify SD-JWT VC from an EUDI Wallet via OID4VP 🟡 | [docs](https://docs.procivis.ch/desk/verify-sd-jwt-vc-eudi) |
| Truvity | EUDIW connector with mdoc credential types and certificate handling 🟡 | [docs](https://docs.truvity.com/eudiw-connector/how-to-guides/mdoc-credential-types) |
| Sumsub | EUDI Wallet verification page 🟡 | [Sumsub](https://sumsub.com/eudi-wallet/) |

Questions to ask any vendor: which national wallets have you tested in production (not sandbox)? Both formats and both revocation
mechanisms? `x5c` and `x5u` issuer headers? DC API (`openid4vp-v1-signed`/`unsigned`, `org-iso-mdoc`) and QR fallback? Who holds the WRPAC
private key? What do you store, for how long, and how does that square with Art. 5b(10)? Can you export KYC evidence in a form your AML
compliance accepts?

## 4. Credential formats

| Dimension | SD-JWT VC | ISO/IEC 18013-5 mdoc |
|---|---|---|
| Wire format | JWS compact + `~`-separated disclosures + KB-JWT (text) | CBOR DeviceResponse, COSE_Sign1 (binary; base64url inside `vp_token`) |
| Selective disclosure | per-claim salted hashes in `_sd`, decoys allowed ✅ | per-element salted digests in the MSO ✅ |
| Crypto (HAIP minimum) | ES256 ✅ | ES256 (COSE -7 or -9) ✅ |
| Holder binding | `cnf.jwk` + KB-JWT (`aud`, `nonce`, `sd_hash`) ✅ | deviceKey + DeviceAuth over SessionTranscript (OpenID4VPHandover) ✅ |
| Standard status | RFC 9901 ✅; SD-JWT VC in RFC Editor queue ✅ | ISO/IEC 18013-5; 18013-7:2025 for online ✅ |
| Online vs proximity | online-first | proximity heritage (NFC/BLE) plus online via 18013-7 / OpenID4VP |
| Browser routes | OpenID4VP over DC API (Chrome) ✅ | `org-iso-mdoc` over DC API (Safari, Chrome) ✅/🟠 |
| Size, 2 claims (our PID) | 2,929 B 🧪 | 1,801 B CBOR / 2,402 B base64url 🧪 |
| Size, 11 claims | 3,670 B 🧪 | 2,699 B / 3,599 B 🧪 |
| Verify, 2 claims (median) | 0.376 ms 🧪 | 0.334 ms 🧪 |
| Library maturity (our reading) | many JSON/JOSE stacks; RFC-level libraries in JS, Kotlin, Python, Rust | fewer stacks; EC Kotlin/Swift libs, Multipaz, pyMDOC-CBOR, vendor SDKs |
| Pitfalls | issuer header `x5c` vs `x5u`/`x5t#S256` ✅; claim paths for nested objects | CBOR tag 24 and date tags, digests over the *tagged* bytes, transcript construction |

## 5. Open-source verifier stacks and SDKs (repository facts, not tested)

| Stack | Language | Latest release seen | Notes |
|---|---|---|---|
| EC reference verifier endpoint (`eudi-srv-web-verifier-endpoint-23220-4-kt`) | Kotlin | v0.12.3, 18 Dec 2026 ✅ | the repo name includes `-23220-4-`; pairs with the `eudi-web-verifier` UI (v0.13.0) ✅ |
| `eudi-lib-jvm-openid4vp-kt` / `eudi-lib-jvm-sdjwt-kt` | Kotlin/JVM | both v1.0.0, 4 Dec 2026 ✅ | EC libraries for OpenID4VP and SD-JWT |
| walt.id identity | Kotlin | v1.3.2, 18 Dec 2026 ✅ | community stack is open source 🟡 |
| Credo (OpenWallet Foundation) | TypeScript | v0.7.5, 18 Nov 2026 ✅ | agent framework with OpenID4VC modules 🟡 |
| Multipaz (OpenWallet Foundation) | Kotlin Multiplatform | 0.103.0, 11 Dec 2026 ✅ | mdoc/ISO 18013 heritage 🟡 |
| SpruceID openid4vp | Rust | ❌ release not checked | "Rust implementation of ... OID4VP 1.0" 🟡 |
| pyMDOC-CBOR (IdentityPython) | Python | 1.5.0, 1 Dec 2026 ✅ | mdoc issue/verify |
| sd-jwt-python (OWF Labs) | Python | GitHub release v0.10.4, Feb 2024 ✅ | reference implementation used for the SD-JWT spec examples ✅; check for newer PyPI versions |
| @sd-jwt/core | TypeScript | 0.25.1, Nov 2026 🟠 | describes itself as RFC 9901 core library 🟡 |
| Keycloak `oid4vc-vp` | Java | 26.8.0 ✅ | experimental, disabled by default ✅ |
| adorsys keycloak-oid4vp-plugin | Java | ❌ not checked | OpenID4VP 1.0 verifier as Keycloak plugin 🟡 |
| pac4j OpenID4VP client | Java | ❌ not checked | DCQL queries and user profiles 🟡 ([docs](https://www.pac4j.org/docs/clients/openid4vp-advanced.html)) |
| Sphereon SSI SDK | TypeScript | ❌ not checked | listed in the brief; current EUDI status not verified |
| This workshop | Python | n/a | teaching code: real crypto, simplified registration certificate, no OS/browser integration |

## 6. Decision matrix: when to build vs broker vs buy

| Your situation | Build | Broker | Buy | Why |
|---|---|---|---|---|
| Bank/PSP with in-house IAM team, many apps, strict data residency | ◐ verifier core | ● | ◐ for KYC onboarding | apps stay on OIDC; keep login data in-house; buy KYC breadth while wallets settle |
| Mid-size regulated RP (insurer, telco), one or two flows, needs it by Dec 2027 | ○ | ◐ | ● | vendor tracks wallets, formats and certificates; you still register and own intended use |
| Identity/IDV vendor or platform (you *are* the intermediary) | ● | ○ | ○ | it's your product; Art. 5b(10) storage limits apply to you |
| Public sector service (already under 5f(1)) | ◐ | ● | ◐ | national eID broker or reference stack; often national guidance exists |
| VLOP (5f(3)) | ● | ● | ○ | scale and "minimum data necessary" favour owning the verifier behind the IdP |
| Startup testing demand, not obliged (micro/small exempt) | ○ | ○ | ● | pilot with a SaaS; revisit when wallets are certified |
| Age or attribute checks only (no identity) | ◐ | ◐ | ● | request one attribute; avoid PID; consider separate attestations |

● good fit · ◐ partial / for some parts · ○ poor fit. Our opinion from the evidence above, not a vendor ranking.

**Rules of thumb.**
1. Keep apps on OIDC; put wallets behind your IdP or a verifier service.
2. Register one intended use per purpose; request the minimum; enforce it in code (lab 3, lab 5).
3. Budget for both formats and both revocation mechanisms from day one.
4. Treat the national sandbox list as your test matrix; nobody's wallet is certified yet 🟠.
5. Decide the KYC evidence model with compliance before choosing a vendor.
