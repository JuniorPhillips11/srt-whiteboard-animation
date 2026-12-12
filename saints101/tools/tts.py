import json, sys, wave, re
from pathlib import Path
from piper import PiperVoice
P = Path(sys.argv[1]); model = sys.argv[2]
GAP = 0.6
fix = [("1225","twelve twenty-five"),("1273","twelve seventy-three"),("7 March 1274","the seventh of March, twelve seventy-four"),
       ("1323","thirteen twenty-three"),("1567","fifteen sixty-seven"),("Saints 101","Saints one oh one"),
       ("Theologiae","Tay-oh-low-jee-eye"),("Cassino","Cass-eeno")]
voice = PiperVoice.load(model)
lines = [l.strip() for l in (P/"script.txt").read_text().splitlines() if l.strip()]
out = wave.open(str(P/"narration.wav"),"wb"); first=True; t=0.0; cues=[]
for i,line in enumerate(lines):
    spoken=line
    for a,b in fix: spoken=spoken.replace(a,b)
    frames=b""; 
    for ch in voice.synthesize(spoken):
        if first:
            out.setnchannels(ch.sample_channels); out.setsampwidth(ch.sample_width); out.setframerate(ch.sample_rate); first=False; sr=ch.sample_rate; sw=ch.sample_width
        frames+=ch.audio_int16_bytes
    dur=len(frames)/(sr*sw)
    out.writeframes(frames); out.writeframes(b"\0"*int(GAP*sr)*sw)
    cues.append({"index":i+1,"startMs":round(t*1000),"endMs":round((t+dur)*1000),"text":line})
    t+=dur+GAP
out.close()
(P/"cues.json").write_text(json.dumps(cues,indent=1,ensure_ascii=False))
def ts(ms): return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
(P/"thomas-aquinas.srt").write_text("".join(f"{c['index']}\n{ts(c['startMs'])} --> {ts(c['endMs'])}\n{c['text']}\n\n" for c in cues))
print(f"total {t:.1f}s, {len(cues)} cues")
