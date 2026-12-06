import sherpa_onnx, soundfile as sf, subprocess, os, json, sys
D = "/home/claude/tts/kokoro-en-v0_19"
cfg = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
            model=f"{D}/model.onnx", voices=f"{D}/voices.bin",
            tokens=f"{D}/tokens.txt", data_dir=f"{D}/espeak-ng-data"),
        num_threads=2))
tts = sherpa_onnx.OfflineTts(cfg)
# speakers: 0 af,1 af_bella,2 af_nicole,3 af_sarah,4 af_sky,5 am_adam,6 am_michael,7 bf_emma,8 bf_isabella,9 bm_george,10 bm_lewis
CAST = {
    "pip":     dict(sid=6, speed=1.12, semis=4.5, fx=""),
    "remy":    dict(sid=9, speed=1.15, semis=-1, fx="highpass=f=300,lowpass=f=3400,acrusher=bits=8:mix=0.25"),
    "remyspk": dict(sid=9, speed=1.0, semis=3, fx="highpass=f=500,lowpass=f=2800,acrusher=bits=6:mix=0.5"),
    "grizzle": dict(sid=10, speed=0.82, semis=-6, fx="lowpass=f=1800,aecho=0.6:0.5:40:0.2"),
    "penny":   dict(sid=1, speed=1.1, semis=2, fx=""),
}
LINES = [
    ("v01", "pip", ["NOT the spin cycle!"], []),
    ("v02", "pip", ["Whoa...", "is this sock heaven?"], [0.25]),
    ("v03", "remy", ["Nope.", "Lost and found.", "Mostly lost.", "Press one for help.", "Press two to panic."], [0.18,0.15,0.3,0.25]),
    ("v04", "remyspk", ["Aaaaaah!"], []),
    ("v05", "pip", ["Aaaaaah!"], []),
    ("v06", "remy", ["Only way home is the Door.", "It opens when a human opens the dryer."], [0.25]),
    ("v07", "pip", ["Easy.", "Don't worry.", "I've got a plan...", "ish."], [0.2,0.15,0.35]),
    ("v08", "pip", ["Part of the plan!"], []),
    ("v09", "grizzle", ["Finders...", "KEEPERS!"], [0.35]),
    ("v10", "remy", ["Mute."], []),
    ("v11", "pip", ["Come with me!"], []),
    ("v12", "remy", ["Can't.", "Low battery.", "GO!"], [0.15,0.2]),
    ("v13", "penny", ["Pip?!"], []),
    ("v14", "pip", ["Penny?!"], []),
    ("v15", "grizzle", ["Finders...", "keepers."], [0.4]),
    ("v16", "pip", ["Oh no.", "Not the"], [0.2]),
]
import numpy as np
os.makedirs("vo", exist_ok=True)
out = {}
only = sys.argv[1:]
def proc(text, c, tag):
    a = tts.generate(text, sid=c["sid"], speed=c["speed"])
    raw = f"vo/{tag}_raw.wav"; sf.write(raw, a.samples, a.sample_rate)
    r = a.sample_rate; f = 2 ** (c["semis"] / 12)
    chain = f"asetrate={int(r*f)},aresample=48000,atempo={1/f:.4f}"
    if c["fx"]: chain += "," + c["fx"]
    chain += ",silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-af",chain,"-ar","48000","-ac","1",f"vo/{tag}_p.wav"],check=True)
    x,_ = sf.read(f"vo/{tag}_p.wav"); return x
for name, who, segs, gaps in LINES:
    if only and name not in only: continue
    c = CAST[who]; parts=[]
    for i,t in enumerate(segs):
        parts.append(proc(t,c,f"{name}_{i}"))
        if i < len(gaps): parts.append(np.zeros(int(48000*gaps[i])))
    x = np.concatenate(parts); sf.write(f"vo/{name}_c.wav", x, 48000)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"vo/{name}_c.wav","-af","loudnorm=I=-16:TP=-1.5","-ar","48000","-ac","1",f"vo/{name}.wav"],check=True)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"vo/{name}.wav"]))
    out[name]=round(d,2); print(name, who, round(d,2), " ".join(segs))
prev = json.load(open("vo/durations.json")) if os.path.exists("vo/durations.json") else {}
prev.update(out); json.dump(prev, open("vo/durations.json","w"))
