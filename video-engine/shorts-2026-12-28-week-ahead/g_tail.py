# ---------------- transitions (vertical, designed; no dissolves) ----------------
def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
_YY, _XX = np.mgrid[0:VH, 0:VW].astype(np.float32); _DIAG = _XX + (_YY - VH / 2) * 0.32
_HON = np.array(HONEY, np.float32); _INKC = np.array((10, 14, 24), np.float32)
def tr_push(a, b, p):
    e = ss(p); A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    off = int(round(VW * (1 - e))); drift = int(round(VW * 0.28 * e)); out = np.empty_like(A)
    out[:, : VW - drift] = A[:, drift:]; out[:, VW - drift:] = A[:, -1:]; out *= (1 - 0.45 * e)
    if off > 0:
        x0 = max(0, off - 80); out[:, x0:off] *= np.linspace(1, 0.45, off - x0, dtype=np.float32)[None, :, None]
    out[:, off:] = B[:, : VW - off]
    if 0 < off < VW - 4: out[:, off:off + 4] = out[:, off:off + 4] * 0.3 + _HON * 0.7
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
def tr_bar(a, b, p, band=150, ink=22):
    pos = lerp(-band - ink - 700, VW + 700 + band, ss(p))
    m_all = np.clip((pos - _DIAG) / 2, 0, 1)[:, :, None]; m_ink = np.clip((pos - band - _DIAG) / 2, 0, 1)[:, :, None]
    m_b = np.clip((pos - band - ink - _DIAG) / 2, 0, 1)[:, :, None]
    A = np.asarray(a.convert("RGB"), np.float32); B = np.asarray(b.convert("RGB"), np.float32)
    out = A * (1 - m_all) + _HON * (m_all - m_ink) + _INKC * (m_ink - m_b) + B * m_b
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------- subscribe ending (channel rule since Dec 13, 2026) ----------------
def sc_sub(t):
    """Last ~2.5 s: Market Mind wordmark + Subscribe pill over the hook background, so the loop flows back to frame 0."""
    im = photo_bg(0, 0.0); s = TL["segs"][-1]; a = s["t0"] - 0.05; e = TL["end"]
    fade_out = clamp((e - t) / 0.22)                                    # elements leave before the loop point
    p = ss(clamp((t - a) / (7 / FPS)))                                   # 7-frame slide + fade in
    sc_a = 0.5 * min(p, fade_out)
    if sc_a > 0.01:
        scrim = Image.new("RGBA", (VW, VH), NAVY + (int(255 * sc_a),)); im.alpha_composite(scrim)
    wm = big_num("MARKET MIND", 120, WHITE); y0 = 700
    alpha_paste(im, wm, ((VW - wm.width) / 2, y0 + (1 - p) * 34), p * fade_out)
    q = ss(clamp((t - a - 0.12) / (7 / FPS)))
    pill = pill_img(SUB_PILL, GREEN, INK, size=54)
    alpha_paste(im, pill, ((VW - pill.width) / 2, y0 + wm.height + 40 + (1 - q) * 34), q * fade_out)
    return im

if LINES[-1][2] is None and sc_sub not in SCENES: SCENES = SCENES + [sc_sub]

def chrome(im, t, j, sc):
    # brand + date (top), headline, source, subtitles
    tag = pill_img("MARKET MIND", HONEY, INK, size=30); alpha_paste(im, tag, (40, 160))
    alpha_paste(im, small("DATA AS OF " + globals().get("ASOF", "DEC 11, 2026") + " CLOSE", 26), (40 + tag.width + 16, 170))
    if globals().get("DISCLAIMER"): alpha_paste(im, small(DISCLAIMER, 20, (200, 206, 220)), (42, 214), 0.85)
    s = TL["segs"][j]; hd = LINES[j][2]
    if hd is None:
        for a, b, c in sub_chunks(LINES[j][1], s["dur"]):
            if s["t0"] + a - 0.04 <= t < s["t0"] + b - (0.04 if b < s["dur"] - 0.01 else -0.3):
                alpha_paste(im, sub_img(c), (0, 1410), min(1, (t - s["t0"] - a + 0.04) / 0.08))
        return im
    ha = -1 if j == 0 else s["t0"] - GAP + 0.05
    if j > 0 and LINES[j - 1][2] == hd: ha = -1
    p = prog(t, ha, 0.2); him = headline_img(hd)
    sc_ = lerp(1.25, 1.0, back(p)) if ha >= 0 else 1.0; h2 = scaled(him, sc_)
    paste_with_shadow(im, h2, ((VW - h2.width) / 2, 290 + (him.height - h2.height) / 2), alpha=min(1, p * 4) if ha >= 0 else 1, blur=14, off=(0, 8), op=0.5)
    if SRC.get(sc): alpha_paste(im, small("SOURCE: " + SRC[sc], 24), (PX + 6, PY + PH + 14))
    for a, b, c in sub_chunks(LINES[j][1], s["dur"]):
        if s["t0"] + a - 0.04 <= t < s["t0"] + b - (0.04 if b < s["dur"] - 0.01 else -GAP):
            alpha_paste(im, sub_img(c), (0, 1410 if sc else 1420), min(1, (t - s["t0"] - a + 0.04) / 0.08) if t > 0.1 else 1)
    return im

def frame(t):
    j = seg_at(t); sc = TL["segs"][j]["scene"]
    def full(sc_, tt):
        jj = max(i for i, s in enumerate(TL["segs"]) if s["scene"] == sc_ and (s["t0"] - GAP <= tt or i == min(k for k, q in enumerate(TL["segs"]) if q["scene"] == sc_)))
        return chrome(SCENES[sc_](tt), tt, jj if TL["segs"][jj]["scene"] == sc_ else j, sc_).convert("RGB")
    cur = chrome(SCENES[sc](t), t, j, sc).convert("RGB")
    t_in = scene_start(sc) - GAP
    if sc > 0 and t < t_in + TRS[sc][1]:
        prev = full(sc - 1, t); cur = TRS[sc][0](prev, cur, (t - t_in) / TRS[sc][1])
    return cur

class VWriter:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()
def chunk(args):
    f0, f1 = args; out = os.path.join(OUT, f"part{f0:05d}.mp4"); w = VWriter(out)
    for f in range(f0, f1): w.add(frame(f / FPS))
    w.close(); return out
def render():
    from multiprocessing import Pool
    nf = round(TL["end"] * FPS); jobs = [(a, min(nf, a + 150)) for a in range(0, nf, 150)]
    with Pool(4) as pool: parts = sorted(pool.map(chunk, jobs))
    lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    for p in parts: os.remove(p)

def audio():
    sys.argv = ["x"]; sys.path.insert(0, AI)
    import music_mix as M, audio_lf as A
    voice = [(s["wav"], s["t0"]) for s in TL["segs"]]
    fx = []; cuts = []
    for j, s in enumerate(TL["segs"]):
        for a, b, c in sub_chunks(LINES[j][1], s["dur"]): fx.append((s["t0"] + a, A.pop(), 0.3))
        if j and s["scene"] != TL["segs"][j - 1]["scene"]: cuts.append((s["t0"] - GAP, TRS[s["scene"]][0] is tr_bar))
    if "extra_fx" in globals(): fx += extra_fx(A)
    wav = os.path.join(OUT, "mix.wav"); M.mix(TL["end"], voice, fx, cuts, wav, fade_in=0.2, head_bars=0)
    final = os.path.join(HERE, FINAL); M.mux(os.path.join(OUT, "video.mp4"), wav, final); print(final)

def cover():
    frame(0.0).save(os.path.join(HERE, COVER)); print("cover ok")

TRS = {1: (tr_push, 0.5), 2: (tr_bar, 0.6), 3: (tr_push, 0.5), 4: (tr_bar, 0.6), 5: (tr_push, 0.5), 6: (tr_bar, 0.6), 7: (tr_push, 0.4)}
if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    c = sys.argv[1]
    if c == "voice": voice()
    elif c == "preview": frame(float(sys.argv[2])).save(sys.argv[3])
    elif c == "render": render()
    elif c == "audio": audio()
    elif c == "cover": cover()
