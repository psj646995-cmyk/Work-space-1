"""
기도편지 템플릿 20종.
  1~5  : 흰 바탕의 깔끔한 기본형
  6~20 : 파스텔 편지지 (절기 / 계절 / 아프리카 / 편지)

각 템플릿 = 배치(layout) + 첫 쪽 머리(mast) + 장식(motif) + 기도제목 모양(pray)
          + 말씀 모양(verse) + 기본정보 위치(info) + 색/글꼴(vars)

  layout : side(사진 옆 글) news2col(신문 2단) magazine(넓은 사진) grid(포토) timeline(타임라인)
  mast   : classic band hero center split news air
  motif  : plain topbar tint paper frame airmail
  pray   : rule(굵은 선) panel(연한 면) dark(진한 면)
  verse  : side(왼쪽 선) center(가운데)
  info   : first(첫 쪽 제목 아래) last(마지막 쪽 끝)
  zig    : 사진 좌우 번갈아      cards : 소식을 카드 위에
  tape   : 사진에 마스킹테이프   polaroid : 폴라로이드 사진   stickers : 스티커 (stickers.py)
  꾸밈 장식 motif : lined(줄 노트) graph(모눈) dots(도트) stitch(바느질 테두리) snow(눈)
                   waves(물결) savanna(사바나 언덕) baobab(초원) kente(켄테 천 띠) mudcloth(머드클로스 무늬)
  tag    : 제목 위 손글씨 인사 (예: Merry Christmas)
"""

SANS = '"Pretendard", "Malgun Gothic", sans-serif'
MYEONGJO = '"NanumMyeongjo", "Batang", serif'
BATANG = '"GowunBatang", "Batang", serif'
DODUM = '"GowunDodum", "Pretendard", "Malgun Gothic", sans-serif'
HAND = '"NanumPenScript", "Pretendard", sans-serif'


def T(no, name, layout, mast, motif="plain", pray="rule", verse="side", info="last", zig=False, cards=False,
      tape=False, polaroid=False, stickers=(), tag="", **v):
    return dict(no=no, name=name, layout=layout, mast=mast, motif=motif, pray=pray, verse=verse,
                info=info, zig=zig, cards=cards, tape=tape, polaroid=polaroid, stickers=list(stickers), tag=tag,
                vars={"--" + k.replace("_", "-"): val for k, val in v.items()})


GREEN = dict(c_accent="#00693e", c_accent2="#22ac39")
HANDS = dict(f_head=HAND, head_w="400", head_scale="1.5", f_title=HAND, title_w="400", title_scale="1.55")
SOFT = dict(zig=True, cards=True, tape=True)

TEMPLATES = [
    # ---------------- 1~5: 흰 바탕 기본형 ----------------
    T(1, "기아대책 클래식", "side", "classic", "topbar", "panel", "side", "first", zig=True,
      **GREEN, c_tint="#f1f5f2", c_pray="#f1f5f2"),
    T(2, "뉴스레터 2단", "news2col", "classic", "plain", "panel", "side", "first",
      c_accent="#16707d", c_accent2="#4fb3bf", c_ink="#1b2b30", c_line="#dbe5e7", c_pray="#eef5f6"),
    T(3, "포토 에세이", "magazine", "hero", "plain", "dark", "center", "last",
      c_accent="#00693e", c_accent2="#7fd18f", c_ink="#1c2420", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(4, "헤드라인 신문", "news2col", "news", "plain", "rule", "side", "last",
      c_accent="#b3122b", c_accent2="#b3122b", c_ink="#111111", c_line="#d4d4d4",
      f_body=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(5, "사역 타임라인", "timeline", "band", "plain", "panel", "side", "first",
      **GREEN, c_band="#0d4f33", c_pray="#f1f5f2", c_line="#d9e4dd"),

    # ---------------- 6~8: 절기 ----------------
    T(6, "크리스마스", "side", "center", "snow", "panel", "center", "last", **SOFT,
      stickers=["tree", "star", "snow"], tag="Merry Christmas",
      c_bg="#f9e8ea", c_card="#ffffff", c_pray="#f2f8f3", c_accent="#b0283c", c_accent2="#2e7d4f",
      c_ink="#2e1519", c_line="#efd6da", st1="#c8323c", st2="#3f9a62", st3="#f4c542",
      c_tape="rgba(63,154,98,.45)", r_card="3mm", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(7, "부활절", "side", "split", "dots", "panel", "center", "first", **SOFT, polaroid=True,
      stickers=["egg", "flower", "cross"], tag="He is Risen!",
      c_bg="#f4efff", c_card="#ffffff", c_pray="#fffbe8", c_paper_line="rgba(150,120,220,.3)",
      c_accent="#7457c7", c_accent2="#f2c94c", c_ink="#2a2145", c_line="#e3dcf6",
      st1="#f59ab9", st2="#fff0a3", st3="#8fd3c1", c_tape="rgba(255,226,120,.7)", r_card="4mm", f_body=DODUM),
    T(8, "추수감사절", "side", "air", "stitch", "panel", "center", "last", **SOFT, polaroid=True,
      stickers=["wheat", "maple", "leaf"], tag="Give Thanks",
      c_bg="#fbeddc", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(190,120,60,.5)",
      c_accent="#b0602a", c_accent2="#e2a54e", c_ink="#3a2414", c_line="#efdcc6",
      st1="#e3803f", st2="#a3b16a", st3="#e8b946", c_tape="rgba(227,128,63,.45)", r_card="3mm",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),

    # ---------------- 9~12: 계절 ----------------
    T(9, "봄 벚꽃", "side", "split", "dots", "panel", "center", "first", **SOFT, polaroid=True,
      stickers=["flower", "bird", "flower"], tag="Hello Spring",
      c_bg="#fdebf1", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(235,120,155,.35)",
      c_accent="#c2456b", c_accent2="#f29bb5", c_ink="#3a1f29", c_line="#f5d5df",
      st1="#f48fb1", st2="#9ad0b5", st3="#ffd36e", c_tape="rgba(150,195,240,.6)", r_card="4mm",
      f_body=DODUM, **HANDS),
    T(10, "여름 바다", "side", "hero", "waves", "panel", "side", "last", **SOFT,
      stickers=["sun", "cloud", "drop"], tag="Summer Days",
      c_bg="#e3f5fa", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#1b84a6", c_accent2="#7fcde6", c_ink="#123241", c_line="#cbe8f1",
      st1="#53b3da", st2="#ffffff", st3="#ffcf4d", c_tape="rgba(255,207,77,.6)", r_card="4mm", r_img="3mm"),
    T(11, "가을 단풍", "side", "center", "lined", "panel", "center", "last", **SOFT, polaroid=True,
      stickers=["maple", "leaf", "maple"], tag="Hello Autumn",
      c_bg="#fff0e1", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(200,110,50,.2)",
      c_accent="#bf5527", c_accent2="#e9a23b", c_ink="#3a1f10", c_line="#f3dcc6",
      st1="#e2703a", st2="#d9a23e", st3="#f0c24f", c_tape="rgba(233,162,59,.5)", r_card="3mm",
      f_body=DODUM, **HANDS),
    T(12, "겨울 눈꽃", "side", "center", "snow", "panel", "center", "last", **SOFT,
      stickers=["snow", "star", "snow"], tag="Warm Winter",
      c_bg="#e7f0fa", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#3a6ea8", c_accent2="#9cc2ea", c_ink="#16263c", c_line="#d5e2f1",
      st1="#5d8fcf", st2="#8fbde8", st3="#ffd76b", c_tape="rgba(143,189,232,.6)", r_card="4mm", r_img="3mm",
      f_body=DODUM),

    # ---------------- 13~17: 아프리카 ----------------
    T(13, "아프리카 사바나", "side", "split", "savanna", "panel", "side", "first", **SOFT, polaroid=True,
      stickers=["sun", "acacia", "acacia"], tag="From Africa with Love",
      c_bg="#fdf1e4", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#c0622d", c_accent2="#eaa45c", c_ink="#3a2414", c_line="#f1dcc6",
      st1="#8a5a3a", st2="#d9a066", st3="#ffbf4d", c_tape="rgba(234,164,92,.5)", r_card="3mm"),
    T(14, "아프리카 켄테", "side", "center", "kente", "panel", "center", "last", **SOFT,
      tag="Greetings from Africa",
      c_bg="#fff7e8", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#b5651d", c_accent2="#6fae7c", c_ink="#2e2316", c_line="#f0e2c6",
      k1="#f4c76a", k2="#6fae7c", k3="#e5866a", k4="#8a7560", c_tape="rgba(111,174,124,.45)", r_card="3mm",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(15, "아프리카 머드클로스", "news2col", "classic", "mudcloth", "panel", "side", "last",
      tag="Africa Prayer Letter",
      c_bg="#f8ece2", c_pray="#fffaf4", c_accent="#a4532f", c_accent2="#d99a72", c_ink="#33211a",
      c_line="#e8d4c4", k1="#dcb69c", k2="#fff8f0", r_card="2mm"),
    T(16, "바오밥 나무", "side", "air", "baobab", "panel", "side", "last", **SOFT, polaroid=True,
      stickers=["baobab", "sun", "baobab"], tag="Rooted in Christ",
      c_bg="#f1f6e6", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#5a7d2c", c_accent2="#a8cc7a", c_ink="#22301a", c_line="#dde8cc",
      st1="#9a6a45", st2="#8dbf68", st3="#ffcd57", c_tape="rgba(255,205,87,.55)", r_card="3mm"),
    T(17, "생명의 물", "side", "center", "waves", "panel", "center", "first", **SOFT,
      stickers=["drop", "sun", "drop"], tag="Living Water",
      c_bg="#e5f5f7", c_card="#ffffff", c_pray="#ffffff",
      c_accent="#1b7d97", c_accent2="#7ccbe0", c_ink="#12323b", c_line="#cbe7ee",
      st1="#45acd3", st2="#cdeef7", st3="#ffcd57", c_tape="rgba(124,203,224,.55)", r_card="4mm", r_img="3mm",
      f_body=DODUM),

    # ---------------- 18~20: 편지 ----------------
    T(18, "에어메일 편지", "side", "air", "airmail", "rule", "center", "last", zig=True, tape=True,
      stickers=["plane", "envelope", "plane"], tag="Par Avion",
      c_bg="#fdf8ec", c_accent="#2e5597", c_accent2="#c94a43", c_ink="#1d2940", f_head=MYEONGJO, f_title=MYEONGJO,
      title_w="800", c_line="#e2e0d6", st1="#e0645c", st2="#7fa2d8", st3="#ffd25e", c_tape="rgba(120,160,220,.5)"),
    T(19, "라벤더 편지지", "side", "center", "lined", "panel", "center", "last", **SOFT,
      stickers=["heart", "envelope", "sparkle"], tag="With Love & Prayer",
      c_bg="#f1edfb", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(120,100,200,.22)",
      c_accent="#6b55b5", c_accent2="#b3a3e8", c_ink="#2b2346", c_line="#e3dcf5",
      st1="#b39ddb", st2="#f6b8c8", st3="#ffd66b", c_tape="rgba(179,157,219,.55)", r_card="4mm", r_img="3mm",
      f_body=DODUM, **HANDS),
    T(20, "크래프트 스크랩북", "side", "split", "stitch", "panel", "side", "last", **SOFT, polaroid=True,
      stickers=["leaf", "flower", "sparkle"], tag="Our Story",
      c_bg="#ead9bb", c_card="#fbf6ec", c_pray="#fbf6ec", c_paper_line="rgba(110,75,35,.45)",
      c_accent="#8a5a2b", c_accent2="#c9a46a", c_ink="#3a2a1c", c_text="#4a3d31", c_muted="#8f7c66", c_line="#e6d8c2",
      st1="#e07a5f", st2="#7f9f62", st3="#f2c14e", c_tape="rgba(214,120,96,.55)", r_card="2mm",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
]

BY_NO = {t["no"]: t for t in TEMPLATES}
