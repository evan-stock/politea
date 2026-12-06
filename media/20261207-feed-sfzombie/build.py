"""더피드 숏츠형 릴스 — 미국 각지 마약 중독자들이 샌프란시스코로 오는 이유 (TTS 없음, 원본 소리 그대로)
원본: 샌프란시스코 시민기자 JJ Smith(X @war24182236) 자전거 POV 영상, 7th & Market 일대.
      받은 곳: X @FIFI_Egypt https://x.com/FIFI_Egypt/status/2129561185527980205 (1080x1460 239.7초, 재게시본)
화면: 원작자 JJ SMITH 로고가 왼쪽 아래(y 1160~1370)에 고정 → 위쪽 0~1140만 잘라 씀(흐림 없음).
      위 검정 띠 제목(shorts_reel 기본형) + 아래 영상, 그 아래 검정. 대사는 한국어 크게 + 영어 작게 2단.
구간: 이야기형(인터뷰 결말까지) 약 90초, 컷으로만 이어붙임(전환 효과 없음).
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
TITLE = ["미국 각지 중독자들이", "[샌프란시스코로 몰려드는 이유]"]
MUTTER = "이유는 본인 입으로 직접 말합니다"
TSIZE = 76
CROP_H = 1140                     # 원작자 로고(1160~) 위까지만
VY = sr.BAND                      # 영상 위치(440~1580)

# (원본 시작, 원본 끝)
SEG = [(0.0, 13.0), (40.5, 50.3), (112.5, 124.4), (142.5, 146.5), (158.8, 179.3), (180.3, 183.9), (193.9, 221.0)]
# (원본 시각 시작, 끝, 한국어, 영어 원문 또는 None=상황 라벨)
SUBS = [
    (0.0, 13.0, "샌프란시스코 마켓 스트리트", None),
    (40.5, 47.5, "몸이 꺾인 채 멈춰 선 사람들", None),
    (47.5, 50.3, "젊은이, 바지 좀 올려", "Youngster, pull your pants up"),
    (112.5, 118.3, "휠체어에서 약을 준비하는 남성", None),
    (118.3, 120.8, "펜타닐이야, 필로폰이야?", "Fent? Ain't crystal?"),
    (120.8, 122.7, "둘 다 섞는다고?", "So you mix them both?"),
    (122.7, 124.4, "와, 그거 독하겠네", "Wow, that's powerful."),
    (142.5, 146.5, "같이 약 하면서 서로 이름은 알아요?", "Y'all getting high together, y'all know each other's name?"),
    (158.8, 163.6, "새크라멘토, 플레이서빌에서 왔어요", "Sacramento and Placerville"),
    (163.6, 166.4, "워싱턴이요", "Washington"),
    (166.4, 173.6, "다른 주에서 얼마나 많이\n샌프란시스코로 오는지 궁금해서요", "How many people come to San Francisco from different states?"),
    (173.6, 175.6, "여기 온 지 얼마나 됐어요?", "How long you been here?"),
    (175.6, 178.2, "저랑 얘는 2월 24일부터요", "Me and her been here since February 24"),
    (178.2, 179.3, "2월 24일?", "February 24?"),
    (180.3, 183.9, "샌프란시스코엔 왜 온 거예요?", "What was your reason for coming to San Francisco?"),
    (193.9, 197.7, "왜 여기 눌러앉기로 했어요?", "What made y'all decide to stay in San Francisco?"),
    (197.7, 200.5, "아까 말했잖아요", "You said it a minute ago"),
    (208.2, 209.6, "뭐가 더 싸다고요?", "The what's cheaper?"),
    (209.6, 215.5, "여기가 [마약이 더 싸요]", "The dope is cheaper here"),
    (215.5, 217.3, "질도 더 좋아요?", "Is the dope better here?"),
    (217.3, 218.4, "[네]", "Yeah"),
    (218.4, 221.0, "다들 몸 조심해요", "Y'all stay safe"),
]
KR_Y, EN_Y = 1470, 1528


def title_png(path):
    sr.overlay(TITLE, path, size=TSIZE)
    ov = Image.open(path)
    d = ImageDraw.Draw(ov)
    # 제목 위로 조금 올리고 아래에 혼잣말 한 줄: 기본 overlay를 다시 그림
    d.rectangle((0, 0, W, sr.BAND), fill=(8, 8, 10, 255))
    f = ImageFont.truetype(fl.F, TSIZE)
    sr.italic_line(ov, TITLE[0], 250, f)
    sr.italic_line(ov, TITLE[1], 345, f)
    d = ImageDraw.Draw(ov)
    fm = ImageFont.truetype(fl.FM, 36); fl.W = W
    fl.line(d, MUTTER, 412, fm, fg=(225, 225, 225))
    ov.save(path)


def sub_png(kr, en, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fl.W = W
    fk = ImageFont.truetype(fl.F, 58); fe = ImageFont.truetype(fl.FM, 34)
    ks = kr.split('\n')
    if en is None:   # 상황 라벨: 검정 상자 + 흰 글씨
        t = ks[0]; tw = d.textlength(t, font=fk)
        d.rounded_rectangle(((W - tw) / 2 - 26, KR_Y - 64, (W + tw) / 2 + 26, KR_Y + 18), 10, fill=(0, 0, 0, 215))
        fl.line(d, t, KR_Y, fk)
    else:
        ys = [KR_Y] if len(ks) == 1 else [KR_Y - 70, KR_Y]
        for t, y in zip(ks, ys):
            fl.line(d, t, y, fk, stroke=7)
        fl.line(d, en, EN_Y + 6, fe, fg=(235, 235, 235), stroke=5)
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); title_png(ov)
    # 1) 구간을 먼저 잘라 붙인다(메모리 절약)
    parts = []; offs = []; t0 = 0.0
    for i, (a, b) in enumerate(SEG):
        p = os.path.join(tmp, f'p{i}.mp4'); parts.append(p)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', SRC,
                        '-vf', f'crop={W}:{CROP_H}:0:0,setsar=1,fps=30',
                        '-af', f'afade=t=in:d=0.04,afade=t=out:st={b - a - 0.05:.3f}:d=0.05',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-c:a', 'pcm_s16le', p.replace('.mp4', '.mov')], check=True)
        parts[-1] = p.replace('.mp4', '.mov')
        offs.append((a, b, t0)); t0 += b - a
    DUR = t0
    lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    cat = os.path.join(tmp, 'cat.mov')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat], check=True)
    # 2) 자막을 한 줄짜리 이미지 목록(concat demuxer)으로
    blank = os.path.join(tmp, 'blank.png'); Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(blank)
    ev = []
    for k, (s, e, kr, en) in enumerate(SUBS):
        seg = next(o for o in offs if o[0] - 0.01 <= s < o[1])
        ts = seg[2] + s - seg[0]; te = seg[2] + min(e, seg[1]) - seg[0]
        p = os.path.join(tmp, f's{k}.png'); sub_png(kr, en, p); ev.append((ts, te, p))
    ev.sort(); seq = []; cur = 0.0
    for ts, te, p in ev:
        if ts > cur + 0.001: seq.append((blank, ts - cur))
        seq.append((p, te - max(ts, cur))); cur = te
    if cur < DUR: seq.append((blank, DUR - cur))
    sl = os.path.join(tmp, 's.txt')
    open(sl, 'w').write('ffconcat version 1.0\n' + ''.join(f"file '{p}'\nduration {d:.3f}\n" for p, d in seq) + f"file '{seq[-1][0]}'\n")
    fc = (f"color=c=0x08080a:s={W}x{H}:r=30:d={DUR:.3f}[bg];[bg][0:v]overlay=0:{VY}:shortest=1[x0];[x0][1:v]overlay=0:0[x1];"
          f"[2:v]fps=30,format=rgba[sb];[x1][sb]overlay=0:0:eof_action=pass,format=yuv420p[ov];"
          f"[0:a]afade=t=out:st={DUR - 0.5:.2f}:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11[au]")
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cat, '-i', ov, '-f', 'concat', '-safe', '0', '-i', sl,
                    '-filter_complex', fc, '-map', '[ov]', '-map', '[au]',
                    '-t', f'{DUR:.2f}', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '19',
                    '-preset', 'veryfast', '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 3.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    print('길이', round(DUR, 1))
    return out


if __name__ == '__main__':
    print(build())
