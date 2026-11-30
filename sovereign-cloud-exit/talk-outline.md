# Talk outline (~35 min): "Leaving is a feature: sovereign cloud and vendor exit, measured"

> General information, not legal advice. Audience: engineers, architects, platform and delivery leads who get the question "can we get off our US hyperscaler, and use EU-hosted LLMs?".
> Goal: separate *sovereignty posture* (where should this run, under whose control) from *exit readiness* (how fast can we leave anything), show what the
> EU texts already require, and show with our workshop numbers where an exit really hurts.
> Legend: ✅ verified source, 🟡 vendor claim, 🟠 secondary, ❌ unverified, 🧪 measured in our workshop, 🔮 forecast (see `research.md`, `workshop-plan.md`).

| # | Min | Section | Content | Visual / demo |
|---|---|---|---|---|
| 1 | 0-3 | Hook | "We need an exit plan by Friday." Two very different requests hide in that sentence: *who can reach our data* and *how fast can we leave*. | two doors |
| 2 | 3-8 | Why now | Gartner USD 80 bn forecast 🔮; EC EUR 180 m tender with the Cloud Sovereignty Framework ✅; CADA proposal ✅ (not law); CLOUD Act text ✅ and the French Senate testimony 🟠; 702 sunset but still running ✅; licence shocks (VMware, Terraform, MinIO) 🟠 | dated timeline |
| 3 | 8-12 | What "sovereign" means officially | 8 objectives, SEAL-0..4, weights (supply chain 20 %) ✅; tender result: three at SEAL-3, one at SEAL-2 with Google tech ✅; hyperscaler partitions 🟡; our fictional scoring lab 🧪 | SEAL ladder + weights bar |
| 4 | 12-16 | The rights you already have | Data Act Chapter VI: notice <= 2 months, transition 30 days (7 months max), retrieval >= 30 days, zero switching charges from 12 Jan 2027 ✅; DORA exit plan per contract, tested ✅ | the clock |
| 5 | 16-21 | Where lock-in lives | Lock-in map of "parcelhub": 45.7 % openness, 9 T3 resources (IAM, KMS keys, workflow, triggers, object lock); refactors before exit -> 66.4 % 🧪 | tier bars, "decouple first" list |
| 6 | 21-25 | Data: "S3-compatible" is not one thing | 14 behaviour probes: 14 / 13 / 8; Garage accepted object lock and let us delete; tags lost; 30 old versions left behind; cut-over with 0 code changes 🧪 | probe matrix, live demo |
| 7 | 25-29 | AI: switching the model is easy, switching the behaviour is not | 0 % fully correct with the prompt "as written" on all three providers; 63-79 % with a portable prompt; who serves a free model; EU routing needs a paid plan 🧪 | before/after table |
| 8 | 29-32 | The exit plan as code | completeness vs DORA RTS Art. 10; clock; 20-week runbook vs 30-day window: 14 weeks must happen before notice 🧪 | plan check output |
| 9 | 32-35 | What to do on Monday | classify, map, decouple, contract, drill; honest limits; repo link | checklist + QR |
| - | 35-45 | Q&A | see `talk-script.md` Q&A section | |

Fallback if a demo fails: all outputs are committed in `workshop/results/`.
