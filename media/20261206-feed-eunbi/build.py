"""더피드 숏츠형 릴스 — 산타걸 카리나 다음 타자 권은비 (TTS 없음, 원본 소리 그대로)
원본: 사용자 인스타 공유 링크 https://www.instagram.com/share/__rcvqzYY → 릴스 DgmD2OwTbPA
      (화면 워터마크 @FLU.VO Mag, 720x960 12.5초). 재업로드본이라 가슴 쪽 흐림이 원래 영상에 박혀 있다(우리가 넣은 것 아님).
      원출처 직캠은 12.06 유튜브 최근 권은비 직캠과 대조했지만 못 찾음.
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 영상 + THE/FEED). 영상은 자르지 않고 너비 1080에 맞춤(1080x1440).
      12.07 사용자: 원본에 박힌 제목·자막이 안 보이게 → 원출처를 다시 찾았지만 못 찾아, 박힌 글씨 위쪽만 잘라 씀.
        0~3.4초(제목 글씨 y≥535): 위 0~530px만 / 3.4초~(자막 y 640~730): 위 0~630px만. 너비 1080에 맞춰 띠 아래 붙이고
        아래 빈 곳은 검정 그대로, 거기에 우리 해설 자막. 우리 쪽 흐림·모자이크 없음.
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts/feed_reel'))
import shorts_reel as sr
import feedlib as fl
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'v1.mp4')
TITLE = ["산타걸 카리나 다음 타자", "[권은비 등판] ㄷㄷ"]
CUT = 3.4                      # 원본 제목 글씨 → 자막 바뀌는 지점(장면도 바뀜)
CROP1, CROP2 = 530, 630        # 구간별로 남길 위쪽 높이(원본 720x960 기준)
SUB_Y = 1622
SUBS = [
    (0.0, CUT, "산타걸 카리나 독주\n막으러 온 [권은비]"),
    (CUT, 8.0, "카리나 선물에 이은\n[권은비의 선물] ㄷㄷ"),
    (8.0, 99, "여러분 취향은\n[누구 쪽]?"),
]


def sub_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 66); fl.W = W
    ls = text.split('\n'); ys = [SUB_Y] if len(ls) == 1 else [SUB_Y - 42, SUB_Y + 42]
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
    SW = 1268                              # 양옆을 조금(원본 기준 약 46px씩) 잘라 크게 보이게
    h1, h2 = round(CROP1 * SW / 720) // 2 * 2, round(CROP2 * SW / 720) // 2 * 2
    fc = (f'[0:v]split[x1][x2];'
          f'[x1]trim=0:{CUT},setpts=PTS-STARTPTS,crop=720:{CROP1}:0:0,scale={SW}:{h1}:flags=lanczos,crop={W}:{h1}:(iw-{W})/2:0,setsar=1,fps=30,'
          f'pad={W}:{h2}:0:0:color=0x08080a[p1];'
          f'[x2]trim=start={CUT},setpts=PTS-STARTPTS,crop=720:{CROP2}:0:0,scale={SW}:{h2}:flags=lanczos,crop={W}:{h2}:(iw-{W})/2:0,setsar=1,fps=30[p2];'
          f'[p1][p2]concat=n=2:v=1:a=0[v];'
          f'color=c=0x08080a:s={W}x{H}:r=30[bg];[bg][v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s0, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s0:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[o];[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[au]'
    ins = ['-i', ov] + sum([['-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', fc, '-map', '[o]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 6.5))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
