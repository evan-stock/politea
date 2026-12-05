"""더피드 숏츠형 릴스 — 머스크 "10년 뒤 지금 같은 돈은 의미 없어진다 → 테슬라 주식은 가치 엄청날 것" (TTS 없음, 원본 소리 그대로)
원본: 테슬라 공식 유튜브 '2026 Annual Shareholder Meeting | Tesla' https://www.youtube.com/watch?v=HuN0vGI3xok 1:17:10~1:20:30
      = video/y1.mp4(cardnews media/20261205-muskmoney-src, +4630초 = 유튜브 원본 초), 받아쓰기 a1.srt.
오쓸판(cardnews media/20261205-muskmoney-reel)과 겹치지 않게: 제목·첫 장면을 '10년 뒤 화폐' 대사로 바꾸고, 주주 질문을 둘째 장면에 넣음.
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 아래 영상 꽉 채움 + THE/FEED). 흐림·모자이크 없음. 원본 자막 없음.
순서: 10년 뒤 화폐 의미 없음(155~165) → 주주 질문(23~28) → 초지능에 달러는 거추장(104~109) → 회사 가치 > 미국 경제(173~188) → 테슬라 주식(191~194)
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts/feed_reel'))
import feedlib as fl
import shorts_reel as sr
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'y1.mp4')
TITLE = ['머스크 "10년 뒤엔 돈이"', '[의미 없어진다] ㄷㄷ']
VH = H - sr.BAND
SW = round(1920 * VH / 1080)
def fx(c):
    return max(0, min(SW - W, int(c * SW - W / 2)))

# (원본 시작, 끝, 화면 가운데 가로 위치) — 얼굴 위치(haar) 기준, 사이 쉼만 덜어냄
SEGS = [
    (154.45, 155.95, 0.52),   # ten years from now
    (156.90, 162.00, 0.52),   # it's not obvious to me that currency in the conventional sense will be relevant
    (163.00, 164.85, 0.52),   # I think most likely will not.
    (23.35, 28.00, 0.36),     # 주주: In a world where ... money won't matter, how do we think about Tesla stock?
    (104.10, 105.35, 0.45),   # I think it will be
    (105.95, 108.95, 0.46),   # too clunky for the super intelligences to use dollars
    (173.10, 178.35, 0.58),   # I would say probably in dollar terms the value of any companies that
    (179.35, 183.30, 0.65),   # are good at scaling super intelligence and robotics will
    (184.95, 187.95, 0.60),   # be bigger than the U.S. economy
    (191.45, 194.40, 0.56),   # you know, Tesla shares will be worth a lot.
]
OUT = []; _t = 0
for a, b, _ in SEGS:
    OUT.append(round(_t, 2)); _t += b - a
DUR = round(_t, 2)
def o(src):
    for (a, b, _), s in zip(SEGS, OUT):
        if a - 0.01 <= src <= b + 0.01: return round(s + max(0, src - a), 2)
    raise ValueError(src)

SUBS = [  # (출력 시작, 끝, 글) [대괄호] 빨강
    (0, o(156.90), '지금부터 10년 뒤엔'),
    (o(156.90), o(163.00), '지금 같은 의미의 화폐가\n[계속 의미 있을지] 모르겠어요'),
    (o(163.00), o(23.35), '제 생각엔\n[아마 없을 거예요]'),
    (o(23.35), o(104.10), '주주: 돈이 의미 없는 세상이면\n[테슬라 주식은] 어떻게 되죠?'),
    (o(104.10), o(173.10), '초지능 AI가 달러를 쓰기엔\n[너무 거추장스러울] 거예요'),
    (o(173.10), o(179.35), '달러로 따지면 아마'),
    (o(179.35), o(184.95), '초지능·로봇을 잘 키우는\n[회사들의 가치는]'),
    (o(184.95), o(191.45), '[미국 경제 전체보다]\n더 커질 거예요'),
    (o(191.45), 99, '그러니까 테슬라 주식은\n[가치가 엄청날 거예요]'),
]
SUB_Y = 1560
SFX = [(o(23.35) - 0.05, 'swoosh_short.mp3', 0.25),   # 질문 장면으로 넘어갈 때
       (o(191.45) - 0.05, 'dudung.mp3', 0.30)]        # 테슬라 주식 공개


def sub_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 64); fl.W = W
    ls = text.split('\n')
    ys = [SUB_Y] if len(ls) == 1 else [SUB_Y - 40, SUB_Y + 40]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=8)
    yc = sum(ys) / len(ys) - 24
    lay = lay.transform((W, H), Image.AFFINE, (1, sr.SHEAR, -sr.SHEAR * yc, 0, 1, 0), Image.BICUBIC)
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov)
    for i, (_, _, t) in enumerate(SUBS):
        sub_png(t, os.path.join(tmp, f's{i}.png'))
    # 메모리 아끼려고 구간을 먼저 따로 잘라 이어 붙임
    parts = []
    for i, (s, e, c) in enumerate(SEGS):
        p = os.path.join(tmp, f'p{i}.mov'); parts.append(p)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.2f}', '-i', SRC, '-t', f'{e - s:.2f}',
                        '-vf', f'scale={SW}:{VH}:flags=lanczos,crop={W}:{VH}:{fx(c)}:0,setsar=1,fps=30',
                        '-af', f'afade=t=in:d=0.03,afade=t=out:st={e - s - 0.04:.2f}:d=0.04,aresample=48000',
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', p], check=True)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(tmp, 'joined.mov')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined], check=True)
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30:d={DUR}[bg];[bg][0:v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[ov]'
    k0 = len(SUBS) + 2
    fc += ';[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[m]'
    mix = '[m]'
    for j, (t, f, vol) in enumerate(SFX):
        fc += f';[{k0 + j}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[x{j}]'
        mix += f'[x{j}]'
    fc += f';{mix}amix=inputs={len(SFX) + 1}:normalize=0:duration=first[au]'
    ins = ['-i', joined, '-i', ov] + sum([['-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    ins += sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', f'{DUR:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', o(158.5)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build(), DUR, OUT)
