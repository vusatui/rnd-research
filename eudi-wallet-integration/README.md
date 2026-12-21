# EU Digital Identity (EUDI) Wallet integration

What "accept EUDI Wallet for login and KYC" means at the end of 2026: what eIDAS 2.0 (Regulation (EU) 2024/1183) and its implementing acts
actually require and when (wallets due 24 Dec 2026, private relying-party acceptance due 24 Dec 2027), the roles and trust framework
(PID Providers, wallets and WSCDs, relying parties, access and registration certificates, trusted lists), the protocol stack (OpenID4VP 1.0,
DCQL, HAIP, the W3C Digital Credentials API), the two credential formats every verifier has to handle (IETF SD-JWT VC and ISO/IEC 18013-5 mdoc),
holder binding, revocation with Token Status Lists, login vs KYC patterns, relying-party onboarding, and a runnable, fully local workshop
that builds and breaks a verifier with real cryptography.

> Regulatory parts are **general information, not legal advice**. Engineering-oriented reading of public sources as of 2026-12-21.
> No vendor is rated.

- [`research.md`](research.md) - sources with ✅/🟡/🟠/🔮/❌/🧪 markers ([Verified], [Vendor claim], [Secondary source], [Forecast], [Unverified], [Measured]): legal timeline, rollout status, architecture and roles, OpenID4VP/DCQL/HAIP, SD-JWT VC vs mdoc, holder binding, revocation, browser support, unlinkability, login vs KYC, RP onboarding, pitfalls, our measurements, open items
- [`comparison.md`](comparison.md) - build vs broker vs buy; managed offers as claimed; SD-JWT VC vs mdoc with our numbers; open-source verifier stacks and SDKs; decision matrix
- [`talk-outline.md`](talk-outline.md) - ~35 min talk, 10 segments with timing, demo hooks and Q&A themes
- [`talk-script.md`](talk-script.md) - ~34.5 min read-aloud talk script, aligned slide by slide with the deck, with 10 prepared Q&A answers
- [`presentation/`](presentation/) - serious 27-slide Excalidraw deck, presenter view with speaker notes and synced audience view ([`presentation/present.html`](presentation/present.html)), PDF and exports
- [`workshop-plan.md`](workshop-plan.md) + [`workshop/`](workshop/) - 5 labs (SD-JWT VC, mdoc, OpenID4VP verifier, trust and revocation, login vs KYC), 40 pytest tests, measured results in [`workshop/results/`](workshop/results/); no API keys, no LLM, no network
- [`workshop/PARTICIPANTS.md`](workshop/PARTICIPANTS.md) - participant guide: prerequisites, setup, every lab step by step with expected output, timing, troubleshooting (verified from a clean clone on 2026-12-21)

Quick start:

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python -m pytest
python ex3_oid4vp_verifier/verifier.py
```

Status: Done (2026-12-21). Research, comparison, talk outline and script, 27-slide deck with presenter view, tested workshop and participant guide verified from a clean clone.
