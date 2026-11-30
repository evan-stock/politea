"""더피드 숏츠형 릴스 — 산타 카리나에 둘로 갈린 여초 반응 (TTS 없음, 원본 소리 그대로)
영상: 11.29 에스파 6주년 팬미팅 'Kiss N Tell' 카리나 세로 직캠(유튜브, 맥북 도우미로 받음) → video/k1.mp4
반응: 한컷매거진(@hancut.mag) 인스타 게시물 https://www.instagram.com/p/DgUoHnyAUzg/ 본문에 인용된 여성시대 글 중
      선정적·비방성 문장(신체 언급·성희롱 언급)은 빼고 골라 흰 댓글 카드로 하나씩 띄운다. 출처는 캡션에만(2026-11-30 사용자).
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
START = float(os.environ.get('START', 0))   # 직캠에서 쓸 구간 시작초
Y = float(os.environ.get('Y', 0.0))        # 세로 맞춤 위치(0=위)
TITLE = ["산타 카리나 두고 갈린", "[여초 반응] ㄷㄷ"]

TAGS = {'비판': (255, 59, 48), '옹호': (10, 132, 255), '반응': (120, 120, 128)}
# (시작, 끝, 꼬리표, 문장)
CARDS = [
    (0.3, 3.6, '반응', "산타 의상 하나로\n커뮤가 내전 중"),
    (3.6, 7.2, '비판', "요즘 여돌들은 왜 이렇게\n노출을 못 해서 안달이냐"),
    (7.2, 10.6, '비판', "백래시가 와서\n의상 비판도 못 하게 한다"),
    (10.6, 14.4, '옹호', "닝닝 옷이 더 심했는데\n왜 카리나한테만 각박하냐"),
    (14.4, 18.4, '반응', "평소 같으면 대동단결해서 깠을 텐데\n이번엔 쉴드가 더 많다"),
]
END_T = 18.4
END_SUB = "여러분 생각은\n[비판 vs 옹호]?"
DUR = 22.0
CARD_Y = 1330   # 카드 가운데 높이


def card_png(tag, text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(fl.F, 34); fb = ImageFont.truetype(fl.FM, 50); fs = ImageFont.truetype(fl.FM, 28)
    ls = text.split('\n'); lh = 66
    tw = max(d.textlength(t, font=fb) for t in ls)
    cw = max(620, int(tw) + 96); ch = 96 + lh * len(ls) + 26
    x0 = (W - cw) // 2; y0 = CARD_Y - ch // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 10, x0 + cw + 6, y0 + ch + 10), 34, fill=(0, 0, 0, 110))
    lay.alpha_composite(sh); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 34, fill=(255, 255, 255, 250))
    c = TAGS[tag]; pw = d.textlength(tag, font=ft) + 36
    d.rounded_rectangle((x0 + 36, y0 + 30, x0 + 36 + pw, y0 + 78), 24, fill=c)
    d.text((x0 + 36 + pw / 2, y0 + 54), tag, font=ft, fill='white', anchor='mm')
    d.text((x0 + 36 + pw + 18, y0 + 54), '여초 커뮤니티', font=fs, fill=(130, 130, 138), anchor='lm')
    for i, t in enumerate(ls):
        d.text((x0 + 36, y0 + 96 + lh * i + lh - 16), t, font=fb, fill=(20, 20, 24), anchor='ls')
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
