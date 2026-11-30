"""더피드 숏츠형 릴스 — 산타 카리나에 둘로 갈린 여초 반응 (TTS 없음, 원본 소리 그대로)
영상: 11.28 첫날 에스파 6주년 팬미팅 'Kiss N Tell' 카리나 세로 직캠(유튜브 fEzAmZJay9w 0:45~1:09, 맥북 도우미로 받음) → video/k1.mp4
반응: 한컷매거진(@hancut.mag) 인스타 게시물 https://www.instagram.com/p/DgUoHnyAUzg/ 2~5번 이미지의 여성시대 글 원문을
      흰 댓글 카드로 하나씩 띄운다. 출처는 캡션에만(2026-11-30 사용자).
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 아래 영상 꽉 채움 + THE/FEED). 흐림·모자이크 없음.
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts/feed_reel'))
import feedlib as fl
import shorts_reel as sr
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'k1.mp4')
START = float(os.environ.get('START', 2.5))   # 직캠에서 쓸 구간 시작초
Y = float(os.environ.get('Y', 0.0))        # 세로 맞춤 위치(0=위)
TITLE = ["산타 카리나 두고 갈린", "[여초 반응] ㄷㄷ"]

# 한컷매거진 게시물 2~5번 이미지의 여성시대 글 제목·첫 줄을 맞춤법까지 원문 그대로(2026-11-30 사용자: "날것 그대로의 워딩").
# 노골적인 신체 묘사가 든 글(엉밑살·가슴모양·몸매 등)은 뺀다.
# (시작, 끝, 제목, 본문 첫 줄 또는 '')
CARDS = [
    (0.2, 3.0, "카리나 왜 난리야?? 가슴때문에??", "큰거 원래 알았잖아 뭐 새삼스럽게... 와그런겨"),
    (3.0, 5.6, "백래시 오지게 온건 맞는듯 의상비판도 못하게하네", ""),
    (5.6, 8.2, "닝닝옷이 더 심한데 뭔 카리나한테만 존나 각박하냐..", ""),
    (8.2, 10.8, "카리나팬들은 슬랜더 여돌들 머리채 왜이렇게잡지", ""),
    (10.8, 13.2, "카리나팬들은 남초 성희롱글이나 욕하던가", ""),
    (13.2, 16.2, "카리나팬들 정병안오나", "나는 내가 좋아하는 여돌 자꾸 성희롱 당하면 ㄹㅇ정병올거같음....."),
    (16.2, 18.6, "여시 좀 쉬어야겠다", ""),
]
END_T = 18.6
END_SUB = "여러분 생각은\n[어느 쪽]?"
DUR = 21.5
CARD_Y = 1330   # 카드 가운데 높이


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    return out + [cur]


def card_png(title, body, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fh = ImageFont.truetype(fl.FM, 28); fb = ImageFont.truetype(fl.FM, 52); fs = ImageFont.truetype(fl.FM, 34)
    maxw = 860
    tl = wrap(d, title, fb, maxw); bl = wrap(d, body, fs, maxw)[:2] if body else []
    lh, sh_ = 68, 46
    tw = max([d.textlength(t, font=fb) for t in tl] + [d.textlength(t, font=fs) for t in bl])
    cw = max(560, int(tw) + 80); ch = 84 + lh * len(tl) + (sh_ * len(bl) + 10 if bl else 0) + 24
    x0 = (W - cw) // 2; y0 = CARD_Y - ch // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 10, x0 + cw + 6, y0 + ch + 10), 30, fill=(0, 0, 0, 110))
    lay.alpha_composite(sh); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 30, fill=(255, 255, 255, 250))
    d.text((x0 + 40, y0 + 50), '여초 커뮤니티', font=fh, fill=(140, 140, 148), anchor='ls')
    y = y0 + 84
    for t in tl:
        d.text((x0 + 40, y + lh - 18), t, font=fb, fill=(20, 20, 24), anchor='ls'); y += lh
    y += 10
    for t in bl:
        d.text((x0 + 40, y + sh_ - 12), t, font=fs, fill=(110, 110, 118), anchor='ls'); y += sh_
    lay.save(path)


def sub_png(text, path, y=1330):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 76); fl.W = W
    ls = text.split('\n'); ys = [y - 46, y + 46]
    for t, yy in zip(ls, ys):
        fl.line(d, t, yy, f, stroke=9)
    yc = sum(ys) / len(ys) - 26
    lay = lay.transform((W, H), Image.AFFINE, (1, sr.SHEAR, -sr.SHEAR * yc, 0, 1, 0), Image.BICUBIC)
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov)
    for i, (_, _, tag, t) in enumerate(CARDS):
        card_png(tag, t, os.path.join(tmp, f'c{i}.png'))
    sub_png(END_SUB, os.path.join(tmp, 'end.png'))
    n = len(CARDS)
    ins = ['-i', ov] + sum([['-loop', '1', '-t', str(DUR), '-i', os.path.join(tmp, f'c{i}.png')] for i in range(n)], [])
    ins += ['-loop', '1', '-t', str(DUR), '-i', os.path.join(tmp, 'end.png')]
    sfx = os.path.join(ROOT, 'assets/sfx/mouse_click.mp3')
    ins += sum([['-i', sfx] for _ in range(n)], [])
    vh = H - sr.BAND
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30:d={DUR}[bg];'
          f'[0:v]scale={W}:{vh}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{vh}:(iw-{W})/2:(ih-{vh})*{Y},setsar=1[v];'
          f'[bg][v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s, e, _, _) in enumerate(CARDS):
        # 펀치 인: 처음 0.12초 동안 108%→100%
        fc += (f";[{i + 2}:v]format=rgba,scale=w='{W}*(1+0.08*max(0,1-(t-{s})/0.12))':h='{H}*(1+0.08*max(0,1-(t-{s})/0.12))':eval=frame,"
               f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2[cc{i}]")
        fc += f";[{last}][cc{i}]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[o{i}]"
        last = f'o{i}'
    fc += f";[{last}][{n + 2}:v]overlay=0:0:enable='gte(t,{END_T:.2f})'[vo];[vo]format=yuv420p[ov]"
    a = f'[0:a]atrim=0:{DUR},asetpts=N/SR/TB,loudnorm=I=-14:TP=-1.5:LRA=11[m]'
    mix = '[m]'
    for i, (s, _, _, _) in enumerate(CARDS):
        k = n + 3 + i
        a += f';[{k}:a]volume=0.35,adelay={int(s * 1000)}|{int(s * 1000)}[x{i}]'
        mix += f'[x{i}]'
    a += f';{mix}amix=inputs={n + 1}:normalize=0:duration=first[au]'
    fc += ';' + a
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(START), '-t', str(DUR), '-i', SRC, *ins,
                    '-filter_complex', fc, '-map', '[ov]', '-map', '[au]', '-t', str(DUR),
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 1.5))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
