#!/usr/bin/env python3
"""Era Mirror euro-2002 Short. Narration with Chatterbox (local, CPU ok), one WAV per line: assets/audio/vo/<scene>_<nn>.wav.
Voice: cloned from the channel's synthetic narrator (Kokoro am_michael renders from the UFO film), so it is one calm male
documentary voice and no real person's voice. Each line is transcribed with faster-whisper and re-rendered (up to 3 takes)
if the words drift. Run with the chatterbox venv: ~/.local/share/chatterbox/.venv/bin/python build/tts_chatterbox.py [ids]"""
import json, re, sys, difflib, os
from pathlib import Path
import torch, torchaudio as ta

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/audio/vo"; OUT.mkdir(parents=True, exist_ok=True)
REF = ROOT / "assets/audio/ref_voice_narrator.wav"
ONLY = sys.argv[1:]
EXAG, CFG, TEMP = 0.4, 0.3, 0.7

from num2words import num2words
def _num(m):
    t = m.group(0).replace(",", "")
    try:
        if "." in t: return num2words(float(t))
        n = int(t)
        return num2words(n, to="year") if 1900 <= n <= 2099 else num2words(n)
    except Exception: return t
def norm(s):
    s = s.lower().replace("&", " and ").replace("%", " percent").replace("$", "")
    s = re.sub(r"\d[\d,]*(\.\d+)?", _num, s)
    s = s.replace("-", " ")
    return [w for w in re.sub(r"[^a-z ]+", " ", s).split() if w != "and"]

from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
torch.manual_seed(7)
model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
asr = WhisperModel("small", device="cpu", compute_type="int8")
script = json.load(open(ROOT / "script/script.json"))
report = json.load(open(OUT / "report.json")) if (OUT / "report.json").exists() else {}
for sc in script["scenes"]:
    for i, ln in enumerate(sc["lines"], 1):
        key = f"{sc['id']}_{i:02d}"
        if ONLY and key not in ONLY and sc["id"] not in ONLY: continue
        f = OUT / f"{key}.wav"
        if f.exists() and not ONLY: continue
        best = None
        for take in range(3):
            wav = model.generate(ln["say"], language_id="en", audio_prompt_path=str(REF), exaggeration=EXAG, cfg_weight=CFG, temperature=TEMP).cpu()
            tmp = OUT / f"_{key}_t{take}.wav"; ta.save(str(tmp), wav, model.sr)
            segs, _ = asr.transcribe(str(tmp), language="en")
            heard = " ".join(s.text for s in segs)
            # compare against the TTS text (numbers spelled out) and the caption text, keep the better match
            score = max(difflib.SequenceMatcher(None, norm(ln["say"]), norm(heard)).ratio(),
                        difflib.SequenceMatcher(None, norm(ln["text"]), norm(heard)).ratio())
            dur = wav.shape[-1] / model.sr
            if best is None or score > best[0]: best = (score, tmp, heard, dur)
            if score >= 0.88: break
        best[1].replace(f)
        for t in OUT.glob(f"_{key}_t*.wav"): t.unlink()
        report[key] = {"score": round(best[0], 3), "dur": round(best[3], 2), "heard": best[2].strip()}
        json.dump(report, open(OUT / "report.json", "w"), indent=1)
        print(key, report[key]["score"], report[key]["dur"], flush=True)
print("done")
