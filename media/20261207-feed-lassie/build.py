"""더피드 숏츠형 릴스 — 실종된 3살을 찾던 루이빌 경찰 앞에 나타난 주인 모를 동네 개(래시)
원본: 루이빌 경찰(LMPD) 공식 페이스북 릴스 https://www.facebook.com/reel/893242683489642
      = video/v1.mp4 (1920x1080, 4분 13초). LMPD가 직접 편집한 바디캠 + 헬기 + 조시 톰프슨 경관 인터뷰.
      사건: 2026년 1월 켄터키주 루이빌 7구역, 2월 LMPD 공개. 대사는 받아쓰기(cardnews transcribe, whisper medium).
'퍼온 콘텐츠' 판정 회피용 오리지널 요소: 구간 재구성(원본 4분 → 약 1분 50초, 개가 앞장서는 장면을 맨 앞에), 한/영 2단 대사 자막, 상황 꼬리표,
      개의 행동을 정리한 마지막 그래픽 카드(직접 제작), 개를 따라가는 화면 위치 조정.
흐림·모자이크 추가 없음(아이 얼굴 흐림은 LMPD 원본에 있던 것). 전환 효과 없이 컷으로만 이어 붙임.
사용하지 않는 구간: 인터뷰 얼굴만 나오는 부분 대부분, 집 앞 노크 장면(83~112초), 끝 LMPD 로고(240초~).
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
TITLE = ['실종된 3살을 찾던 경찰 앞에', '[갑자기 나타난 개]']
VH = H - sr.BAND
SW = round(1920 * VH / 1080)       # 높이 1480에 맞춘 원본 가로 폭
CROPW = W / SW                     # 보이는 가로 비율(약 0.41)

# 원본 사용 구간 (시작, 끝, [(원본초, 화면 가운데 가로 비율)]) — 1초·0.5초 간격 프레임으로 확인
# 개가 나오는 동안은 개가 로고(아래 가운데)에 가리지 않게 화면 가운데에서 살짝 비켜 둔다(+0.07)
# 2026-12-07 사용자 "노잼" → v2: 개가 앞장서는 장면을 맨 앞(미리보기)에 두고, 설명·걷는 구간을 줄여 약 1분 50초로
DOG = [(139.5, .795), (145.0, .795), (145.5, .77), (147.0, .77), (148.5, .62), (150.0, .45), (152.0, .52), (152.3, .52)]
SEGS = [
    (140.0, 146.3, [(140.0, .795), (145.0, .795), (145.5, .77), (146.3, .77)]),   # 미리보기: 짖으며 앞장서는 개
    (6.4, 15.6, [(6.4, .30), (9.0, .30), (11.0, .45), (15.6, .50)]),
    (23.7, 28.0, [(23.7, .50), (28.0, .50)]),
    (78.0, 81.5, [(78.0, .50), (81.5, .50)]),
    (129.6, 152.3, [(129.6, .50), (130.5, .50), (132.0, .22), (133.5, .34), (134.5, .52), (135.5, .77), (136.0, .67),
                    (138.0, .67)] + DOG),
    (167.8, 201.9, [(167.8, .50), (201.9, .50)]),
    ('freeze', 201.9, 204.6),      # 원본 202~204.5초는 검은 화면 → 직전 2.3초(아이가 내리는 장면)를 늘려 깔고 소리만 이어감
    (204.8, 222.8, [(204.8, .42), (222.8, .45)]),
    (230.8, 233.4, [(230.8, .62), (233.4, .62)]),
    (236.8, 240.7, [(236.8, .62), (240.7, .62)]),
]
CARD = 5.0


def rng(s):
    return (s[1], s[2]) if s[0] == 'freeze' else (s[0], s[1])


def seg_len(s):
    a, b = rng(s); return round(b - a, 2)


OFFS = []
_t = 0.0
for s in SEGS:
    OFFS.append(_t); _t = round(_t + seg_len(s), 2)
VD = _t
DUR = round(VD + CARD, 2)


def o(t):
    """원본 초 → 결과 영상 초(미리보기 구간은 건너뜀)"""
    for s, off in list(zip(SEGS, OFFS))[1:]:
        a, b = rng(s)
        if a - 0.05 <= t <= b + 0.05:
            return round(off + min(max(t, a), b) - a, 2)
    raise ValueError(t)


def place(a0, b0):
    """원본 구간 [a0,b0]이 결과 영상에 놓이는 모든 (시작, 끝)"""
    out = []
    for s, off in zip(SEGS, OFFS):
        a, b = rng(s); x, y = max(a, a0), min(b, b0)
        if y - x > 0.3:
            out.append((round(off + x - a, 2), round(off + y - a, 2)))
    return out


# (원본 시작, 원본 끝, 한국어, 원문)
SUBS = [
    (6.4, 11.2, '7구역에서 [3살 아이 실종]\n신고가 들어왔어요', 'We received a run of a missing three-year-old.'),
    (11.2, 12.0, '3살이요?', 'Three?'),
    (12.0, 15.6, '그렇게 어린 아이면\n[겁부터 나죠]', "Anytime you have a kid that young, you're fearful."),
    (15.6, 22.5, '11세 미만이 실종되면\n출동 중 아닌 경찰은 [전원 투입]', "If you're not on a run actively, everyone goes to it."),
    (23.7, 25.5, '[항공대 헬기]도 띄웠어요', 'We call the air unit up.'),
    (25.5, 33.5, '우리는 땅에서, 헬기는 하늘에서\n[동네를 샅샅이] 뒤졌죠', "Canvas on the ground, canvas above us."),
    (65.6, 67.4, '그 초인종 카메라로 가보자', "Let's just go back to the ring camera."),
    (67.4, 72.2, '초인종 카메라로 [처음 신고한 집주인]과\n직접 이야기했어요', 'I got to talk to the lady that called the original run.'),
    (72.2, 78.0, '아이가 어디로 갔는지\n단서를 물었더니', 'Just get some cues on where this kid might have went.'),
    (78.0, 81.5, '"[길 건너 집]에 있어요"', "He's in the house across the street."),
    (113.4, 116.0, '앞마당으로 가는데\n[정말 이상한 일]이 생겼어요', 'The craziest thing happened.'),
    (116.0, 118.2, '[개 한 마리]가\n저랑 같이 걷기 시작해요', "There's a dog, starts walking with me."),
    (118.2, 123.0, '어디서 온 개인지 모르니\n처음엔 [좀 경계했죠]', "You don't know where the dog's from."),
    (123.0, 127.2, '저한테 짖으면서\n[현관까지 계속 따라와요]', "He's barking, chirping at me a little bit."),
    (127.2, 129.6, '다시 문을 두드렸어요', 'Again, a knock on the house again.'),
    (129.6, 131.2, '가자, [찾으러 가자]', "Let's go find him, come on, let's go."),
    (131.2, 135.5, '제가 개를 좋아하거든요\n그래서 [손짓]을 했죠', "I guess I'm a dog guy, right?"),
    (135.5, 137.2, '"자, 아이 찾으러 가자"', "Hey, let's go find this kid."),
    (137.2, 144.0, '그러자 개가 [바로 뛰어나가]\n뒷마당으로 저를 데려가요', 'The dog immediately runs off and is leading me to the backyard.'),
    (144.7, 146.2, '뭐야? [보여줘, 가자]', "What? Show me, let's go."),
    (146.3, 148.4, '뒷마당 끝까지 데려갔어요', 'It led me all the way back to the backyard.'),
    (148.4, 152.3, '뒷마당에 [아이들이 있나] 싶었죠', "I'm thinking, okay, there's kids in this backyard."),
    (152.5, 156.6, '무전으로 [지원 차량]을 더 불렀어요', 'I get on the radio, just get more cars there.'),
    (157.9, 159.8, '[뒷문이 열려] 있었어요', 'I noticed the back door was open.'),
    (160.3, 164.7, '날 추운데 3살 아이가 갈 곳은?\n[집 안]이죠', "Where would a three-year-old go when it's cold? Inside."),
    (164.9, 167.4, '집 안을 뒤지고 뒷문으로 나왔어요', 'We exited the home at the rear door.'),
    (167.8, 172.6, '그사이 개는\n[다시 그 차로] 달려갔어요', 'As we were exiting, the dog ran right back to the car.'),
    (173.1, 177.2, '동료는 개를 따라가고\n저는 [차고]를 확인하러 갔죠', 'Officer Storey followed the dog. I went to check the garage.'),
    (177.6, 179.2, '그때 동료가 외쳤어요', 'The next thing I heard Officer Storey yell.'),
    (179.3, 181.1, '"[여기 있어요, 찾았어요]"', "He's right here, I got him."),
    (181.2, 184.3, '뒷마당에 세워둔 [SUV 안]이었어요', 'He was in the SUV in the backyard.'),
    (184.4, 186.8, '아이는 조수석에서\n[겁에 질려] 있었어요', 'The kid was in the front passenger seat, terrified.'),
    (186.8, 188.6, '그 버튼 눌러봐, 그 아래, 그거', 'Hit the button right there, below it, right there.'),
    (188.6, 192.8, '아빠 모드로\n[잠금 해제] 버튼을 누르게 했어요', "I'm trying to get this kid to hit the unlock button."),
    (192.8, 196.7, '아이가 손잡이를 당기는 순간\n제가 [문을 확 열었어요]', 'He yanked and I pulled that door open quickly.'),
    (196.7, 201.7, '그렇게 [행복한 아이]는\n처음 봤어요', "I don't think I've ever seen a happier kid in my life."),
    (201.7, 204.6, '차에서 뛰어내려 제 목을\n[꼭 끌어안고 안 놔줬어요]', "He jumped out, bear hugged my neck and wouldn't let go."),
    (204.8, 206.6, '잘했어, 친구', 'Good job, buddy.'),
    (207.4, 209.9, '[래시], 래시야', 'Lassie, Lassie, man.'),
    (209.9, 211.0, '조심해', 'Watch out.'),
    (211.0, 213.0, '[래시가 찾았네]', 'Lassie found it.'),
    (213.0, 216.0, '개는 아이가 있는 곳으로\n[곧장] 갔던 거예요', 'The dog went right to where the kid was.'),
    (216.0, 218.0, '차 [뒤 범퍼]로 가서', 'The dog went right to the back bumper.'),
    (218.0, 222.8, '우리 [경찰견]들이 하는 것처럼\n그냥 앉아 있었어요', 'Just like police dogs do. Just sat there.'),
    (223.4, 229.0, '지금 생각하면 개가\n"[여기야, 따라와]" 했던 거죠', 'Hey, over here, man, come over here, follow me.'),
    (229.0, 230.8, '누가 [보낸 개] 같았어요', 'That dog was sent somewhere else, man.'),
    (230.8, 233.4, '처음 보는 개였고\n[그 뒤로도 못 봤어요]', "I've never seen a dog before. I've not seen it since."),
    (233.4, 236.8, '2년 동안 이 동네를\n순찰했는데도요', "I've patrolled the neighborhood for two years."),
    (236.8, 240.7, '어디서 왔는지 몰라요\n[하늘이 보낸 선물]이었죠', "I don't know where the dog came from. It was a blessing."),
]
# 상황 꼬리표(영상 위쪽, 빨간 상자)
TAGS = [
    (140.0, 146.3, '실종된 3살을 찾던 경찰 앞에 나타난 개'),
    (6.4, 11.2, '처음부터 · 2026년 1월, 미국 켄터키주 루이빌'),
    (78.0, 81.5, '옆집 초인종 카메라로 물어본 집주인 답'),
    (131.8, 137.2, '어디선가 나타난 개'),
    (207.4, 213.0, '래시: 아이를 구하는 영화 속 명견'),
    (230.8, 240.7, '조시 톰프슨 경관 (루이빌 경찰)'),
]
SUB_TOP, SUB_BOT = 640, 1540      # 바디캠은 아래쪽에 개가 있어 위(하늘)에, 인터뷰는 아래에
TAG_Y = sr.BAND + 60
SFX = [(o(132.0) - 0.05, 'dudung.mp3', 0.30),
       (OFFS[1] - 0.05, 'swoosh_short.mp3', 0.25), (o(179.3) - 0.05, 'swoosh_short.mp3', 0.25),
       (VD - 0.05, 'swoosh_short.mp3', 0.25)]

CARD_HEAD = '이 개가 [그날 한 일]'
CARD_TAG = '루이빌 경찰 바디캠 정리'
CARD_STEPS = ['수색하던 경찰 옆에 나타나\n[짖으며 따라다님]', '"찾으러 가자" 손짓에\n[뒷마당으로 앞장]',
              '경찰이 집 안을 뒤지는 사이\n[다시 그 차로 달려감]', '아이가 있던 SUV\n[뒤 범퍼에 앉아 기다림]']
CARD_WARN = '이 개의 주인은 지금도 모른다고 해요'
SRCLINE = '영상: 루이빌 경찰(LMPD) 공개 바디캠·인터뷰'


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


def sub_png(ko, en, top, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fl.W = W
    f = ImageFont.truetype(fl.F, 64); fe = ImageFont.truetype(fl.FM, 34)
    ls = ko.split('\n')
    if top:
        ys = [SUB_TOP] if len(ls) == 1 else [SUB_TOP, SUB_TOP + 80]
    else:
        base = SUB_BOT - (40 if en else 0)
        ys = [base] if len(ls) == 1 else [base - 40, base + 40]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=8)
    if en:
        fl.line(d, en, ys[-1] + 60, fe, fg=(225, 225, 225), stroke=6)
    lay.save(path)


def tag_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fb = ImageFont.truetype(fl.FM, 36)
    tw = d.textlength(text, font=fb) + 44
    d.rounded_rectangle(((W - tw) / 2, TAG_Y - 30, (W + tw) / 2, TAG_Y + 30), 28, fill=fl.RED)
    d.text((W / 2, TAG_Y), text, font=fb, fill='white', anchor='mm')
    lay.save(path)


def card_png(path):
    im = Image.new('RGB', (W, VH), (14, 14, 14)); d = ImageDraw.Draw(im); fl.W = W
    ft = ImageFont.truetype(fl.F, 74); fs = ImageFont.truetype(fl.F, 50); fn = ImageFont.truetype(fl.F, 46)
    fb = ImageFont.truetype(fl.FM, 30)
    tw = d.textlength(CARD_TAG, font=fb) + 40
    d.rounded_rectangle(((W - tw) / 2, 60, (W + tw) / 2, 112), 26, fill=fl.RED)
    d.text((W / 2, 86), CARD_TAG, font=fb, fill='white', anchor='mm')
    fl.line(d, CARD_HEAD, 215, ft)
    y = 300
    for i, s in enumerate(CARD_STEPS, 1):
        ls = s.split('\n'); h = 70 + 62 * (len(ls) - 1) + 40
        d.rounded_rectangle((60, y, W - 60, y + h), 28, fill=(32, 32, 34))
        d.ellipse((90, y + h / 2 - 34, 158, y + h / 2 + 34), fill=fl.RED)
        d.text((124, y + h / 2), str(i), font=fn, fill='white', anchor='mm')
        ty = y + h / 2 - 31 * (len(ls) - 1) + 18
        for k, t in enumerate(ls):
            fl.line(d, t, ty + 62 * k, fs, x0=190)
        y += h + 26
    d.text((W / 2, y + 40), CARD_WARN, font=ImageFont.truetype(fl.F, 44), fill=fl.RED, anchor='mm')
    d.text((W / 2, VH - 300), SRCLINE, font=ImageFont.truetype(fl.FM, 28), fill=(150, 150, 150), anchor='mm')
    im.save(path)


def xexpr(keys, a):
    """구간 안 시간 t(0부터)에 따라 가로 자르기 위치를 키프레임 사이 직선으로 옮기는 ffmpeg 식"""
    px = lambda c: max(0, min(SW - W, c * SW - W / 2))
    if len(keys) == 1 or all(abs(k[1] - keys[0][1]) < 1e-6 for k in keys):
        return f'{px(keys[0][1]):.1f}'
    e = f'{px(keys[-1][1]):.1f}'
    for (t0, c0), (t1, c1) in reversed(list(zip(keys, keys[1:]))):
        a0, a1 = t0 - a, t1 - a; x0, x1 = px(c0), px(c1)
        e = f'if(lt(t\\,{a1:.2f})\\,{x0:.1f}+({x1 - x0:.1f})*(t-{a0:.2f})/{max(a1 - a0, 0.01):.2f}\\,{e})'
    return e


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); overlay(ov)
    layers = []   # (시작, 끝, png)
    for i, (a, b, ko, en) in enumerate(SUBS):
        p = os.path.join(tmp, f's{i}.png'); sub_png(ko, en, a < 229.5, p)
        layers += [(x, y, p) for x, y in place(a, b)]
    for i, (a, b, t) in enumerate(TAGS):
        p = os.path.join(tmp, f't{i}.png'); tag_png(t, p)
        layers += [(x, y, p) for x, y in place(a, b)][:1]
    parts = []
    enc = ['-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2']
    for i, s in enumerate(SEGS):
        p = os.path.join(tmp, f'p{i}.mov'); parts.append(p)
        if s[0] == 'freeze':
            _, a, b = s; va = 199.6; vl = a - va; k = (b - a) / vl
            x = max(0, min(SW - W, .5 * SW - W / 2))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{va}', '-t', f'{vl:.2f}', '-i', SRC, '-ss', f'{a}', '-t', f'{b - a:.2f}', '-i', SRC,
                            '-filter_complex', f'[0:v]setpts={k:.4f}*PTS,scale={SW}:{VH}:flags=lanczos,crop={W}:{VH}:{x:.1f}:0,setsar=1,fps=30[v];[1:a]aresample=48000[a]',
                            '-map', '[v]', '-map', '[a]', '-t', f'{b - a:.2f}', *enc, p], check=True)
            continue
        a, b, keys = s
        af = 'aresample=48000' + (f',afade=t=out:st={b - a - 0.4:.2f}:d=0.4' if b == SEGS[-1][1] else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-i', SRC, '-t', f'{b - a:.2f}',
                        '-vf', f"scale={SW}:{VH}:flags=lanczos,crop={W}:{VH}:'{xexpr(keys, a)}':0,setsar=1,fps=30", '-af', af,
                        *enc, p], check=True)
    png = os.path.join(tmp, 'card.png'); card_png(png)
    p = os.path.join(tmp, 'card.mov'); parts.append(p)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', f'{CARD}', '-i', png,
                    '-f', 'lavfi', '-t', f'{CARD}', '-i', 'anullsrc=r=48000:cl=stereo', '-vf', 'setsar=1,fps=30',
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', '-shortest', p], check=True)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{q}'\n" for q in parts))
    joined = os.path.join(tmp, 'joined.mov')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined], check=True)
    # 자막·꼬리표·제목을 시간대별 한 장으로 합쳐 하나의 영상 층으로 만든다(층 56개를 따로 얹으면 렌더가 너무 느림)
    cuts = sorted({0.0, DUR, *[x for s, e, _ in layers for x in (s, e)]})
    base = Image.open(ov)
    seq = []
    for i, (s, e) in enumerate(zip(cuts, cuts[1:])):
        if e - s < 0.01:
            continue
        im = base.copy()
        for a, b, q in layers:
            if a <= s + 0.001 and b >= e - 0.001:
                im.alpha_composite(Image.open(q))
        q = os.path.join(tmp, f'f{i:03d}.png'); im.save(q); seq.append((q, e - s))
    cl = os.path.join(tmp, 'ovl.txt')
    open(cl, 'w').write(''.join(f"file '{q}'\nduration {d:.3f}\n" for q, d in seq) + f"file '{seq[-1][0]}'\n")
    fc = f'color=c=0x08080a:s={W}x{H}:r=30:d={DUR}[bg];[bg][0:v]overlay=0:{sr.BAND}:shortest=1[a1];[1:v]fps=30,format=rgba[ol];[a1][ol]overlay=0:0:eof_action=repeat,format=yuv420p[ov]'
    k0 = 2
    fc += f';[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={DUR}[m]'
    mix = '[m]'
    for j, (t, f, vol) in enumerate(SFX):
        fc += f';[{k0 + j}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[x{j}]'
        mix += f'[x{j}]'
    fc += f';{mix}amix=inputs={len(SFX) + 1}:normalize=0:duration=first[au]'
    ins = ['-i', joined, '-f', 'concat', '-safe', '0', '-i', cl]
    ins += sum([['-i', os.path.join(ROOT, 'assets/sfx', f)] for _, f, _ in SFX], [])
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', f'{DUR:.2f}',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '21', '-maxrate', '4M', '-bufsize', '8M', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 3.0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build(), DUR)
