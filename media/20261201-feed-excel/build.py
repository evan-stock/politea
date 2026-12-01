"""더피드 밈 릴스 — 업무 90%가 엑셀이라는 '엑셀의 달인' (TTS 없음, 원본 소리 그대로)
원본: X @say____ho https://x.com/say____ho/status/2127424580558139884 (640x480 10.1초, X 최고 화질)
      SBS '생활의 달인' 화면을 흉내 낸 패러디 영상(AI 생성 추정). 출처·AI 표시는 캡션에만.
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + THE/FEED). 원본에 박힌 자막이 잘리지 않게 4:3 영상을
      가로 꽉 맞추고(자르지 않음) 아래 빈 곳은 검정 그대로, 거기에 우리 해설 자막. 흐림·모자이크 없음.
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts/feed_reel'))
import feedlib as fl
import shorts_reel as sr
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'v1.mp4')
VH = 810                     # 4:3 → 1080x810
VY = sr.BAND                 # 영상 위쪽 = 제목 띠 바로 아래
TITLE = ["업무의 90%가 엑셀이라는", "[엑셀의 달인] 당황 ㅋㅋ"]
SUB_Y = int(os.environ.get('SUB_Y', 1440))
SUBS = [
    (0.0, 5.7, "26세 직장인의\n[엑셀 자랑] 시작"),
    (5.7, 99, "근데 [엑셀이 하나도]\n[눈에 안 들어옴] ㅋㅋ"),
]
SFX = [(5.75, 'dudung.mp3', 0.35)]


def sub_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 70); fl.W = W
    ls = text.split('\n'); ys = [SUB_Y] if len(ls) == 1 else [SUB_Y - 44, SUB_Y + 44]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=9)
    yc = sum(ys) / len(ys) - 24
    lay = lay.transform((W, H), Image.AFFINE, (1, sr.SHEAR, -sr.SHEAR * yc, 0, 1, 0), Image.BICUBIC)
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov)
    for i, (_, _, t) in enumerate(SUBS):
        sub_png(t, os.path.join(tmp, f's{i}.png'))
    n = len(SUBS)
    ins = ['-i', ov] + sum([['-i', os.path.join(tmp, f's{i}.png')] for i in range(n)], [])
    ins += sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30[bg];'
          f'[0:v]scale={W}:{VH}:flags=lanczos,setsar=1[v];'
          f'[bg][v]overlay=0:{VY}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[ov]'
    a = '[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[m]'; mix = '[m]'
    for j, (s, _, v) in enumerate(SFX):
        k = n + 2 + j
        a += f';[{k}:a]volume={v},adelay={int(s * 1000)}|{int(s * 1000)}[x{j}]'; mix += f'[x{j}]'
    a += f';{mix}amix=inputs={len(SFX) + 1}:normalize=0:duration=first[au]'
    fc += ';' + a
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 2.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
