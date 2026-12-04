"""더피드 밈 릴스 — 비트코인 하루 -13% 폭락한 날 마이클 세일러 밈 (TTS 없음, 원본 소리 그대로)
원본: X @cyp4er https://x.com/cyp4er/status/2128730097922548146 (720x1280 14.1초, 조회 7.6만). AI로 만든 밈 영상으로 보임 → 캡션에만 표시.
      원본 영어 문구·차트는 빼고 인물 상자(604x522)만 잘라 가로 꽉 맞춤. 사실 확인: Euronews 2026-12-03(NSA 경고 후 BTC 약 $51,600, 24시간 -12%), 영상 차트 -13.1%·고점 대비 -59%.
화면: yamisame와 같은 띠형(위 검정 띠 제목 2줄 + 영상 + 아래 검정에 해설 자막 + THE/FEED). 흐림·모자이크 없음.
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
CROP = 'crop=604:522:58:336'  # 인물 상자만
VH = 933                     # 604x522 → 1080x933
VY = sr.BAND                 # 영상 위쪽 = 제목 띠 바로 아래
TITLE = ["비트코인 하루 -13% 폭락한 날", "[마이클 세일러 상태] ㅋㅋㅋ"]
START = 0.0
SUB_Y = int(os.environ.get('SUB_Y', 1520))
SUBS = [   # 릴스 기준 초
    (0.0, 4.0, "NSA \"AI가 암호 뚫을 수도\"\n[비트코인 하루 -13%]"),
    (4.0, 9.5, "고점 대비 [-59%]\n비트코인 전도사 근황"),
    (9.5, 99, "[완전히 실성함] ㅋㅋㅋ"),
]
SFX = [(3.95, 'dudung.mp3', 0.35)]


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
          f'[0:v]{CROP},scale={W}:{VH}:flags=lanczos,setsar=1[v];'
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
    ct = float(os.environ.get('COVER', 5.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
