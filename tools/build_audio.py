#!/usr/bin/env python3
"""Tighten the ElevenLabs VO, prepend a cold-open hook, and emit a word-timing map.

Usage: python3 -I tools/build_audio.py
Inputs : src/voice.mp3, transcript_raw.json (ElevenLabs Scribe output)
Outputs: project/assets/vo_edit.mp3, project/timing.json
"""
import json, subprocess, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "voice.mp3")
OUT = os.path.join(ROOT, "project", "assets")
os.makedirs(OUT, exist_ok=True)

data = json.load(open(os.path.join(ROOT, "transcript_raw.json")))
words = [w for w in data["transcripts"][0]["words"] if w["type"] == "word"]

# 1) Phrase segments: split where the silence between words is > 0.40 s.
SPLIT = 0.40
segs, cur = [], [words[0]]
for a, b in zip(words, words[1:]):
    if b["start"] - a["end"] > SPLIT:
        segs.append(cur); cur = [b]
    else:
        cur.append(b)
segs.append(cur)

PRE, POST = 0.06, 0.10          # handles around each phrase
GAP_DEFAULT = 0.22              # silence inserted between phrases (=> ~0.38 s perceived pause)
# Dramatic beats keep a longer breath (keyed by first word of the following phrase)
GAP_KEEP = {"Masa": 0.45, "Kini,": 0.45, "Selagi": 0.35, "pulanglah.": 0.40, "Selamat": 0.40}

# 2) Hook: cold open "Selagi ibu dan ayah masih ada," then a hang before the story starts.
hook_words = [w for w in words if 23.4 <= w["start"] <= 25.2]
HOOK_IN, HOOK_OUT = hook_words[0]["start"] - PRE, hook_words[-1]["end"] + 0.18
HOOK_HANG = 0.85                 # silence for the title hit / whoosh

pieces, timing, t = [], [], 0.0
def add_piece(a, b, ws, section):
    global t
    pieces.append((a, b))
    for w in ws:
        timing.append({"text": w["text"], "start": round(t + (w["start"] - a), 3),
                       "end": round(t + (w["end"] - a), 3), "section": section})
    t += b - a

def add_gap(d):
    global t
    pieces.append(("gap", d)); t += d

add_piece(HOOK_IN, HOOK_OUT, hook_words, "hook")
add_gap(HOOK_HANG)
story_start = t
for i, s in enumerate(segs):
    if i:
        add_gap(GAP_KEEP.get(s[0]["text"], GAP_DEFAULT))
    a = max(0.0, s[0]["start"] - PRE)
    b = s[-1]["end"] + POST
    add_piece(a, b, s, "story")
add_gap(1.6)  # tail for outro card / music sting
total = t

# 3) Render with ffmpeg: trim each piece with 15 ms fades, concat.
filters, labels = [], []
for i, p in enumerate(pieces):
    if p[0] == "gap":
        filters.append(f"anullsrc=r=44100:cl=mono,atrim=0:{p[1]:.3f}[p{i}]")
    else:
        a, b = p; d = b - a
        filters.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=mono,"
                       f"afade=t=in:d=0.015,afade=t=out:st={d-0.03:.3f}:d=0.03[p{i}]")
    labels.append(f"[p{i}]")
filters.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=7[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-filter_complex", ";".join(filters),
                "-map", "[out]", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "160k",
                os.path.join(OUT, "vo_edit.mp3")], check=True)

orig = words[-1]["end"] - words[0]["start"]
json.dump({"total": round(total, 3), "story_start": round(story_start, 3), "words": timing},
          open(os.path.join(ROOT, "project", "timing.json"), "w"), indent=1, ensure_ascii=False)
print(f"segments={len(segs)} original_speech_span={orig:.2f}s edited_total={total:.2f}s story_start={story_start:.2f}s")
for w in timing:
    print(f'{w["start"]:6.2f} {w["end"]:6.2f} {w["section"]:5} {w["text"]}')
