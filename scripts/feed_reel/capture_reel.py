"""더피드 '캡처 몰입형' 릴스 (2026-11-29 사용자 승인 새 양식, TTS 없음·무음 → 음악은 앱에서)

화면(1080x1920, 바탕 #0E0E0E):
  맨 위 빨간 진행 막대(10px) / 빨간 꼬리표(kicker) + 큰 헤드라인 2줄(왼쪽 정렬, Pretendard Black 84, [빨강])
  / 작은 회색 출처 줄(label) / 실제 캡처·영상 크게(폭 980, 둥근 모서리, 흐림·모자이크 없음)
  / 핵심 문장 빨간 형광펜 박스(장면 시작 0.3초 뒤) / 아래 큰 한 줄(bottom, 76px 가운데) / 하단 THE/FEED
  장면 전환은 컷 + 펀치 인만.

사용:
  from capture_reel import Scene, build
  build([Scene(kicker='단독', head=['강남서', '[원정 성매매]'], src=('vid', 'sbs.mp4', 31.8), label='SBS 8뉴스', bottom=['…'], dur=3.0), ...],
        out='media/<id>/reel.mp4', cover_at=1.0)
  src: ('img', 경로) 또는 ('vid', 경로, 시작초). mark=(x1,y1,x2,y2) 는 원본 캡처 픽셀 좌표(vid는 1920x1080 기준).
"""
import os, subprocess, tempfile
from dataclasses import dataclass, field
import feedlib as fl
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
BG = (14, 14, 14); RED = (255, 59, 48)
CW = 980; CX = 50
FT = lambda s: ImageFont.truetype(fl.F, s)
FB = lambda s: ImageFont.truetype(fl.FM, s)
ENC = ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30']


@dataclass
class Scene:
    kicker: str
    head: list
    src: tuple
    label: str = ''
    bottom: list = field(default_factory=list)
    mark: tuple = None
    dur: float = 3.0
    fx: bool = False      # 움직이는 효과(펀치 인 + 형광펜 0.3초 뒤)는 핵심 장면만 (11-29 사용자)


def _rich(d, x, y, text, f, fg=(255, 255, 255)):
    parts, buf, red = [], '', False
    for ch in text:
        if ch in '[]':
            if buf: parts.append((buf, red)); buf = ''
            red = ch == '['
        else:
            buf += ch
    if buf: parts.append((buf, red))
    for t, r in parts:
        d.text((x, y), t, font=f, fill=RED if r else fg); x += d.textlength(t, font=f)


def _plain(t):
    return t.replace('[', '').replace(']', '')


def _layout(sc, src_w, src_h):
    top = 150; headh = 86 + 100 * len(sc.head) + 84 - 100   # 꼬리표 + 헤드라인
    y0r = top + headh + 84
    s = CW / src_w; ch = src_h * s
    bot = 110 + 96 * len(sc.bottom) if sc.bottom else 0
    maxh = 1640 - y0r - bot
    if ch > maxh: s = maxh / src_h; ch = maxh
    cw = src_w * s
    block = (y0r - top) + ch + bot
    oy = max(0, int((1660 - top - block) / 2))
    return s, int(round(cw / 2) * 2), int(round(ch / 2) * 2), int((W - cw) / 2), y0r + oy, oy


def _base(sc, i, cw, ch, cx, y0, tmp, oy=0):
    by = y0 + ch + 110  # 아래 큰 줄: 캡처 바로 밑
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    f = FB(30); tw = d.textlength(sc.kicker, font=f)
    d.rounded_rectangle((70, 150 + oy, 70 + tw + 36, 202 + oy), 26, fill=RED); d.text((88, 160 + oy), sc.kicker, font=f, fill='white')
    for k, line in enumerate(sc.head):
        _rich(d, 66, 236 + oy + k * 100, line, FT(84))
    if sc.label:
        d.text((cx, y0 - 46), sc.label, font=FB(28), fill=(150, 150, 156))
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((cx, y0 + 12, cx + cw, y0 + ch + 20), 30, fill=90)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    fb = FT(76)
    for k, line in enumerate(sc.bottom):
        x = (W - d.textlength(_plain(line), font=fb)) / 2
        _rich(d, x, by + k * 96, line, fb)
    fl.stacked_logo(d, W / 2, 1715, feed=50, center=True)
    p = f'{tmp}/b{i}.png'; im.save(p); return p


def _frame(i, cw, ch, cx, y0, mark_px, tmp):
    """테두리 + (있으면) 형광펜 박스를 투명 PNG로."""
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(a)
    d.rounded_rectangle((cx, y0, cx + cw - 1, y0 + ch - 1), 28, outline=(60, 60, 66, 255), width=2)
    p1 = f'{tmp}/f{i}.png'; a.save(p1); p2 = None
    if mark_px:
        m = Image.new('RGBA', (W, H), (0, 0, 0, 0)); md = ImageDraw.Draw(m)
        x1, y1, x2, y2 = mark_px
        md.rectangle((x1, y1, x2, y2), fill=(255, 59, 48, 70))
        md.rectangle((x1 - 6, y1 - 6, x2 + 6, y2 + 6), outline=RED + (255,), width=6)
        p2 = f'{tmp}/m{i}.png'; m.save(p2)
    return p1, p2


def _mask(cw, ch, tmp, i):
    m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 28, fill=255)
    p = f'{tmp}/k{i}.png'; m.save(p); return p


def _trim(f, o):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                    '-ar', '48000', '-ac', '2', o], check=True)
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o],
                                capture_output=True, text=True).stdout)


def build(scenes, out, cover_at=1.0, voice=None, sfx=None, gap=0.12, intro=0.2):
    """voice: 장면별 내레이션 wav 목록(TTS형, 사용자가 요청할 때만). 주면 장면 길이 = 문장 길이.
    sfx: [(장면 번호, 파일, 볼륨)] — 핵심 장면만."""
    tmp = tempfile.mkdtemp(); clips = []
    vt = []
    if voice:
        for i, (sc, f) in enumerate(zip(scenes, voice)):
            o = f'{tmp}/v{i:02d}.wav'; d = _trim(f, o); vt.append(o)
            sc.dur = d + gap + (intro if i == 0 else 0)
        scenes[-1].dur += 0.4
    total = sum(s.dur for s in scenes)
    for i, sc in enumerate(scenes):
        if sc.src[0] == 'img':
            sw, sh_ = Image.open(sc.src[1]).size
        else:
            sw, sh_ = 1920, 1080
        s, cw, ch, cx, y0, oy = _layout(sc, sw, sh_)
        base = _base(sc, i, cw, ch, cx, y0, tmp, oy)
        mark_px = None
        if sc.mark and sc.fx:
            x1, y1, x2, y2 = sc.mark
            mark_px = (cx + x1 * s, y0 + y1 * s, cx + x2 * s, y0 + y2 * s)
        frm, mk = _frame(i, cw, ch, cx, y0, mark_px, tmp)
        mask = _mask(cw, ch, tmp, i)
        if sc.src[0] == 'img':
            cin = ['-loop', '1', '-framerate', '30', '-t', f'{sc.dur:.3f}', '-i', sc.src[1]]
        else:
            cin = ['-ss', str(sc.src[2]), '-t', f'{sc.dur:.3f}', '-i', sc.src[1]]
        ins = ['-loop', '1', '-framerate', '30', '-t', f'{sc.dur:.3f}', '-i', base, *cin,
               '-loop', '1', '-framerate', '30', '-t', f'{sc.dur:.3f}', '-i', mask,
               '-loop', '1', '-framerate', '30', '-t', f'{sc.dur:.3f}', '-i', frm]
        fc = (f'[1:v]scale={cw}:{ch}:flags=lanczos,fps=30,setsar=1,format=rgba[c];[2:v]format=gray[mk];[c][mk]alphamerge[cr];'
              f'[0:v][cr]overlay={cx}:{y0}:shortest=1[a];[a][3:v]overlay=0:0[b]')
        last = 'b'
        if mk:
            ins += ['-loop', '1', '-framerate', '30', '-t', f'{sc.dur:.3f}', '-i', mk]
            fc += f";[b][4:v]overlay=0:0:enable='gte(t,0.3)'[c2]"; last = 'c2'
        if sc.fx:
            fc += f";[{last}]scale=w='2*trunc(540*max(1,1+0.06*exp(-t*14)))':h=-2:eval=frame,crop={W}:{H},setsar=1,format=yuv420p[v]"
        else:
            fc += f";[{last}]format=yuv420p[v]"
        o = f'{tmp}/s{i:02d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-t', f'{sc.dur:.3f}', *ENC, '-an', o], check=True)
        clips.append(o)
    lst = f'{tmp}/l.txt'; open(lst, 'w').write(''.join(f"file '{c}'\n" for c in clips))
    body = f'{tmp}/body.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', body], check=True)
    # 진행 막대 + 무음
    fc = (f"color=c=0x282828:s={W}x10:r=30[g];color=c=0xFF3B30:s={W}x10:r=30[r];"
          f"[0:v][g]overlay=0:0:shortest=1[a];[a][r]overlay=x='-{W}+{W}*t/{total:.3f}':y=0:shortest=1,format=yuv420p[v]")
    ains = ['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']; amap = '1:a'
    if voice or sfx:
        starts = []; t = 0.0
        for sc in scenes: starts.append(t); t += sc.dur
        parts = []; k = 1
        for i, f in enumerate(vt):
            ms = int((starts[i] + (intro if i == 0 else 0)) * 1000)
            ains += ['-i', f]; fc += f';[{k}:a]adelay={ms}|{ms}[a{k}]'; parts.append(f'[a{k}]'); k += 1
        for (i, f, vol) in (sfx or []):
            ms = int(max(0, starts[i] - 0.05) * 1000)
            ains += ['-i', f]; fc += f';[{k}:a]aresample=48000,adelay={ms}|{ms},volume={vol}[a{k}]'; parts.append(f'[a{k}]'); k += 1
        fc += ';' + ''.join(parts) + f'amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f}[aout]'; amap = '[aout]'
        ains = ains[6:]  # 무음 입력 빼기
        fc = fc.replace(f'[{1}:a]', '[1:a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', body, *ains,
                    '-filter_complex', fc, '-map', '[v]', '-map', amap, '-t', f'{total:.3f}', '-c:v', 'libx264', '-crf', '20',
                    '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{cover_at}', '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(os.path.dirname(out), 'reel_cover.jpg')], check=True)
    return out, total
