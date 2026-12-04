"""더피드 숏츠형 릴스 — 중국 식당 직원들의 홀 댄스 (TTS 없음, 원본 소리 그대로)
원본: X @Waldorfia https://x.com/waldorfia/status/2128571344505954653 (1180x2556 22.1초, 휴대폰 화면 녹화본)
      일본 X에서 "같은 영상의 가까이 찍은 버전, 박력이 다르다" 글로 16만 조회(12.04 기준).
화면: 휴대폰 녹화라 위 상태바(0~160px)·아래 재생버튼(2296px~)을 잘라내고 shorts_reel 기본형(위 검정 띠 제목 + 아래 영상).
      흐림·모자이크 없음. 원본 자막 없음. 가까이 찍은 앞부분(~12.47초)은 위쪽, 멀리 찍은 뒷부분은 조금 아래쪽을 보여 줌.
구간: 0~21초(인사 후 퇴장 직전까지)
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
TITLE = ["자본주의 국가보다 더", "[자본주의스러운 공산국가] ㅋㅋ"]   # 2026-12-05 사용자 제목
VH = H - sr.BAND                      # 1480
TOP, BOT = 160, 2296                  # 휴대폰 상태바·재생버튼 제외한 원본 영역
SH = round((BOT - TOP) * W / 1180)    # 너비 1080에 맞춘 높이(1955)
CUT = 12.47                           # 가까이 → 멀리 장면 바뀜
Y1, Y2 = 0, 320                       # 장면별 세로 자르기 위치
DUR = 21.0
SUBS = [   # 2026-12-05 사용자: 내용도 '자본주의스러운 공산국가' 관점으로
    (0.0, 3.6, "공산국가 중국의 한 식당\n직원들이 [홀에서 댄스]"),
    (3.6, 7.6, "손님 끌려고\n[춤 공연까지] 준비"),
    (7.6, 12.47, "밥값 하나에\n[공연까지 서비스] ㄷㄷ"),
    (12.47, 16.2, "자본주의 식당보다\n[더 치열한 손님 쟁탈전]"),
    (16.2, 18.4, "마지막까지\n[칼같이 맞추고]"),
    (18.4, 99, "이 정도면\n[자본주의 끝판왕] ㅋㅋ"),
]
SUB_Y = 1600
TSIZE = 78                             # 둘째 줄이 길어 조금 줄임
SFX = []                               # 원본 음악이 핵심이라 효과음 없음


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
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov, size=TSIZE)
    for i, (_, _, t) in enumerate(SUBS):
        sub_png(t, os.path.join(tmp, f's{i}.png'))
    fc = (f"[0:v]trim=0:{DUR},crop=1180:{BOT - TOP}:0:{TOP},scale={W}:{SH}:flags=lanczos,"
          f"crop={W}:{VH}:0:'if(gte(t,{CUT}),{Y2},{Y1})',setsar=1,fps=30[cv];"
          f"color=c=0x08080a:s={W}x{H}:r=30:d={DUR}[bg];[bg][cv]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]")
    last = 'b0'
    for i, (s, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += (f';[{last}]format=yuv420p[ov];[0:a]atrim=0:{DUR},afade=t=out:st={DUR - 0.6}:d=0.6,'
           f'loudnorm=I=-14:TP=-1.5:LRA=11[au]')
    ins = ['-i', SRC, '-i', ov] + sum([['-loop', '1', '-t', str(DUR), '-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', f'{DUR:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 2.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
