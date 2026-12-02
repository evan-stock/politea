import sys, numpy as np, cv2
sys.path.insert(0,'/home/claude/politea/scripts/feed_reel')
import feedlib as fl
from PIL import Image, ImageDraw, ImageFont
SRC='/home/claude/cardnews/media/20261202-uro/'; OUT='/mnt/project-files/thefeed/20261203-feed-uro/'
fl.W=1080
for i in range(1,10):
    n=f'{i:02d}'; im=cv2.imread(SRC+n+'.jpg')
    m=np.zeros(im.shape[:2],np.uint8)
    if i==1: m[1226:1296,365:715]=255
    else: m[32:82,36:262]=255
    im=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(p)
    if i==1: fl.logo(d,1282,size=46,cx=540)
    else: fl.logo(d,72,size=34,cx=44+90)
    p.save(OUT+f'{n}.jpg',quality=93)
ims=[Image.open(OUT+f'{i:02d}.jpg').resize((360,450)) for i in range(1,10)]
g=Image.new('RGB',(1080,1350))
for k,t in enumerate(ims): g.paste(t,((k%3)*360,(k//3)*450))
g.save('/tmp/claude-0/-home-claude/1361540c-ab36-557a-b9e0-5e1907db1bf9/scratchpad/uro/all.jpg')
