"""
기도편지 템플릿 20종.

각 템플릿 = 배치(layout) + 첫 쪽 머리(mast) + 장식(motif) + 색/글꼴(vars)
  배치:  card(카드형) zigzag(지그재그) news2col(신문 2단) magazine(매거진)
         grid(포토 그리드) timeline(타임라인)
  머리:  band(색 띠) hero(큰 사진) center(가운데) split(폴라로이드) news(신문) air(에어메일)
"""

SANS = '"Pretendard", "Malgun Gothic", sans-serif'
MYEONGJO = '"NanumMyeongjo", "Batang", serif'
BATANG = '"GowunBatang", "Batang", serif'
DODUM = '"GowunDodum", "Pretendard", "Malgun Gothic", sans-serif'
HAND = '"NanumPenScript", "Pretendard", sans-serif'
BLACK = '"BlackHanSans", "Pretendard", sans-serif'

TEMPLATES = [
    dict(no=1, name="기아대책 그린", layout="card", mast="band", motif="leaf", vars={
        "--c-main": "#00693e", "--c-sub": "#22ac39", "--c-accent": "#f2c94c", "--c-card": "#f1f7f2",
        "--c-line": "#d5e6da", "--c-pray-bg": "#00693e"}),
    dict(no=2, name="에어메일 편지", layout="zigzag", mast="air", motif="airmail", vars={
        "--c-main": "#2f5fa8", "--c-sub": "#d6453d", "--c-accent": "#f6d36b", "--c-card": "#f4f6fb",
        "--c-line": "#cdd6e8", "--c-pray-bg": "#fdf6e3", "--c-pray-text": "#2b2b2b", "--c-pray-num": "#d6453d",
        "--c-pray-num-text": "#fff", "--f-body": BATANG, "--f-title": BATANG, "--title-w": "700"}),
    dict(no=3, name="청록 뉴스레터", layout="news2col", mast="band", motif="plain", vars={
        "--c-main": "#16808f", "--c-sub": "#16808f", "--c-accent": "#f5c542", "--c-card": "#eef6f7",
        "--c-line": "#cfe3e6", "--c-pray-bg": "#f5d64e", "--c-pray-text": "#2a2a2a", "--c-pray-num": "#16808f",
        "--c-pray-num-text": "#fff", "--c-mast-bg": "#16808f"}),
    dict(no=4, name="밤하늘 네이비", layout="magazine", mast="hero", motif="dark", vars={
        "--c-main": "#f5c542", "--c-sub": "#f5c542", "--c-accent": "#f5c542",
        "--c-pray-bg": "#f5c542", "--c-pray-text": "#13284a", "--c-pray-num": "#13284a", "--c-pray-num-text": "#f5c542"}),
    dict(no=5, name="라벤더 손편지", layout="news2col", mast="center", motif="inset", vars={
        "--c-main": "#5a4bb7", "--c-sub": "#8b7fe0", "--c-accent": "#ffd56b", "--c-deco": "#e6e1fb",
        "--c-card": "#f4f2fd", "--c-line": "#dcd6f7", "--c-pray-bg": "#f1eefe", "--c-pray-text": "#2b2b2b",
        "--c-pray-num": "#8b7fe0", "--c-pray-num-text": "#fff", "--f-body": DODUM, "--f-title": DODUM}),
    dict(no=6, name="크래프트 종이", layout="zigzag", mast="split", motif="paper", vars={
        "--c-bg": "#f7f0e3", "--c-main": "#7a4b23", "--c-sub": "#b07a3f", "--c-accent": "#e8c57a",
        "--c-card": "#efe4cf", "--c-line": "#dccaa8", "--c-text": "#3b2f25", "--c-muted": "#8c7a66",
        "--c-pray-bg": "#7a4b23", "--c-verse-bg": "#efe4cf", "--f-body": MYEONGJO, "--f-title": MYEONGJO, "--title-w": "800"}),
    dict(no=7, name="미니멀 화이트", layout="magazine", mast="center", motif="plain", vars={
        "--c-main": "#1f1f1f", "--c-sub": "#00693e", "--c-accent": "#22ac39", "--c-card": "#f5f5f5",
        "--c-line": "#e2e2e2", "--c-pray-bg": "#f5f5f5", "--c-pray-text": "#1f1f1f", "--c-pray-num": "#1f1f1f",
        "--c-pray-num-text": "#fff"}),
    dict(no=8, name="선셋 오렌지", layout="card", mast="hero", motif="corner", vars={
        "--c-main": "#c8551b", "--c-sub": "#f08a3c", "--c-accent": "#ffd166", "--c-card": "#fff3ea",
        "--c-line": "#f6d9c4", "--c-pray-bg": "#c8551b"}),
    dict(no=9, name="하늘 파랑", layout="grid", mast="band", motif="wave", vars={
        "--c-main": "#1f6fb2", "--c-sub": "#3aa0e8", "--c-accent": "#ffd75e", "--c-deco": "#e4f2fc",
        "--c-card": "#eef6fd", "--c-line": "#cfe3f4", "--c-pray-bg": "#1f6fb2", "--c-mast-bg": "#1f6fb2"}),
    dict(no=10, name="올리브 내추럴", layout="zigzag", mast="center", motif="frame", vars={
        "--c-main": "#55652b", "--c-sub": "#8a9a4b", "--c-accent": "#e3c770", "--c-card": "#f3f4ea",
        "--c-line": "#dde0c8", "--c-pray-bg": "#f3f4ea", "--c-pray-text": "#2e3318", "--c-pray-num": "#55652b",
        "--c-pray-num-text": "#fff", "--f-body": BATANG, "--f-title": BATANG}),
    dict(no=11, name="버건디 클래식", layout="news2col", mast="center", motif="frame", vars={
        "--c-main": "#7d1f2e", "--c-sub": "#b08a3e", "--c-accent": "#d7b56d", "--c-card": "#faf5ef",
        "--c-line": "#e8d9c6", "--c-pray-bg": "#7d1f2e", "--c-pray-num": "#d7b56d",
        "--f-body": MYEONGJO, "--f-title": MYEONGJO, "--title-w": "800"}),
    dict(no=12, name="민트 프레시", layout="card", mast="band", motif="bloom", vars={
        "--c-main": "#0f8a72", "--c-sub": "#2cc5a3", "--c-accent": "#ffe28a", "--c-deco": "#d9f6ee",
        "--c-deco2": "#fff3c4", "--c-card": "#ecfaf6", "--c-line": "#c9eee4", "--c-pray-bg": "#0f8a72",
        "--c-mast-bg": "#0f8a72", "--r-card": "5mm", "--r-img": "3mm", "--f-body": DODUM}),
    dict(no=13, name="포토 갤러리", layout="grid", mast="hero", motif="plain", vars={
        "--c-main": "#262b33", "--c-sub": "#00693e", "--c-accent": "#22ac39", "--c-card": "#f3f4f6",
        "--c-line": "#e1e3e8", "--c-pray-bg": "#262b33", "--c-pray-num": "#22ac39", "--c-pray-num-text": "#fff"}),
    dict(no=14, name="옐로 포인트", layout="card", mast="split", motif="plain", vars={
        "--c-main": "#2d3142", "--c-sub": "#e0a800", "--c-accent": "#ffd23f", "--c-card": "#fff8dc",
        "--c-line": "#f1e3a6", "--c-pray-bg": "#ffd23f", "--c-pray-text": "#2d3142", "--c-pray-num": "#2d3142",
        "--c-pray-num-text": "#ffd23f"}),
    dict(no=15, name="크리스마스 레드", layout="zigzag", mast="center", motif="snow", vars={
        "--c-main": "#b0122c", "--c-sub": "#1f7a3f", "--c-accent": "#f2c94c", "--c-deco": "#b0122c",
        "--c-card": "#fbf1f2", "--c-line": "#f0d4d8", "--c-pray-bg": "#1f7a3f", "--f-title": BATANG}),
    dict(no=16, name="봄 꽃 핑크", layout="card", mast="split", motif="bloom", vars={
        "--c-main": "#c2456b", "--c-sub": "#ef8fab", "--c-accent": "#ffe08a", "--c-deco": "#ffe1ea",
        "--c-deco2": "#fff3c9", "--c-card": "#fff2f6", "--c-line": "#f7d3de", "--c-pray-bg": "#c2456b",
        "--r-card": "5mm", "--r-img": "3mm", "--f-body": DODUM, "--f-title": DODUM}),
    dict(no=17, name="헤드라인 신문", layout="news2col", mast="news", motif="plain", vars={
        "--c-main": "#111111", "--c-sub": "#c8102e", "--c-accent": "#c8102e", "--c-card": "#f2f2f2",
        "--c-line": "#cfcfcf", "--c-pray-bg": "#f2f2f2", "--c-pray-text": "#111", "--c-pray-num": "#c8102e",
        "--c-pray-num-text": "#fff", "--f-body": MYEONGJO, "--f-title": BLACK, "--title-w": "400"}),
    dict(no=18, name="사역 타임라인", layout="timeline", mast="band", motif="leaf", vars={
        "--c-main": "#00693e", "--c-sub": "#22ac39", "--c-accent": "#f2c94c", "--c-card": "#f1f7f2",
        "--c-line": "#cfe2d5", "--c-pray-bg": "#f1f7f2", "--c-pray-text": "#1f3b2b", "--c-pray-num": "#00693e",
        "--c-pray-num-text": "#fff"}),
    dict(no=19, name="수채화 블루", layout="magazine", mast="split", motif="wave", vars={
        "--c-main": "#2c4f8c", "--c-sub": "#5c8fd6", "--c-accent": "#f7d488", "--c-deco": "#e6effb",
        "--c-card": "#f1f5fc", "--c-line": "#d6e2f5", "--c-pray-bg": "#2c4f8c", "--f-title": BATANG}),
    dict(no=20, name="감사 카드", layout="timeline", mast="air", motif="frame", vars={
        "--c-main": "#8a6d2f", "--c-sub": "#b8964a", "--c-accent": "#e9d39a", "--c-card": "#fbf7ec",
        "--c-line": "#eadfbf", "--c-pray-bg": "#fbf7ec", "--c-pray-text": "#3a2f18", "--c-pray-num": "#8a6d2f",
        "--c-pray-num-text": "#fff", "--f-body": BATANG, "--f-title": MYEONGJO, "--title-w": "800"}),
]

BY_NO = {t["no"]: t for t in TEMPLATES}

# 머리 장식에 흰 로고를 쓰는 경우
WHITE_LOGO_MASTS = {"band", "hero"}
DARK_MOTIFS = {"dark"}
