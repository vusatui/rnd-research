#!/usr/bin/env python3
"""Write ../present.html: an offline presenter for the exported slides, adapted from
system-one-models/presentation/serious/tools/make_presenter.py (without demo video and ambient sound).
Open it in Chrome (double-click; works from file://, no server, no network).

Keys: → / Space / PageDown next · ← / PageUp previous · Home/End · F fullscreen · N speaker notes · P audience window
Slides build in (elements fade in top to bottom, from the inline SVG export). The presenter window shows the notes
(one sentence per line); P opens a synced audience window (slides only, no notes, no HUD). Both windows stay in sync
(BroadcastChannel, localStorage fallback), whichever one you drive.
   python3 make_presenter.py   (after node export_frames.mjs)"""
import glob, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

pngs = sorted(glob.glob(os.path.join(ROOT, "export", "slide-*.png")))
notes_md = open(os.path.join(ROOT, "speaker-notes.md")).read()
# sentence end = . ? ! (optionally followed by a closing quote/bracket) + space + a capital, digit, quote or stage direction;
# decimals ("0.16 s") and "e.g." never match because they aren't followed by space + capital
SENT = re.compile(r"(?<=[.?!])(?:(?<=[^A-Z]\.)|(?<=[?!]))\s+(?=[A-Z0-9\"“(&<])|(?<=</em>)\s+")
notes = {}
for m in re.finditer(r"^## Slide (\d+) · (.+?)\n(.*?)(?=^## |^---|\Z)", notes_md, re.S | re.M):
    body = html.escape(m.group(3).strip())
    body = re.sub(r"\*\[(.+?)\]\*", r"<em>[\1]</em>", body)
    parts = []
    for p in body.split("\n\n"):
        items = re.findall(r"^- \*\*(\d+):(\d+)\*\* — (.+)$", p, re.M)
        if items:  # timestamped demo comments: highlighted while the clip plays, click = seek
            parts.append("<ol class=ts>" + "".join(f'<li data-t="{int(a) * 60 + int(b)}"><b>{a}:{b}</b> {t}</li>' for a, b, t in items) + "</ol>")
        else:  # prose: one sentence per line, small gap between lines, bigger gap between paragraphs
            sents = [x.strip() for x in SENT.split(" ".join(p.split())) if x.strip()]
            parts.append("<ul class=ph>" + "".join(f"<li>{x}</li>" for x in sents) + "</ul>")
    notes[int(m.group(1))] = f"<h3>Slide {m.group(1)} · {html.escape(m.group(2))}</h3>" + "".join(parts)

slides = []
for p in pngs:
    n = int(os.path.basename(p).split("-")[1])
    svg = open(p[:-4] + ".svg").read() if os.path.exists(p[:-4] + ".svg") else ""
    slides.append({"svg": svg, "img": "export/" + os.path.basename(p), "notes": notes.get(n, "")})

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Talk to me like a person · presenter</title>
<style>
html,body{margin:0;height:100%;background:#0e1628;overflow:hidden;font-family:system-ui,sans-serif}
#stage{position:absolute;left:50%;top:50%;width:1600px;height:900px;transform-origin:0 0;background:#fff}
#stage img.slide{position:absolute;inset:0;width:1600px;height:900px}
#svg{position:absolute;inset:0;width:1600px;height:900px;background:#fff}#svg svg{width:1600px;height:900px;display:block}
@keyframes bi{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.bi{opacity:0;animation:bi .5s ease-out forwards}
#hud{position:fixed;right:14px;bottom:10px;color:#8b9cb5;font:13px monospace;opacity:.0;transition:opacity .3s}
body:hover #hud{opacity:.8}
#notes{position:fixed;left:0;right:0;bottom:0;max-height:38vh;overflow:auto;background:rgba(14,22,40,.96);color:#e8edf4;
  font:20px/1.5 Georgia,serif;padding:12px 28px;display:none;border-top:3px solid #e8590c}
#notes ul.ph{list-style:none;padding:0;margin:0 0 18px}#notes ul.ph li{margin:0 0 8px;padding-left:10px;border-left:3px solid rgba(139,156,181,.35)}
#notes h3{font:600 15px system-ui;color:#e8590c;margin:6px 0}
#aud{position:fixed;right:14px;top:10px;font:13px system-ui;color:#e8edf4;background:#e8590c;border:0;border-radius:6px;padding:6px 10px;cursor:pointer;opacity:.25;transition:opacity .3s}
#aud:hover{opacity:1}
body.audience #notes,body.audience #hud,body.audience #aud{display:none!important}
body.audience{cursor:none}
</style></head><body>
<div id="stage"><img class="slide" id="img" alt=""><div id="svg"></div></div>
<div id="notes"></div><div id="hud"></div><button id="aud" title="P: open the audience window">audience window (P)</button>
<script>
const S = SLIDES;
const AUDIENCE = new URLSearchParams(location.search).get("view") === "audience";
if (AUDIENCE) { document.body.classList.add("audience"); document.title = "Talk to me like a person"; }
let i = 0, peer = false;
const img = document.getElementById("img"), notes = document.getElementById("notes"), hud = document.getElementById("hud"), stage = document.getElementById("stage");
S.forEach(s => { const p = new Image(); p.src = s.img; });
// ---- sync between the presenter window and the audience window (BroadcastChannel, localStorage fallback) ----
const CH = "voice-ai-contact-center-deck", ME = Math.random().toString(36).slice(2);
let bc = null; try { bc = new BroadcastChannel(CH); bc.onmessage = (e) => recv(e.data); } catch (_) {}
addEventListener("storage", (e) => { if (e.key === CH && e.newValue) { try { recv(JSON.parse(e.newValue)); } catch (_) {} } });
function send(m) { m.from = ME; m.n = Date.now() + Math.random(); if (bc) bc.postMessage(m); try { localStorage.setItem(CH, JSON.stringify(m)); } catch (_) {} }
const seen = new Set();
function recv(m) {
  if (!m || m.from === ME || seen.has(m.n)) return; seen.add(m.n);
  if (m.type === "hello") { peer = true; if (!AUDIENCE) send({ type: "slide", i }); status(); return; }
  if (m.type === "slide") { peer = true; if (m.i !== i) show(m.i, true); status(); }
}
function openAudience() { window.open(location.pathname + "?view=audience#" + (i + 1), "voice-audience", "popup,width=1280,height=720"); }
document.getElementById("aud").onclick = openAudience;
// ---------------------------------------------------------------------------------------------------------
function fit() { const k = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.transform = `scale(${k}) translate(-50%,-50%)`; }
function show(n, remote) {
  n = Math.max(0, Math.min(S.length - 1, n)); i = n; const s = S[i];
  img.src = s.img; notes.innerHTML = AUDIENCE ? "" : s.notes; build(s);
  history.replaceState(null, "", "#" + (i + 1)); status();
  if (!remote) send({ type: "slide", i });
}
const svgBox = document.getElementById("svg");
function build(s) {  // build-in: the slide's elements fade in, top to bottom
  if (!s.svg) { svgBox.innerHTML = ""; return; }
  svgBox.innerHTML = s.svg; const root = svgBox.querySelector("svg"); if (!root) return;
  const els = [...root.children].filter(e => e.tagName !== "defs" && e.tagName !== "metadata" && e.tagName !== "style");
  const ys = els.map(e => { try { const b = e.getBoundingClientRect(); return b.top * 3 + b.left * 0.2; } catch (_) { return 0; } });
  const order = els.map((e, k) => k).sort((a, b) => ys[a] - ys[b]); const step = Math.min(60, 1100 / Math.max(1, els.length));
  order.forEach((k, r) => { const e = els[k]; e.classList.remove("bi"); e.style.animationDelay = (r * step) + "ms"; e.classList.add("bi"); });
}
function status() { if (AUDIENCE) return; hud.textContent = `${i + 1}/${S.length}  ·  N notes  F fullscreen  P audience window${peer ? " (linked)" : ""}`; }
addEventListener("keydown", e => {
  const k = e.key;
  if (["ArrowRight", "PageDown", " "].includes(k)) { e.preventDefault(); show(i + 1); }
  else if (["ArrowLeft", "PageUp", "Backspace"].includes(k)) { e.preventDefault(); show(i - 1); }
  else if (k === "Home") show(0); else if (k === "End") show(S.length - 1);
  else if (!AUDIENCE && (k === "n" || k === "N")) notes.style.display = notes.style.display === "block" ? "none" : "block";
  else if (!AUDIENCE && (k === "p" || k === "P")) openAudience();
  else if (k === "f" || k === "F") document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
});
addEventListener("resize", fit); fit();
if (!AUDIENCE) notes.style.display = "block";
i = -1; show((parseInt(location.hash.slice(1)) || 1) - 1, AUDIENCE);
send({ type: "hello" });
</script></body></html>"""
page = page.replace("const S = SLIDES;", "const S = " + json.dumps(slides) + ";", 1)
open(os.path.join(ROOT, "present.html"), "w").write(page)
print("present.html:", len(slides), "slides,", sum(1 for s in slides if s["notes"]), "with notes")
