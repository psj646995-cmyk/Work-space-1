"""
기도편지 디자인 프로그램

input 폴더의 원고(Word .docx / 한글 .hwpx / 한글 .hwp)를 읽어
고른 템플릿으로 기도편지 PDF 와 JPG 를 output 폴더에 만듭니다.

사진은 원고 안에 붙여 넣어도 되고, input 폴더에 1.jpg, 2.jpg ... 처럼
번호를 붙여 넣어도 됩니다. (N번 사진 -> N번 소식 옆)
"""

from __future__ import annotations

import os
import re
import sys
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from letter_reader import Letter, Photo, read_letter  # noqa: E402
from letter_render import build_html, find_browser, html_to_pdf, pdf_to_jpgs  # noqa: E402
from templates import BY_NO, TEMPLATES  # noqa: E402

INFO_FILE = BASE / "기본정보.txt"
MAX_PAGES = 4
INPUT = BASE / "input"
OUTPUT = BASE / "output"
DOC_EXTS = {".docx", ".hwpx", ".hwp"}
IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".heic", ".heif"}


class Tee:
    """화면과 log.txt 에 같이 씁니다. 진행 막대는 화면에만 보여 줍니다."""

    def __init__(self, stream, path):
        self.stream, self.file = stream, open(path, "w", encoding="utf-8")
        self.bar = ""

    def _clear(self):
        if self.bar:
            self.stream.write("\r" + " " * 78 + "\r")

    def write(self, s):
        self._clear()
        self.stream.write(s)
        self.file.write(s)
        self.file.flush()
        if self.bar and (s.endswith("\n") or not s):
            self.stream.write(self.bar)
        self.stream.flush()

    def flush(self):
        self.stream.flush()
        self.file.flush()

    def show_bar(self, text):
        self._clear()
        self.bar = text
        self.stream.write(text)
        self.stream.flush()

    def end_bar(self):
        if self.bar:
            self._clear()
            self.bar = ""
            self.stream.flush()


class Progress:
    """편지 만드는 진행 상황을 ■■■□□□ 45% 막대로 보여 줍니다."""

    def __init__(self, total):
        self.total, self.done = max(total, 1), 0

    def step(self, label="", n=1):
        self.done = min(self.done + n, self.total)
        self.draw(label)

    def draw(self, label=""):
        pct = int(self.done * 100 / self.total)
        fill = pct // 5
        text = f"  [{'■' * fill}{'□' * (20 - fill)}] {pct:3d}%  {label}"[:70]
        out = sys.stdout
        if isinstance(out, Tee):
            out.show_bar(text)
        else:
            print(text)

    def finish(self):
        if isinstance(sys.stdout, Tee):
            sys.stdout.end_bar()


def load_basic_info(letter: Letter) -> None:
    """기본정보.txt (이름 : 내용) 를 읽어 원고에 비어 있는 곳을 채웁니다. 원고 내용이 우선."""
    if not INFO_FILE.exists():
        return
    raw = INFO_FILE.read_bytes()
    for enc in ("utf-8-sig", "cp949", "utf-16"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        print("  [알림] 기본정보.txt 를 읽지 못했습니다. 메모장에서 'UTF-8' 로 저장해 주세요.")
        return
    have = set()
    for ln in letter.contact:
        m = re.match(r"^\s*([^:：]{1,14}?)\s*[:：]", ln)
        if m:
            have.add(re.sub(r"\s+", "", m.group(1)))
    added = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith(("#", "※", "//")):
            continue
        m = re.match(r"^([^:：]{1,20}?)\s*[:：]\s*(.*)$", ln)
        if not m or not m.group(2).strip():
            continue
        key, val = m.group(1).strip(), m.group(2).strip()
        k = re.sub(r"\s+", "", key)
        if k in ("선교사이름", "선교사", "이름", "보내는사람", "보내는분"):
            if not letter.sender:
                letter.sender = val
                added.append(key)
        elif k in ("나라", "국가", "사역지", "선교지"):
            if not letter.country:
                letter.country = val
                added.append(key)
        elif k in ("편지제목", "제목"):
            if not letter.title:
                letter.title = val
                added.append(key)
        elif k not in have:
            letter.contact.append(f"{key} : {val}")
            have.add(k)
            added.append(key)
    if added:
        print(f"  기본정보.txt 에서 가져옴: {', '.join(added)}")


def safe_name(s: str) -> str:
    return re.sub(r'[\\/:*?"<>|]+', "_", s).strip() or "기도편지"


def folder_photos(letter: Letter) -> None:
    """input 폴더(와 그 안의 '사진' 폴더)에 번호로 넣은 사진을 소식에 붙입니다."""
    files = []
    for d in (INPUT, INPUT / "사진"):
        if d.is_dir():
            files += [p for p in d.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS]
    if not files:
        return
    if any(p.suffix.lower() in (".heic", ".heif") for p in files):
        try:
            from pillow_heif import register_heif_opener

            register_heif_opener()
        except Exception:
            print("  [알림] HEIC(아이폰) 사진은 pillow-heif 가 있어야 읽을 수 있어 건너뜁니다.")
            files = [p for p in files if p.suffix.lower() not in (".heic", ".heif")]

    by_num: dict[int, list[Path]] = {}
    for p in sorted(files, key=lambda x: x.name):
        stem = p.stem.strip()
        if re.match(r"^(대표|표지|cover|0)(\D|$)", stem, re.I):
            if letter.cover is None:
                letter.cover = Photo(data=p.read_bytes(), name=p.name)
                print(f"  사진 폴더: {p.name} -> 대표 사진")
            continue
        m = re.match(r"^(?:사진\s*)?(\d{1,2})\s*번?(?:\s*[-_ .()]\s*\d+\)?)?", stem)
        if m:
            by_num.setdefault(int(m.group(1)), []).append(p)
        else:
            print(f"  [알림] {p.name}: 파일 이름이 번호로 시작하지 않아 어디에 넣을지 몰라 건너뜁니다. (예: 1.jpg, 1-2.jpg)")

    secs = {s.number: s for s in letter.sections}
    for n, paths in sorted(by_num.items()):
        sec = secs.get(n)
        if sec is None:
            print(f"  [알림] {n}번 사진이 있는데 {n}번 소식이 없어 넣지 못했습니다: {', '.join(p.name for p in paths)}")
            continue
        if sec.photos:
            print(f"  [알림] {n}번 소식에는 원고 안에 이미 사진이 있어, 폴더의 {n}번 사진은 쓰지 않았습니다.")
            continue
        sec.photos = [Photo(data=p.read_bytes(), name=p.name) for p in paths]
        print(f"  사진 폴더: {', '.join(p.name for p in paths)} -> {n}번 소식")


def print_summary(letter: Letter) -> None:
    print(f"  제목      : {letter.title}")
    if letter.subtitle or letter.date:
        print(f"  몇월/날짜 : {letter.subtitle or ''} {letter.date or ''}".rstrip())
    if letter.sender or letter.country:
        print("  보내는 분 : " + f"{letter.country} {letter.sender}".strip())
    print(f"  말씀      : {'있음' if letter.verse else '없음'}   인사말: {len(letter.greeting)}문단   대표 사진: {'있음' if letter.cover else '없음'}")
    for s in letter.sections:
        print(f"  {s.number}번 소식 : {s.title or '(제목 없음)'}  - 글 {len(s.paragraphs)}문단, 사진 {len(s.photos)}장")
    n_pray = sum(len(g.items) for g in letter.prayers)
    print(f"  기도제목  : {n_pray}개   마무리: {len(letter.closing)}문단   기본정보: {len(letter.contact)}줄")
    for w in letter.warnings:
        print(f"  [알림] {w}")


def ask_templates(letter: Letter) -> list[int]:
    m = re.search(r"\d+", letter.template or "")
    if m and int(m.group()) in BY_NO:
        n = int(m.group())
        print(f"  원고에 적힌 템플릿: {n}번 ({BY_NO[n]['name']})")
        return [n]
    if letter.template and "전부" in letter.template:
        return [t["no"] for t in TEMPLATES]
    print()
    print("  템플릿 목록 (모양은 '템플릿 미리보기' 폴더에서 볼 수 있어요)")
    for i in range(0, len(TEMPLATES), 4):
        print("   " + "   ".join(f"{t['no']:>2}. {t['name']:<9}" for t in TEMPLATES[i:i + 4]))
    if not sys.stdin or not sys.stdin.isatty():
        print(f"  (입력 창이 없어 {len(TEMPLATES)}개를 모두 만듭니다)")
        return [t["no"] for t in TEMPLATES]
    while True:
        try:
            ans = input(f"\n  템플릿 번호를 입력하세요 (여러 개는 1,5,7 / 엔터만 누르면 {len(TEMPLATES)}개 전부): ").strip()
        except EOFError:
            ans = ""
        if not ans:
            return [t["no"] for t in TEMPLATES]
        nums = [int(x) for x in re.findall(r"\d+", ans)]
        bad = [x for x in nums if x not in BY_NO]
        if nums and not bad:
            return nums
        print(f"  1~{len(TEMPLATES)} 사이 번호로 다시 입력해 주세요.")


def make_overview(results: list[tuple[int, list[Path]]], out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    def font(sz):
        for f in ("C:/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/malgun.ttf",
                  "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "/System/Library/Fonts/AppleSDGothicNeo.ttc"):
            try:
                return ImageFont.truetype(f, sz)
            except OSError:
                pass
        return ImageFont.load_default()

    tw, th = 330, int(330 * 297 / 210)
    cols = 5
    rows = (len(results) + cols - 1) // cols
    pad, lab = 20, 40
    big = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad), "#eef1ee")
    d = ImageDraw.Draw(big)
    for i, (no, jpgs) in enumerate(results):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + lab + pad)
        big.paste(Image.open(jpgs[0]).resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x, y + 6), f"{no:02d}  {BY_NO[no]['name']}  ({len(jpgs)}쪽)", fill="#1f1f1f", font=font(22))
    big.save(out, quality=86)


def process(doc: Path, browser: str | None) -> bool:
    print("=" * 60)
    print(f" 원고: {doc.name}")
    print("=" * 60)
    letter = read_letter(doc)
    folder_photos(letter)
    load_basic_info(letter)
    print_summary(letter)
    if not (letter.sections or letter.greeting):
        print("  [오류] 원고에서 내용을 찾지 못했습니다. '작성양식.docx' 를 참고해 주세요.")
        return False

    nos = ask_templates(letter)
    name = safe_name(doc.stem)
    out_dir = OUTPUT / name
    work = out_dir / "_html(수정·인쇄용)"
    jpg_dir = out_dir / "JPG(카톡·SNS용)"
    out_dir.mkdir(parents=True, exist_ok=True)
    print()
    if not browser:
        print("  [오류] PDF 를 만들 Microsoft Edge 또는 Chrome 을 찾지 못했습니다.")
        print("         대신 HTML 파일만 만듭니다. 더블클릭해서 열고 Ctrl+P -> 'PDF로 저장' 하세요.")
    results = []
    prog = Progress(len(nos) * 3 + (1 if len(nos) > 1 else 0))
    prog.draw("준비 중")
    for i, no in enumerate(nos, 1):
        t = BY_NO[no]
        label = f"{no:02d}_{t['name']}"
        head = f"[{i}/{len(nos)}] {t['name']}"
        try:
            prog.draw(f"{head} - 디자인")
            html = build_html(letter, no, work)
            prog.step(f"{head} - PDF 만드는 중")
            if not browser:
                prog.step("", 2)
                print(f"  [{i}/{len(nos)}] 템플릿 {label}: HTML 완료 ({html.name})")
                continue
            pdf = out_dir / f"{name}_{label}.pdf"
            html_to_pdf(browser, html, pdf)
            prog.step(f"{head} - 그림(JPG) 만드는 중")
            jpgs = pdf_to_jpgs(pdf, jpg_dir, f"{name}_{label}")
            prog.step(f"{head} - 완료")
            results.append((no, jpgs))
            n = len(jpgs)
            note = ""
            if n > MAX_PAGES:
                note = f"  ※ 글이 많아 {MAX_PAGES}쪽을 넘었습니다. 글을 조금 줄이면 {MAX_PAGES}쪽 안에 들어가요."
            print(f"  [{i}/{len(nos)}] 템플릿 {label}: 완료 ({n}쪽){note}")
        except Exception as e:
            done_units = i * 3 - prog.done
            if done_units > 0:
                prog.step("", done_units)
            print(f"  [{i}/{len(nos)}] 템플릿 {label}: 실패\n    [오류] {type(e).__name__}: {e}")
    if len(results) > 1:
        ov = out_dir / f"{name}_한눈에비교.jpg"
        prog.draw("비교 이미지 만드는 중")
        make_overview(results, ov)
        prog.step("완료")
        prog.finish()
        print(f"\n  여러 템플릿을 한 장에 모은 비교 이미지: {ov.name}")
    prog.done = prog.total
    prog.draw("완료")
    prog.finish()
    print(f"  [{'■' * 20}] 100%  완료")
    print(f"\n  결과 폴더: {out_dir}")
    return bool(results) or not browser


def main() -> int:
    INPUT.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True)
    sys.stdout = Tee(sys.stdout, BASE / "log.txt")
    sys.stderr = sys.stdout

    docs = sorted(p for p in INPUT.iterdir()
                  if p.is_file() and p.suffix.lower() in DOC_EXTS and not p.name.startswith(("~$", ".")))
    if not docs:
        print("[오류] input 폴더에 원고가 없습니다.")
        print(f"       {INPUT}")
        print("       Word(.docx) 또는 한글(.hwpx / .hwp) 원고를 넣고 다시 실행해 주세요.")
        print("       처음이라면 '작성양식.docx' 를 복사해서 채워 쓰면 가장 정확합니다.")
        return 1
    browser = find_browser()
    print(f"[점검] PDF 만들 브라우저: {browser or '없음'}")
    print(f"[점검] 원고 {len(docs)}개: {', '.join(d.name for d in docs)}\n")

    ok = 0
    for doc in docs:
        try:
            ok += bool(process(doc, browser))
        except Exception as e:
            print(f"\n  [오류] {doc.name} 처리 중 문제가 생겼습니다: {type(e).__name__}: {e}")
            if doc.suffix.lower() == ".hwp":
                print("         한글에서 '다른 이름으로 저장' -> .hwpx 또는 .docx 로 저장한 뒤 다시 해 보세요.")
            traceback.print_exc(file=sys.stdout)
        print()
    print("=" * 60)
    print(f" 완료: 원고 {len(docs)}개 중 {ok}개 성공. output 폴더를 확인하세요.")
    print(" 기록 파일: log.txt")
    print("=" * 60)
    if os.name == "nt" and ok:
        try:
            os.startfile(str(OUTPUT))  # 결과 폴더 열기
        except Exception:
            pass
    return 0 if ok == len(docs) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("\n[오류] 예상치 못한 문제로 멈췄습니다. 아래 내용을 그대로 알려주세요:\n")
        traceback.print_exc(file=sys.stdout)
        sys.exit(1)
