import sys
from PIL import Image
ims=[Image.open(p).resize((432,768)) for p in sys.argv[2:]]
sh=Image.new("RGB",(432*len(ims)+10*(len(ims)-1),768),(255,255,255))
for i,im in enumerate(ims): sh.paste(im,(i*442,0))
sh.save(sys.argv[1])
