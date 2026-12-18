"""
기도편지 원고(Word .docx / 한글 .hwpx / 한글 .hwp)를 읽어서
편지 내용(제목, 인사말, 소식+사진, 기도제목 ...)으로 정리합니다.

두 가지 원고를 모두 읽을 수 있습니다.
  1) 작성양식.docx 처럼 [1번 소식 제목], [1번 사진] 같은 표시가 있는 원고
     -> 표시대로 정확하게 들어갑니다. (권장)
  2) 표시 없이 평소처럼 쓴 원고
     -> 소제목/사진 위치를 보고 최대한 알아서 나눕니다.
"""

from __future__ import annotations

import io
import re
import struct
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET

# ---------------------------------------------------------------------------
# 편지 내용 구조
# ---------------------------------------------------------------------------


@dataclass
class Photo:
    data: bytes          # 이미지 원본 바이트
    name: str = ""       # 원래 파일 이름 (있으면)
    caption: str = ""


@dataclass
class Section:
    number: int
    title: str = ""
    paragraphs: list[str] = field(default_factory=list)
    photos: list[Photo] = field(default_factory=list)


@dataclass
class PrayerGroup:
    title: str
    items: list[str] = field(default_factory=list)


@dataclass
class Letter:
    template: str = ""            # 양식에 적은 템플릿 번호 (없으면 "")
    title: str = ""               # 편지 제목 (예: 르완다 기도편지)
    subtitle: str = ""            # 몇월 기도편지 (예: 11월 기도편지)
    date: str = ""
    country: str = ""
    sender: str = ""              # 보내는 사람 (예: 김OO · 박OO 선교사)
    verse: str = ""               # 말씀 구절
    greeting: list[str] = field(default_factory=list)
    cover: Photo | None = None    # 대표 사진
    sections: list[Section] = field(default_factory=list)
    prayers: list[PrayerGroup] = field(default_factory=list)
    closing: list[str] = field(default_factory=list)
    contact: list[str] = field(default_factory=list)  # 파송교회, 연락처, 후원계좌 등
    warnings: list[str] = field(default_factory=list)


# 원고를 읽으면 나오는 한 줄 한 줄: ("text", 글, 굵게/제목스타일 여부) 또는 ("image", Photo)
Item = tuple


# ---------------------------------------------------------------------------
# 1. 파일 읽기 -> Item 목록
# ---------------------------------------------------------------------------

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A_BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
R_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
V_IMAGEDATA = "{urn:schemas-microsoft-com:vml}imagedata"


def read_docx(path: Path) -> list[Item]:
    import docx  # python-docx

    doc = docx.Document(str(path))
    part = doc.part
    items: list[Item] = []

    def image_from_rid(rid):
        try:
            p = part.related_parts[rid]
            return Photo(data=p.blob, name=Path(p.partname).name)
        except Exception:
            return None

    def para_is_heading(p_el) -> bool:
        ppr = p_el.find(f"{W_NS}pPr")
        if ppr is not None:
            st = ppr.find(f"{W_NS}pStyle")
            if st is not None:
                val = (st.get(f"{W_NS}val") or "").lower()
                if val.startswith(("heading", "title", "subtitle")) or "제목" in val:
                    return True
        runs = [r for r in p_el.iter(f"{W_NS}r") if "".join(t.text or "" for t in r.iter(f"{W_NS}t")).strip()]
        if runs and all(
            r.find(f"{W_NS}rPr") is not None and r.find(f"{W_NS}rPr").find(f"{W_NS}b") is not None
            and r.find(f"{W_NS}rPr").find(f"{W_NS}b").get(f"{W_NS}val", "1") not in ("0", "false")
            for r in runs
        ):
            return True
        return False

    def handle_paragraph(p_el):
        buf = []
        for node in p_el.iter():
            tag = node.tag
            if tag == f"{W_NS}t":
                buf.append(node.text or "")
            elif tag == f"{W_NS}tab":
                buf.append(" ")
            elif tag in (f"{W_NS}br", f"{W_NS}cr"):
                buf.append("\n")
            elif tag == A_BLIP:
                rid = node.get(R_EMBED)
                ph = image_from_rid(rid) if rid else None
                if ph:
                    text = "".join(buf)
                    if text.strip():
                        items.append(("text", text, para_is_heading(p_el)))
                    buf = []
                    items.append(("image", ph))
            elif tag == V_IMAGEDATA:
                rid = node.get(R_ID)
                ph = image_from_rid(rid) if rid else None
                if ph:
                    items.append(("image", ph))
        text = "".join(buf)
        heading = para_is_heading(p_el)
        for line in text.split("\n"):
            items.append(("text", line, heading))

    def walk(el):
        for child in el:
            if child.tag == f"{W_NS}p":
                handle_paragraph(child)
            elif child.tag == f"{W_NS}tbl":
                for tc in child.iter(f"{W_NS}tc"):
                    for p in tc.findall(f"{W_NS}p"):
                        handle_paragraph(p)
            elif child.tag == f"{W_NS}sdt":
                content = child.find(f"{W_NS}sdtContent")
                if content is not None:
                    walk(content)

    walk(doc.element.body)
    return items


HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"
HC = "{http://www.hancom.co.kr/hwpml/2011/core}"
OPF = "{http://www.idpf.org/2007/opf/}"


def read_hwpx(path: Path) -> list[Item]:
    items: list[Item] = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        # 그림 id -> 파일 경로 (content.hpf 매니페스트)
        id2href = {}
        hpf = next((n for n in names if n.lower().endswith("content.hpf")), None)
        if hpf:
            root = ET.fromstring(z.read(hpf))
            for el in root.iter():
                if el.tag.endswith("item") and el.get("id") and el.get("href"):
                    id2href[el.get("id")] = el.get("href")

        def load_image(ref):
            href = id2href.get(ref)
            cands = [href] if href else []
            cands += [n for n in names if Path(n).stem == ref]
            for c in cands:
                if c and c in names:
                    return Photo(data=z.read(c), name=Path(c).name)
            return None

        sections = sorted(
            (n for n in names if re.match(r"Contents/section\d+\.xml$", n)),
            key=lambda n: int(re.findall(r"\d+", n)[-1]),
        )
        for sec in sections:
            root = ET.fromstring(z.read(sec))

            def handle_p(p):
                buf = []

                def flush():
                    text = "".join(buf)
                    buf.clear()
                    for line in text.split("\n"):
                        items.append(("text", line, False))

                def visit(el):
                    for ch in el:
                        tag = ch.tag
                        if tag == f"{HP}t":
                            # <hp:t> 안에 <hp:tab/> <hp:lineBreak/> 같은 자식이 섞일 수 있음
                            if ch.text:
                                buf.append(ch.text)
                            for sub in ch:
                                if sub.tag.endswith("lineBreak"):
                                    buf.append("\n")
                                elif sub.tag.endswith("tab"):
                                    buf.append(" ")
                                if sub.tail:
                                    buf.append(sub.tail)
                        elif tag == f"{HP}p":
                            flush()
                            handle_p(ch)
                        elif tag == f"{HC}img" or tag.endswith("}img"):
                            ref = ch.get("binaryItemIDRef")
                            ph = load_image(ref) if ref else None
                            if ph:
                                flush()
                                items.append(("image", ph))
                        else:
                            visit(ch)

                visit(p)
                flush()

            for p in root:
                if p.tag == f"{HP}p":
                    handle_p(p)
    return items


# --- HWP 5.0 (바이너리) -----------------------------------------------------

TAG_PARA_TEXT = 67
TAG_SHAPE_PICTURE = 85
TAG_BIN_DATA = 18


def _records(data: bytes):
    pos, n = 0, len(data)
    while pos + 4 <= n:
        (hdr,) = struct.unpack_from("<I", data, pos)
        pos += 4
        tag = hdr & 0x3FF
        size = (hdr >> 20) & 0xFFF
        if size == 0xFFF:
            (size,) = struct.unpack_from("<I", data, pos)
            pos += 4
        yield tag, data[pos:pos + size]
        pos += size


def _para_text(payload: bytes) -> str:
    out = []
    i, n = 0, len(payload) // 2
    while i < n:
        (c,) = struct.unpack_from("<H", payload, i * 2)
        if c >= 32:
            out.append(chr(c))
            i += 1
        elif c in (10,):
            out.append("\n")
            i += 1
        elif c in (13, 0) or 24 <= c <= 31:
            i += 1
        elif c == 9:  # 탭(인라인 컨트롤, 8칸)
            out.append(" ")
            i += 8
        else:  # 확장/인라인 컨트롤은 8칸(16바이트)
            i += 8
    return "".join(out)


def read_hwp(path: Path) -> list[Item]:
    import olefile

    items: list[Item] = []
    ole = olefile.OleFileIO(str(path))
    try:
        header = ole.openstream("FileHeader").read()
        flags = struct.unpack_from("<I", header, 36)[0]
        compressed = bool(flags & 1)
        if flags & 2:
            raise RuntimeError("암호가 걸린 HWP 파일은 읽을 수 없습니다. 암호를 풀고 다시 저장해 주세요.")

        def read_stream(name):
            raw = ole.openstream(name).read()
            if compressed:
                try:
                    return zlib.decompress(raw, -15)
                except zlib.error:
                    return zlib.decompress(raw)
            return raw

        # 그림 BinData 스트림: BIN0001.jpg ...
        bin_streams = {}
        for entry in ole.listdir():
            if len(entry) == 2 and entry[0] == "BinData":
                m = re.match(r"BIN([0-9A-Fa-f]{4})\.(\w+)", entry[1])
                if m:
                    bin_streams[int(m.group(1), 16)] = "/".join(entry)

        def load_bin(bin_id):
            name = bin_streams.get(bin_id)
            if not name:
                return None
            raw = ole.openstream(name).read()
            try:
                data = zlib.decompress(raw, -15)
            except zlib.error:
                data = raw
            return Photo(data=data, name=Path(name).name)

        sec_names = sorted(
            ("/".join(e) for e in ole.listdir() if len(e) == 2 and e[0] == "BodyText" and e[1].startswith("Section")),
            key=lambda s: int(re.findall(r"\d+", s)[-1]),
        )
        for sec in sec_names:
            data = read_stream(sec)
            for tag, payload in _records(data):
                if tag == TAG_PARA_TEXT:
                    for line in _para_text(payload).split("\n"):
                        items.append(("text", line, False))
                elif tag == TAG_SHAPE_PICTURE and len(payload) >= 73:
                    # 그림 정보: 테두리(12) + 사각형(32) + 자르기(16) + 여백(8) + 밝기/명암/효과(3) + BinData ID
                    (bin_id,) = struct.unpack_from("<H", payload, 71)
                    ph = load_bin(bin_id)
                    if ph:
                        items.append(("image", ph))
    finally:
        ole.close()
    return items


def read_items(path: Path) -> list[Item]:
    ext = path.suffix.lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".hwpx":
        return read_hwpx(path)
    if ext == ".hwp":
        return read_hwp(path)
    raise RuntimeError(f"지원하지 않는 파일 형식입니다: {path.name} (docx, hwpx, hwp 만 가능)")


# ---------------------------------------------------------------------------
# 2. Item 목록 -> Letter
# ---------------------------------------------------------------------------

LABEL_RE = re.compile(r"^\s*[\[［【〔]\s*([^\]］】〕]{1,30}?)\s*[\]］】〕]\s*(.*)$")


def _norm(s: str) -> str:
    return re.sub(r"[\s·:：_\-]+", "", s)


def classify_label(raw: str):
    """'[1번 소식 제목]' 같은 표시를 (종류, 번호)로 바꿉니다. 모르는 표시는 None."""
    s = _norm(raw)
    m = re.search(r"\d+", s)
    if m:
        num = int(m.group())
        word = (s[:m.start()] + s[m.end():]).replace("번", "", 1)
        if "설명" in word or "캡션" in word:
            return ("caption", num)
        if "사진" in word or "그림" in word:
            return ("photo", num)
        if "제목" in word:
            return ("sec_title", num)
        if word == "" or "내용" in word or "소식" in word:
            return ("sec_body", num)
        return None
    table = [
        (("템플릿", "디자인", "양식번호"), "template"),
        (("편지제목", "제목", "타이틀"), "title"),
        (("몇월기도편지", "월기도편지", "기도편지월", "부제", "호수", "몇월소식", "몇월호", "월호", "발행호", "통권"), "subtitle"),
        (("날짜", "발행일", "작성일"), "date"),
        (("나라", "국가", "사역지", "선교지"), "country"),
        (("보내는사람", "선교사", "이름", "작성자"), "sender"),
        (("말씀", "성경", "요절"), "verse"),
        (("인사말", "인사", "서두"), "greeting"),
        (("대표사진", "표지사진", "메인사진"), "cover"),
        (("개인기도제목", "가정기도제목", "가족기도제목"), "prayer_personal"),
        (("사역기도제목",), "prayer_ministry"),
        (("기도제목", "기도부탁", "함께기도"), "prayer"),
        (("마무리", "맺음말", "끝인사"), "closing"),
        (("연락처", "후원", "계좌", "파송", "보내는곳", "주소", "기본정보", "이메일", "메일", "전화"), "contact"),
    ]
    for keys, kind in table:
        if any(s == k or s.startswith(k) for k in keys):
            return (kind, 0)
    return None


BULLET_RE = re.compile(r"^\s*(?:\d{1,2}\s*[.)．、]|[①-⑳]|[-•·*▪◦●○▶►]|\(\d{1,2}\))\s*")


def _clean_lines(lines: list[str]) -> list[str]:
    """빈 줄로 문단을 나누고 ※ 안내문은 버립니다."""
    paras, cur = [], []
    for ln in lines:
        t = ln.strip()
        if t.startswith("※"):
            continue
        if not t:
            if cur:
                paras.append(" ".join(cur))
                cur = []
            continue
        cur.append(t)
    if cur:
        paras.append(" ".join(cur))
    return paras


def _paragraphs(lines: list[str]) -> list[str]:
    """한 줄 = 한 문단 (Word 는 보통 문단마다 줄이 나뉘어 있음)."""
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("※")]


def _prayer_items(lines: list[str]) -> list[str]:
    out = []
    for ln in lines:
        t = ln.strip()
        if not t or t.startswith("※"):
            continue
        if BULLET_RE.match(t) or not out:
            out.append(BULLET_RE.sub("", t, count=1).strip())
        else:
            out[-1] += " " + t  # 번호 없이 이어지는 줄은 앞 항목에 붙임
    return [o for o in out if o]


def build_from_labels(items: list[Item]) -> Letter:
    letter = Letter()
    buckets: dict[tuple, list] = {}
    order: list[tuple] = []
    current = None
    for it in items:
        if it[0] == "text" and it[1].strip().startswith(("※", "■")):
            continue  # 안내문, 양식의 구역 제목
        if it[0] == "text":
            m = LABEL_RE.match(it[1])
            if m:
                lab = classify_label(m.group(1))
                if lab:
                    current = lab
                    if current not in buckets:
                        buckets[current] = []
                        order.append(current)
                    rest = m.group(2).strip()
                    if rest:
                        buckets[current].append(("text", rest, False))
                    continue
            if current:
                buckets[current].append(it)
        else:
            if current:
                buckets[current].append(it)
            else:
                letter.warnings.append("표시([ ]) 앞에 있는 사진 1장은 어디에 넣을지 몰라 건너뛰었습니다.")

    def texts(key):
        return [x[1] for x in buckets.get(key, []) if x[0] == "text"]

    def images(key):
        return [x[1] for x in buckets.get(key, []) if x[0] == "image"]

    def one_line(key):
        return " ".join(p for p in _paragraphs(texts(key)))

    letter.template = one_line(("template", 0))
    letter.title = one_line(("title", 0))
    letter.subtitle = one_line(("subtitle", 0))
    letter.date = one_line(("date", 0))
    letter.country = one_line(("country", 0))
    letter.sender = one_line(("sender", 0))
    letter.verse = " ".join(_paragraphs(texts(("verse", 0))))
    letter.greeting = _paragraphs(texts(("greeting", 0)))
    letter.closing = _paragraphs(texts(("closing", 0)))
    # 양식에 미리 적힌 '파송교회 :' 처럼 내용이 비어 있는 줄은 버림
    letter.contact = [ln for ln in _paragraphs(texts(("contact", 0)))
                      if not re.match(r"^[^:：]{1,20}[:：]\s*$", ln)]
    cov = images(("cover", 0))
    if cov:
        letter.cover = cov[0]
        letter.cover.caption = one_line(("cover", 0))

    nums = sorted({k[1] for k in buckets if k[0] in ("sec_title", "sec_body", "photo", "caption")})
    for n in nums:
        sec = Section(number=n)
        sec.title = one_line(("sec_title", n))
        body_lines = texts(("sec_body", n))
        sec.paragraphs = _paragraphs(body_lines)
        # [1번 소식] 하나만 쓰고 제목을 따로 안 적었으면 첫 줄을 제목으로
        if not sec.title and ("sec_title", n) not in buckets and len(sec.paragraphs) > 1 and len(sec.paragraphs[0]) <= 40:
            sec.title = sec.paragraphs.pop(0)
        pics = images(("photo", n)) + images(("sec_body", n)) + images(("sec_title", n))
        caps = _paragraphs(texts(("caption", n))) + _paragraphs(texts(("photo", n)))
        for i, ph in enumerate(pics):
            if i < len(caps):
                ph.caption = caps[i]
        if len(caps) == 1 and len(pics) > 1:
            pics[0].caption = caps[0]
        sec.photos = pics
        if not (sec.title or sec.paragraphs or sec.photos):
            continue
        letter.sections.append(sec)

    groups = [
        (("prayer", 0), ""),
        (("prayer_ministry", 0), "사역을 위해"),
        (("prayer_personal", 0), "가정을 위해"),
    ]
    for key, gtitle in groups:
        its = _prayer_items(texts(key))
        if its:
            letter.prayers.append(PrayerGroup(gtitle, its))
    if len(letter.prayers) == 1:
        letter.prayers[0].title = ""
    return letter


# --- 표시 없이 쓴 원고 --------------------------------------------------------

END_PUNCT = re.compile(r"[.!?。…~^)\]\"'”’다요죠음함임]$")
VERSE_RE = re.compile(r"[(（]\s*[가-힣]{1,6}\s*\d{1,3}\s*[:：장]\s*\d{1,3}")


def _looks_like_heading(text: str, flagged: bool, next_text: str | None) -> bool:
    t = text.strip()
    if not t or len(t) > 45:
        return False
    if flagged:
        return True
    if BULLET_RE.match(t) or VERSE_RE.search(t):
        return False
    if END_PUNCT.search(t):
        return False
    return bool(next_text) and len(next_text.strip()) > len(t)


def build_freeform(items: list[Item]) -> Letter:
    letter = Letter()
    # 연속된 텍스트를 정리
    seq = [it for it in items if not (it[0] == "text" and not it[1].strip())]
    texts_only = [it for it in seq if it[0] == "text"]

    # 제목: 첫 줄이 짧으면
    if texts_only and len(texts_only[0][1].strip()) <= 40:
        letter.title = texts_only[0][1].strip()
        seq.remove(texts_only[0])

    mode = "greeting"
    sec: Section | None = None
    prayer_lines: list[str] = []
    after_prayer: list[str] = []
    pending_images: list[Photo] = []

    for idx, it in enumerate(seq):
        nxt = next((x[1] for x in seq[idx + 1:] if x[0] == "text"), None)
        if it[0] == "image":
            if mode == "section" and sec is not None:
                sec.photos.append(it[1])
            elif mode == "greeting" and letter.cover is None:
                letter.cover = it[1]
            else:
                pending_images.append(it[1])
            continue
        text = it[1].strip()
        key = _norm(text)
        if key.startswith(("기도제목", "함께기도", "기도부탁")) and len(text) <= 25:
            mode = "prayer"
            continue
        if mode == "prayer":
            numbered = any(BULLET_RE.match(x) for x in prayer_lines)
            if BULLET_RE.match(text) or not prayer_lines or (not numbered and len(text) < 60):
                prayer_lines.append(text)
                continue
            mode = "closing"
        if mode in ("greeting", "section", "closing") and _looks_like_heading(text, it[2], nxt):
            sec = Section(number=len(letter.sections) + 1, title=text)
            letter.sections.append(sec)
            if pending_images:
                sec.photos.extend(pending_images)
                pending_images = []
            mode = "section"
            continue
        if mode == "greeting":
            if not letter.verse and VERSE_RE.search(text) and len(text) < 160:
                letter.verse = text
            else:
                letter.greeting.append(text)
        elif mode == "section" and sec is not None:
            sec.paragraphs.append(text)
        else:
            after_prayer.append(text)

    if prayer_lines:
        letter.prayers.append(PrayerGroup("", _prayer_items(prayer_lines)))
    # 기도제목 뒤의 글 중 '드림/올림'으로 끝나는 짧은 줄은 보내는 사람
    for t in list(after_prayer):
        if re.search(r"(드림|올림|드립니다)$", t) and len(t) < 50:
            letter.sender = letter.sender or re.sub(r"\s*(드림|올림)$", "", t)
            after_prayer.remove(t)
        elif re.fullmatch(r"\d{4}\s*[.년]\s*\d{1,2}\s*[.월]?\s*(\d{1,2}\s*[.일]?)?", t):
            letter.date = letter.date or t
            after_prayer.remove(t)
    letter.closing = after_prayer
    if pending_images and letter.sections:
        letter.sections[-1].photos.extend(pending_images)
    letter.warnings.append(
        "원고에 [1번 소식] 같은 표시가 없어 소제목·사진 위치를 보고 자동으로 나눴습니다. "
        "결과가 이상하면 '작성양식.docx' 에 옮겨 적어 주세요."
    )
    return letter


def read_letter(path: Path) -> Letter:
    items = read_items(path)
    labeled = sum(1 for it in items if it[0] == "text" and LABEL_RE.match(it[1]) and classify_label(LABEL_RE.match(it[1]).group(1)))
    letter = build_from_labels(items) if labeled >= 2 else build_freeform(items)
    if not letter.title:
        letter.title = f"{letter.country} 기도편지" if letter.country else "기도편지"
    # 사진으로 열 수 없는 그림(클립아트 등 벡터 그림)은 빼기
    from PIL import Image

    def ok(ph):
        try:
            Image.open(io.BytesIO(ph.data)).verify()
            return True
        except Exception:
            return False

    for sec in letter.sections:
        good = [ph for ph in sec.photos if ok(ph)]
        if len(good) < len(sec.photos):
            letter.warnings.append(f"{sec.number}번 소식의 그림 {len(sec.photos) - len(good)}개는 사진 파일이 아니라서(도형/클립아트) 뺐습니다.")
        sec.photos = good
    if letter.cover and not ok(letter.cover):
        letter.warnings.append("대표 사진을 열 수 없어 뺐습니다.")
        letter.cover = None
    for sec in letter.sections:
        if not sec.paragraphs and sec.photos:
            letter.warnings.append(f"{sec.number}번 소식에 사진만 있고 글이 없습니다.")
    return letter
