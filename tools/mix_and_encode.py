#!/usr/bin/env python3
"""Mix VO + SFX from the composition's <audio> clips and encode frames to the final MP4.
Usage: python3 -I tools/mix_and_encode.py <frames_dir> <out.mp4>"""
import re, subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frames, out = sys.argv[1], sys.argv[2]
html = open(os.path.join(ROOT, "project", "index.html")).read()
clips = re.findall(r'<audio id="([^"]+)" data-start="([\d.]+)" data-duration="[\d.]+" data-track-index="\d+" data-volume="([\d.]+)" src="([^"]+)"', html)
total = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', html).group(1))
args, fl = ["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", f"{frames}/f%05d.jpg"], []
for k, (cid, st, vol, src) in enumerate(clips):
    args += ["-i", os.path.join(ROOT, "project", src)]
    ms = int(float(st) * 1000)
    fl.append(f"[{k+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{k}]")
fl.append("".join(f"[a{k}]" for k in range(len(clips))) +
          f"amix=inputs={len(clips)}:normalize=0:duration=longest,atrim=0:{total},alimiter=limit=0.89[aout]")
args += ["-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "veryfast", "-b:v", "1900k", "-maxrate", "2600k", "-bufsize", "4000k",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "160k", "-t", str(total), out]
subprocess.run(args, check=True)
print(f"mixed {len(clips)} audio clips, total {total}s -> {out}")
