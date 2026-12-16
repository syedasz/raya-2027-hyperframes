#!/usr/bin/env bash
# Synthesised placeholder SFX (royalty-free, generated with ffmpeg). Swap for library SFX before final if wanted.
set -euo pipefail
cd "$(dirname "$0")/../project/assets"
mkdir -p sfx
F="ffmpeg -y -v error"
# whoosh: pink noise, band-pass sweeping up then down, swelled envelope
$F -f lavfi -i "anoisesrc=c=pink:r=44100:d=0.9:a=0.9" -af "highpass=f=300,lowpass=f='2500',volume='sin(PI*t/0.9)^2':eval=frame,afade=t=out:st=0.7:d=0.2,aecho=0.6:0.4:40:0.25" -c:a libmp3lame -b:a 128k sfx/whoosh.mp3
# impact: low sine thump with fast decay + noise click
$F -f lavfi -i "aevalsrc='0.9*sin(2*PI*(55+80*exp(-t*18))*t)*exp(-t*4.5)+0.15*(random(0)-0.5)*exp(-t*40)':s=44100:d=1.6" -af "lowpass=f=1800,aecho=0.7:0.5:60|120:0.3|0.2" -c:a libmp3lame -b:a 128k sfx/impact.mp3
# chime: bell partials (raya sparkle)
$F -f lavfi -i "aevalsrc='0.25*sin(2*PI*1318.5*t)*exp(-t*2.2)+0.18*sin(2*PI*1975.5*t)*exp(-t*3)+0.12*sin(2*PI*2637*t)*exp(-t*4)+0.10*sin(2*PI*3951*t)*exp(-t*6)':s=44100:d=2.2" -af "aecho=0.8:0.6:90|180:0.35|0.2" -c:a libmp3lame -b:a 128k sfx/chime.mp3
# riser: noise with rising high-pass + volume ramp
$F -f lavfi -i "anoisesrc=c=white:r=44100:d=1.4:a=0.5" -af "volume='pow(t/1.4,2.2)':eval=frame,highpass=f=1200,lowpass=f=9000,afade=t=out:st=1.32:d=0.08" -c:a libmp3lame -b:a 128k sfx/riser.mp3
# pop: soft tick for text pops
$F -f lavfi -i "aevalsrc='0.6*sin(2*PI*(900-500*t/0.08)*t)*exp(-t*55)':s=44100:d=0.12" -c:a libmp3lame -b:a 128k sfx/pop.mp3
# heartbeat-ish soft swell for the emotional turn
$F -f lavfi -i "aevalsrc='0.8*sin(2*PI*48*t)*(exp(-pow((t-0.05)/0.04,2))+0.7*exp(-pow((t-0.33)/0.05,2)))':s=44100:d=0.8" -af "lowpass=f=400" -c:a libmp3lame -b:a 128k sfx/heartbeat.mp3
ls -la sfx
