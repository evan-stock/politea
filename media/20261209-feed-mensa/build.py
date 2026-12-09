"""더피드 숏츠형 릴스 — 'IQ 163 멘사' 한준호 행안부 장관 후보자의 아나운서 시절 덧셈 퀴즈(MBC 환상의 짝꿍)
원본: 유튜브 쇼츠 @HOT이슈 https://youtube.com/shorts/ogT6AkMyWUg (MBC '환상의 짝꿍' 장면 재가공본) = video/y1.mp4
'퍼온 콘텐츠' 판정 회피(12/09 계정 추천 제한):
  - HOT이슈가 넣은 것 전부 제외: 위 제목 띠, 영상 위 노란 자막·워터마크(화면을 잘라 냄, 흐림 없음), 2.2~5.5초 HOT이슈 내레이션,
    31.0초 뒤 HOT이슈 해설·기사 캡처 구간.
  - 우리 제목·대사 자막·문제 라벨·정답 표시, 끝에 사실 확인 카드(직접 제작, 기사 기준) 추가.
끝 정리 카드엔 BGM(curious_kitten, 12/09 사용자: 카드에 소리가 없음).
사실: 주간경향 2026-12-04, 위키트리(더팩트 인용) 2026-12-04. 정치 평가 없이 방송 발언과 준비단 해명만 나란히.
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
TITLE = ["'IQ 163 멘사' 장관 후보자", '[아나운서 시절 덧셈 퀴즈]']
# 원본 화면 중 MBC 영상만: x 130~830, y 465~1290 (노란 자막 y1330~, 워터마크 x840~ 제외)
CX, CY, CW, CH = 130, 465, 700, 825
VW, VH = W, round(CH * W / CW)          # 1080 x 1273
VY = sr.BAND                            # 440 ~ 1713
CUTS = [(0.0, 2.2), (5.5, 31.0)]        # 원본 사용 구간
CARD = 7.0
VD = round(sum(b - a for a, b in CUTS), 2)
DUR = round(VD + CARD, 2)


def o(t):
    acc = 0.0
    for a, b in CUTS:
        if a <= t <= b:
            return round(acc + t - a, 2)
        acc += b - a
    raise ValueError(t)


# (원본 시작, 끝, 자막, 작은 줄)
RAW = [
    (0.0, 1.2, '실례지만 [아이큐가?]', None),
    (1.2, 2.2, '그냥 뭐 [멘사]입니다', None),
    (5.5, 9.5, '[8 + 59] = ?', None),
    (9.5, 11.5, '[6 + 86] = ?', None),
    (11.5, 14.4, '"90…"', None),
    (14.4, 15.0, '"92인데요"', '정답 92'),
    (15.0, 17.0, '[8 + 67] = ?', None),
    (17.0, 20.0, '"70…"', None),
    (20.0, 21.0, '"75인데요"', '정답 75'),
    (21.0, 23.5, '옆에서 얘기하시니까\n깜짝깜짝 놀라요', None),
    (23.5, 25.0, '[3 + 69] = ?', None),
    (25.0, 28.0, '"71…"', None),
    (28.0, 28.5, '"72인데요"', '정답 72'),
    (28.5, 30.5, '[6 + 91] = ?', None),
    (30.5, 31.0, '"[101]"', '정답 97'),
]
SUBS = [(o(a), o(b) if b != 2.2 else o(2.2), t, s) for a, b, t, s in RAW]
SUBS = [(s, e if e > s else VD, t, x) for s, e, t, x in SUBS]
SUB_Y = 1610
SFX = [(o(5.5) - 0.05, 'swoosh_short.mp3', 0.25),
       (o(30.5), 'buzz_wrong.mp3', 0.22),
       (VD - 0.05, 'dudung.mp3', 0.30)]

FACTS = [
    ('2007년 MBC 방송', '"멘사 회원, 실제 IQ는 [163]"'),
    ('12월 3일 청문회 준비단', '"[2009년] 가입, IQ [154]"'),
    ('인사청문요청안', '전문대 졸업 이력 [누락] → 사과'),
    ('인사청문회', '[12월 10일] 국회 행정안전위'),
]
BGM = os.path.join(ROOT, '../cardnews/assets/bgm/worthy/curious_kitten.mp3')  # 유튜브 오디오 보관함, 표기 불필요
BGM_SS = 11.0
SRCLINE = '기사: 주간경향, 더팩트(12/4) · 영상: MBC 환상의 짝꿍'


def overlay(path):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, sr.BAND), fill=(8, 8, 10, 255))
    f = ImageFont.truetype(fl.F, 80)
    for t, y in zip(TITLE, [300, 400]):
        sr.italic_line(ov, t, y, f)
    d = ImageDraw.Draw(ov); fl.W = W
    for y in range(1640, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * ((y - 1640) / (H - 1640)) ** 1.2)))
    fl.stacked_logo(d, W / 2, 1800, feed=50, center=True)
    ov.save(path)


def sub_png(txt, small, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fl.W = W
    f = ImageFont.truetype(fl.F, 70); fs = ImageFont.truetype(fl.F, 44)
    ls = txt.split('\n')
    base = SUB_Y - (36 if small else 0)
    ys = [base] if len(ls) == 1 else [base - 42, base + 42]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=9)
    if small:
        hl = small.startswith('정답')
        fl.line(d, small, ys[-1] + 74, fs, fg=(255, 214, 10) if hl else (230, 230, 230), stroke=7)
    lay.save(path)


def card_png(path):
    ch = H - sr.BAND
    im = Image.new('RGB', (W, ch), (14, 14, 14)); d = ImageDraw.Draw(im); fl.W = W
    ft = ImageFont.truetype(fl.F, 70); fk = ImageFont.truetype(fl.FM, 34); fv = ImageFont.truetype(fl.F, 50)
    fb = ImageFont.truetype(fl.FM, 30)
    tag = '한준호 행정안전부 장관 후보자'
    tw = d.textlength(tag, font=fb) + 44
    d.rounded_rectangle(((W - tw) / 2, 70, (W + tw) / 2, 124), 27, fill=fl.RED)
    d.text((W / 2, 97), tag, font=fb, fill='white', anchor='mm')
    fl.line(d, '[멘사·IQ] 논란, 정리하면', 225, ft)
    y = 320
    for k, v in FACTS:
        h = 170
        d.rounded_rectangle((60, y, W - 60, y + h), 28, fill=(32, 32, 34))
        d.text((100, y + 50), k, font=fk, fill=(170, 170, 170), anchor='lm')
        fl.line(d, v, y + 118, fv, x0=100)
        y += h + 24
    d.text((W / 2, y + 40), '전 MBC 아나운서 · 준비단 "고의 누락 아니다"', font=ImageFont.truetype(fl.FM, 32),
           fill=(200, 200, 200), anchor='mm')
    d.text((W / 2, ch - 250), SRCLINE, font=ImageFont.truetype(fl.FM, 28), fill=(150, 150, 150), anchor='mm')
    im.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); overlay(ov)
    for i, (_, _, t, s) in enumerate(SUBS):
        sub_png(t, s, os.path.join(tmp, f's{i}.png'))
    parts = []
    for i, (a, b) in enumerate(CUTS):
        p = os.path.join(tmp, f'p{i}.mov'); parts.append(p)
        af = 'aresample=48000' + (f',afade=t=out:st={b - a - 0.3:.2f}:d=0.3' if i == len(CUTS) - 1 else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-i', SRC, '-t', f'{b - a:.2f}',
                        '-vf', f'crop={CW}:{CH}:{CX}:{CY},scale={VW}:{VH}:flags=lanczos,pad={W}:{H - sr.BAND}:0:0:color=0x08080a,setsar=1,fps=30',
                        '-af', af, '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', p], check=True)
    png = os.path.join(tmp, 'card.png'); card_png(png)
    p = os.path.join(tmp, 'card.mov'); parts.append(p)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', f'{CARD}', '-i', png,
                    '-f', 'lavfi', '-t', f'{CARD}', '-i', 'anullsrc=r=48000:cl=stereo', '-vf', 'setsar=1,fps=30',
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-shortest', p], check=True)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(tmp, 'joined.mov')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined], check=True)
    fc = f'color=c=0x08080a:s={W}x{H}:r=30:d={DUR}[bg];[bg][0:v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]'
    last = 'b0'
    for i, (s, e, _, _) in enumerate(SUBS):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[ov]'
    k0 = 1  # 오디오는 따로 wav로 먼저 만든다(한 번에 섞으면 26초 뒤 소리가 끊김, 12/09)
    vfc = fc
    fc = ''
    fc += f'[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={DUR}[m]'
    mix = '[m]'
    for j, (t, f, vol) in enumerate(SFX):
        fc += f';[{k0 + j}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[x{j}]'
        mix += f'[x{j}]'
    kb = k0 + len(SFX)
    fc += (f';[{kb}:a]atrim=0:{CARD},asetpts=PTS-STARTPTS,loudnorm=I=-19:TP=-2,afade=t=in:d=0.25,'
           f'afade=t=out:st={CARD - 0.8}:d=0.8,adelay={int(VD * 1000)}|{int(VD * 1000)}[bg2]')
    mix += '[bg2]'
    fc += f';{mix}amix=inputs={len(SFX) + 2}:normalize=0:duration=first[au]'
    ains = ['-i', joined] + sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    ains += ['-ss', str(BGM_SS), '-i', BGM]
    wav = os.path.join(tmp, 'mix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ains, '-filter_complex', fc, '-map', '[au]', '-t', f'{DUR:.2f}',
                    '-ar', '48000', '-ac', '2', wav], check=True)
    lp = ['-loop', '1', '-framerate', '30', '-t', f'{DUR}']
    ins = ['-i', joined, *lp, '-i', ov] + sum([[*lp, '-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    ins += ['-i', wav]
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', vfc, '-map', '[ov]', '-map', f'{len(SUBS) + 2}:a', '-t', f'{DUR:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', o(1.6)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build(), DUR)
