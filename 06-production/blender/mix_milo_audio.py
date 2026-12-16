#!/usr/bin/env python3
"""Create original 30s N13 music/SFX cue bed and mux it into the silent Blender MP4."""
import math, wave, struct, os, subprocess, sys
ROOT=os.path.abspath(os.environ.get("GITHUB_WORKSPACE","."))
BUILD=os.path.join(ROOT,"build")
RATE=44100
DURATION=30.0
N=int(RATE*DURATION)
left=[0.0]*N
right=[0.0]*N

def add_tone(t, freq, dur=0.18, amp=0.12, pan=0.0, harmonics=True):
    start=max(0,int(t*RATE)); end=min(N,int((t+dur)*RATE))
    for i in range(start,end):
        x=(i-start)/RATE
        env=math.exp(-x*(10.0/dur))
        v=math.sin(2*math.pi*freq*x)
        if harmonics: v += 0.32*math.sin(2*math.pi*freq*2*x)
        v *= amp*env
        left[i] += v*(1-pan)*0.5
        right[i] += v*(1+pan)*0.5

# Original, simple pizzicato-like plucked motif; no borrowed melody or vocals.
scale=[523.25,659.25,783.99,659.25,587.33,698.46,880.0,698.46]
beat=0.5
for k,t in enumerate([i*beat for i in range(60)]):
    add_tone(t,scale[k%len(scale)],dur=0.22,amp=0.105,pan=(-0.25 if k%2 else 0.25))
    if k%2==1:
        add_tone(t+0.24,scale[(k+2)%len(scale)]/2,dur=0.12,amp=0.035,pan=0.0,harmonics=False)

# Timestamped original SFX accents from the N13 v3.0 cue sheet.
cues=[
 (1.0,1174,0.14,0.16,-0.2), (4.5,440,0.22,0.08,-0.2),
 (6.5,880,0.16,0.17,0.2), (9.0,988,0.13,0.13,-0.2),
 (10.0,220,0.24,0.15,0.2), (12.0,330,0.10,0.08,-0.2),
 (14.0,370,0.10,0.08,0.2), (15.0,740,0.20,0.12,0.0),
 (19.0,260,0.12,0.18,0.0), (20.5,660,0.35,0.10,0.0),
 (23.0,784,0.42,0.17,0.0), (25.0,520,0.12,0.09,-0.2),
 (27.0,1046,0.12,0.14,0.2), (28.0,392,0.32,0.10,0.0),
 (29.5,1046,0.35,0.13,0.0)
]
for cue in cues:
    add_tone(*cue)

wav_path=os.path.join(BUILD,"milo_n13_original_audio.wav")
with wave.open(wav_path,"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
    frames=bytearray()
    for l,r in zip(left,right):
        l=max(-0.95,min(0.95,l)); r=max(-0.95,min(0.95,r))
        frames.extend(struct.pack("<hh",int(l*32767),int(r*32767)))
    w.writeframes(frames)

silent=os.path.join(BUILD,"milo_the_mirrors_delay_whatsapp.mp4")
final=os.path.join(BUILD,"milo_the_mirrors_delay_final.mp4")
subprocess.run(["ffmpeg","-y","-i",silent,"-i",wav_path,"-map","0:v:0","-map","1:a:0",
 "-c:v","copy","-c:a","aac","-b:a","192k","-t","30","-movflags","+faststart",final],check=True)
if not os.path.isfile(final) or os.path.getsize(final)==0:
    raise RuntimeError("Final audio/video mux did not produce a valid file.")
os.replace(final,silent)
print("AUDIO_MUX_OK="+silent)
