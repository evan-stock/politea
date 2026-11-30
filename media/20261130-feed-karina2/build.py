"""더피드 숏츠형 릴스 — 카리나 산타 의상 첫날 vs 둘째 날 (TTS 없음, 원본 소리 그대로)
원본: 인스타 릴스 https://www.instagram.com/reel/DgV3RwZzhzx/ (화면 워터마크 1ma2c), 540x960 14.3초, 좌우 2분할
화면: 원본 아래쪽 절반에 자막·워터마크가 박혀 있음 → 흐리지 않고 위쪽(날짜 표시까지 0~520px)만 잘라 씀.
      아래 빈 곳은 검정 그대로, 우리 자막·로고만.
앞선 게시물: 20261128-feed-karina(첫날 산타 의상)의 후속.
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../scripts/feed_reel'))
import feedlib as fl
import shorts_reel as sr
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'k1.mp4')
TITLE = ["하룻밤 새 달라진 산타 카리나", "[첫날 vs 둘째 날] ㄷㄷ"]
CROP_H = 520                 # 원본 540x960 중 위쪽 520px(자막·워터마크 위)
VH = CROP_H * 2              # 1080x1040
SRC_LABEL = "영상: 인스타 1ma2c"
SUB_Y = 1590

SUBS = [
    (0.0, 4.8, "왼쪽은 [11.28 첫날]\n루돌프 머리띠"),
    (4.8, 9.6, "오른쪽은 [11.29 둘째 날]\n산타 모자에 앞머리까지"),
    (9.6, 99, "하루 만에 바뀐 의상\n[어느 쪽이 더 낫나요?]"),
]


def sub_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 66); fl.W = W
    ls = text.split('\n')
    ys = [SUB_Y] if len(ls) == 1 else [SUB_Y - 42, SUB_Y + 42]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=8)
    yc = sum(ys) / len(ys) - 24
    lay = lay.transform((W, H), Image.AFFINE, (1, sr.SHEAR, -sr.SHEAR * yc, 0, 1, 0), Image.BICUBIC)
    lay.save(path)


def src_png(path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.FM, 26)
    tw = d.textlength(SRC_LABEL, font=f)
    d.text((W - 28 - tw, sr.BAND + 22), SRC_LABEL, font=f, fill=(255, 255, 255, 200), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov); src_png(os.path.join(tmp, 'src.png'))
    for i, (_, _, t) in enumerate(SUBS):
        sub_png(t, os.path.join(tmp, f's{i}.png'))
    ins = ['-i', ov, '-i', os.path.join(tmp, 'src.png')] + sum([['-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30[bg];'
          f'[0:v]crop=540:{CROP_H}:0:0,scale={W}:{VH}:flags=lanczos,setsar=1[v];'
          f'[bg][v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[a2];[a2][2:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 3}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[o];[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[au]'
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', fc, '-map', '[o]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '6.0', '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
