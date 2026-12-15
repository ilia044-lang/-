import sys
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); big = im.resize((540, 960)); small = im.resize((68, 120), Image.LANCZOS)
o = Image.new('RGB', (540 + 40 + 200, 960), (40, 40, 44)); o.paste(big, (0, 0)); o.paste(small, (580 + 66, 420))
d = ImageDraw.Draw(o); d.text((600, 380), "120 px tall:", fill=(230, 230, 230)); o.save(out, quality=92)
