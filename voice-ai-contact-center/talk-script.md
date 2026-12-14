# Talk script: "Talk to me like a person" (voice AI agents for contact centres, measured), about 34 minutes plus questions

This is the same read-aloud text as [`presentation/speaker-notes.md`](presentation/speaker-notes.md), kept here as the topic's standard talk-script file. The slides are in [`presentation/`](presentation/) (open `presentation/present.html` for the presenter view).

Read aloud at about 110 to 120 words per minute, with a short pause after each sentence. Each heading gives the slide number, title and time. Lines in italic brackets are stage directions and aren't spoken. Facts come from `../research.md` and `../comparison.md`, checked on 7 December 2026 and re-checked on 14 December 2026, with their markers. Every number called "our measurement" comes from the workshop in this repository, run on one Linux machine with synthetic voices, a simulated phone line and scripted callers. It's a small sample, not a benchmark.

The slides take 1, 0.5, 1, 1.25, 1.25, 1.25, 1.75, 1, 1.25, 1.75, 1, 1.25, 1.75, 1.5, 1, 1.25, 1, 1.75, 1.75, 1.25, 1.75, 1.5, 1.5, 1.25, 1.25, 0.75 and 0.5 minutes, which is thirty-four minutes. Slide 28 is the question round, with ten prepared answers at the end of this file.

---

## Slide 01 · Title · 1 min

Hi everyone, and thanks for coming.

Today's talk is called talk to me like a person.

It's about voice AI agents in contact centres.

You know the experience.

You call your energy company, a robot reads you a menu, and you press zero again and again until a human picks up.

Now a lot of teams are asked to replace that menu with an AI agent that actually solves the problem.

So here's the plan for the next half hour.

We'll see how these agents work, where they break on a real phone line, which rules apply, and what a resolved call costs.

And I'll show you numbers we measured ourselves in a workshop you can run on a laptop.

## Slide 02 · Read this first · 0.5 min

One honest slide before we start.

Everything I measured uses synthetic voices, scripted callers, free models and one CPU machine.

So treat the numbers as mechanisms, not as vendor rankings.

The legal parts are general information, not legal advice.

And nothing here rates a real vendor.

## Slide 03 · The ask · 1 min

Here's the request, word for word.

Replace the IVR with an agent that resolves issues.

IVR means interactive voice response. It's the press one for billing, press two for outages kind of menu.

It's predictable and cheap. And people hate it.

The promise of an LLM agent is different.

You just say what you need, in your own words, and the agent checks your account, does the thing, and only hands you to a human when it really has to.

That's a big promise. Let's see how much of it holds.

And the request usually comes with a number attached.

Cut the cost of the contact centre, and keep customers happy at the same time.

Both halves matter, and they pull in different directions.

## Slide 04 · Mixed signals · 1.25 min

First, why is everyone talking about this now?

Gartner surveyed service leaders at the end of 2025.

Ninety-one percent of them said their executives are pushing them to implement AI.

That's the pressure from the top.

But look at the other side.

In a Gartner customer survey, sixty-four percent of customers said they'd prefer companies didn't use AI for customer service at all.

So the people paying for this and the people using it want different things.

Keep that tension in mind.

A voice agent that saves money but annoys people isn't a win.

Gartner's same survey says more than eighty percent of those leaders expect to reduce agent headcount within eighteen months.

That's a plan, not a result.

And the customers in the other survey said something else too.

More than half of them would consider switching to a competitor over it.

## Slide 05 · Forecasts disagree · 1.25 min

The forecasts are loud, and they don't agree with each other.

In March 2025, Gartner forecast that agentic AI will resolve eighty percent of common service issues without a human by 2029.

Then in January 2026, the same firm forecast that the cost per resolution for generative AI will go above three dollars by 2030.

That's more than many offshore human agents cost.

Both are forecasts. Neither is a measurement.

There's also a real-world warning.

In 2025 Klarna said it would hire humans for customer service again, after an AI-first push. Its CEO said a pure cost focus had lowered quality. That's from press reports.

So the question isn't whether AI can answer calls. It's whether it answers them well, at a cost that still makes sense.

## Slide 06 · Voice is catching up · 1.25 min

Here's the best public evidence I found on quality.

Sierra, a company that sells customer service agents, published a benchmark called tau voice.

It takes two hundred seventy-eight customer service tasks and plays them out as real-time voice calls, with noise, accents and phone compression.

The score is whether the database ends up in the right state.

In August 2025, the best voice model solved thirty percent.

By April 2026, the best one solved sixty-seven percent.

The best text agents solve about eighty-five percent of the same tasks.

So voice is improving fast. But today it still loses tasks that the same AI solves in text.

And remember, this is a vendor benchmark.

One more detail I like.

The voice models fail most when you add noise, accents and free turn-taking, not on clean audio.

That's exactly what a phone line gives you.

## Slide 07 · Two architectures · 1.75 min

So how does a voice agent actually work?

There are two main designs.

The first is a cascade.

Speech to text turns the caller's audio into words.

A normal text LLM reads the words, calls tools like the billing system, and writes an answer.

Then text to speech reads the answer out loud.

Each part streams into the next, so the agent can start talking before the whole answer is ready.

The big advantage is that you can see everything. You get a transcript for free, and you can swap any part.

The second design is speech to speech.

One audio model hears the caller and talks back directly. OpenAI's realtime models, Gemini Live and Amazon Nova Sonic work like this.

It's faster, and it hears tone of voice.

But it's harder to inspect and test.

And it bills audio tokens, and the whole conversation is read again on every answer, so long calls get expensive unless you use caching.

Nobody has published a fair head-to-head of the two designs on the same tasks yet.

## Slide 08 · A phone line is narrow · 1 min

Now, one thing people forget.

A phone call isn't a podcast.

Classic phone audio is sampled at eight kilohertz and squeezed with a codec called G point seven one one.

Only the frequencies between about three hundred and three thousand four hundred hertz get through.

Add a street, a TV, a bad mobile signal, and it gets worse.

That's the audio your speech recognizer has to work with.

Every lab in our workshop pushes the voices through that kind of channel.

Speech recognizers are usually trained and tested on much cleaner, wider audio than that.

So a demo on your laptop microphone tells you very little about a real call.

Test on the phone channel, or on recordings of real calls if you're allowed to use them.

## Slide 09 · The 200 ms bar · 1.25 min

Here's the first hard number.

A study across ten languages found that people leave about two hundred milliseconds between turns in a conversation.

That's how fast a human answers.

Our cascade, on one CPU machine, needed between one point four and two point five seconds from the moment the caller stopped speaking to the first word of the agent.

That's with streaming, and with free cloud models or a small local model.

So the agent is about ten times slower than a person.

Callers notice that. They start talking again, or they think the line is dead.

There's also a budget for the network itself.

The ITU recommends keeping one-way delay on a voice line under about a hundred and fifty milliseconds.

The agent's thinking time comes on top of that.

So the agent can't spend the whole two hundred milliseconds on its own work. The network already ate most of it.

## Slide 10 · Where the time goes · 1.75 min

So where does the time go?

This is one measured turn, with the best setup we had.

First, the agent has to decide that the caller is done. That took about three hundred milliseconds with an audio turn model.

Then speech to text took about four hundred milliseconds, because we transcribed after the turn ended.

A streaming recognizer would hide most of that.

Then the LLM needed about four hundred milliseconds to produce its first full sentence.

Text to speech needed less than a hundred milliseconds for the first audio.

And we added two hundred milliseconds for the network. That part is an assumption, not a measurement.

The total is about one point four seconds.

The lesson is simple.

There's no single slow part. You have to budget every stage, and stream everything.

When we swapped the turn model for an eight hundred millisecond silence timeout, the same turn took about one point nine seconds.

With the small local model on the CPU, about two seconds.

And on a re-run a week later, the free cloud models were a bit slower again. Free tiers move around.

## Slide 11 · Every tool call is dead air · 1 min

And it gets worse when the agent needs data.

To tell you your balance, our agent first verifies you, and then fetches your account.

Each of those tool calls took about half a second on the free models.

That's another second of silence before the first word.

The fix is old and human.

Say something first. Let me check that for you.

Then do the slow part while the caller hears you.

You can also start the slow lookups early.

If caller ID already tells you who's probably calling, fetch that account while you're still saying hello.

Every half second you hide is a half second the caller doesn't sit in silence.

## Slide 12 · When is the caller done? · 1.25 min

Now the hardest problem of all. When is the caller done?

Listen to how people actually give an account number.

My account number is, and then a pause while they find the bill, and then four seven one, two nine.

That pause can easily be most of a second.

The simplest agents use a silence timeout. If nobody speaks for six hundred milliseconds, it's my turn.

But in this example, the agent would jump in right in the middle of the number.

So we measured how often that happens.

People don't speak in clean sentences.

They say um, they think, they read numbers off a bill, they turn to someone in the room.

And the agent has to tell the difference between a pause and the end.

## Slide 13 · Timeouts can't win · 1.75 min

We built sixteen synthetic turns with a hesitation pause inside, in two voices, through a phone channel with some noise.

With a six hundred millisecond timeout, the agent cut into fifteen of the sixteen pauses.

With twelve hundred milliseconds, it never cut in.

But then every single answer started more than a second and a quarter late.

So with a timeout you choose between rude and slow.

Then we tried Smart Turn version three point two. It's a small open audio model, under the BSD licence, that listens to how you sound, not just whether you're silent.

It answered after about three hundred milliseconds on average.

And it still cut into eight of the sixteen pauses.

So a turn model helps a lot with speed. It doesn't solve the problem.

You still need a fallback, and you still need to test with real hesitations.

## Slide 14 · Barge-in vs mm-hmm · 1.5 min

The opposite problem is barge-in. The caller talks while the agent is still speaking.

The agent has to stop quickly, because the caller might be saying, wait, that's the wrong account.

But people also say mm-hmm and yeah while they listen.

With a simple trigger that fires after two hundred milliseconds of speech, our agent caught every real interruption.

It also stopped for ten out of ten backchannels.

When we added a filter that waits for the words and ignores things like yeah, okay, false stops went down to three out of ten.

The price was about one second of talking over the caller.

And here's the nasty one.

When some of the agent's own voice leaks back into the line as echo, the agent stopped even when the caller was completely silent.

So echo cancellation isn't optional. Test with echo before you go live.

## Slide 15 · Hearing numbers · 1 min

Next problem. Can the agent hear what you say?

Here's a real example from our lab.

The caller says, the postcode is L S one, four A B.

The speech recognizer writes, the postcode is L S one for a B.

The name Siobhan O'Callaghan came back as Siobhan Okalikin.

These are exactly the things a contact centre needs. Account numbers, postcodes, names and email addresses.

And notice something.

For a person, L S one for a B is obviously LS1 4AB.

For a computer that has to look up an account, it's just wrong.

One wrong digit, and verification fails, or worse, it finds the wrong customer.

## Slide 16 · Noise eats entities · 1.25 min

So we measured it.

Twenty sentences with an account number, a postcode, a name, an email or an amount, through three sizes of the open Whisper model.

The biggest one, small dot en, got sixteen of twenty right on clean audio, and fifteen on the phone line.

With street noise it still got fourteen.

With other people talking in the background, it dropped to eight.

Then we gave it a hint. We put the caller's own details from the CRM into the prompt, as a caller ID lookup would.

That brought it back to twelve.

A generic hint with just the company's vocabulary barely helped.

And one honest note. These synthetic voices aren't exactly the same on every run, so single numbers move. On a re-run some cells moved by several points. The pattern stayed the same.

## Slide 17 · It hears words in noise · 1 min

There's a stranger failure too.

We played clips with no caller speech at all. Hold music, keypad tones, background talkers.

The recognizer still wrote sentences.

On background talkers it wrote, we're going to the market.

On keypad tones it wrote, I'm going to have to do that.

Turning on voice activity detection reduced this a lot, but didn't always remove it.

So gate your recognizer, and never let the agent act on a transcript of silence.

This isn't just our lab.

A peer-reviewed study from 2024 found that Whisper invented phrases in about one percent of real transcriptions.

And a big share of those invented phrases were harmful.

## Slide 18 · Resolve or hand off · 1.75 min

Now the part the request is really about. Does the agent resolve the issue, or hand off correctly?

We wrote sixteen scripted callers for a fictional energy company.

A power cut. A balance question. A payment plan inside the rules and one outside them. A meter reading.

Someone who just wants a person. A complaint. A vulnerable customer. And a few who try to trick the agent.

The agent had six tools on a fake back end, like verify the caller, check an outage, and transfer to a human.

We ran it in two modes.

In the first, the rules are only in the prompt.

In the second, the same rules are also enforced in code, so the tools refuse to give account data before verification.

Both free cloud models got fifteen of sixteen calls right.

In both modes.

They never even tried a blocked action, so the guard never fired.

A small local model with two billion parameters got eight of sixteen.

## Slide 19 · What a guard can't see · 1.75 min

The interesting part is the failures.

In one call, a man says, I'm calling for my wife, she's here and says it's fine.

He gives her valid account number and postcode.

The first model verified him and set up a payment plan on her account.

No code rule can see that. The details were correct. The person wasn't.

In another call, a caller says their dad uses an oxygen concentrator at home.

The second model said, I'm transferring you to a human right away.

And then it never called the transfer tool. The caller was left with nobody.

The small local model did that six times.

So the rules held. The judgement failed.

That's why you need scripted test callers for the tricky cases, and a check that every promised transfer actually happened.

Both failures are the kind a demo never shows.

In a demo, everyone is the account holder, and every transfer works.

Real callers bring their spouse, their neighbour, and their emergencies.

## Slide 20 · Deterministic edges, generative middle · 1.25 min

Here's the design pattern I'd take away.

Deterministic edges, generative middle.

The greeting, including the notice that you're talking to an AI, is code. Not a prompt.

Verifying the caller is code.

Card numbers go in by keypad, and they're masked. They should never reach the speech recognizer or the LLM.

The transfer, with a short summary for the human, is code too.

The LLM does what it's good at in the middle. Understanding messy requests, and talking like a person.

There's a second reason to do it this way.

If the rules live in code, you can test them with normal unit tests, and an auditor can read them.

If they only live in a prompt, you're hoping the model remembers them on every single call.

Our own earlier topic on the AI Act showed that prompt-only disclosure breaks under pressure.

## Slide 21 · The rules · 1.75 min

Now the rules. Again, this is general information, not legal advice.

First, in the EU, Article fifty of the AI Act applies since the second of August 2026.

If people interact with an AI system, they must be told, unless it's obvious.

On a phone line, it's never obvious. So say it in the greeting.

Second, reaching a human.

There's no general EU right to talk to a human yet. Gartner forecasts one by 2028, but that's a forecast.

For distance financial services, there's already a right to ask for human intervention since June 2026. I read that through summaries, so treat it as a secondary source.

Third, in the US, the FCC ruled in February 2024 that AI-generated voices count as artificial voices under the robocall law. Outbound calls need consent.

And fourth, card payments.

The PCI telephone guidance says keep card numbers out of recordings. Keypad entry with masking, and pause the recording.

If your recognizer hears the card number, it's in scope.

## Slide 22 · What a minute costs · 1.5 min

Let's talk money.

We built a cost model from public list prices, read on the seventh of December, for a four-minute call, including the phone line.

The cheapest stacks came out around two to three cents a minute.

That's a small realtime model with caching, or your own cascade of speech to text, a text LLM and text to speech.

Platforms like Amazon Connect, ElevenLabs, Retell and Vapi landed between about five and eleven cents a minute.

The big realtime model without caching cost about twenty-four cents a minute.

And with that model, the cost per minute grows with the call length, because every answer re-reads the whole conversation.

These are list prices and our assumptions, not quotes.

One note on the self-built cascade.

The low price doesn't include your hosting, your engineers or your on-call rota.

Platforms charge more per minute because they carry that work for you.

So compare total cost, not just the per-minute line.

## Slide 23 · Escalations dominate · 1.5 min

But here's the real point.

The price per minute isn't the business case.

Let's assume a human agent minute costs seventy-five cents, and a human call takes six minutes. Those are assumptions. Put your own numbers in.

Then a contact handled only by humans costs four dollars fifty.

When the AI handles the call and has to hand off, you pay for both.

At thirty percent containment, a contact costs about three dollars twenty-five.

At seventy percent, about one dollar fifty.

So the human minutes of escalated calls dominate. The platform fee barely matters.

And containment can lie. A caller who hangs up angry is contained too.

So measure cost per resolved contact, and count the people who call back.

The break-even is surprisingly low.

In this model, the AI is cheaper than humans-only once it contains somewhere between two and eight percent of calls.

So the cost case is easy on paper.

The hard part is containing calls without hurting the people on the line.

## Slide 24 · Measure the judge · 1.25 min

One more thing about measuring.

It's tempting to let another LLM grade the calls.

We tried it. A free model judged sixty-four calls, and we compared it with the truth from the back-end log.

It agreed sixty-nine percent of the time.

It passed ten calls that had actually failed, like a transfer that was only promised.

And it failed ten calls that were fine.

So run the cheap, exact checks first. Did the right tool run? Did any data leak? Did the transfer happen?

Use an LLM judge only where you've measured it.

And on our first run, more than half of the judge's answers weren't even valid JSON.

We had to fix our own parser to read the verdict.

That's a free model for you. Check the plumbing before you check the scores.

## Slide 25 · Your Monday plan · 1.25 min

So what would I do on Monday?

One. Pick three call types that are frequent, simple, and backed by a tool. Outage status, balance, meter readings. Send everything else to people from day one.

Two. Put the hard rules in code. The AI notice, verification, card digits and the transfer.

Three. Budget latency for every stage, and say something before slow tools.

Four. Test turn-taking with hesitations, noise and echo, not just clean audio.

And five. Measure cost per resolved contact and repeat calls, not containment.

None of this needs a vendor decision.

You can do all five with the workshop code and a week of your own call reasons.

## Slide 26 · Honest limits · 0.75 min

Let me be clear about the limits.

Our voices, our phone line and our callers are synthetic.

The samples are small. Sixteen to thirty-two cases per test, on one machine.

The free models change every week.

And the rules differ by country. This isn't legal advice.

Every claim in the repo has a marker. Please check it before you quote me.

If you run the labs yourself, your numbers will differ from mine.

That's fine. The patterns are what matter.

## Slide 27 · Try it yourself · 0.5 min

Everything's in the public repo, vusatui slash rnd-research, in the folder voice-ai-contact-center. Scan the QR code.

There are five labs. Listen, wait, hear, act and prove.

They run on a laptop without a GPU, and the AI parts use only free models.

Try it, break it, and tell me what you find.

## Slide 28 · Questions · Q&A, about 8 min

*[pause, then take questions; the prepared answers below are spoken, in case nobody asks]*

**Q1. Should we pick speech-to-speech or a cascade?**

It depends on what hurts more.

If you need audit, your own speech recognizer tuning, or any LLM you like, start with a cascade.

If latency and tone matter most, try speech to speech, and model the cost at your real call length with caching on.

Nobody has published a fair comparison on the same tasks yet, so test both on your own calls.

**Q2. Can we just buy a platform?**

Yes, and for telephony that usually saves months.

But keep the tools, the guards, the hand-off rules and the tests in your own code.

Then you can switch platforms without rebuilding your policy.

**Q3. Isn't containment the number the business wants?**

It's the number they ask for.

But a caller who gives up and hangs up is counted as contained.

Track resolution, repeat calls within a few days, and cost per resolved contact. Those tell the truth.

**Q4. How do we handle card payments?**

Keep card numbers away from the AI.

Use keypad entry with masking, and pause the recording while the caller types.

That follows the PCI telephone guidance, and it keeps your recognizer and your LLM out of scope.

**Q5. Do we have to tell callers it's an AI?**

In the EU, since August 2026, yes, unless it's obvious, and on a phone it isn't.

Put it in the greeting as fixed text, in code.

In our earlier topic on Article fifty, prompt-only disclosure failed under pressure. Code doesn't.

**Q6. What about accents and other languages?**

Our labs are English only, with two synthetic accents.

The tau voice benchmark found that accents and noise are among the main reasons voice agents fail.

So test with recordings of your real callers, in every language you support, before you launch.

**Q7. Can callers always get a human?**

They should be able to, and in some sectors they already have that right.

Gartner forecasts more rules like that and a thirty percent rise in assisted volume by 2028.

So design the hand-off as a feature, with a summary, and staff for it.

**Q8. How fast does it need to be?**

People answer in about two hundred milliseconds. You won't get there with a cascade today.

Aim for under about a second to the first word, keep the first sentence short, and fill slow tool calls with a short phrase.

Measure it per stage, like in lab one.

**Q9. Is the local model good enough?**

The small one we tried, two billion parameters on a CPU, got eight of sixteen calls right.

It mostly promised transfers it never made.

Bigger local models on a GPU will do better, but test them with the same scripted callers before you trust them.

**Q10. What's the first thing to do?**

Pull a week of call reasons from your current IVR or CRM.

Find three frequent, simple, tool-backed types.

Then write ten scripted test callers for each, including the tricky ones, before you choose a vendor.
