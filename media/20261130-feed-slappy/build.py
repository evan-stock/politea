"""더피드 밈 릴스 — 비키니 여친 두고 GTA6만 보던 남친 (TTS 없음, 원본 소리 그대로)
원본: X @SlappySonn https://x.com/slappysonn/status/2127240622973354266 (480x854 10.1초, X에 올라간 최고 화질)
      창문 밖에서 찍은 연출 콩트 영상. 흐림·모자이크 없음, 출처는 캡션에만(2026-11-30 사용자).
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 아래 영상 꽉 채움 + THE/FEED) + 아래 자막 3장.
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
Y = float(os.environ.get('Y', 0.55))   # 세로 맞춤 위치(0=위)
TITLE = ["비키니 여친 옆에 두고", "[GTA6만 보던 남친] ㅋㅋ"]
SUB_Y = int(os.environ.get('SUB_Y', 1530))
SUBS = [
    (0.0, 3.4, "여친이 비키니 입고 와도\n[게임 화면만 보는 남친]"),
    (3.4, 6.9, "참다못한 여친이\n[플스를 번쩍] 들더니"),
    (6.9, 99, "[TV 박살] ㅋㅋㅋ\n누구 잘못인가요?"),
]
SFX = [(6.45, 'explosion.mp3', 0.30)]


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
    vh = H - sr.BAND
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30[bg];'
          f'[0:v]scale={W}:{vh}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{vh}:(iw-{W})/2:(ih-{vh})*{Y},setsar=1[v];'
          f'[bg][v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]')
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
    ct = float(os.environ.get('COVER', 4.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
