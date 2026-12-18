"""개발용: 빈 작성양식.docx 와 예시(르완다) 원고를 만듭니다.

    python3 dev/make_forms.py
"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = Path(__file__).resolve().parent / "example_photos"
GREEN = RGBColor(0x00, 0x69, 0x3E)
GRAY = RGBColor(0x8A, 0x8A, 0x8A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


LIGHT = "EAF4EE"     # 왼쪽 제목 칸
HEAD = "00693E"      # 구역 제목 줄
SUBHEAD = "D6ECDD"   # 소식 번호 줄
GUIDE = "F4F6F4"


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "맑은 고딕"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "맑은 고딕")
    st.font.size = Pt(10)
    st.paragraph_format.space_after = Pt(2)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
        s.top_margin = s.bottom_margin = Cm(1.6)
    return doc


def _shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def _borders(table, color="B9D3C2"):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def _row_height(row, cm):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(cm * 567)))
    h.set(qn("w:hRule"), "atLeast")
    trPr.append(h)


def _vcenter(cell):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def _set_text(cell, text, bold=False, color=None, size=None, align=None):
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.bold = bold
    if color:
        r.font.color.rgb = color
    if size:
        r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    return p


def _hint(cell, text, new_para=True, align=None):
    p = cell.add_paragraph() if new_para else cell.paragraphs[0]
    r = p.add_run("※ " + text)
    r.font.size = Pt(8)
    r.font.color.rgb = GRAY
    if align is not None:
        p.alignment = align
    return p


class Form:
    """왼쪽: 초록 칸 [제목]  /  오른쪽: 흰 칸 (여기에 적기)"""

    def __init__(self, doc):
        self.doc = doc
        self.t = None

    def _table(self):
        if self.t is None:
            self.t = self.doc.add_table(rows=0, cols=2)
            self.t.alignment = WD_TABLE_ALIGNMENT.CENTER
            self.t.autofit = False
            _borders(self.t)
        return self.t

    def end(self):
        self.t = None
        self.doc.add_paragraph()

    def section(self, text):
        row = self._table().add_row()
        c = row.cells[0].merge(row.cells[1])
        _shade(c, HEAD)
        _set_text(c, "■ " + text, bold=True, color=WHITE, size=11)
        _row_height(row, 0.8)
        _vcenter(c)

    def subsection(self, text):
        row = self._table().add_row()
        c = row.cells[0].merge(row.cells[1])
        _shade(c, SUBHEAD)
        _set_text(c, "■ " + text, bold=True, color=GREEN, size=10.5)
        _vcenter(c)

    def field(self, name, hint="", value=None, height=0.9, photo_hint=False):
        row = self._table().add_row()
        left, right = row.cells
        left.width, right.width = Cm(4.4), Cm(13.0)
        _shade(left, LIGHT)
        _set_text(left, f"[{name}]", bold=True, color=GREEN)
        if hint:
            _hint(left, hint)
        _vcenter(left)
        _row_height(row, height)
        if photo_hint:
            _hint(right, "이 칸에 사진을 붙여 넣으세요 (가로·세로 사진 모두 OK, 여러 장 가능)",
                  new_para=False, align=WD_ALIGN_PARAGRAPH.CENTER)
        if value is None:
            return right
        first = not photo_hint
        for v in (value if isinstance(value, list) else [value]):
            p = right.paragraphs[0] if first else right.add_paragraph()
            first = False
            if isinstance(v, Path):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(v), width=Cm(7.5))
            else:
                p.add_run(v)
        return right


def guide(doc, title_text, lines):
    """맨 위 제목 띠 + 사용법 상자 (모두 결과에 나오지 않는 글)"""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    _shade(c, HEAD)
    _set_text(c, "■ " + title_text, bold=True, color=WHITE, size=17)
    p = c.add_paragraph()
    r = p.add_run("※ 오른쪽 흰 칸만 채우면 기아대책 로고가 들어간 기도편지로 자동으로 만들어집니다.")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xE4, 0xF2, 0xE8)
    _row_height(t.rows[0], 1.9)
    _vcenter(c)
    doc.add_paragraph()
    g = doc.add_table(rows=1, cols=1)
    g.alignment = WD_TABLE_ALIGNMENT.CENTER
    _borders(g, "D5DBD6")
    c = g.rows[0].cells[0]
    _shade(c, GUIDE)
    _set_text(c, "■ 이렇게 쓰세요", bold=True, color=GREEN)
    for ln in lines:
        p = c.add_paragraph()
        r = p.add_run("※ " + ln)
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x55, 0x5B, 0x57)
    doc.add_paragraph()


HELP = [
    "왼쪽 초록 칸의 [ ] 제목은 지우지 말고, 오른쪽 흰 칸에 내용을 적거나 사진을 붙여 넣으세요.",
    "회색 ※ 글씨는 안내문이라 편지에 나오지 않습니다. 그냥 둬도 되고 지워도 됩니다.",
    "N번 사진은 N번 소식 옆에 들어갑니다. 휴대폰으로 찍은 가로·세로 사진 모두 잘리지 않게 들어가요.",
    "안 쓰는 칸은 비워 두면 됩니다. 소식이 더 필요하면 4번 소식 표를 복사해서 번호만 5, 6… 으로 바꾸세요.",
    "맨 아래 [기본 정보](파송교회·후원계좌·연락처 등)는 처음 한 번만 채워 두세요. "
    "다음 달에는 지난 원고 파일을 복사해서 소식만 바꾸면 기본 정보가 그대로 들어갑니다.",
    "다 쓰면 이 파일을 input 폴더에 넣고 '실행하기'를 더블클릭하세요.",
]


def fill_form(doc, v: dict):
    """v 에 값이 있으면 채운 예시, 없으면 빈 양식"""
    f = Form(doc)
    f.section("1. 편지 기본 정보")
    f.field("템플릿 번호", "1~20 (템플릿 미리보기 폴더). 비우면 실행할 때 고를 수 있어요", v.get("tpl"))
    f.field("편지 제목", "예) 르완다 기도편지", v.get("title"))
    f.field("몇월 기도편지", "예) 11월 기도편지", v.get("issue"))
    f.field("나라", "예) 르완다", v.get("country"))
    f.field("보내는 사람", "예) 김OO · 박OO 선교사", v.get("sender"))
    f.field("날짜", "예) 2026. 11.", v.get("date"))
    f.section("2. 여는 글")
    f.field("말씀", "성경 구절 (없으면 비워 두세요)", v.get("verse"), height=1.4)
    f.field("인사말", "문단마다 줄을 바꿔 주세요", v.get("greeting"), height=2.5)
    f.section("3. 대표 사진 (첫 장 맨 위)")
    f.field("대표 사진", "가로 사진이 가장 잘 어울려요", v.get("cover"), height=4.5, photo_hint=True)
    f.field("대표 사진 설명", "언제·어디서 (없어도 돼요)", v.get("cover_cap"))
    f.end()

    secs = v.get("secs") or [{}] * 4
    for n, sec in enumerate(secs, 1):
        f.section(f"{n}번 소식")
        f.field(f"{n}번 소식 제목", "한 줄로 짧게", sec.get("title"))
        f.field(f"{n}번 소식 내용", "문단마다 줄을 바꿔 주세요", sec.get("paras"), height=4.5)
        f.field(f"{n}번 사진", f"{n}번 소식 옆에 들어가요", sec.get("pics"), height=4.5, photo_hint=True)
        f.field(f"{n}번 사진 설명", "사진이 여러 장이면 한 줄에 하나씩", sec.get("caps"))
        f.end()

    f.section("4. 기도제목 · 마무리")
    f.field("기도제목", "한 줄에 하나씩. 번호는 안 써도 돼요", v.get("prayers"), height=4)
    f.field("마무리 인사", "끝인사 (없어도 돼요)", v.get("closing"), height=2.5)
    f.section("5. 기본 정보 (후원 안내)")
    f.field("기본 정보", "콜론(:) 뒤에 내용을 적으세요. 비어 있는 줄은 편지에 안 나와요. 줄을 더 추가해도 돼요 (예: 카카오톡 : abc123)",
            v.get("info", ["파송교회 : ", "후원계좌 : ", "연락처 : ", "이메일 : ", "주소 : "]), height=3.2)
    f.end()


def make_blank():
    doc = new_doc()
    guide(doc, "기도편지 작성양식", HELP)
    fill_form(doc, {})
    out = ROOT / "작성양식.docx"
    doc.save(out)
    print(out)


def make_example():
    doc = new_doc()
    guide(doc, "기도편지 작성양식 (예시)", ["이 파일은 작성 예시입니다. input 폴더에 넣고 실행해 보세요."] + HELP[:3])
    secs = [
        ("시골 목사님 12분과 함께한 목회자 양육반 세미나", [
            "지난 4월 세미나 이후, 목사님들이 각자의 교회로 돌아가 양육반을 이어가는 모습을 보며 얼마나 감사했는지 모릅니다. 저희는 씨앗을 뿌렸을 뿐인데, 주님의 신실한 종들을 통해 양육반이 충성되게 이어지는 것을 보며 목회자 세미나가 얼마나 열매 맺는 사역인지 발견하게 되었습니다.",
            "그래서 9월에 다시 2박 3일 일정으로 목회자 양육반 세미나 \"Growing in Christ\"를 열었습니다. 시골 각지에서 목사님 열두 분이 키갈리까지 먼 길을 올라오셨습니다.",
            "예배와 모임이 어려운 이때, 목사님들께는 함께 모여 말씀 앞에 머무는 시간 자체가 큰 위로였습니다. 하나님께서 은혜를 부어 주셔서 지쳐 있던 목사님들이 위로와 새 힘을 얻고 각자의 사역지로 돌아가셨습니다. 시골 교회를 홀로 지키며 사역하시는 목사님들이 이 은혜를 붙들고 성도들을 말씀으로 잘 양육하실 수 있도록 함께 기도해 주세요.",
        ], [], []),
        ("키레헤 교회 마르셀 목사님의 교통사고", [
            "키레헤 교회를 담임하시는 마르셀 목사님이 9월에 큰 교통사고를 당하셨습니다. 사고로 한쪽 안구를 적출하는 수술을 받으셨고, 지금까지도 병원에 입원해 계십니다.",
            "몸의 고통뿐 아니라 마음의 충격도 크실 텐데, 주님께서 목사님을 붙들어 주시기를 간절히 기도합니다. 목사님의 빠른 회복과 함께, 목사님이 자리를 비운 동안 키레헤 교회 성도들이 흔들리지 않도록 기도 부탁드립니다.",
        ], ["2.jpg"], []),
        ("8년을 함께한 무네제로 형제를 떠나보내며", [
            "저희와 8년 동안 함께 사역해 온 무네제로 형제가 이제 자신의 길을 가게 되었습니다. 목회자로 준비하겠다며 신학교까지 다녔는데, 한국에 다녀온 뒤로 마음이 바뀌었는지… 다른 길을 걸어가기로 했습니다 ^^",
            "아쉬운 마음이 크지만, 8년 동안 아이들과 교회를 함께 섬겨 준 무네제로 형제에게 참 고맙습니다. 어디에 있든 하나님께서 형제의 걸음을 인도해 주시고, 함께 쌓은 시간이 형제 안에서 귀한 열매로 맺히기를 기도합니다.",
        ], ["3.jpg"], []),
        ("무젱가 싱글맘 30가정에 나눈 염소", [
            "올해는 6월부터 9월까지 르완다 전역에 가축질병이 번져 가축시장이 모두 문을 닫았습니다. 여름 내내 발을 동동 구르며 기다리다가, 10월에 드디어 시장이 다시 열려 기사가라 디스트릭 무젱가 마을 싱글맘 30가정에 염소를 나누었습니다.",
            "염소를 받으러 온 엄마들 가운데 상당수가 태어난 지 2~3주 된 갓난아기를 안은 십대 엄마들이었습니다. 코로나로 학교가 문을 닫았던 시절 일자리를 찾아 키갈리로 나갔다가 싱글맘이 되어 돌아온 소녀들이 많았습니다. 그런 엄마들에게 염소 한 마리는 '너도 다시 시작할 수 있다'는 하나님의 위로입니다.",
            "아직 예배당을 건축 중인 무젱가 교회가 마을 싱글맘 42명을 한 사람 한 사람 품기 시작했습니다. 염소를 받은 엄마들은 첫 새끼를 얻은 뒤 어미 염소를 교회에 돌려드리고, 그 어미 염소는 다음 싱글맘에게 다시 나눠집니다. 엄마들이 염소를 키우며 말씀으로 함께 자라가는 모임이 되기를 소망합니다.",
        ], ["4.jpg"], []),
        ("물은 생명입니다", [
            "하반기에는 세 곳에서 식수지원 사역이 이루어졌습니다. 8월에는 후예 디스트릭 차레라 교회 성도들이 2.6km 산길을 직접 땅을 파고 파이프를 묻어, 드디어 마을 입구와 교회 안에 공동 취수장이 생겼습니다. 9월에는 서북부 야비라시 루라제 마을에 공동 취수장이 세워졌습니다. 10월에는 후예 부나지 교회에서 산사태로 쓸려 간 식수 파이프를 다시 공사해 공동 취수장이 복원되었습니다.",
            "이제 교회는 주일에 말씀을 나누는 곳일 뿐 아니라, 날마다 생수가 흐르는 곳이 되었습니다. 교회를 통해 흘러가는 물이 마을 사람들에게 예수님의 생수를 전하는 통로가 되기를 기도합니다. 식수지원 사역이 계속 이어져 르완다 곳곳에 안전한 물이 공급되도록 기도 부탁드립니다.",
        ], ["5.jpg"], []),
        ("방과후 돌봄교실, 새 집에서 다시 시작합니다", [
            "이번 학기부터 가스펠 아카데미 사역을 완전히 내려놓았습니다. 선교사님 내외분이 현지 교감을 채용해 학교를 새롭게 세팅하시기로 하셔서 저희는 손을 떼게 되었습니다.",
            "가스펠 아카데미 안에서 해 오던 방과후 지역아동 돌봄교실은 카구구 공립학교 근처에 집을 얻어 새롭게 시작합니다. 이번 학기에 등록한 서른 명의 아이들이 모두 카구구 공립학교에 다닙니다. 이제 아이들 학교 바로 가까이에서 모이니 주눅 들지 않고 더 편하게 찾아올 수 있을 것 같습니다.",
            "감사하게도 이전할 집 계약을 마무리했습니다. 센터를 세팅해서 11월 중순부터 주 3회 방과후 돌봄교실을 다시 시작합니다. 책걸상도 새로 사야 하고, 집 수리까지… 할 일이 한가득입니다 ㅎㅎ 우선 월세 40만 원으로 시작하기로 했습니다.",
            "하나님께서 새로운 마음을 주시고 새 일을 시작하시니, 겨자씨만 한 믿음으로 첫걸음을 내딛습니다.",
        ], ["6-1.jpg", "6-2.jpg"], []),
        ("가족소식", [
            "동희는 5월에 해군에 입대해 소청도에서 복무하고 있습니다. 군 생활 동안 하나님께서 동희를 안전하게 지켜 주시기를 기도합니다. 동건이는 대학 원서를 내고 결과를 기다리고 있습니다. 동건이가 마음껏 꿈을 펼칠 수 있는 학교로 인도되고, 장학금도 잘 결정되도록 기도 부탁드립니다.",
        ], [], []),
    ]
    fill_form(doc, dict(
        title="르완다 기도편지", issue="11월 기도편지", country="르완다", sender="김기현 · 박지만 선교사",
        date="2026. 11.", verse="“보라 내가 새 일을 행하리니 이제 나타낼 것이라” (이사야 43:19)",
        greeting=["샬롬^^ 존귀하신 주님의 이름으로 문안드립니다."],
        cover=[PHOTOS / "cover.jpg"],
        cover_cap='2026 Tailoring & Bible Workshop "Growing in Christ" · 9월 22–24일, 키갈리',
        secs=[dict(title=t, paras=paras, pics=[PHOTOS / p for p in pics] or None, caps=caps or None)
              for t, paras, pics, caps in secs],
        prayers=[
        "1. 한쪽 눈을 잃고 아직 병상에 계신 마르셀 목사님을 주님께서 꼭 안아 주시고, 몸과 마음의 상처를 싸매 주시도록",
        "2. 11월 중순에 재개되는 방과후 돌봄교실에 필요한 책걸상과 운영 재정(간식비·교사 급여)이 잘 채워지도록",
        "3. 양육반 세미나에 참여한 목사님들 교회마다 양육반이 잘 정착되고 닫힌 르완다 예배처소가 속히 열리도록",
        "4. 군에 있는 동희가 주님을 더 깊이 만나고 동건이가 마음껏 꿈을 펼칠 수 있는 학교와 장학금의 문이 열리도록",
        "5. 성령충만하고 영적전투에서 승리하는 믿음과 체력을 주시도록",
    ],
        closing=[
        "돌아보면 올 한 해는 내려놓고, 떠나보내고, 기다리는 시간이었습니다. 정들었던 자리를 내려놓았고, 8년을 함께한 동역자를 떠나보냈고, 문 닫힌 가축시장 앞에서 몇 달을 기다렸습니다. 그런데 그 빈자리마다 하나님은 조용히 새 일을 준비하고 계셨습니다.",
        "겨자씨만 한 믿음이지만, 멀리서 함께 기도해 주시는 후원자님들이 계셔서 오늘도 다시 한 걸음을 내딛습니다. 늘 곁에서 함께 걸어 주셔서 진심으로 감사드립니다.",
    ],
        info=["파송교회 : OO교회", "후원계좌 : OO은행 000-0000-0000 (예금주 기아대책)", "이메일 : missionary@example.com"],
    ))
    out_dir = ROOT / "예시"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "예시_르완다기도편지.docx"
    doc.save(out)
    print(out)


if __name__ == "__main__":
    make_blank()
    make_example()
