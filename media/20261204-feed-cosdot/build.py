"""더피드 숏츠형 릴스 — 인터뷰 중 난입한 남성, 기자부터 감싼 크리스 헴스워스 (TTS 없음, 원본 소리 그대로)
원본: X @cosdotmedia https://x.com/cosdotmedia/status/2128796856935391470 (10 News Queensland 영상, 2346x1320 47.9초)
사실: 2026-12-04 골드코스트 '어벤져스: 둠스데이' 행사, 10 News 앤절라 비숍 기자 인터뷰 중 남성이 펜스를 넘어 달려듦.
      경호원 2명·다른 기자가 제압, 헴스워스가 기자를 감싸고 괜찮냐고 물음(Parade·LADbible 12.04).
      헴스워스: "I thought I was getting a cuddle and then it was chaos" / "I don't think I did much"
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 아래 영상 꽉 채움 + THE/FEED). 흐림·모자이크 없음. 원본 자막 없음.
구간: 난입 0~11.6초 → 인터뷰 14.4~25.5 → 26.4~32.9 → "토르가 구해줬다" 41.1~43.4 (31초)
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
TITLE = ["인터뷰 중 난입한 남성에", "[기자부터 감싼 토르] ㄷㄷ"]
VH = H - sr.BAND
SW = round(2346 * VH / 1320)          # 세로를 맞춘 뒤 원본 너비
def fx(c):                            # 화면 가운데에 올 원본 가로 위치(0~1) → crop x
    return max(0, min(SW - W, int(c * SW - W / 2)))

# (원본 시작, 끝, [(원본 시각부터, 가운데 위치)])
SEGS = [
    (0.0, 11.6, [(0.0, 0.46), (1.0, 0.52), (3.0, 0.50), (8.3, 0.24)]),
    (14.4, 25.5, [(14.4, 0.50)]),
    (26.4, 32.9, [(26.4, 0.50)]),
    (41.1, 43.4, [(41.1, 0.52)]),
]
# 자막: (출력 시작, 끝, 글)  [대괄호] 빨강
SUBS = [
    (0.0, 1.2, "토르 인터뷰 중\n[갑자기 뛰어든 남성]"),
    (1.2, 4.4, "펜스 넘어 기자·토르에게\n[그대로 몸 날림]"),
    (4.4, 8.3, "경호원·다른 기자가\n[바로 제압]"),
    (8.3, 11.6, "그 와중에 토르는\n[기자부터 감쌌다]"),
    (11.6, 13.5, "기자: 목숨 구해줘서\n[고마워요]"),
    (13.5, 15.4, "토르: 제가 한 건\n[별로 없는데요]"),
    (15.4, 19.5, "안아주러 오는 줄 알았는데\n[순식간에 난장판] ㅋㅋ"),
    (19.5, 22.7, "기자: 덕분에\n[완전 멀쩡해요]"),
    (22.7, 26.5, "팬들이 좋아하는 건 알겠는데\n어떤 팬은 [너무] 좋아하네요"),
    (26.5, 29.2, "애정 표현이었던 걸로…\n기자: [글쎄요] ㅋㅋ"),
    (29.2, 99, "기자: 나 오늘\n[토르한테 구조됨] ㅋㅋ"),
]
SUB_Y = 1560
SFX = [(8.3, 'dudung.mp3', 0.30)]   # 감싸는 순간 하나만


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


def xexpr(keys):
    e = str(fx(keys[0][1]))
    for t0, c in keys[1:]:
        e = f"if(gte(t,{t0}),{fx(c)},{e})"
    return e


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov)
    for i, (_, _, t) in enumerate(SUBS):
        sub_png(t, os.path.join(tmp, f's{i}.png'))
    dur = sum(e - s for s, e, _ in SEGS)
    fc = ''
    for i, (s, e, keys) in enumerate(SEGS):
        fc += (f"[0:v]trim={s}:{e},scale={SW}:{VH}:flags=lanczos,crop={W}:{VH}:'{xexpr(keys)}':0,setpts=PTS-STARTPTS,setsar=1,fps=30[v{i}];"
               f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={e - s - 0.04:.2f}:d=0.04[a{i}];")
    n = len(SEGS)
    fc += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[cv][ca];'
    fc += f'color=c=0x08080a:s={W}x{H}:r=30:d={dur}[bg];[bg][cv]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]'
    last = 'b0'
    for i, (s, e, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[ov]'
    k0 = len(SUBS) + 2
    fc += ';[ca]loudnorm=I=-14:TP=-1.5:LRA=11[m]'
    mix = '[m]'
    for j, (t, f, vol) in enumerate(SFX):
        fc += f';[{k0 + j}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[x{j}]'
        mix += f'[x{j}]'
    fc += f';{mix}amix=inputs={len(SFX) + 1}:normalize=0:duration=first[au]'
    ins = ['-i', SRC, '-i', ov] + sum([['-loop', '1', '-t', str(dur), '-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    ins += sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', f'{dur:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 9.3))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
