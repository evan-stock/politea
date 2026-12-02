"""더피드 숏츠형 릴스 — 트위치 스트리머 Novaruu, 생방송 중 서랍(문) 잘못 열고 당황 (TTS 없음, 원본 소리 그대로)
원본: X @hrikkr_yamisame 2128019077440622954 (조회 206만), 트위치 Novaruu 방송 클립. v1.mp4 1280x720 22.3초.
화면: 원본 자막 없음 → 인물 쪽으로 꽉 채워 자름(검정 띠·흐림 없음). 대사 번역 자막 + 상황 자막(괄호).
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../scripts/feed_reel'))
import feedlib as fl
import shorts_reel as sr
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
V = os.path.join(HERE, 'video')
TITLE = ["생방송 중 서랍 잘못 연", "[트위치 스트리머 ㅋㅋㅋ]"]
XR = 0.56                    # 가로 자르기 위치(0=왼쪽, 1=오른쪽)
SRC_LABEL = "영상: 트위치 Novaruu (X @hrikkr_yamisame)"

SEG = [
    ('v1', 4.00, 7.00, "고양이들은 병원 가는 게\n너무 스트레스라서…"),
    ('v1', 7.00, 9.00, "(뭐 꺼내려고\n[서랍을 열었는데])"),
    ('v1', 9.00, 11.70, "오 마이 갓…"),
    ('v1', 11.70, 13.60, "([얼음])"),
    ('v1', 13.60, 16.80, "아냐 아냐\n[문 잘못 열었어]"),
    ('v1', 16.80, 22.25, "(전 세계에 [생중계] 완료) ㅋㅋ"),
]


def sub_png(text, path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.F, 80); fl.W = W
    ls = text.split('\n')
    ys = [1471] if len(ls) == 1 else [1421, 1521]
    for t, y in zip(ls, ys):
        fl.line(d, t, y, f, stroke=9)
    yc = sum(ys) / len(ys) - 28
    lay = lay.transform((W, H), Image.AFFINE, (1, sr.SHEAR, -sr.SHEAR * yc, 0, 1, 0), Image.BICUBIC)
    lay.save(path)


def src_png(path):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(fl.FM, 26)
    tw = d.textlength(SRC_LABEL, font=f)
    d.text((W - 28 - tw, sr.BAND + 22), SRC_LABEL, font=f, fill=(255, 255, 255, 200), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    lay.save(path)


def build():
    tmp = tempfile.mkdtemp()
    vh = H - sr.BAND
    parts = []
    for i, (k, s, e, _) in enumerate(SEG):
        p = os.path.join(tmp, f'p{i:02d}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s}', '-t', f'{e - s:.2f}', '-i', os.path.join(V, f'{k}.mp4'),
                        '-vf', f'scale=-2:{vh}:flags=lanczos,crop={W}:{vh}:(iw-{W})*{XR}:0,fps=30,setsar=1',
                        '-af', 'aresample=48000', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast',
                        '-c:a', 'aac', '-b:a', '192k', p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    cat = os.path.join(tmp, 'cat.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat], check=True)
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov); src_png(os.path.join(tmp, 'src.png'))
    t, times = 0.0, []
    for i, (_, s, e, txt) in enumerate(SEG):
        sub_png(txt, os.path.join(tmp, f's{i:02d}.png')); times.append((t, t + e - s)); t += e - s
    ins = ['-i', ov, '-i', os.path.join(tmp, 'src.png')] + sum([['-i', os.path.join(tmp, f's{i:02d}.png')] for i in range(len(SEG))], [])
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30[bg];[bg][0:v]overlay=0:{sr.BAND}:shortest=1[a1];'
          f'[a1][1:v]overlay=0:0[a2];[a2][2:v]overlay=0:0[b0]')
    last = 'b0'
    for i, (s, e) in enumerate(times):
        fc += f";[{last}][{i + 3}:v]overlay=0:0:enable='gte(t,{s:.2f})*lt(t,{e:.2f})'[c{i}]"
        last = f'c{i}'
    fc += f';[{last}]format=yuv420p[o];[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[au]'
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cat, *ins, '-filter_complex', fc, '-map', '[o]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{times[3][0] + 0.6:.2f}', '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out, t


if __name__ == '__main__':
    print(build())
