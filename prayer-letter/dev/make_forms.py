"""개발용: 빈 작성양식.docx 와 예시(르완다) 원고를 만듭니다.

    python3 dev/make_forms.py
"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = Path(__file__).resolve().parent / "example_photos"
GREEN = RGBColor(0x00, 0x69, 0x3E)
GRAY = RGBColor(0x8A, 0x8A, 0x8A)


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "맑은 고딕"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "맑은 고딕")
    st.font.size = Pt(10.5)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2)
        s.top_margin = s.bottom_margin = Cm(2)
    return doc


def title(doc, text, sub):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = GREEN
    for line in sub:
        note(doc, line)
    doc.add_paragraph()


def label(doc, text, value=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run(f"[{text}]")
    r.bold = True
    r.font.color.rgb = GREEN
    if value:
        p.add_run(" " + value)
    return p


def note(doc, text):
    p = doc.add_paragraph()
    r = p.add_run("※ " + text)
    r.font.size = Pt(8.5)
    r.font.color.rgb = GRAY
    return p


def body(doc, lines):
    for ln in lines:
        doc.add_paragraph(ln)


def photo(doc, path, width_cm=7.5):
    doc.add_paragraph().add_run().add_picture(str(path), width=Cm(width_cm))


HELP = [
    "[  ] 로 표시된 칸 아래(또는 옆)에 내용을 적어 주세요. 표시 글자는 지우지 마세요.",
    "※ 로 시작하는 회색 안내문은 결과에 나오지 않습니다. 지워도 되고 그냥 둬도 됩니다.",
    "N번 사진은 N번 소식 옆에 들어갑니다. 사진은 Word 에 그대로 붙여 넣으면 됩니다(여러 장 가능).",
    "소식이 더 필요하면 [5번 소식 제목] [5번 소식 내용] [5번 사진] 처럼 번호만 바꿔 추가하세요. 안 쓰는 번호는 비워 두면 됩니다.",
]


def make_blank():
    doc = new_doc()
    title(doc, "기도편지 작성양식", HELP)
    label(doc, "템플릿 번호")
    note(doc, "1~20 중 하나 (템플릿 미리보기 폴더 참고). 비워 두면 실행할 때 고를 수 있고, 엔터만 누르면 20개 전부 만들어 줍니다.")
    for lab, hint in [
        ("편지 제목", "예) 르완다 기도편지"),
        ("몇월 기도편지", "몇월 기도편지인지 적어 주세요. 예) 11월 기도편지"),
        ("나라", "예) 르완다"),
        ("보내는 사람", "예) 김OO · 박OO 선교사"),
        ("날짜", "예) 2026. 11."),
    ]:
        label(doc, lab)
        note(doc, hint)
    label(doc, "말씀")
    note(doc, '예) "보라 내가 새 일을 행하리니 이제 나타낼 것이라" (이사야 43:19)')
    label(doc, "인사말")
    note(doc, "문단마다 줄을 바꿔 주세요.")
    doc.add_paragraph()
    label(doc, "대표 사진")
    note(doc, "첫 쪽 맨 위에 크게 들어갈 사진 1장 (없어도 됩니다). 바로 아래 줄에 사진 설명을 적을 수 있어요.")
    for n in range(1, 5):
        label(doc, f"{n}번 소식 제목")
        label(doc, f"{n}번 소식 내용")
        doc.add_paragraph()
        label(doc, f"{n}번 사진")
        note(doc, f"{n}번 소식 옆에 들어갈 사진을 여기에 붙여 넣으세요.")
        label(doc, f"{n}번 사진 설명")
        note(doc, "사진이 여러 장이면 설명도 한 줄에 하나씩 순서대로.")
    label(doc, "기도제목")
    note(doc, "한 줄에 하나씩. 번호는 안 써도 됩니다. 나눠 쓰고 싶으면 [사역 기도제목] [가정 기도제목] 칸을 따로 만들어도 돼요.")
    doc.add_paragraph()
    label(doc, "마무리 인사")
    doc.add_paragraph()
    label(doc, "기본 정보")
    note(doc, "한 줄에 하나씩 '이름 : 내용' 으로. 예) 파송교회 : OO교회 / 후원계좌 : OO은행 000-000 (예금주) / 이메일 : ...")
    note(doc, "매번 같은 내용이면 프로그램 폴더의 '기본정보.txt' 에 한 번만 적어 두세요. 여기 칸은 비워도 됩니다.")
    out = ROOT / "작성양식.docx"
    doc.save(out)
    print(out)


def make_example():
    doc = new_doc()
    title(doc, "기도편지 작성양식 (예시)", ["이 파일은 작성 예시입니다. input 폴더에 넣고 실행해 보세요."])
    label(doc, "템플릿 번호")
    label(doc, "편지 제목", "르완다 기도편지")
    label(doc, "몇월 기도편지", "11월 기도편지")
    label(doc, "나라", "르완다")
    label(doc, "보내는 사람", "김기현 · 박지만 선교사")
    label(doc, "날짜", "2026. 11.")
    label(doc, "말씀")
    body(doc, ["“보라 내가 새 일을 행하리니 이제 나타낼 것이라” (이사야 43:19)"])
    label(doc, "인사말")
    body(doc, ["샬롬^^ 존귀하신 주님의 이름으로 문안드립니다."])
    label(doc, "대표 사진")
    photo(doc, PHOTOS / "cover.jpg", 12)
    body(doc, ['2026 Tailoring & Bible Workshop "Growing in Christ" · 9월 22–24일, 키갈리'])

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
    for n, (t, paras, pics, caps) in enumerate(secs, 1):
        label(doc, f"{n}번 소식 제목", t)
        label(doc, f"{n}번 소식 내용")
        body(doc, paras)
        if pics:
            label(doc, f"{n}번 사진")
            for pic in pics:
                photo(doc, PHOTOS / pic)
        if caps:
            label(doc, f"{n}번 사진 설명")
            body(doc, caps)
    label(doc, "기도제목")
    body(doc, [
        "1. 한쪽 눈을 잃고 아직 병상에 계신 마르셀 목사님을 주님께서 꼭 안아 주시고, 몸과 마음의 상처를 싸매 주시도록",
        "2. 11월 중순에 재개되는 방과후 돌봄교실에 필요한 책걸상과 운영 재정(간식비·교사 급여)이 잘 채워지도록",
        "3. 양육반 세미나에 참여한 목사님들 교회마다 양육반이 잘 정착되고 닫힌 르완다 예배처소가 속히 열리도록",
        "4. 군에 있는 동희가 주님을 더 깊이 만나고 동건이가 마음껏 꿈을 펼칠 수 있는 학교와 장학금의 문이 열리도록",
        "5. 성령충만하고 영적전투에서 승리하는 믿음과 체력을 주시도록",
    ])
    label(doc, "마무리 인사")
    body(doc, [
        "돌아보면 올 한 해는 내려놓고, 떠나보내고, 기다리는 시간이었습니다. 정들었던 자리를 내려놓았고, 8년을 함께한 동역자를 떠나보냈고, 문 닫힌 가축시장 앞에서 몇 달을 기다렸습니다. 그런데 그 빈자리마다 하나님은 조용히 새 일을 준비하고 계셨습니다.",
        "겨자씨만 한 믿음이지만, 멀리서 함께 기도해 주시는 후원자님들이 계셔서 오늘도 다시 한 걸음을 내딛습니다. 늘 곁에서 함께 걸어 주셔서 진심으로 감사드립니다.",
    ])
    label(doc, "기본 정보")
    body(doc, [
        "파송교회 : OO교회",
        "후원계좌 : OO은행 000-0000-0000 (예금주 기아대책)",
        "이메일 : missionary@example.com",
    ])
    out_dir = ROOT / "예시"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "예시_르완다기도편지.docx"
    doc.save(out)
    print(out)


if __name__ == "__main__":
    make_blank()
    make_example()
