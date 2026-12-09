# Shorts video engine (v2)

9:16 1080x1920 Shorts: dark navy channel look, extruded 3D headlines, matplotlib 3D charts,
cards that swing in, a live ticker, plus the Lemo-Opuscar Caption News touches (chunk-slam
captions with one yellow keyword, channel bug + source tag, rolling counters, document
highlighter, white flash on the turn, split screen, lit grid, cuts on a 0.5 s grid).

## Setup
```
pip install matplotlib pillow numpy scipy pymupdf kokoro-onnx soundfile
# fonts -> ../fonts : Anton.ttf (google/fonts ofl/anton), Inter-Black/ExtraBold/SemiBold.otf (rsms/inter v4.0, extras/otf)
# Kokoro model -> ../kokoro : kokoro.onnx + voices.bin (thewh1teagle/kokoro-onnx model-files-v1.0)
```

## Run (Fed Dec 9 2026 example)
```
python3 data.py            # fresh prices -> data.json   (always right before rendering)
python3 script.py          # VO lines built from data.json -> vo/*.wav + timeline.json
python3 audio.py           # music + foley + voice -> mix.wav
python3 render_fed.py all  # scenes/*.mp4 in parallel
./assemble.sh              # final mp4, -14 LUFS
python3 render_fed.py preview <seconds> out.png   # check one frame
```
`engine.py` is reusable; a new video = a new `render_<topic>.py` + `script.py` lines.
