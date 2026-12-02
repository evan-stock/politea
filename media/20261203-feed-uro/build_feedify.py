import sys, numpy as np
sys.path.insert(0,'/home/claude/politea/scripts/feed_reel')
import feedlib as fl
from PIL import Image, ImageDraw, ImageFont
SRC='/home/claude/cardnews/media/20261202-uro/'; OUT='/mnt/project-files/thefeed/20261203-feed-uro/'
W,H=1080,1350; fl.W=W
# 표지: 사진 + 아래 검정 그라데이션 + 흰/빨강 제목 2줄 + THE/FEED
im=Image.open(SRC+'cover_fade_hq.jpg').convert('RGB').resize((W,H))
g=np.zeros((H,1),np.float32); y0,y1=760,1010
for y in range(H): g[y]=0 if y<y0 else min(1,(y-y0)/(y1-y0))*0.96
a=np.asarray(im).astype(np.float32)*(1-g[:,:,None])+8*g[:,:,None]
im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
f=ImageFont.truetype(fl.F,84)
fl.line(d,"비뇨기과 원장이 직접 밝힌",1080,f)
fl.line(d,"[이혼한 진짜 이유] ㄷㄷ",1185,f)
fl.stacked_logo(d,W/2,1218,feed=52,center=True)
im.save(OUT+'01.jpg',quality=93)
# 본문: 노랑 강조 글자 → 더피드 빨강
YEL=np.array([255,214,60.]); RED=np.array(fl.RED,float)
for i in range(2,10):
    n=f'{i:02d}'; a=np.asarray(Image.open(OUT+n+'.jpg').convert('RGB')).astype(np.float32)
    r,gc,b=a[...,0],a[...,1],a[...,2]
    m=(gc-b>70)&(r-b>90)&(r>110)
    a[m]=a[m]*(RED/YEL)
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save(OUT+n+'.jpg',quality=93)
ims=[Image.open(OUT+f'{i:02d}.jpg').resize((360,450)) for i in range(1,10)]
gr=Image.new('RGB',(1080,1350))
for k,t in enumerate(ims): gr.paste(t,((k%3)*360,(k//3)*450))
gr.save(OUT+'preview_all.jpg',quality=90)
