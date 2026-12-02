"""더피드 밈 릴스 — 생방송 중 서랍(문) 잘못 연 트위치 스트리머 (TTS 없음, 원본 소리 그대로)
원본: X @hrikkr_yamisame https://x.com/hrikkr_yamisame/status/2128019077440622954 (1280x720 22.3초, 조회 206만)
      트위치 스트리머 Novaruu 방송 클립. 4초부터 끝까지 사용. 출처는 캡션에만.
화면: excel과 같은 띠형(위 검정 띠 제목 2줄 + 16:9 영상 가로 꽉 맞춤 + 아래 검정에 해설 자막 + THE/FEED). 흐림·모자이크 없음.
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
VH = 608                     # 16:9 → 1080x608
VY = sr.BAND                 # 영상 위쪽 = 제목 띠 바로 아래
TITLE = ["방송 중 서랍 잘못 연 스트리머", "[딜○ 컬렉션 공개] ㅋㅋㅋ"]
START = 4.0                  # 원본에서 쓰기 시작하는 초
SUB_Y = int(os.environ.get('SUB_Y', 1250))
SUBS = [   # 릴스 기준 초(원본 - 4.0). 원글 표현대로 '딜○'로 한 글자 가림
    (0.0, 3.0, "고양이들은 병원 가는 게\n너무 스트레스라서…"),
    (3.0, 4.3, "뭐 꺼내려고\n[서랍을 열었는데]"),
    (4.3, 7.7, "서랍 속에\n[딜○가 한가득]"),
    (7.7, 9.6, "\"오 마이 갓…\"\n[그대로 얼음]"),
    (9.6, 12.8, "\"아냐 아냐\n[문 잘못 열었어]\""),
    (12.8, 99, "이미 [전 세계 생중계] 완료 ㅋㅋ"),
]
SFX = [(4.25, 'dudung.mp3', 0.35)]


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
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(START), '-i', SRC, *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 7.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
