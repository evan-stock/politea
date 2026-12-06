"""더피드 숏츠형 릴스 — 산타걸 카리나 다음 타자 권은비 (TTS 없음, 원본 소리 그대로)
원본: 사용자 인스타 공유 링크 https://www.instagram.com/share/__rcvqzYY → 릴스 DgmD2OwTbPA
      (화면 워터마크 @FLU.VO Mag, 720x960 12.5초). 재업로드본이라 가슴 쪽 흐림이 원래 영상에 박혀 있다(우리가 넣은 것 아님).
      원출처 직캠은 12.06 유튜브 최근 권은비 직캠과 대조했지만 못 찾음.
화면: shorts_reel 기본형(위 검정 띠 제목 2줄 + 영상 + THE/FEED). 영상은 자르지 않고 너비 1080에 맞춤(1080x1440).
      원본에 제목·자막이 박혀 있어 우리 자막은 넣지 않는다. 우리 쪽 흐림·모자이크 없음.
"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts/feed_reel'))
import shorts_reel as sr

W, H = 1080, 1920
SRC = os.path.join(HERE, 'video', 'v1.mp4')
TITLE = ["산타걸 카리나 다음 타자", "[권은비 등판] ㄷㄷ"]
VH = 1440


def build():
    tmp = tempfile.mkdtemp()
    ov = os.path.join(tmp, 'ov.png'); sr.overlay(TITLE, ov)
    fc = (f'color=c=0x08080a:s={W}x{H}:r=30[bg];[0:v]scale={W}:{VH}:flags=lanczos,setsar=1,fps=30[v];'
          f'[bg][v]overlay=0:{sr.BAND}:shortest=1[a1];[a1][1:v]overlay=0:0,format=yuv420p[o];'
          f'[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[au]')
    out = os.path.join(HERE, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-i', ov, '-filter_complex', fc, '-map', '[o]', '-map', '[au]',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
                    '-movflags', '+faststart', out], check=True)
    ct = float(os.environ.get('COVER', 9.5))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ct), '-i', out, '-frames:v', '1', '-q:v', '2',
                    os.path.join(HERE, 'reel_cover.jpg')], check=True)
    return out


if __name__ == '__main__':
    print(build())
