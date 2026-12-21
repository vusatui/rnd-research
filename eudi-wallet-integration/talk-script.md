# Talk script: "Show me your wallet" (accepting the EU Digital Identity Wallet for login and KYC), about 34.5 minutes plus questions

This is the same read-aloud text as [`presentation/speaker-notes.md`](presentation/speaker-notes.md), kept here as the topic's standard talk-script file. The slides are in [`presentation/`](presentation/) (open `presentation/present.html` for the presenter view).

Read aloud at about 110 to 120 words per minute, with a short pause after each sentence. Each heading gives the slide number, title and time. Lines in italic brackets are stage directions and aren't spoken. Facts come from `research.md` and `comparison.md`, checked on 21 December 2026, with their markers. Every number called "our measurement" comes from the workshop in this repository, run on one Linux box with 8 vCPUs on 21 December 2026. The labs use a fictional bank, a fictional PID and a fully local trust ecosystem, so treat the numbers as mechanisms, not benchmarks.

The slides take 1, 0.5, 1.25, 1.5, 1.5, 1.5, 1.75, 1.5, 1.75, 1.5, 1.5, 1.25, 1.5, 1.5, 1.25, 1.75, 1.5, 1.25, 1.25, 1.25, 1.5, 1.25, 1.5, 1.25, 0.75 and 0.5 minutes, which is thirty-four and a half minutes. Slide 27 is the question round, with ten prepared answers at the end of this file.

---

## Slide 01 · Title · 1 min

Hi everyone, and thanks for coming.

Today's talk is called show me your wallet.

It's about the EU Digital Identity Wallet, and what it means when someone asks you to accept it for login and KYC.

KYC means know your customer. It's the identity check you do when you onboard someone.

The wallet is the biggest change to digital identity in Europe in ten years.

And the first deadline is this week.

So in the next half hour, we'll look at what's due when, what's inside one wallet presentation, where the real work hides, and how login differs from KYC.

And I'll show you code that we wrote and ran ourselves, with real cryptography, on one laptop.

## Slide 02 · Read this first · 0.5 min

One honest slide before we start.

Our workshop uses a fictional bank called Demo Bank, a fictional person called Erika Mustermann, and demo keys and certificates.

It runs fully locally, with no network and no real wallet.

So treat the numbers as mechanisms, not as vendor rankings.

The legal parts are general information, not legal advice.

And nothing here rates a real vendor.

## Slide 03 · The ask · 1.25 min

Here's the request, word for word.

Accept EUDI Wallet for login and KYC.

EUDI stands for European Digital Identity.

It usually arrives with a date attached, and a feeling that it's urgent.

And it's a reasonable request. The law really is moving.

But the sentence hides a lot of questions.

Do we have to? By when? Can our users actually present a wallet today?

What do we build? And does login mean the same thing as KYC?

Let's take them one by one.

## Slide 04 · Two deadlines · 1.5 min

There are two dates you need to know, and they're a year apart.

The first one is the twenty-fourth of December 2026, which is three days from today.

By then, every Member State must provide at least one wallet to its citizens.

The second one is the twenty-fourth of December 2027, which is three hundred sixty-eight days away.

By then, certain private companies must accept the wallet.

Both dates come from the same rule.

The core implementing acts entered into force on the twenty-fourth of December 2024.

Member States got twenty-four months, and private relying parties got thirty-six.

A relying party is anyone who asks the wallet for data. That's you, if you accept it.

One caveat. Those dates are our arithmetic from the twenty-day entry-into-force rule, and the same dates appear in public trackers.

So the wallet deadline is this week. Your deadline, for most of you, is a year later.

## Slide 05 · Who has to accept? · 1.5 min

So who exactly has to accept it?

The trigger isn't the sector. It's strong authentication.

If you're a private company, and the law or a contract requires you to use strong user authentication for online identification, then you have to accept the wallet.

The article names transport, energy, banking, financial services, social security, health, drinking water, postal services, digital infrastructure, education and telecommunications.

Very large online platforms have their own rule. They must accept it for user authentication, for the minimum data necessary.

Micro and small enterprises are exempt.

And here's the part people miss.

You only have to accept it when the user voluntarily asks for it.

So it's an extra option for your users. It doesn't replace your existing login or your existing KYC.

You still need your passwords, your passkeys and your other identity methods.

## Slide 06 · Uneven rollout · 1.5 min

Now, can your users actually present a wallet today?

Only sometimes.

As of the fourteenth of December 2026, two national wallets are in production, before EUDI certification.

Denmark has AltID, since June, and Italy has IT-Wallet inside the IO app, since November.

Germany plans its launch for the second of January 2027.

Several other countries only have sandboxes, like France, Poland and Romania.

And trackers show zero of twenty-seven Member States with a certified wallet on the Commission's list.

These rollout facts come from secondary sources, so treat them as a snapshot.

There's another gap on the relying party side.

Of fourteen Member States that one tracker follows, only two had a registrar confirmed in an adopted national act.

A registrar is the national body you register with as a relying party.

So for 2027, design for national wallets that behave slightly differently, and for certificates that may arrive later than your project plan.

## Slide 07 · The cast · 1.75 min

Let's meet the players.

First, the PID Provider. PID means person identification data. It's the core identity credential, and the PID Provider signs it.

Second, the wallet. It's an app on the user's phone, and the holder's private keys live in secure hardware, called the wallet secure cryptographic device.

Third, the relying party, which is your service. It asks for attributes and verifies them.

Fourth, the registrar. You register there, and you declare what you intend to use the data for.

Fifth, the access certificate provider. It gives you a certificate, so the wallet can see who's asking.

And sixth, the trusted lists. These are published lists of trust anchors, for PID Providers, access certificate providers, registrars and others.

The newer framework also adds lists of trusted entities, and the rules require support for both kinds of list.

So when a wallet shows you a credential, you're not trusting the phone.

You're trusting the PID Provider, and the lists that say which PID Providers are real.

## Slide 08 · One presentation · 1.5 min

Here's what happens in one presentation.

Your verifier builds a request. The protocol is called OpenID for Verifiable Presentations, and version one point zero has been final since July 2025.

The request contains a query, written in DCQL, which says which credential and which claims you want.

It contains a fresh nonce, so the answer can't be reused.

And it's signed with your access certificate.

The wallet fetches the request, checks your signature, and shows the user who's asking and what they want.

The user approves, and the wallet sends back an encrypted response.

In our lab, the signed request is five thousand two hundred fifty-eight bytes.

The encrypted response is four thousand seven hundred twenty-seven bytes for SD-JWT VC, and four thousand one hundred thirty-three bytes for mdoc.

A profile called HAIP narrows the choices, so everyone implements the same subset.

It's been final since December 2025, and the July 2026 amending act writes it into law.

## Slide 09 · The wallet checks you first · 1.75 min

Before the user sees anything, the wallet checks you.

In our lab three, the wallet sees that the relying party is Demo Bank AG in Germany, that the registered intended use is login, and which attributes are being asked for.

Now watch what happens when we ask for too much.

*[demo, or read the committed output of lab 3, section 4]*

We requested KYC attributes under a login registration.

The wallet refused. It listed birth place, expiry date, nationality and resident address as beyond the registered intended use.

The law says the same thing. You register, you declare your intended use and the data you'll request, and you must not request anything else.

And the wallet lets the user report a suspicious request to the data protection authority.

So over-asking isn't just rude. It's the easiest way to get refused, and possibly reported.

In the same lab, we replayed a response, used an unknown access certificate authority, and used someone else's registration certificate.

All six attacks and mistakes were rejected as expected.

## Slide 10 · Selective disclosure · 1.75 min

Now let's open the credential itself.

The first format is SD-JWT VC. It's a JSON web token with a trick.

Each claim is packed with a random salt and hashed, and the signed token only carries the hashes.

The holder keeps the disclosures, which are the salt, the claim name and the value.

To show a claim, the holder sends its disclosure, and the verifier hashes it and checks it against the signed list.

So the holder can show two claims out of eleven, and the signature still checks out.

Our demo credential has eleven disclosures, and the top-level list has twelve digests, because three of them are decoys.

Decoys hide how many claims the credential really has.

The holder also signs a key binding token, which proves they hold the key the issuer bound into the credential.

Our lab reproduces the test vector from RFC 9901, the SD-JWT standard.

And verifying a two-claim presentation takes a median of zero point three seven six milliseconds on our box.

## Slide 11 · Seven ways to break it · 1.5 min

A format is only as good as the checks around it.

So in lab one, we attacked our own SD-JWT VC verifier seven ways.

*[demo, or read the committed output of lab 1, section 4]*

We changed a disclosure after issuance. Rejected.

We signed the key binding with another key, like a stolen credential. Rejected.

We stripped the key binding. Rejected.

We replayed the presentation to another verifier. Rejected, because the audience didn't match.

We replayed it in a new session. Rejected, because the nonce didn't match.

We appended an extra disclosure after the key binding. Rejected, because the key binding covers the exact presentation.

And we used a credential from an issuer that isn't on the trusted list. Rejected.

Seven of seven.

None of these checks is optional. If you skip one, one of these attacks gets through.

## Slide 12 · Same PID, other format · 1.25 min

Here's the twist.

The same PID also comes in a second format, called mdoc.

It comes from the mobile driving licence world, ISO standard 18013-5.

Instead of JSON, it uses CBOR, which is a compact binary encoding.

Instead of JWT signatures, it uses COSE.

The issuer signs a mobile security object, which holds a salted digest for every data element.

And the holder proves possession with a device signature over the session transcript, which includes the verifier, the nonce and the response address.

The reference framework keeps a rule called PID underscore 01.

It says a PID Provider shall issue any PID in both formats.

So you don't get to pick one. If you want every wallet to work, you verify both.

## Slide 13 · Two formats, measured · 1.5 min

We issued the same PID in both formats and compared the sizes.

For a two-claim login, SD-JWT VC with its key binding is two thousand nine hundred twenty-nine bytes.

The mdoc response is one thousand eight hundred one bytes, or two thousand four hundred two as base64url text.

For a seven-claim KYC, it's three thousand three hundred fifty-five against two thousand three hundred five.

For all eleven claims, it's three thousand six hundred seventy against two thousand six hundred ninety-nine.

So mdoc is smaller, but not dramatically, once it's encoded as text.

Verification is fast for both. Zero point three seven six milliseconds for SD-JWT VC, and zero point three three four for mdoc, for two claims.

And the claim names differ.

SD-JWT VC says birthdate, and mdoc says birth date, with an underscore.

One says nationalities, the other says nationality.

So you need two parsers, two holder-binding checks, and one internal vocabulary.

## Slide 14 · Who do you trust? · 1.5 min

A valid signature only means something if you trust the signer.

So the verifier checks the issuer certificate against a chain, and the chain must end at a trust anchor on a trusted list.

In lab four, checking that chain takes a median of zero point zero eight four milliseconds.

Then we broke it three ways.

An issuer that isn't on the list was rejected.

An expired PID Provider certificate was rejected.

And a PID Provider certificate that was revoked on its authority's revocation list was rejected.

That last one matters a lot.

If an issuer key is compromised and revoked, every credential it signed stops being trusted.

That's why you need fresh lists, and why trust-list handling is part of your verifier, not an afterthought.

## Slide 15 · Revocation and status · 1.25 min

Certificates aren't the only thing that gets revoked. Single credentials do too.

The main mechanism is the Token Status List.

The credential carries an index and a web address.

The verifier downloads a signed, compressed list of small status values, and looks up that index.

Zero means valid, one means invalid, and two means suspended.

In lab four, we reproduced both test vectors from the draft specification.

Then we took one credential, index four thousand two hundred forty-two, and suspended it. The same presentation was rejected.

We revoked it, and it was rejected again.

And because the verifier downloads the whole list, the issuer never learns which credential was checked.

That's called herd privacy.

The draft also recommends random indices and decoy entries, so the index doesn't leak when a credential was issued.

## Slide 16 · Two revocation mechanisms · 1.5 min

Now here's a detail that's easy to miss.

The law allows two mechanisms.

One is the status list we just saw.

The other is a revocation list, which is an identifier list.

And the amended implementing act says that where a relying party needs to verify revocation status, it shall support both.

So budget for two.

The good news is that status lists are small.

We built lists with random revocations.

One million credentials with one percent revoked compress to thirteen thousand nine hundred fifty bytes.

At zero point one percent, it's two thousand two hundred twenty-one bytes.

At five percent, it's forty-five thousand sixty-six bytes.

Decoding and looking up takes at most zero point seven eight milliseconds.

And with caching, fifty more checks caused zero extra downloads.

Short-lived credentials, valid for twenty-four hours or less, don't need revocation at all.

## Slide 17 · Login is not KYC · 1.75 min

Now the most important design point in this talk.

Login and KYC are not the same product.

Login means, is this the same person as last time?

It needs a stable key, and as few attributes as possible.

KYC means, who is this person, and can we prove we checked?

It needs the anti-money-laundering attributes, and evidence you can keep.

In lab five, we registered two intended uses, login and KYC, with two different requests.

For login, the app doesn't get the PID attributes.

It gets an ID token from your identity broker, with a pairwise subject, an assurance level and the login method.

For KYC, the output is an evidence record plus the verified attributes in your customer master.

Login happens every session. KYC happens once, and again when something expires or the risk changes.

The KYC angle has a legal basis too.

The EU anti-money-laundering regulation accepts electronic identification at assurance level substantial or high, and the wallet is provided at level high.

That regulation applies from the tenth of July 2027.

## Slide 18 · No universal identifier · 1.25 min

So how do you find the same account next time?

Here's the surprise. The PID has no universal stable identifier.

There's a personal administrative number, but it's optional and specific to each Member State.

And the rulebook says a user is allowed to refuse to present a mandatory attribute.

In lab five, we derive a pairwise, salted key.

When the personal number is there, the match is strong.

When it isn't, we fall back to names, birth date and issuing country, and the match is weak.

On the second weak login, our gate asks for a step-up.

That's sensible, because names change with marriage, transliterations differ, and twins share birth dates.

So link once, carefully, and then use your own long-lived authenticator, like a passkey.

And losing the phone means losing the wallet keys.

A wallet is a great way to re-prove who someone is, but don't make it the only way into an account.

## Slide 19 · Same person, two formats · 1.25 min

Now let's see the two formats meet in one flow.

*[demo, or read the committed output of lab 5, sections 2 and 3]*

Erika logs in with SD-JWT VC, and the account is created.

Then she logs in with mdoc, and she lands on the same account, with the same subject.

That only works because we normalise both formats to the same data identifiers.

Without that step, birthdate and birth date would look like two different people, or two broken logins.

Then she does KYC.

We keep an evidence record with the attributes, the issuer certificate fingerprint, the format, the status at verification time, and a hash of the presentation.

We don't store the raw presentation.

The record we keep is nine hundred three bytes, against five thousand two hundred five bytes received.

Whether a hash plus attributes counts as a copy for your supervisor is a legal question. Decide it with compliance.

And a full login round trip, including the status check and the gate, takes a median of one point eight five three milliseconds.

## Slide 20 · What goes wrong · 1.25 min

Let's collect the ways this breaks.

Over-asking. The wallet refuses, and the user can report you.

Replay. In lab three we posted the same response twice, and we put an old token into a new transaction. Both were rejected.

Registrars that aren't ready. Production access certificates may lag your plan.

Specification versions pinned in law. The implementing act cites draft twenty of the Token Status List, while the IETF is at draft twenty-two.

So pin your versions, and watch the consolidated acts.

And one more. A library that still speaks Presentation Exchange predates the final OpenID4VP specification, which uses DCQL.

## Slide 21 · Browsers disagree · 1.5 min

Then there's the browser.

The W3C Digital Credentials API lets a website ask for a credential through the browser or the operating system.

It's still a working draft, as of the fourth of December 2026.

Chrome shipped presentation in Chrome 141.

Safari supports it from version 26, but it's reported as mdoc only.

And Mozilla's standards position on the proposal is negative.

The implementing act itself admits that where the device can't support both required protocols, the requirement can't be met.

So for a web relying party in 2027, one protocol and one format won't reach every user.

Plan for OpenID4VP with SD-JWT VC, OpenID4VP with mdoc, and the ISO online profile over the browser API.

And keep a QR code fallback, where the phone scans the screen and talks to your server directly.

## Slide 22 · Build, broker or buy · 1.5 min

So how do you get there?

There are three main routes.

You can build your own verifier. You control the data flows, and there's no fee per check, but you own both formats, both revocation mechanisms, the trust lists and the upgrades.

You can use an identity broker. You put the verifier behind your identity provider, and your apps keep speaking OpenID Connect.

Keycloak 26.8.0 ships an experimental verifier, disabled by default.

For some other identity providers, we found no first-party verifier, so you federate with a verifier service.

Or you can buy a managed service. It's the fastest start, and the vendor tracks wallets and specifications.

But a vendor acting for you is itself a relying party, and the law says intermediaries shall not store data about the content of the transaction.

And it's still your registration and your intended use.

Our rule of thumb is simple. Keep your apps on OpenID Connect, and put wallets behind your identity provider or a verifier service.

## Slide 23 · Your Monday plan · 1.25 min

So what would I do on Monday?

One. Pick your purposes, like login, KYC and age check, and register one intended use for each, with the minimum attributes.

Two. Put the verifier behind your identity provider, so your apps keep getting normal tokens.

Three. Budget for two formats and two revocation mechanisms from day one.

Four. Get a sandbox access certificate, for example from a national sandbox, and start testing.

Five. Agree the KYC evidence model with compliance before you choose a vendor.

And six. Test against the national sandboxes, because no wallet is certified yet.

None of this needs a vendor decision this week.

## Slide 24 · Honest limits · 1.5 min

Let me be clear about the limits.

Our bank, our person and our certificates are fictional.

Our registration certificate is a simplified, clearly labelled version.

Our verifier reads issuer keys from the certificate chain in the header, and not from the other header style the amended act uses for PIDs.

We didn't talk to any real wallet, browser or operating system.

The rollout facts come from secondary sources, and they change month to month.

And the legal parts are general information, not legal advice.

Every claim in the repo has a marker. Please check it before you quote me.

If you run the labs yourself, your timings will differ from mine.

That's fine. The patterns are what matter.

## Slide 25 · Takeaways · 0.75 min

Four things to remember.

The clock for most private relying parties ends on the twenty-fourth of December 2027, and the wallet is an extra option for users, not a replacement.

One presentation is OpenID4VP, plus DCQL, plus one of two formats, plus trust lists, plus status.

Two formats, two revocation mechanisms and browser differences are the real cost.

And login and KYC need different requests, different registrations and different storage.

Ask for less. The wallet and the law both punish over-asking.

## Slide 26 · Try it yourself · 0.5 min

Everything's in the public repo, vusatui slash rnd-research, in the folder eudi-wallet-integration. Scan the QR code.

There are five labs. SD-JWT VC, mdoc, the OpenID4VP verifier, trust and revocation, and login versus KYC.

They run on a laptop, with no API keys, no network after install, and no AI model.

The forty tests pass in about two seconds.

Try it, break it, and tell me what you find.

## Slide 27 · Questions · Q&A, about 10 min

*[pause, then take questions; the prepared answers below are spoken, in case nobody asks]*

**Q1. Do we have to support the wallet if we already offer video identification or national eID?**

If you're in scope of Article 5f paragraph 2, you have to accept it as an option, from the twenty-fourth of December 2027.

The trigger is that strong user authentication is required by law or by contract, and the user has to ask for the wallet voluntarily.

Micro and small enterprises are exempt.

But it doesn't replace what you have. It's an additional way in, so plan to run it next to your current methods.

Please confirm your own scope with your legal team, because this isn't legal advice.

**Q2. Can we drop passwords and passkeys once the wallet works?**

No, I wouldn't.

Losing the phone means losing the wallet keys, and not every user will have a wallet in 2027.

A wallet is excellent for re-proofing someone during account recovery.

So link the wallet to the account once, and keep a long-lived authenticator like a passkey for daily login.

**Q3. Which format should we support first?**

You'll need both eventually.

The reference framework says PID Providers issue every PID in both SD-JWT VC and mdoc.

And browsers route formats differently. Safari's browser path is reported as mdoc only, and Chrome supports the OpenID4VP path.

If you start with one, make sure your internal data model is already format-neutral, so the second one is a parser, not a redesign.

**Q4. Is a hash of the presentation enough as anti-money-laundering evidence?**

We don't know, and nobody should pretend to.

The regulation asks obliged entities to keep a copy of the documents and information obtained, including through electronic identification means.

Our lab keeps the attributes, the issuer fingerprint, the status at verification time and a hash, and not the raw presentation.

Whether that counts as a copy is a question for your supervisor and your compliance team.

Decide it before you build storage, because it changes your data model.

**Q5. Can a SaaS vendor see our customers' data?**

Technically, a vendor that runs the verifier handles the response.

Legally, an intermediary acting for a relying party is itself a relying party, and it shall not store data about the content of the transaction.

So read the vendor's data processing terms with that sentence in mind, and ask what they store, for how long, and where.

Also ask who holds the private key of your access certificate.

**Q6. What about payments and strong customer authentication?**

OpenID4VP has a field called transaction data, which binds a presentation to a specific transaction, like a payment.

Wallets that don't support it must reject such a request.

One vendor documents using it for dynamic linking in payments.

The WE BUILD large-scale pilot also tests payments.

We didn't implement it, but it's one of the stretch goals in the workshop plan.

**Q7. Is selective disclosure enough for privacy? Can relying parties track users?**

Selective disclosure hides values, not the credential.

The same issuer signature, salts and holder key appear every time, so two relying parties can correlate the same user.

The reference framework answers with batch issuance, where the wallet gets several copies with different keys, and with short-lived attestations.

Zero-knowledge proofs are a separate discussion topic, not something a relying party must support today.

**Q8. When can we test against real wallets?**

Start with sandboxes.

France, Germany, Poland and Romania have public sandboxes, and Germany's includes a registrar that issues access and registration certificates.

Denmark and Italy run wallets in production, before certification.

And the framework publishes conformance test cases.

Expect national wallets to behave slightly differently through 2027, so build a test matrix rather than testing one wallet.

**Q9. How much work is the cryptography?**

Very little, honestly.

Verifying a two-claim presentation takes well under half a millisecond on our box, and a full round trip takes under two milliseconds.

The real work is trust lists, registration, two formats, two revocation mechanisms, account linking and testing.

That's why a teaching verifier fits in five short labs, while a production rollout takes months.

**Q10. What's the first thing to do?**

Write down your purposes.

For each one, list the minimum attributes you need, and check that against what you'd register.

Then decide where the verifier sits, ideally behind your identity provider.

And talk to compliance about KYC evidence before you talk to any vendor.
