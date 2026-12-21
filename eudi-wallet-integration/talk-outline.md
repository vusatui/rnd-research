# Talk outline (~35 min): "Show me your wallet: accepting the EU Digital Identity Wallet for login and KYC"

> Regulatory parts are general information, not legal advice. Audience: engineers, architects, product and delivery leads who get the request
> "accept EUDI Wallet for login and KYC".
> Goal: explain what is due when, what a wallet presentation really is (OpenID4VP + SD-JWT VC or mdoc + trust lists + status), where the work
> hides (two formats, registration, revocation, browsers), how login differs from KYC, and show it working and failing with our workshop code.
> Legend: ✅ verified source, 🟡 vendor claim, 🟠 secondary, ❌ unverified, 🧪 measured in our workshop, 🔮 forecast (see `research.md`, `workshop-plan.md`).

## Narrative arc

Hook (a deadline this week) -> what the law really asks (and doesn't) -> what's inside one presentation -> the two-format problem ->
trust and revocation -> login vs KYC -> what goes wrong -> build, broker or buy -> Monday plan.

| # | Min | Section | Content | Visual / demo |
|---|---|---|---|---|
| 1 | 0-3 | Hook | 24 Dec 2026: every Member State owes its citizens a wallet ✅. 24 Dec 2027: banks, telcos, transport, health and others must accept it on request ✅. "Accept EUDI Wallet for login and KYC" lands on your desk now | countdown: 3 days / 368 days |
| 2 | 3-7 | What the law asks, and what it doesn't | Art. 5f(2) trigger is *strong authentication*, not sector; micro/small exempt; VLOPs 5f(3); "only upon the voluntary request of the user"; register, declare intended use, never ask more (5b) ✅; rollout: 2 national wallets in production pre-certification, 0 certified, Germany 2 Jan 2027 🟠🔮 | timeline + EU map |
| 3 | 7-11 | Anatomy of one presentation | issuer -> wallet -> verifier; OpenID4VP request signed with an access certificate, DCQL, nonce; encrypted response; HAIP narrows the choices ✅ | sequence diagram; **demo: lab 3 request/response** |
| 4 | 11-15 | Selective disclosure, for real | SD-JWT: salted hashes, decoys, KB-JWT; RFC 9901 vector reproduced; tampered value, stolen credential, appended disclosure all rejected 🧪 | **live: lab 1 attacks section** |
| 5 | 15-18 | Same PID, other format | mdoc: CBOR, COSE, MSO digests, DeviceAuth bound to the session; PID_01 says both formats ✅; 2,929 B vs 1,801 B for a 2-claim login 🧪; `birthdate` vs `birth_date` | side-by-side bytes table; **demo: lab 2** |
| 6 | 18-21 | Trust and revocation | trusted lists and LoTEs, access and registration certificates; status list *and* identifier list both required for RPs ✅; 1 M credentials at 1 % revoked = 13,950 B 🧪; herd privacy, random indices ✅ | bitstring animation; **demo: lab 4 revoke/suspend** |
| 7 | 21-25 | Login is not KYC | login = pairwise `sub` via your IdP; KYC = AML attributes + evidence; no universal identifier in the PID ✅; same account across formats only after normalisation 🧪; 903 B kept vs 5,205 B received 🧪 | two-column slide; **demo: lab 5** |
| 8 | 25-29 | What goes wrong | over-asking refused by the wallet 🧪; replay in two variants 🧪; browser fragmentation (Chrome yes, Safari mdoc, Firefox negative) ✅; registrars not ready 🟠; spec versions pinned in law (TSL -20 vs -22) ✅ | "red flags" card |
| 9 | 29-32 | Build, broker or buy | three approaches, decision matrix, questions for vendors; Art. 5b(10) for intermediaries ✅ | decision matrix |
| 10 | 32-35 | What to do on Monday | pick purposes and register them; put the verifier behind your IdP; budget two formats and two revocation mechanisms; get a sandbox WRPAC; agree the KYC evidence model with compliance; test against national sandboxes; repo link | checklist + QR |
| - | 35-45 | Q&A | themes below | |

## Key takeaways (one line each)

1. The legal clock for most private RPs ends on 24 Dec 2027, and it's an extra option for users, not a replacement.
2. One wallet presentation = OpenID4VP + DCQL + one of two formats + trust lists + status; the crypto takes well under a millisecond 🧪.
3. Two formats, two revocation mechanisms and browser differences are the real cost.
4. Login and KYC need different requests, registrations and storage.
5. Ask for less: the wallet and the law both punish over-asking.

## Demo hooks (all offline, no keys)

- Lab 1: `python ex1_sd_jwt_vc/sd_jwt_vc.py` - read section 4 (seven attacks rejected) aloud.
- Lab 2: `python ex2_mdoc_cbor/mdoc_lab.py` - the size table.
- Lab 3: `python ex3_oid4vp_verifier/verifier.py` - wallet's view of the RP, then "over_asking".
- Lab 4: `python ex4_trust_revocation/trust_status.py` - revoke idx 4242 and watch the same presentation fail.
- Lab 5: `python ex5_login_kyc_flow/flow.py` - same `sub` from SD-JWT VC and mdoc; the KYC evidence record.
- Fallback if a demo fails: all outputs are committed in `workshop/results/`.

## Q&A themes to prepare

- "Do we have to support it if we already have video-ident / eID?" (Art. 5f(2) scope, voluntary user request, size exemption)
- "Can we drop passwords/passkeys for the wallet?" (no; recovery and availability; wallet as re-proofing)
- "Which format should we support first?" (both, eventually; which browsers route which)
- "Is a hash of the presentation enough as AML evidence?" (open; compliance decision; AMLR Art. 77)
- "Can a SaaS vendor see our customers' data?" (Art. 5b(10) intermediaries; contracts)
- "What about payments and SCA?" (`transaction_data`, WE BUILD pilot)
- "Is it tracking-safe?" (selective disclosure vs unlinkability; batch issuance; ZKP still a discussion topic)
- "When can we test against real wallets?" (national sandboxes: DE, FR, PL, RO; IT and DK in production pre-certification 🟠)
