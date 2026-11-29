"""더피드 릴스 '캡처 몰입형'(새 양식, scripts/feed_reel/capture_reel.py) — 일본 AV배우 강남 원정 성매매: 17명 명단 찌라시의 정체 + 거론 배우 직접 부인 + 일본 반응.
TTS형(11-29 사용자 요청: "tts 넣고 움직이는 효과는 중요한 장면만"): Gemini Fenrir 1.2배속, 효과(펀치 인·형광펜·효과음)는 1·4·6번 장면만. 흐림·모자이크 없음. 실명 명단은 이름이 나오기 전 문단까지만 실물 캡처.
캡처: src/xlist.png(X @sonsarang3814 2026-07-10 글, 프로필 사진 잘라냄) · src/tw1c.png·tw2c.png(아오조라 히카리 X 11-29, 프로필 사진 잘라냄)
      · src/jp.png(펜앤마이크 11-28 기사 문단) · sbs.mp4(SBS 8뉴스 4eaSysJ4Z6c 0:15~1:50)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts', 'feed_reel'))
from capture_reel import Scene, build
S = lambda n: os.path.join(HERE, 'src', n)
V = os.path.join(HERE, 'sbs.mp4')
CHY = (110, 945, 1420, 1035)   # SBS 하단 자막 띠
scenes = [
    Scene('단독', ['강남서 일본 AV배우', '[원정 성매매] 적발'], ('vid', V, 31.8), 'SBS 8뉴스 · 11월 27일', ['시간당 [최대 1천만 원]'], None, 3.2, fx=True),
    Scene('단독', ['텔레그램에 뜬', "'[네임드 내한 확정]'"], ('vid', V, 5.5), 'SBS 8뉴스 · 11월 27일', ['22명 중 [20명]이 실제 배우'], None, 3.0),
    Scene('찌라시', ['그러자 X에', '[17명 실명 명단] 확산'], ('img', S('xlist.png')), 'X 게시글 (이름 나오는 부분부터는 생략)', ['"원정 성매매 [폭로]"'], (25, 120, 640, 170), 3.2),
    Scene('찌라시', ['근데 이 명단 글', '[7월 10일]에 올라왔다'], ('img', S('xlist.png')), 'X 게시글 작성 시각', ['이번 적발 보도는 [11월 27일]'], (25, 345, 565, 398), 3.4, fx=True),
    Scene('팩트체크', ['법무부가 밝힌', '배우 실명은 [0명]'], ('vid', V, 73.5), 'SBS 8뉴스 · 법무부 이민특수조사대', ['실명·소속사 [비공개]'], None, 2.8),
    Scene('팩트체크', ['거론된 배우', '[직접 등판]'], ('img', S('tw1c.png')), '아오조라 히카리 X · 11월 29일 · 조회 65.4만', ['"[터무니없는 사실무근]"'], (25, 255, 600, 310), 3.6, fx=True),
    Scene('팩트체크', ['한 줄 더', '[남겼다]'], ('img', S('tw2c.png')), '같은 날 추가 글', ['"그럴 여유 없어요!"', '"[애초에 하고 싶지도 않아요]"'], (583, 175, 825, 220), 3.4),
    Scene('현지 반응', ['일본 현지도', '[발칵]'], ('img', S('jp.png')), '펜앤마이크 · 11월 28일', ['"[국가 망신]이다"'], (452, 130, 738, 192), 3.0),
    Scene('THE FEED', ['출처 없는 명단', '[믿으시겠어요?]'], ('vid', V, 24.3), 'SBS 8뉴스 · 11월 27일', ['댓글로 [생각] 남겨주세요'], None, 3.0),
]
SFX = os.path.join(HERE, '..', '..', 'assets', 'sfx')
voice = [os.path.join(HERE, 'tts', f'l{i:02d}.wav') for i in range(1, 10)]
sfx = [(0, os.path.join(SFX, 'boom.mp3'), 0.9), (3, os.path.join(SFX, 'dudung.mp3'), 0.45), (5, os.path.join(SFX, 'swoosh_short.mp3'), 0.4)]
print(build(scenes, os.path.join(HERE, 'reel.mp4'), cover_at=1.2, voice=voice, sfx=sfx))
