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
  zig    : 사진 좌우 번갈아      cards : 소식을 카드 위에
  tape   : 사진에 마스킹테이프   polaroid : 폴라로이드 사진   stickers : 스티커 (stickers.py)
  꾸밈 장식 motif : lined(줄 노트) graph(모눈) dots(도트) stitch(바느질 테두리)
"""

SANS = '"Pretendard", "Malgun Gothic", sans-serif'
MYEONGJO = '"NanumMyeongjo", "Batang", serif'
BATANG = '"GowunBatang", "Batang", serif'
DODUM = '"GowunDodum", "Pretendard", "Malgun Gothic", sans-serif'
HAND = '"NanumPenScript", "Pretendard", sans-serif'


def T(no, name, layout, mast, motif="plain", pray="rule", verse="side", info="last", zig=False, cards=False,
      tape=False, polaroid=False, stickers=(), **v):
    return dict(no=no, name=name, layout=layout, mast=mast, motif=motif, pray=pray, verse=verse,
                info=info, zig=zig, cards=cards, tape=tape, polaroid=polaroid, stickers=list(stickers),
                vars={"--" + k.replace("_", "-"): val for k, val in v.items()})


GREEN = dict(c_accent="#00693e", c_accent2="#22ac39")

TEMPLATES = [
    T(1, "기아대책 클래식", "side", "classic", "topbar", "panel", "side", "first", zig=True,
      **GREEN, c_tint="#f1f5f2", c_pray="#f1f5f2"),
    T(2, "에어메일 편지", "side", "air", "airmail", "rule", "center", "last", zig=True, tape=True,
      stickers=["plane", "envelope", "heart"],
      c_bg="#fffdf6", c_accent="#2e5597", c_accent2="#c94a43", c_ink="#1d2940", f_head=MYEONGJO, f_title=MYEONGJO,
      title_w="800", c_line="#dde2ea", st1="#e0645c", st2="#7fa2d8", st3="#ffd25e", c_tape="rgba(120,160,220,.5)"),
    T(3, "그린 밴드", "side", "band", "plain", "panel", "side", "last",
      **GREEN, c_band="#00693e", c_tint="#f1f5f2", c_pray="#eef4f0"),
    T(4, "미니멀 모노", "magazine", "center", "plain", "rule", "center", "last",
      c_accent="#1e1e1e", c_accent2="#22ac39", c_ink="#151515", c_text="#3b3b3b", c_line="#e4e4e4"),
    T(5, "뉴스레터 2단", "news2col", "classic", "plain", "panel", "side", "first",
      c_accent="#16707d", c_accent2="#4fb3bf", c_ink="#1b2b30", c_line="#dbe5e7", c_pray="#eef5f6"),
    T(6, "크래프트 스크랩북", "side", "split", "stitch", "panel", "side", "last", zig=True, cards=True, tape=True,
      polaroid=True, stickers=["leaf", "flower", "sparkle"],
      c_bg="#ead9bb", c_card="#fbf6ec", c_pray="#fbf6ec", c_paper_line="rgba(110,75,35,.45)",
      c_accent="#8a5a2b", c_accent2="#c9a46a", c_ink="#3a2a1c", c_text="#4a3d31", c_muted="#8f7c66", c_line="#e6d8c2",
      st1="#e07a5f", st2="#7f9f62", st3="#f2c14e", c_tape="rgba(214,120,96,.55)", r_card="2mm",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(7, "포토 에세이", "magazine", "hero", "plain", "dark", "center", "last",
      c_accent="#00693e", c_accent2="#7fd18f", c_ink="#1c2420", f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(8, "네이비 리포트", "side", "band", "plain", "dark", "side", "first",
      c_accent="#22406e", c_accent2="#e0b35a", c_ink="#16233a", c_band="#16233a", c_line="#dde2ea", c_tint="#f2f4f8"),
    T(9, "하늘 구름 편지", "side", "center", "graph", "panel", "center", "last", zig=True, cards=True, tape=True,
      stickers=["cloud", "sun", "plane"],
      c_bg="#e8f3fc", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(70,140,205,.16)",
      c_accent="#2f7bbf", c_accent2="#8cc4ee", c_ink="#18324a", c_line="#d6e6f3",
      st1="#5aa0e0", st2="#d4eafc", st3="#ffcc4d", c_tape="rgba(255,204,77,.6)", r_card="4mm", r_img="3mm", f_body=DODUM),
    T(10, "올리브 저널", "side", "center", "frame", "rule", "center", "last",
      c_accent="#5b6b2e", c_accent2="#a9b46a", c_ink="#2b3118", c_line="#e1e3d2",
      f_head=BATANG, f_title=BATANG, f_body=BATANG, title_w="700"),
    T(11, "버건디 클래식", "news2col", "center", "frame", "rule", "center", "last",
      c_accent="#7d1f2e", c_accent2="#c9a25a", c_ink="#2e1418", c_line="#eadcd0",
      f_head=MYEONGJO, f_title=MYEONGJO, f_body=MYEONGJO, title_w="800"),
    T(12, "민트 잎사귀", "side", "split", "stitch", "panel", "side", "first", cards=True, tape=True,
      stickers=["leaf", "sparkle", "bird"],
      c_bg="#e4f3ea", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(60,140,100,.45)",
      c_accent="#2f7d5c", c_accent2="#7cc4a0", c_ink="#1d3a2e", c_line="#d4e8dc",
      st1="#f4a6b8", st2="#5fae84", st3="#ffd66b", c_tape="rgba(255,182,193,.7)", r_card="4mm", r_img="2.5mm", f_body=DODUM),
    T(13, "포토 갤러리", "grid", "hero", "plain", "dark", "side", "last",
      c_accent="#262b33", c_accent2="#22ac39", c_ink="#1d2128", c_line="#e1e3e8"),
    T(14, "레몬 도트", "side", "center", "dots", "panel", "center", "last", zig=True, cards=True, tape=True,
      polaroid=True, stickers=["star", "sun", "heart"],
      c_bg="#fff4cc", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(220,160,20,.4)",
      c_accent="#b87d00", c_accent2="#f2c14e", c_ink="#3a2f12", c_line="#f1e2b0",
      st1="#ff8c69", st2="#7cc4a0", st3="#ffcf3d", c_tape="rgba(120,190,230,.55)", r_card="3mm"),
    T(15, "성탄 카드", "side", "center", "frame", "panel", "center", "last", zig=True, cards=True, tape=True,
      stickers=["tree", "star", "heart"],
      c_bg="#fbf4ea", c_card="#ffffff", c_accent="#9e1b2f", c_accent2="#1f6b3f", c_ink="#2a1518", c_line="#ecdcdc",
      c_pray="#ffffff", st1="#c8323c", st2="#2e8b57", st3="#f4c542", c_tape="rgba(200,50,60,.45)", r_card="2mm",
      f_head=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(16, "벚꽃 편지지", "side", "split", "dots", "panel", "center", "first", zig=True, cards=True, tape=True,
      polaroid=True, stickers=["flower", "heart", "sparkle"],
      c_bg="#fdebf1", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(235,120,155,.35)",
      c_accent="#c2456b", c_accent2="#f29bb5", c_ink="#3a1f29", c_line="#f5d5df",
      st1="#f48fb1", st2="#9ad0b5", st3="#ffd36e", c_tape="rgba(150,195,240,.6)", r_card="4mm",
      f_head=HAND, head_w="400", head_scale="1.5", f_title=HAND, title_w="400", title_scale="1.55", f_body=DODUM),
    T(17, "헤드라인 신문", "news2col", "news", "plain", "rule", "side", "last",
      c_accent="#b3122b", c_accent2="#b3122b", c_ink="#111111", c_line="#d4d4d4",
      f_body=MYEONGJO, f_title=MYEONGJO, title_w="800"),
    T(18, "사역 타임라인", "timeline", "band", "plain", "panel", "side", "first",
      **GREEN, c_band="#0d4f33", c_pray="#f1f5f2", c_line="#d9e4dd"),
    T(19, "블루 매거진", "magazine", "classic", "plain", "panel", "side", "first",
      c_accent="#2c4f8c", c_accent2="#7ea4dc", c_ink="#172640", c_line="#dce3ee", c_pray="#eff3f9",
      f_head=MYEONGJO, title_w="700"),
    T(20, "라벤더 편지지", "side", "center", "lined", "panel", "center", "last", zig=True, cards=True, tape=True,
      stickers=["heart", "envelope", "sparkle"],
      c_bg="#f1edfb", c_card="#ffffff", c_pray="#ffffff", c_paper_line="rgba(120,100,200,.22)",
      c_accent="#6b55b5", c_accent2="#b3a3e8", c_ink="#2b2346", c_line="#e3dcf5",
      st1="#b39ddb", st2="#f6b8c8", st3="#ffd66b", c_tape="rgba(179,157,219,.55)", r_card="4mm", r_img="3mm",
      f_head=HAND, head_w="400", head_scale="1.5", f_title=HAND, title_w="400", title_scale="1.55", f_body=DODUM),
]

BY_NO = {t["no"]: t for t in TEMPLATES}

# 첫 쪽 머리 위에 흰 로고를 쓰는 경우
WHITE_LOGO_MASTS = {"band"}
