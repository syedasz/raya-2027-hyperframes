# Raya 2027 — "Selagi ibu dan ayah masih ada"

Vertical (1080×1920) Hari Raya ad edited as a **Hyperframes** composition (HTML + GSAP), with every
caption, motion graphic and SFX cue locked to the ElevenLabs word timestamps of the voiceover
(voice: *Zain – Smooth Malay Commercial Ads*).

> Status: **FINAL** — `renders/Raya2027_Final_Hyperframes.mp4` (1080×1920, 30 fps, 34.9 s, H.264 + AAC, ~−15 LUFS).
>
> `project/assets/video.mp4` ialah proksi (360×640, CRF 20, keyframe tiap 0.5 s) daripada `Raya2027_20261216114318.mp4`. Bunyi asal video dimatikan; VO ElevenLabs sahaja + SFX.

## Struktur
| Path | Isi |
|---|---|
| `project/index.html` | Composition Hyperframes (`data-composition-id="main"`, 34.9 s @30fps) |
| `project/assets/vo_edit.mp3` | VO yang sudah dikemas (hook + dead air dibuang, loudnorm −14 LUFS) |
| `project/assets/vo_original.mp3` | VO asal ElevenLabs |
| `project/assets/sfx/` | SFX sintesis (whoosh, impact, riser, pop, chime, heartbeat) — boleh tukar ke library SFX |
| `project/timing.json` | Masa setiap perkataan selepas edit |
| `project/transcript_elevenlabs.json` | Transkrip Scribe asal |
| `tools/` | Skrip build (audio, SFX, generator composition) + shim GSAP untuk semakan offline |
| `preview/index.html` | Player preview (iframe `composition.html` + kawalan) |

## Video EDL (composition ← sumber)
| Composition | Sumber | Shot |
|---|---|---|
| 0.00–3.09 | 20.00 | Hook: salam/cium tangan ibu (flash-forward) |
| 3.09–12.76 | 0.00 | DULU: budak dengan sampul duit raya (sepia) |
| 12.76–16.85 | 10.00 | Lelaki buka album |
| 16.85–21.69 | 14.17 | Foto dalam album → dissolve → wajah sebak |
| 21.69–25.24 | 22.75 | KINI: peluk & salam ibu ayah |
| 25.24–28.08 | 20.00 | Callback: shot hook dalam konteks penuh |
| 28.08–29.68 | 26.30 | “pulanglah.” close-up sebak |
| 29.68–30.69 | 18.95 | “Hargailah mereka.” close-up |
| 30.69–34.90 | 23.40 | Bawah overlay outro |

Teks burned-in dalam sumber (28–30 s) sengaja dielakkan.

## Struktur edit
| Masa | Beat | Visual / SFX |
|---|---|---|
| 0.0 | Hook (cold open) | "Selagi ibu dan ayah masih ada…" teks besar, riser → whoosh + impact + flash |
| 3.1 | DULU | Video sepia + grain, tajuk "Dulu", label sudut, kapsyen karaoke |
| 8.3 | Checklist raya | Chip Baju baharu / Kasut baharu / Hati penuh gembira + pop |
| 12.8 | Masa berlalu | Odometer tahun 2007 → 2027 + whoosh |
| 15.8 | Kenangan | Bingkai polaroid + light leak + chime |
| 21.7 | KINI | Flash, sepia → warna penuh, whoosh + impact |
| 25.2 | Callback emosi | Letterbox, heartbeat, teks besar tengah |
| 28.1 | "pulanglah." | Hero word emas + impact |
| 30.7 | Outro | Corak ketupat, Selamat Hari Raya Aidilfitri, Maaf Zahir & Batin, sparkle + chime |

## Jalankan
```bash
npm run build          # regenerate VO edit + composition from timings
npm run preview        # Hyperframes studio preview
npm run render         # Hyperframes CLI render
# Offline render used for the delivered final (no CLI available in the build env):
node tools/serve.mjs project 8770 &
node tools/render_frames.mjs http://localhost:8770/index.html frames 30 0 1047
python3 -I tools/mix_and_encode.py frames renders/Raya2027_Final_Hyperframes.mp4
```
Laraskan `data-media-start` pada `<video id="bg">` untuk pilih titik mula footage.
