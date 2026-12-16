"""
기도편지 템플릿 20종.

각 템플릿 = 배치(layout) + 첫 쪽 머리(mast) + 장식(motif) + 기도제목 모양(pray)
          + 말씀 모양(verse) + 기본정보 위치(info) + 색/글꼴(vars)

  layout : side(사진 옆 글) news2col(신문 2단) magazine(넓은 사진) grid(포토) timeline(타임라인)
  mast   : classic band hero center split news air
  motif  : plain topbar tint paper frame airmail
  pray   : rule(굵은 선) panel(연한 면) dark(진한 면)
  verse  : side(왼쪽 선) center(가운데)
  info   : first(첫 쪽 제목 아래) last(마지막 쪽 끝)
  zig    : 사진 좌우 번갈아      cards : 소식을 연한 면 위에
"""

SANS = '"Pretendard", "Malgun Gothic", sans-serif'
MYEONGJO = '"NanumMyeongjo", "Batang", serif'
BATANG = '"GowunBatang", "Batang", serif'
DODUM = '"GowunDodum", "Pretendard", "Malgun Gothic", sans-serif'


def T(no, name, layout, mast, motif="plain", pray="rule", verse="side", info="last", zig=False, cards=False, **v):
    return dict(no=no, name=name, layout=layout, mast=mast, motif=motif, pray=pray, verse=verse,
                info=info, zig=zig, cards=cards,
                vars={"--" + k.replace("_", "-"): val for k, val in v.items()})


GREEN = dict(c_accent="#00693e", c_accent2="#22ac39")

TEMPLATES = [
    T(1, "기아대책 클래식", "side", "classic", "topbar", "panel", "side", "first", zig=True,
      **GREEN, c_tint="#f1f5f2", c_pray="#f1f5f2"),
    T(2, "에어메일 편지", "side", "air", "airmail", "rule", "center", "last", zig=True,
      c_accent="#2e5597", c_accent2="#c94a43", c_ink="#1d2940", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800",
      c_line="#dde2ea"),
    T(3, "그린 밴드", "side", "band", "plain", "panel", "side", "last",
      **GREEN, c_band="#00693e", c_tint="#f1f5f2", c_pray="#eef4f0"),
    T(4, "미니멀 모노", "magazine", "center", "plain", "rule", "center", "last",
      c_accent="#1e1e1e", c_accent2="#22ac39", c_ink="#151515", c_text="#3b3b3b", c_line="#e4e4e4"),
    T(5, "뉴스레터 2단", "news2col", "classic", "plain", "panel", "side", "first",
      c_accent="#16707d", c_accent2="#4fb3bf", c_ink="#1b2b30", c_line="#dbe5e7", c_pray="#eef5f6"),
    T(6, "크래프트 종이", "side", "split", "paper", "rule", "side", "last", zig=True,
      c_bg="#f8f3ea", c_accent="#8a5a2b", c_accent2="#c9a46a", c_ink="#3a2a1c", c_text="#4a3d31",
      c_muted="#9b8a76", c_line="#e2d6c2", c_tint="#f1e8d9", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(7, "포토 에세이", "magazine", "hero", "plain", "dark", "center", "last",
      c_accent="#00693e", c_accent2="#7fd18f", c_ink="#1c2420", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(8, "네이비 리포트", "side", "band", "plain", "dark", "side", "first",
      c_accent="#22406e", c_accent2="#e0b35a", c_ink="#16233a", c_band="#16233a", c_line="#dde2ea", c_tint="#f2f4f8"),
    T(9, "스카이 그리드", "grid", "classic", "topbar", "panel", "side", "last", zig=True,
      c_accent="#2a6fb0", c_accent2="#7fb6e6", c_ink="#16283a", c_line="#dbe4ee", c_pray="#eef4fa"),
    T(10, "올리브 저널", "side", "center", "frame", "rule", "center", "last",
      c_accent="#5b6b2e", c_accent2="#a9b46a", c_ink="#2b3118", c_line="#e1e3d2",
      f_head=BATANG, f_title=BATANG, f_body=BATANG, title_w="700"),
    T(11, "버건디 클래식", "news2col", "center", "frame", "rule", "center", "last",
      c_accent="#7d1f2e", c_accent2="#c9a25a", c_ink="#2e1418", c_line="#eadcd0",
      f_head=MYEONGJO, f_title=MYEONGJO, f_body=MYEONGJO, title_w="800"),
    T(12, "세이지 카드", "side", "split", "tint", "panel", "side", "first", cards=True,
      c_accent="#3f7f6a", c_accent2="#86c2ac", c_ink="#1f332c", c_tint="#eef4f1", c_pray="#e3eee9", c_line="#d6e4de"),
    T(13, "포토 갤러리", "grid", "hero", "plain", "dark", "side", "last",
      c_accent="#262b33", c_accent2="#22ac39", c_ink="#1d2128", c_line="#e1e3e8"),
    T(14, "차콜 & 머스터드", "side", "split", "plain", "dark", "side", "last", zig=True,
      c_accent="#b8860b", c_accent2="#f0c04a", c_ink="#26282e", c_line="#e5e2d8"),
    T(15, "성탄 카드", "side", "center", "frame", "panel", "center", "last", zig=True,
      c_accent="#9e1b2f", c_accent2="#1f6b3f", c_ink="#2a1518", c_line="#ecdcdc", c_pray="#f7efef",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(16, "로즈 에세이", "magazine", "split", "tint", "panel", "center", "first",
      c_accent="#a8456a", c_accent2="#e39ab3", c_ink="#2f1a22", c_tint="#faf1f4", c_pray="#f8eaef", c_line="#efdbe2",
      f_head=BATANG, f_title=BATANG, title_w="700"),
    T(17, "헤드라인 신문", "news2col", "news", "plain", "rule", "side", "last",
      c_accent="#b3122b", c_accent2="#b3122b", c_ink="#111111", c_line="#d4d4d4",
      f_body=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(18, "사역 타임라인", "timeline", "band", "plain", "panel", "side", "first",
      **GREEN, c_band="#0d4f33", c_pray="#f1f5f2", c_line="#d9e4dd"),
    T(19, "블루 매거진", "magazine", "classic", "plain", "panel", "side", "first",
      c_accent="#2c4f8c", c_accent2="#7ea4dc", c_ink="#172640", c_line="#dce3ee", c_pray="#eff3f9",
      f_head=MYEONGJO, title_w="700"),
    T(20, "감사 편지", "timeline", "air", "paper", "rule", "center", "last",
      c_bg="#fcfaf4", c_accent="#8a6d2f", c_accent2="#c8a965", c_ink="#2f2614", c_line="#e9dfc6",
      f_head=MYEONGJO, f_title=MYEONGJO, f_body=BATANG, title_w="800"),
]

BY_NO = {t["no"]: t for t in TEMPLATES}

# 첫 쪽 머리 위에 흰 로고를 쓰는 경우
WHITE_LOGO_MASTS = {"band"}
