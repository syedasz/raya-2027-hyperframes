#!/usr/bin/env python3
"""Generate the Hyperframes composition (project/index.html) from project/timing.json.

Every caption/word highlight is keyed to the ElevenLabs word timestamps, so re-running
build_audio.py + this script keeps motion graphics locked to the voice.
Usage: python3 -I tools/gen_composition.py
"""
import json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "project", "timing.json")))
W = T["words"]
TOTAL = T["total"]
STORY = T["story_start"]

def find(text, after=0.0):
    for w in W:
        if w["text"].strip(",.").lower() == text.lower() and w["start"] >= after:
            return w
    raise KeyError(text)

# ---- key beats (all derived from VO) -------------------------------------
t_dulu = find("Dulu")["start"]
t_baju = find("Baju")["start"]; t_kasut = find("kasut")["start"]; t_hati = find("hati")["start"]
t_gembira_end = find("gembira")["end"]
t_masa = find("Masa")["start"]; t_dewasa_end = find("dewasa")["end"]
t_kenangan1 = find("kenangan")["start"]; t_yang = find("Yang")["start"]
t_dirindui_end = find("dirindui")["end"]
t_kini = find("Kini")["start"]
t_selagi2 = find("Selagi", after=STORY)["start"]
t_ada2_end = find("ada", after=STORY)["end"]
t_pulang = find("pulanglah")["start"]; t_pulang_end = find("pulanglah")["end"]
t_harga = find("Hargailah")["start"]; t_mereka_end = find("mereka")["end"]
t_selamat = find("Selamat")["start"]

# ---- caption phrases (story only). mode: bottom | big | none ---------------
PHRASES = [
    ("Dulu, setiap kali tiba Aidilfitri,", "bottom"),
    ("kita tak sabar menunggu pagi raya.", "bottom"),
    ("Baju baharu, kasut baharu,", "none"),      # replaced by checklist motion graphic
    ("hati penuh gembira.", "none"),
    ("Masa berlalu,", "bottom"),
    ("kita semakin dewasa.", "bottom"),
    ("Yang tinggal hanyalah kenangan indah", "bottom"),
    ("bersama keluarga yang sentiasa dirindui.", "bottom"),
    ("Kini,", "none"),                           # replaced by KINI title hit
    ("kita pula mencipta kenangan", "bottom"),
    ("bersama keluarga.", "bottom"),
    ("Selagi ibu dan ayah masih ada,", "big"),
    ("pulanglah.", "none"),                      # hero word
    ("Hargailah mereka.", "big"),
    ("Selamat Hari Raya Aidilfitri.", "none"),   # outro card
]
story_words = [w for w in W if w["section"] == "story"]
phr, i = [], 0
for text, mode in PHRASES:
    n = len(text.split())
    ws = story_words[i:i + n]; i += n
    assert " ".join(w["text"] for w in ws) == text, (text, [w["text"] for w in ws])
    phr.append((ws, mode))
assert i == len(story_words)

hook_words = [w for w in W if w["section"] == "hook"]

clips, tl = [], []           # html fragments, gsap lines
def clip(id_, start, dur, track, inner, cls="", style=""):
    clips.append(f'<div id="{id_}" class="clip {cls}" data-start="{start:.2f}" data-duration="{dur:.2f}" '
                 f'data-track-index="{track}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{inner}</div>')
def g(s): tl.append(s)

# ---- base video + grading -------------------------------------------------
# Video EDL: (comp_in, comp_out, source_in, note). Source = Raya2027_20261216114318.mp4 (30 s, 24 fps).
EDL = [
    (0.0,                STORY,              20.00, "HOOK flash-forward: salam ibu (cium tangan)"),
    (STORY,              t_masa - 0.1,       0.00,  "DULU: budak dengan sampul duit raya"),
    (t_masa - 0.1,       t_yang - 0.2 + 1.13, 10.00, "Masa berlalu: lelaki buka album"),
    (t_yang - 0.2 + 1.13, t_kini - 0.1,      14.17, "Kenangan: foto dalam album -> dissolve -> sebak"),
    (t_kini - 0.1,       t_selagi2 - 0.4,    22.75, "KINI: peluk & salam ibu ayah"),
    (t_selagi2 - 0.4,    t_pulang - 0.12,    20.00, "Callback: salam ibu (shot hook, kini penuh)"),
    (t_pulang - 0.12,    t_pulang - 0.12 + 1.6, 26.30, "pulanglah: close-up sebak"),
    (t_pulang - 0.12 + 1.6, t_selamat - 0.35, 18.95, "Hargailah: close-up sebak (D)"),
    (t_selamat - 0.35,   TOTAL,              23.40, "Outro bg (bawah overlay)"),
]
vids = []
for k, (a, b, src, note) in enumerate(EDL):
    vids.append(f'  <!-- {note} -->\n  <video id="v{k}" class="clip vseg" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-track-index="1" '
                f'data-media-start="{src:.2f}" src="assets/video.mp4" muted playsinline preload="auto"></video>')
clips.append(f'''<div id="vidwrap" class="clip" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="1">
  <div id="fallback"><span>SLOT VIDEO<br><small>assets/video.mp4</small></span></div>
{chr(10).join(vids)}</div>''')
clips.append(f'<div id="grain" class="clip" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="2"></div>')
clips.append(f'<div id="vignette" class="clip" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="2"></div>')
g('tl.set("#vidwrap", {"--sep": 0, scale: 1.12}, 0);')
g(f'tl.to("#vidwrap", {{scale: 1.0, duration: {STORY:.2f}, ease: "power1.out"}}, 0);')
g(f'tl.set("#vidwrap", {{"--sep": 1}}, {STORY - 0.05:.2f});')                   # DULU = sepia memory
g(f'tl.to("#vidwrap", {{"--sep": 0, duration: 0.6, ease: "power2.out"}}, {t_kini - 0.05:.2f});')  # KINI = full colour
g(f'tl.to("#vidwrap", {{scale: 1.08, duration: {t_mereka_end - t_selagi2 + 0.4:.2f}, ease: "sine.inOut"}}, {t_selagi2 - 0.2:.2f});')
g(f'tl.to("#vidwrap", {{scale: 1.0, duration: 1.2, ease: "power2.out"}}, {t_selamat - 0.3:.2f});')
g('tl.set("#grain", {opacity: 0}, 0);')
g(f'tl.to("#grain", {{opacity: 0.22, duration: 0.3}}, {STORY - 0.05:.2f});')
g(f'tl.to("#grain", {{opacity: 0, duration: 0.6}}, {t_kini - 0.05:.2f});')

# ---- HOOK (cold open) -----------------------------------------------------
hook_inner = '<div class="hookline">' + " ".join(
    f'<span class="hw" id="hw{k}">{html.escape(w["text"])}</span>' for k, w in enumerate(hook_words)) + '<span class="hw" id="hwdots">…</span></div>'
clip("hookdim", 0, STORY + 0.15, 3, "")
clip("hook", 0, STORY + 0.05, 4, hook_inner)
g('tl.set("#hookdim", {opacity: 0.42}, 0);')
g(f'tl.to("#hookdim", {{opacity: 0, duration: 0.25}}, {STORY - 0.12:.2f});')
for k, w in enumerate(hook_words):
    g(f'tl.fromTo("#hw{k}", {{opacity: 0, y: 40, scale: 0.9}}, {{opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "power3.out"}}, {w["start"] - 0.04:.2f});')
g(f'tl.fromTo("#hwdots", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {hook_words[-1]["end"] + 0.1:.2f});')
g(f'tl.to("#hook .hookline", {{scale: 1.35, opacity: 0, duration: 0.3, ease: "power2.in"}}, {STORY - 0.28:.2f});')
clip("flash1", STORY - 0.1, 0.5, 9, "", cls="flash")
g(f'tl.fromTo("#flash1", {{opacity: 0.9}}, {{opacity: 0, duration: 0.4, ease: "power2.out"}}, {STORY - 0.08:.2f});')

# ---- section titles & labels ----------------------------------------------
clip("tdulu", t_dulu - 0.1, 1.5, 5, '<div class="bigtitle">Dulu</div>')
g(f'tl.fromTo("#tdulu .bigtitle", {{opacity: 0, scale: 1.5}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "expo.out"}}, {t_dulu - 0.1:.2f});')
g(f'tl.to("#tdulu .bigtitle", {{opacity: 0, y: -60, duration: 0.35, ease: "power2.in"}}, {t_dulu + 1.0:.2f});')
clip("ldulu", t_dulu + 1.2, t_kini - t_dulu - 1.25, 5, '<div class="label"><i></i>DULU</div>')
g(f'tl.fromTo("#ldulu .label", {{opacity: 0, x: -40}}, {{opacity: 1, x: 0, duration: 0.4, ease: "power3.out"}}, {t_dulu + 1.2:.2f});')
clip("tkini", t_kini - 0.1, 1.4, 5, '<div class="bigtitle kini">Kini</div>')
g(f'tl.fromTo("#tkini .bigtitle", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)"}}, {t_kini - 0.08:.2f});')
g(f'tl.to("#tkini .bigtitle", {{opacity: 0, y: -60, duration: 0.35, ease: "power2.in"}}, {t_kini + 0.85:.2f});')
clip("lkini", t_kini + 1.1, t_selagi2 - t_kini - 1.2, 5, '<div class="label"><i></i>KINI</div>')
g(f'tl.fromTo("#lkini .label", {{opacity: 0, x: -40}}, {{opacity: 1, x: 0, duration: 0.4, ease: "power3.out"}}, {t_kini + 1.1:.2f});')
clip("flash2", t_kini - 0.15, 0.6, 9, "", cls="flash")
g(f'tl.fromTo("#flash2", {{opacity: 0.85}}, {{opacity: 0, duration: 0.5, ease: "power2.out"}}, {t_kini - 0.12:.2f});')

# ---- checklist motion graphic (Baju baharu / Kasut baharu / Hati gembira) -----
items = [("Baju baharu", t_baju), ("Kasut baharu", t_kasut), ("Hati penuh gembira", t_hati)]
chk = '<div class="checklist">' + "".join(
    f'<div class="chip" id="chip{k}"><b class="kd"></b>{txt}</div>' for k, (txt, _) in enumerate(items)) + '</div>'
clip("chk", t_baju - 0.15, t_gembira_end - t_baju + 0.75, 6, chk)
for k, (_, ts) in enumerate(items):
    g(f'tl.fromTo("#chip{k}", {{opacity: 0, x: -80, scale: 0.85}}, {{opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)"}}, {ts - 0.08:.2f});')
g(f'tl.to("#chk .checklist", {{opacity: 0, y: -40, duration: 0.35, ease: "power2.in"}}, {t_gembira_end + 0.3:.2f});')

# ---- year odometer for "Masa berlalu" --------------------------------------
years = list(range(2007, 2028))
odo = '<div class="odo"><div class="odostrip">' + "".join(f"<div>{y}</div>" for y in years) + '</div></div><div class="odocap">masa berlalu</div>'
clip("years", t_masa - 0.2, t_dewasa_end - t_masa + 0.6, 6, odo)
g(f'tl.fromTo("#years", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {t_masa - 0.2:.2f});')
g(f'tl.fromTo("#years .odostrip", {{y: 0}}, {{y: {-(len(years) - 1) * 210}, duration: {t_dewasa_end - t_masa:.2f}, ease: "power3.inOut"}}, {t_masa:.2f});')
g(f'tl.to("#years", {{opacity: 0, duration: 0.3}}, {t_dewasa_end + 0.25:.2f});')

# ---- memory frame + light leak for "kenangan indah ... dirindui" -------------
clip("memframe", t_yang - 0.2, t_dirindui_end - t_yang + 0.7, 6, '<div class="frame"></div>')
g(f'tl.fromTo("#memframe .frame", {{opacity: 0, scale: 1.08, rotation: 0}}, {{opacity: 1, scale: 1, rotation: -1.5, duration: 0.8, ease: "power3.out"}}, {t_kenangan1 - 0.2:.2f});')
g(f'tl.to("#memframe .frame", {{opacity: 0, duration: 0.4}}, {t_dirindui_end + 0.2:.2f});')
clip("leak", t_kenangan1 - 0.3, t_dirindui_end - t_kenangan1 + 0.8, 7, '<div class="leakblob"></div>')
g(f'tl.fromTo("#leak .leakblob", {{x: -700, opacity: 0}}, {{x: 700, opacity: 0.8, duration: {t_dirindui_end - t_kenangan1 + 0.6:.2f}, ease: "sine.inOut"}}, {t_kenangan1 - 0.3:.2f});')

# ---- letterbox for the emotional callback -----------------------------------
clip("lbox", t_selagi2 - 0.4, t_selamat - t_selagi2 + 0.2, 8, '<div class="bar top"></div><div class="bar bot"></div>')
g(f'tl.fromTo("#lbox .top", {{y: -200}}, {{y: 0, duration: 0.6, ease: "power3.out"}}, {t_selagi2 - 0.4:.2f});')
g(f'tl.fromTo("#lbox .bot", {{y: 200}}, {{y: 0, duration: 0.6, ease: "power3.out"}}, {t_selagi2 - 0.4:.2f});')
g(f'tl.to("#lbox .top", {{y: -200, duration: 0.5, ease: "power2.in"}}, {t_selamat - 0.5:.2f});')
g(f'tl.to("#lbox .bot", {{y: 200, duration: 0.5, ease: "power2.in"}}, {t_selamat - 0.5:.2f});')
clip("dim2", t_selagi2 - 0.4, t_selamat - t_selagi2 + 0.3, 3, "")
g(f'tl.fromTo("#dim2", {{opacity: 0}}, {{opacity: 0.45, duration: 0.6}}, {t_selagi2 - 0.4:.2f});')

# ---- hero word "pulanglah." -------------------------------------------------
clip("hero", t_pulang - 0.12, t_harga - t_pulang + 0.05, 10, '<div class="hero">pulanglah.</div>')
g(f'tl.fromTo("#hero .hero", {{opacity: 0, scale: 1.3}}, {{opacity: 1, scale: 1, duration: 0.5, ease: "expo.out"}}, {t_pulang - 0.1:.2f});')
g(f'tl.to("#hero .hero", {{opacity: 0, scale: 0.96, duration: 0.25}}, {t_harga - 0.25:.2f});')

# ---- captions --------------------------------------------------------------
for p, (ws, mode) in enumerate(phr):
    if mode == "none":
        continue
    s = ws[0]["start"] - 0.12
    nxt = next((q[0][0]["start"] for q in phr[p + 1:]), TOTAL)
    e = min(ws[-1]["end"] + 0.45, nxt - 0.1)
    spans = " ".join(f'<span class="w" id="w{p}_{k}">{html.escape(w["text"])}</span>' for k, w in enumerate(ws))
    cls = "cap" if mode == "bottom" else "capbig"
    clip(f"c{p}", s, e - s + 0.05, 11, f'<div class="{cls}">{spans}</div>')
    g(f'tl.fromTo("#c{p} > div", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.25, ease: "power2.out"}}, {s:.2f});')
    g(f'tl.to("#c{p} > div", {{opacity: 0, duration: 0.15}}, {e - 0.12:.2f});')
    for k, w in enumerate(ws):
        g(f'tl.fromTo("#w{p}_{k}", {{"--hl": 0, scale: 1}}, {{"--hl": 1, scale: 1.08, duration: 0.1}}, {w["start"]:.2f});')
        g(f'tl.to("#w{p}_{k}", {{"--hl": 0, scale: 1, duration: 0.15}}, {w["end"] + 0.03:.2f});')

# ---- outro card -------------------------------------------------------------
sparkles = "".join(f'<i class="sp" id="sp{k}" style="left:{x}%;top:{y}%"></i>' for k, (x, y) in enumerate(
    [(14, 30), (82, 26), (24, 62), (76, 66), (50, 20), (10, 48), (90, 50), (36, 78), (64, 80), (30, 16), (70, 14), (52, 88)]))
outro = f'''<div class="ketupat"></div><div class="outro">
  <div class="o1">Selamat Hari Raya</div><div class="o2">Aidilfitri</div><div class="orule"></div>
  <div class="o3">MAAF ZAHIR &amp; BATIN</div></div>{sparkles}'''
clip("outro", t_selamat - 0.35, TOTAL - t_selamat + 0.35, 12, outro)
g(f'tl.fromTo("#outro", {{opacity: 0}}, {{opacity: 1, duration: 0.5}}, {t_selamat - 0.35:.2f});')
g(f'tl.fromTo("#outro .ketupat", {{scale: 1.2, rotation: 0, opacity: 0}}, {{scale: 1, rotation: 8, opacity: 0.35, duration: 3.5, ease: "power2.out"}}, {t_selamat - 0.35:.2f});')
o1 = find("Selamat")["start"]; o2 = find("Aidilfitri", after=t_selamat)["start"]
g(f'tl.fromTo("#outro .o1", {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power3.out"}}, {o1 - 0.1:.2f});')
g(f'tl.fromTo("#outro .o2", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.7, ease: "back.out(1.6)"}}, {o2 - 0.1:.2f});')
g(f'tl.fromTo("#outro .orule", {{scale: 0}}, {{scale: 1, duration: 0.6, ease: "power3.out"}}, {o2 + 0.4:.2f});')
g(f'tl.fromTo("#outro .o3", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power2.out"}}, {o2 + 0.7:.2f});')
for k in range(12):
    st = o1 + 0.2 + k * 0.17
    g(f'tl.fromTo("#sp{k}", {{opacity: 0, scale: 0, rotation: 45}}, {{opacity: 1, scale: 1, rotation: 45, duration: 0.25, ease: "back.out(3)"}}, {st:.2f});')
    g(f'tl.to("#sp{k}", {{opacity: 0.25, scale: 0.6, duration: 0.6, ease: "sine.inOut"}}, {st + 0.35:.2f});')

# ---- SFX (Hyperframes audio clips) -----------------------------------------
SFX = [
    ("riser",     hook_words[-1]["end"] - 0.35, 0.45),
    ("whoosh",    STORY - 0.2, 0.55),
    ("impact",    STORY - 0.06, 0.7),
    ("pop",       t_baju - 0.06, 0.6), ("pop", t_kasut - 0.06, 0.6), ("pop", t_hati - 0.06, 0.6),
    ("whoosh",    t_masa - 0.1, 0.35),
    ("chime",     t_kenangan1 - 0.05, 0.35),
    ("whoosh",    t_kini - 0.25, 0.5),
    ("impact",    t_kini - 0.08, 0.55),
    ("heartbeat", t_selagi2 - 0.45, 0.8),
    ("impact",    t_pulang - 0.1, 0.6),
    ("whoosh",    t_selamat - 0.45, 0.35),
    ("chime",     t_selamat - 0.05, 0.5),
    ("chime",     o2 + 0.6, 0.35),
]
DUR = {"riser": 1.4, "whoosh": 0.9, "impact": 1.6, "pop": 0.12, "chime": 2.2, "heartbeat": 0.8}
audio = [f'<audio id="vo" data-start="0" data-duration="{TOTAL:.2f}" data-track-index="20" data-volume="1" src="assets/vo_edit.mp3" preload="auto"></audio>']
for k, (name, st, vol) in enumerate(SFX):
    audio.append(f'<audio id="sfx{k}" data-start="{max(0, st):.2f}" data-duration="{DUR[name]}" data-track-index="{21 + k}" '
                 f'data-volume="{vol}" src="assets/sfx/{name}.mp3" preload="auto" data-sfx="{name}"></audio>')

JOIN = "\n  "
css = open(os.path.join(ROOT, "tools", "style.css")).read()
doc = f'''<!doctype html>
<html lang="ms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Raya 2027 — Selagi Ibu dan Ayah Masih Ada</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<!-- Hyperframes composition: 1080x1920 @30fps, {TOTAL:.2f}s. Generated by tools/gen_composition.py from ElevenLabs word timings. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="1080" data-height="1920" data-fps="30">
{chr(10).join(clips)}
{chr(10).join(audio)}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  {JOIN.join(tl)}
  tl.set({{}}, {{}}, {TOTAL:.2f});
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
  // fallback card when assets/video.mp4 is not present yet
  document.querySelectorAll("video.vseg").forEach(v => v.addEventListener("error", () => v.style.display = "none"));
</script>
</body>
</html>
'''
open(os.path.join(ROOT, "project", "index.html"), "w").write(doc)
print(f"clips={len(clips)} tweens={len(tl)} sfx={len(SFX)} total={TOTAL}")
