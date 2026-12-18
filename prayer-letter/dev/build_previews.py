"""개발용: 예시 원고로 템플릿을 모두 만들어 '템플릿 미리보기' 폴더를 채웁니다.

    python3 dev/build_previews.py [작업폴더]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from letter_reader import read_letter  # noqa: E402
from letter_render import build_html, find_browser, html_to_pdf, pdf_to_jpgs  # noqa: E402
from templates import TEMPLATES  # noqa: E402

work = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dev" / "_work"
only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
out = ROOT / "템플릿 미리보기"
out.mkdir(exist_ok=True)

letter = read_letter(ROOT / "예시" / "예시_르완다기도편지.docx")
browser = find_browser()
thumbs = []
for t in TEMPLATES:
    if only and t["no"] not in only:
        continue
    h = build_html(letter, t["no"], work)
    pdf = work / f"t{t['no']:02d}.pdf"
    html_to_pdf(browser, h, pdf)
    jpgs = pdf_to_jpgs(pdf, work / "jpg", f"t{t['no']:02d}", dpi=110)
    # 미리보기: 1쪽 + 2쪽을 나란히
    pages = [Image.open(p) for p in jpgs[:2]]
    W = sum(p.width for p in pages) + 30 * (len(pages) - 1)
    sheet = Image.new("RGB", (W, pages[0].height), "#ffffff")
    x = 0
    for p in pages:
        sheet.paste(p, (x, 0))
        x += p.width + 30
    name = f"{t['no']:02d}_{t['name']}.jpg"
    sheet.save(out / name, quality=85)
    thumbs.append((t, Image.open(jpgs[0])))
    print(name, len(jpgs), "쪽")

if not only:
    # 전체 한눈에 보기 (5 x 4)
    def font(sz):
        for f in ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "C:/Windows/Fonts/malgunbd.ttf"):
            try:
                return ImageFont.truetype(f, sz)
            except OSError:
                pass
        return ImageFont.load_default()

    cols = 6 if len(thumbs) > 20 else 5
    rows = (len(thumbs) + cols - 1) // cols
    tw = 1880 // cols - 24
    th = int(tw * 297 / 210)
    pad, lab = 24, 46
    big = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad + 70), "#eef1ee")
    d = ImageDraw.Draw(big)
    d.text((pad, 22), f"기도편지 템플릿 {len(thumbs)}종  -  번호를 골라 [템플릿 번호] 칸에 적어 주세요", fill="#00693e", font=font(34))
    for i, (t, im) in enumerate(thumbs):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = 70 + pad + r * (th + lab + pad)
        big.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.rectangle([x - 1, y + lab - 1, x + tw, y + lab + th], outline="#c9d3cc")
        d.text((x, y + 6), f"{t['no']:02d}  {t['name']}", fill="#1f1f1f", font=font(24 if cols > 5 else 26))
    big.save(out / "00_전체보기.jpg", quality=86)
    print("00_전체보기.jpg")
