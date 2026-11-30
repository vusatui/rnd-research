# Talk script: "Leaving is a feature" (sovereign cloud and vendor exit, measured), about 34 minutes plus questions

This is the same read-aloud text as [`presentation/speaker-notes.md`](presentation/speaker-notes.md), kept here as the topic's standard talk-script file. The slides are in [`presentation/`](presentation/) (open `presentation/present.html` for the presenter view).

Read aloud at about 110 to 120 words per minute, with a short pause after each sentence. Each heading gives the slide number, title and time. Lines in italic brackets are stage directions and aren't spoken. Facts come from `../research.md` and `../comparison.md`, checked on 30 November 2026, with their markers. Every number called "our measurement" comes from the workshop in this repository, run on one Linux machine on 30 November 2026 against a fictional product called parcelhub. It's a small sample, not a benchmark.

The slides take 1, 0.75, 1.25, 1.5, 1.75, 2, 1.75, 1.75, 2, 1.5, 1.5, 1.75, 2, 1.25, 1.25, 1.5, 1.25, 1.25, 1.5, 1.75, 1, 1.25, 1 and 0.5 minutes, which is thirty-four minutes. Slide 25 is the question round, with ten prepared answers at the end of this file.

---

## Slide 01 · Title · 1 min

Hi everyone, and thanks for coming.

Today's talk is called leaving is a feature.

It's about sovereign cloud and vendor exit.

And I'll try to keep it measured, not dramatic.

Here's why I picked it.

More and more clients ask for two things in one breath.

They want an exit plan from their US hyperscaler.

And they want their AI features to run on European infrastructure.

So we'll do three things.

First, we'll look at what the official documents actually say.

Then we'll look at the rights you already have.

And then I'll show you a workshop where we measured where an exit really hurts.

I'll mark every claim as verified, vendor claim, secondary source or forecast, just like in the repo.

## Slide 02 · Read this first · 0.75 min

One honest slide before we start.

This is general information. It's not legal advice.

I'm an engineer, and this is an engineer's reading of public sources as they stood on the thirtieth of November 2026.

Whether a law applies to you is a question for counsel.

Whether a provider is sovereign enough is a question for your procurement team and maybe your supervisor.

And nothing in this talk rates a real provider.

The candidates you'll see later are fictional on purpose.

## Slide 03 · One sentence, two requests · 1.25 min

Let's look at the client sentence again.

Give us an exit plan from our hyperscaler, and EU-hosted LLMs.

It sounds like one request. It's really two.

The first one is about leaving. Can we get out, how long does it take, and what does it cost?

The second one is about control. Whose law applies to our data, and who can switch our service off?

People mix these up all the time.

You can be fully locked in to a provider with a data centre in Frankfurt.

And you can be very portable on a provider in Virginia.

So keep two questions in your head for the next half hour.

Where can we go? And how fast can we get there?

Everything else is detail.

## Slide 04 · Why now · 1.5 min

Why is this coming up now? Here are some dated signals.

In January 2025, DORA started to apply to the financial sector. It makes exit strategies mandatory for critical services.

In September 2025, the EU Data Act started to apply. It gives every cloud customer a right to switch. We'll look at it in a minute.

In October 2025, the International Criminal Court said it would move about eighteen hundred workstations from Microsoft Office to openDesk. That's from press reports, so it's a secondary source.

Also in late 2025, MinIO put its community edition into maintenance mode. If your exit plan was "we'll just run MinIO", that plan just changed.

In January 2026, AWS launched its European Sovereign Cloud. That's a vendor announcement.

In April 2026, the European Commission awarded a hundred-and-eighty-million-euro sovereign cloud tender to four European providers.

And Gartner forecasts eighty billion dollars of sovereign cloud spending in 2026. That's a forecast, not a fact.

And here's the date to remember. From the twelfth of January 2027, switching charges in the EU must be zero.

## Slide 05 · Where isn't who · 1.75 min

Let's start with the most common mix-up.

Data residency tells you where your bytes are. It doesn't tell you whose law can reach them.

Here's the US CLOUD Act. It's section 2713 of title 18 of the US Code.

It says a US provider must hand over data in its possession, custody or control, regardless of whether that data is located inside or outside the United States.

So a US company's data centre in Germany is still in scope.

In June 2025, Microsoft France's legal director was asked about this under oath in the French Senate.

He said he couldn't guarantee that French data would never go to US authorities. He also said it had never happened. That's from press coverage.

There's a second law, FISA section 702. It formally expired in June 2026. But the existing certifications keep it running, reportedly until March 2027.

And the EU-US Data Privacy Framework is still under appeal at the Court of Justice.

So my point isn't that US clouds are illegal. They're not.

My point is that residency answers a different question.

## Slide 06 · Sovereignty, officially · 2 min

So what does sovereign mean, officially?

The European Commission published a Cloud Sovereignty Framework in October 2025.

It looks at eight objectives.

There's strategic, which is ownership and control.

There's legal and jurisdictional, which is exactly the CLOUD Act question.

Then data and AI, operations, supply chain, technology, security and compliance, and environment.

Each objective gets a weight. Look at the biggest bar.

Supply chain weighs most, at twenty percent.

Ownership, operations and technology get fifteen percent each.

So the Commission isn't asking where your data centre is.

It's asking who controls the whole thing, from the chips to the updates to the people on call.

And that's the part a region switch can't fix.

Let me make that concrete.

If your provider is owned outside the EU, the strategic score is low, no matter where the servers are.

If the software and the updates come from one foreign vendor, the technology score is low too.

And if you can't run the service without that vendor's support, the operational score drops as well.

The framework also gives you a minimum profile. That's a list of the lowest SEAL level you'll accept for each objective.

We'll use exactly that idea later in the workshop, so keep it in mind.

## Slide 07 · The SEAL ladder · 1.75 min

The framework scores each objective on a ladder called SEAL, from zero to four.

SEAL zero means exclusive control from outside the EU.

SEAL four means full EU control, all the way down the stack.

The Commission used this in its own tender. The minimum was SEAL two.

Three winners reached SEAL three. Those were Post Telecom with OVHcloud and Clever Cloud, then STACKIT, and Scaleway.

The fourth, Proximus with S3NS, Clarence and Mistral, reached SEAL two.

This is verified on the Commission's own news page.

And there's more coming. In June 2026 the Commission proposed the Cloud and AI Development Act. It has four assurance levels, from data stored in the Union up to full control of the supply chain.

But it's a proposal. It isn't law yet.

Why does this matter to us as engineers?

Because the client won't ask for a sovereign cloud anymore. They'll ask for SEAL three on supply chain, or something like it.

And then somebody has to translate that into architecture.

Which services can stay? Which ones need a different provider? And which ones need an open-source replacement we run ourselves?

That translation is the work. The label is just the start.

## Slide 08 · The hyperscaler answer · 1.75 min

So how did the big providers answer?

AWS built a separate partition, the European Sovereign Cloud, in Brandenburg. It has its own IAM and EU-resident operators. That's their description.

Microsoft finished its EU Data Boundary and made European digital commitments.

Google partnered with Thales in a company called S3NS. It got the French SecNumCloud label in December 2025.

Now here's my reading, and it's only my reading of the framework.

These moves lift operations and residency a lot.

But ownership stays with the parent company.

And the technology and its updates still come from the same vendor.

So it's a real improvement on some objectives, and almost none on others.

Which one matters for you depends on your threat model, not on the marketing.

And there's one more option that people forget.

You can run it yourself on open source. Kubernetes, PostgreSQL, Keycloak, a self-hosted object store.

That gives you full control. But you also carry the operations, every night and every weekend.

Most real plans end up as a mix. The sensitive parts go to a more sovereign option, and the rest stays where it's cheap and convenient.

## Slide 09 · The rights you already have · 2 min

Now the good news. You already have exit rights.

Chapter six of the EU Data Act has applied since September 2025. It covers cloud and edge services.

Here's the clock.

You give notice. The contract can't ask for more than two months.

Then the switch itself has a transitional period of thirty days.

The provider can stretch that to seven months, but only if it says the switch is technically unfeasible. And it has to tell you within fourteen working days.

You can also extend once yourself.

After that, you get at least thirty days to retrieve your data. And then the provider must erase it.

The contract must also list all the data and digital assets you can export.

Look at the timeline on the slide. It's long on the left and very short on the right.

And that's the trap. Two months of notice feels like plenty. But the actual move gets thirty days.

One more detail I like a lot.

The Data Act also covers switching to your own on-premises infrastructure. So moving back in-house counts too.

And the provider has to help. It must give you reasonable assistance during the switch and keep the service running.

Of course, the law doesn't move your data for you. It gives you a window. What you do in that window is engineering.

## Slide 10 · Zero from January · 1.5 min

And then there's money.

Until the twelfth of January 2027, a provider may charge you for switching, but only its direct costs.

From that date, switching charges must be zero. That includes data egress.

Some providers moved early. In March 2024, AWS waived data transfer costs for customers who leave. Google and Microsoft announced similar programmes.

But read the small print.

Parallel multi-cloud use isn't switching. Egress for that can still be billed at cost.

And early termination fees on a fixed-term contract aren't switching charges either.

There's also the Digital Omnibus proposal, which would relax some rules for older contracts. It's still being negotiated.

So what does this mean in practice?

Egress used to be the classic argument against leaving. Moving a few hundred terabytes could cost real money.

From January that argument mostly goes away for a real switch.

The cost that's left is the engineering. Rewriting, testing, retraining people, running two systems for a while.

And that's exactly the cost we'll measure in the workshop.

## Slide 11 · Banks must test the exit · 1.5 min

If you work with banks or insurers, there's one more law.

DORA has applied since January 2025.

For ICT services that support critical or important functions, financial entities must have exit strategies.

They must be able to exit without disrupting their business, and they must know the alternatives.

And the technical standard goes further. Each contract needs a documented exit plan.

That plan has to cover service interruptions, failed delivery and unexpected termination.

And it must be reviewed and tested regularly.

In November 2025, the European supervisors named nineteen critical ICT providers. AWS, Google Cloud and Microsoft are on that list.

So for a big part of our clients, an exit plan that's never been tested is a finding.

Notice the word tested.

A document in a wiki isn't enough. Somebody has to try it, at least on a slice of the system.

That's why I like writing the plan as code. You can run it, and you can see when it breaks.

We'll get to that near the end.

## Slide 12 · Four tiers of lock-in · 1.75 min

OK, enough law. Let's get technical.

Where does lock-in actually live?

We sorted cloud services into four tiers.

Tier zero speaks an open protocol. PostgreSQL, Kafka, Kubernetes, Redis. You move them with standard tools.

Tier one is a de facto standard, like S3 or DNS. Lots of compatible options, but they're not all the same.

Tier two is a managed service with a proprietary API. Queues, NoSQL tables, functions, identity. You can leave, but code changes.

Tier three has no real equivalent elsewhere. IAM policies, keys you can't export, workflow languages, event triggers, object lock.

Tier three is where exit plans go to die.

The tiers and points are our own heuristic. They're not a standard.

Here's a simple example.

A PostgreSQL database is tier zero. You run pg dump, or logical replication, and you're on another PostgreSQL.

A DynamoDB table is tier two. You can export the data, but your key design and query code have to change.

And an IAM policy is tier three. There's nothing to export. You re-model every statement for the new platform.

Each tier gets effort points. One, two, five and eight. That makes the map easy to compare.

## Slide 13 · Our lock-in map · 2 min

So we built a small tool and pointed it at a fictional product called parcelhub.

It's a parcel tracking app with thirty-one Terraform resources and nine SDK clients in the code.

Here's what came out. This is our measurement.

Five resources are tier zero. Six are tier one. Eleven are tier two.

And nine are tier three.

The tool also found four hard-coded provider IDs in the code. Things like queue URLs and ARNs.

It turns all that into one number we call openness. A hundred would mean everything is tier zero.

Parcelhub scores forty-six percent.

And the tool tells you what to decouple first. It's the KMS key.

Why? Because AWS-generated key material can't be exported. So every byte encrypted under it has to be decrypted and re-encrypted somewhere else.

Look at what sits in tier three for parcelhub.

Three IAM roles and a policy. The KMS key. A Step Functions workflow. A Lambda stream trigger. A Bedrock guardrail. And object lock on the photo bucket.

None of these hold much data.

But every one of them is a redesign, not a copy.

And the map also lists the eight resources that hold customer data. Those are the ones your exit plan has to move and verify.

## Slide 14 · Decouple before notice · 1.25 min

Here's the useful part.

We wrote a scenario file with five refactors you could do while you're still happy with your provider.

Things like moving the queues onto the Kafka cluster you already run, using keys you control, and putting login behind plain OIDC.

With those in place, openness goes from forty-six percent to sixty-six.

The effort points drop from a hundred and ninety-two to a hundred and thirty-four.

Remember the thirty-day window from the Data Act.

Work done before notice doesn't count against that window.

So the cheapest exit is the one you prepare while nobody's leaving.

And these refactors make sense even if you never leave.

Keys you control make audits easier. One messaging system is cheaper to run than three. And plain OIDC lets you add a second identity provider without touching the app.

So you're not paying an exit tax. You're paying down debt you'd pay anyway.

## Slide 15 · S3-compatible isn't one thing · 1.25 min

Next, object storage. Everybody says S3-compatible, so moving should be easy, right?

We tested that. We started three local endpoints.

The first is moto, which emulates AWS S3. The second is SeaweedFS. The third is Garage. Both are open source.

Then we ran fourteen probes.

And we checked behaviour, not just a status code of two hundred.

Moto passed fourteen. SeaweedFS passed thirteen. It failed only on the encryption flag.

Garage passed eight.

Tagging, versioning and bucket policies returned not implemented. That's honest at least.

But two results worried me.

Garage accepted object lock headers, and then it let us delete the locked version.

And it ignored the if-none-match header, so a second write silently overwrote the object.

If you rely on those for compliance or for safe writes, you'd only notice in production.

These are single-node default setups of those versions. Your config may differ.

## Slide 16 · What a copy leaves behind · 1.5 min

Then we migrated a bucket. Three hundred photos, versioned and tagged.

Every object was verified by SHA-256 on both targets. Three hundred out of three hundred. Great.

But a plain copy only takes the latest versions.

Thirty older versions stayed behind on the source.

And on Garage, all three hundred tag sets were lost, because it doesn't do tagging.

The good part is the cut-over.

The sample app needed zero code changes. We changed five environment variables, and it read back its photos.

One practical lesson. Our first cut-over failed with access denied, because the SDK had cached the old credentials.

So a real cut-over means a restart, not just new variables.

Why does this matter?

Older versions are often your recovery story. If ransomware overwrites a file, the old version is how you get it back.

And tags often drive lifecycle rules or access control. Lose them, and those rules quietly stop working.

So your migration check needs more than checksums. Check versions, tags, retention and metadata too.

## Slide 17 · Swap the model in config · 1.25 min

Now the AI part.

We wrote one triage task for parcel support tickets. Twenty-four tickets in eight languages.

The model must return a category, a priority, the language code, and whether there's personal data.

We ran it on two free models through OpenRouter, and on a small open-weight model on our own machine.

All three speak the same OpenAI-compatible API.

So switching the provider is one line in a config file.

Zero code changes.

That's the easy part.

Our lab also has a local option. We run Gemma four, the smallest variant, with Ollama on a plain CPU.

Google publishes it under the Apache two licence.

And it uses the same API as the cloud providers. So for our code, local is just another URL.

## Slide 18 · The prompt didn't travel · 1.25 min

Here's the hard part.

First we used the prompt as a developer would write it for one model.

On all three providers, zero percent of answers got all four fields right.

Zero, on every one.

The models invented their own labels. Damage claim, delivery issue, and dozens more.

They wrote English instead of e n.

And one model returned personal data as an object instead of a yes or no.

Then we wrote a portable prompt. Closed label lists, a JSON schema, and one example.

Now Nemotron got seventy-one percent right. ERNIE got seventy-nine. The local Gemma got sixty-three.

So the API was portable. The behaviour wasn't.

That's our measurement on twenty-four tickets, one run each. It's about drift, not rankings.

The lesson is simple. Your prompts and your evaluation set are part of the exit plan.

## Slide 19 · Who serves the model · 1.5 min

One more thing about models.

Where the model comes from and who runs it are two separate questions.

Our little script asks the router who serves each free model.

We got NVIDIA and Google, which are US companies, and Baidu, which is Chinese.

So an open-weight model doesn't tell you where inference happens.

We also tried the router's EU-only endpoint.

With our free key, we got HTTP four oh three. Regional routing needs a business plan.

Running the model yourself answers the host question completely.

On our CPU box, the small Gemma model took about one point three seconds per answer.

So if you need EU hosting for a model, you have three realistic routes.

You can use a European provider with an OpenAI-compatible API.

You can use a hyperscaler's EU data zone.

Or you can host an open-weight model yourself.

Each one moves the host question in a different direction. And none of them fixes the prompt problem from the last slide.

## Slide 20 · The plan as code · 1.75 min

So how do you put this together? We wrote the exit plan as a YAML file and checked it with a script.

First, it checks completeness. Does the plan cover the DORA and technical standard scenarios? Is there an alternative? Is every dataset listed with a method and a check? Was it tested in the last twelve months?

Our sample plan has thirteen out of thirteen.

Then it runs the Data Act clock.

Notice on the first of December 2026 means the switch starts at the end of January. The transitional period ends on the first of March.

Copying six point seven terabytes takes about a day at one gigabit. So bandwidth isn't the problem.

The problem is the runbook. It takes twenty weeks.

That doesn't fit into thirty days.

So fourteen weeks of work must happen before notice. Or you ask for the extension.

And it pulls in evidence from the other labs. The lock-in score, the storage gaps and the model drift.

So the plan isn't a promise. It's a file with numbers that you can re-run.

If someone adds a new tier three service next quarter, the check will tell you.

## Slide 21 · Score the candidates · 1 min

Last lab. Where do you go?

We scored four fictional providers with the Commission's weights and a minimum SEAL profile.

Provider A is a US hyperscaler in a normal EU region. It scored thirty-one percent and failed four objectives.

Provider B is a separate sovereign partition from a US hyperscaler. Forty-eight percent, and it still failed ownership and technology.

Provider D is an EU partner running licensed US technology. It passed with fifty-six.

Provider C is an EU-owned provider with its own open-source stack. It passed with seventy-five.

But those scores are made up by me, for fictional providers.

The point is the method, not the numbers. Write your own minimum profile, and score candidates against it before you sign.

## Slide 22 · Your Monday plan · 1.25 min

So what do you do on Monday?

Number one. Run the lock-in map on one real repo, and find your tier three items.

Number two. Check your contract for the notice period, the export list and the switching fees.

Number three. Probe your target storage for behaviour, not just compatibility.

Number four. Build a small evaluation set for every prompt you ship.

Number five. Write the exit plan as a file, run the clock, and test it once a year.

None of this needs a migration decision.

It just makes the decision cheaper when it comes.

And if you only do one of these, do number five.

A plan that runs as a script gets updated. A plan in a slide deck gets forgotten.

## Slide 23 · Honest limits · 1 min

Let me be clear about the limits.

This isn't legal advice. Scope, contracts and supervision belong to counsel.

The product is fictional, and the candidates are fictional too.

Moto is an emulator, not AWS. Localhost speed tells you nothing about the internet.

The LLM test is twenty-four tickets on free models. Free models change every week.

And some things are open. The Digital Omnibus and the Cloud and AI Development Act are still proposals. The Data Privacy Framework appeal is pending.

Every claim in the repo has a marker. Please check that file before you quote me.

## Slide 24 · Try it yourself · 0.5 min

Everything's in the public repo, vusatui slash rnd-research, in the folder sovereign-cloud-exit. Scan the QR code.

There are four labs. Map your lock-in, move a bucket, switch a model, and prove the plan.

They run on a laptop without Docker, and the AI lab uses only free models.

Try it on something you own. And if you find a mistake in my reading, please tell me.

## Slide 25 · Questions · Q&A, about 8 min

*[pause, then take questions; the prepared answers below are spoken, in case nobody asks]*

**Q1. Is an EU region of a US provider sovereign?**

It gives you residency. Your data stays in the EU.

But the provider is still a US company, so the CLOUD Act question stays open.

On the Commission's framework, that's usually a low score on ownership and jurisdiction.

Whether that's acceptable depends on your data and your regulator. It isn't a yes or no for everyone.

**Q2. Does the Data Act mean we can leave in thirty days?**

Not quite. Thirty days is the maximum transitional period for the switch itself.

Before that there's notice, up to two months.

And the provider can stretch the transition up to seven months if it's technically unfeasible.

In practice, you only make thirty days if you've prepared before notice.

**Q3. Is egress free now?**

Switching charges, including egress, must be zero from the twelfth of January 2027.

Until then, the provider can only charge its direct costs.

Some providers already waive egress for customers who leave.

But parallel multi-cloud traffic can still be billed at cost. So check what you're actually doing.

**Q4. Does DORA apply to us?**

DORA applies to financial entities in the EU. Banks, insurers, investment firms and a few more.

If you're a supplier to them, it reaches you through their contracts.

If you're neither, the Data Act still gives you switching rights. And an exit plan is still good practice.

**Q5. Is the AWS European Sovereign Cloud enough?**

It's a real change in operations and residency. Separate partition, separate identities, EU-resident staff. That's AWS's own description.

The parent company and the technology stay the same.

So it may be enough for some threat models and not for others. Score it against your own profile.

**Q6. Can we just run MinIO?**

The community edition went into maintenance mode in late 2025, according to press reports. No new binaries or images.

So check the licence and support situation first.

In our lab we tested SeaweedFS and Garage instead, and they behaved very differently.

Whatever you pick, run behaviour probes for the features you actually use.

**Q7. Which EU LLM provider should we use?**

I can't rank them, and we didn't benchmark them.

Several European providers offer OpenAI-compatible APIs, so switching is mostly config.

What I'd do is build an evaluation set first. Then try two providers, and keep the prompt portable.

That's what our lab shows. The API moves easily. The behaviour doesn't.

**Q8. Isn't multi-cloud the answer?**

It can be, for a few critical services. But it's expensive. You pay for two platforms and two skill sets.

And the Data Act doesn't make parallel egress free.

For most teams, a tested exit plan plus a portable architecture is much cheaper than running everything twice.

**Q9. What about keys?**

If your provider generated the keys and you can't export them, you have to re-encrypt everything on the way out.

That's why the KMS key was first on our decouple list.

Bring your own keys, or keep an external key manager, before you need to leave.

**Q10. What's the first thing to do on Monday?**

Run the lock-in map on one real system, and look at your tier three list.

Then open the contract and find the notice period.

Those two numbers tell you whether thirty days is realistic.
