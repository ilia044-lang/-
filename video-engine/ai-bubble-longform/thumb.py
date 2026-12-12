import sys; sys.argv = ["x"]
import render_lf as R
from render_lf import *
base = R.photo_bg("nvcampus", 0, 0, 1, dark=0.72, blur=8, tint=(8, 10, 20), left=False)
base = base.convert("RGBA"); base.alpha_composite(R.hgrad(0, 1300, 0.85, 0.2)); base = base.convert("RGB")
hu = R.cutout("huang", 1080, fade=320, lfade=200)
R.rim_paste(base, hu, (1530 - hu.width / 2, H - hu.height + 60), col=(255, 90, 70), a=0.9)
t1 = head3d_img("HIDDEN", size=230, top=(255, 255, 255), bot=(205, 215, 235), side=(40, 50, 80), depth=16)
t2 = head3d_img("AI CRASH", size=230, top=(255, 130, 110), bot=(230, 40, 30), side=(90, 10, 5), depth=16)
paste_with_shadow(base, t1, (50, 20)); paste_with_shadow(base, t2, (50, 250))
# mini split chart from real data
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
x0, x1, y0, y1 = 90, 1040, 560, 1030
def pts(S): n = len(S); return [(x0 + (x1 - x0) * j / (n - 1), y0 + (y1 - y0) * (5 - v) / 60) for j, (_, v) in enumerate(S)]
SPp, NVp = pts(R.SP), pts(R.NV)
d.polygon(SPp + NVp[::-1], fill=RED + (70,))
R.draw_line(lay, SPp, BLUE, w=12); R.draw_line(lay, NVp, RED, w=12)
base = R.compose(base, lay) if hasattr(R, "compose") else base
for (x, y), s, c, fg in ((SPp[-1], "S&P 500", BLUE, INK), (NVp[-1], "NVIDIA", RED, WHITE)):
    im = pill_img(s, c, fg, size=56); paste_with_shadow(base, im, (x - im.width + 40, y - im.height - 20))
base.save("cover_1080.png"); base.resize((1280, 720), Image.LANCZOS).save("thumbnail_ai_bubble.png")
print("ok")
