"""더피드 숏츠형 릴스 — 의식 잃은 아기를 살린 뉴욕 경찰(NYPD 68경찰서) + 우리가 만든 영아 응급처치 그래픽 2장
원본: NYPD 공식 X @NYPDnews 2026-12-04 게시 바디캠 https://x.com/NYPDnews/status/2128857032786636954
      = video/v1.mp4 (1280x720, 46초). 사건: 2026-11-16 15:48 브루클린 베이리지. NYPD 화면 설명은 '경련으로 의식 잃은 아기',
      게시글은 'choking infant'. 경찰관 1명이 3일 전 새 직무교육(CPR·AED)을 받았음.
'퍼온 콘텐츠' 판정 회피용 오리지널 요소: 한/영 2단 대사 자막, 상황 라벨, 질병관리청 2025 가이드라인 기반 응급처치 그래픽(직접 제작).
원본 0~13초(경고문·NYPD 설명 자막 박힌 구간)는 쓰지 않는다. 흐림·모자이크 추가 없음(아기 얼굴 모자이크는 NYPD 원본에 있던 것).
화면: shorts_reel 기본형(위 검정 띠 제목 + 아래 영상 꽉 채움 + THE/FEED).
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
TITLE = ['의식 잃은 아기 앞에서', '[뉴욕 경찰이 한 행동]']
VH = H - sr.BAND
S0, S1 = 14.4, 40.2          # 원본 사용 구간
VD = round(S1 - S0, 2)
CARD = 5.5                   # 그래픽 한 장 길이
DUR = round(VD + CARD * 2, 2)
o = lambda t: round(t - S0, 2)
# (원본 시작, 끝, 아기·처치 위치 = 원본 가로 비율) — 0.5초 간격 프레임으로 확인
TRACK = [(14.4, 14.9, 0.40), (14.9, 18.0, 0.25), (18.0, 18.9, 0.20), (18.9, 21.0, 0.15), (21.0, 22.4, 0.30),
         (22.4, 24.0, 0.20), (24.0, 25.0, 0.25), (25.0, 27.5, 0.30), (27.5, 30.3, 0.25), (30.3, 32.0, 0.32),
         (32.0, 34.3, 0.45), (34.3, 40.2, 0.30)]

# (시작, 끝, 한국어, 원문) — 원문 없으면 상황 라벨
SUBS = [
    (0.0, o(15.6), '11월 16일 미국 뉴욕 브루클린', None),
    (o(15.6), o(18.4), '경련 후 [의식 잃은 아기]', None),
    (o(18.4), o(20.2), '숨 쉬어요', "She's breathing."),
    (o(20.2), o(26.2), '곧바로 [심폐소생술]', None),
    (o(26.2), o(32.0), '숨 쉬어요, [숨 쉬어요]', "She's breathing. She's breathing."),
    (o(32.0), o(35.6), '이제 숨 쉬어요\n[심폐소생술 했어요]', "She's breathing now. We did the CPR."),
    (o(35.6), o(37.7), '이런 우연이 다 있네', 'What are the odds?'),
    (o(37.7), VD, '이 경찰, [3일 전] 받은 교육\n그대로 한 거였어요', None),
]
SUB_Y = 1560
SFX = [(o(20.2) - 0.05, 'swoosh_short.mp3', 0.25),
       (VD - 0.05, 'dudung.mp3', 0.30),
       (VD + CARD - 0.05, 'swoosh_short.mp3', 0.25)]

CARDS = [
    ('아기가 [숨을 안 쉰다면]', '만 1세 미만',
     ['바로 119, [스피커폰]으로 안내 받기', '단단한 바닥에 반듯이 눕히기',
      '양손으로 감싸고 [두 엄지]로\n가슴 가운데 누르기', '구급대 올 때까지 [멈추지 않기]'], None),
    ('아기 목에 [뭐가 걸렸다면]', '만 1세 미만',
     ['팔 위에 엎드려 머리 낮게,\n날개뼈 사이 [등 두드리기 5번]', '뒤집어서 가슴 가운데를\n한 손 손꿈치로 [밀기 5번]',
      '나올 때까지 [번갈아] 반복', '의식 잃으면 바로 [심폐소생술]'], '배 누르기(하임리히)는 아기에게 하지 않아요'),
]
SRCLINE = '출처: 질병관리청 2025 한국 심폐소생술 가이드라인'


def overlay(path):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, sr.BAND), fill=(8, 8, 10, 255))
    f = ImageFont.truetype(fl.F, 84)
    for t, y in zip(TITLE, [300, 400]):
        sr.italic_line(ov, t, y, f)
    d = ImageDraw.Draw(ov); fl.W = W
    for y in range(1640, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * ((y - 1640) / (H - 1640)) ** 1.2)))
    fl.stacked_logo(d, W / 2, 1715, feed=50, center=True)
    ov.save(path)


def sub_png(ko, en, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fl.W = W
    f = ImageFont.truetype(fl.F, 64); fe = ImageFont.truetype(fl.FM, 36)
    ls = ko.split('\n')
    base = SUB_Y - (40 if en else 0)
    ys = [base] if len(ls) == 1 else [base - 40, base + 40]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=8)
    if en:
        fl.line(d, en, ys[-1] + 62, fe, fg=(225, 225, 225), stroke=6)
    lay.save(path)


def card_png(head, tag, steps, warn, path):
    im = Image.new('RGB', (W, VH), (14, 14, 14)); d = ImageDraw.Draw(im); fl.W = W
    ft = ImageFont.truetype(fl.F, 74); fs = ImageFont.truetype(fl.F, 50); fn = ImageFont.truetype(fl.F, 46)
    fb = ImageFont.truetype(fl.FM, 30)
    # 꼬리표
    tw = d.textlength(tag, font=fb) + 40
    d.rounded_rectangle(((W - tw) / 2, 60, (W + tw) / 2, 112), 26, fill=fl.RED)
    d.text((W / 2, 86), tag, font=fb, fill='white', anchor='mm')
    fl.line(d, head, 215, ft)
    y = 300
    for i, s in enumerate(steps, 1):
        ls = s.split('\n'); h = 70 + 62 * (len(ls) - 1) + 40
        d.rounded_rectangle((60, y, W - 60, y + h), 28, fill=(32, 32, 34))
        d.ellipse((90, y + h / 2 - 34, 158, y + h / 2 + 34), fill=fl.RED)
        d.text((124, y + h / 2), str(i), font=fn, fill='white', anchor='mm')
        ty = y + h / 2 - 31 * (len(ls) - 1) + 18
        for k, t in enumerate(ls):
            fl.line(d, t, ty + 62 * k, fs, x0=190)
        y += h + 26
    if warn:
        d.text((W / 2, y + 40), warn, font=ImageFont.truetype(fl.F, 40), fill=fl.RED, anchor='mm')
        y += 60
    d.text((W / 2, VH - 300), SRCLINE, font=ImageFont.truetype(fl.FM, 28), fill=(150, 150, 150), anchor='mm')
    im.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); overlay(ov)
    for i, (_, _, ko, en) in enumerate(SUBS):
        sub_png(ko, en, os.path.join(tmp, f's{i}.png'))
    # 1) 원본 구간: 높이 1480에 맞춰 키우고, 아기·처치 손이 화면에 들어오게 구간마다 가로 위치를 따라감(12/07 사용자: 처치 장면이 잘려 보임)
    sw = round(1280 * VH / 720)
    parts = []
    for i, (a, b, c) in enumerate(TRACK):
        x = max(0, min(sw - W, int(c * sw - W / 2)))
        p = os.path.join(tmp, f'p{i}.mov'); parts.append(p)
        af = 'aresample=48000' + (f',afade=t=out:st={b - a - 0.4:.2f}:d=0.4' if b == S1 else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-i', SRC, '-t', f'{b - a:.2f}',
                        '-vf', f'scale={sw}:{VH}:flags=lanczos,crop={W}:{VH}:{x}:0,setsar=1,fps=30', '-af', af,
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', p], check=True)
    # 2) 그래픽 카드(무음) — 움직임 없이 컷으로만 넘김(12/07 사용자)
    for i, (hd, tg, st, wn) in enumerate(CARDS):
        png = os.path.join(tmp, f'c{i}.png'); card_png(hd, tg, st, wn, png)
        p = os.path.join(tmp, f'card{i}.mov'); parts.append(p)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', f'{CARD}', '-i', png,
                        '-f', 'lavfi', '-t', f'{CARD}', '-i', 'anullsrc=r=48000:cl=stereo',
                        '-vf', 'setsar=1,fps=30',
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
    k0 = len(SUBS) + 2
    fc += f';[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={DUR}[m]'
    mix = '[m]'
    for j, (t, f, vol) in enumerate(SFX):
        fc += f';[{k0 + j}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[x{j}]'
        mix += f'[x{j}]'
    fc += f';{mix}amix=inputs={len(SFX) + 1}:normalize=0:duration=first[au]'
    lp = ['-loop', '1', '-framerate', '30', '-t', f'{DUR}']
    ins = ['-i', joined, *lp, '-i', ov] + sum([[*lp, '-i', os.path.join(tmp, f's{i}.png')] for i in range(len(SUBS))], [])
    ins += sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', f'{DUR:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', o(24.5)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build(), DUR)
