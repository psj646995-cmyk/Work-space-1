"""
편지 내용(Letter) + 템플릿 -> HTML -> PDF / JPG

PDF 는 컴퓨터에 있는 Microsoft Edge(또는 Chrome)를 화면 없이 실행해서 만듭니다.
(Windows 10/11 에는 Edge 가 기본으로 깔려 있습니다)
"""

from __future__ import annotations

import html
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

from letter_reader import Letter, Photo
from stickers import deco as sticker_deco
from templates import BY_NO

BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
MAX_PX = 1800


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


# ---------------------------------------------------------------------------
# 사진 정리
# ---------------------------------------------------------------------------

# 휴대폰 사진의 표준 비율 (가로 4:3, 16:9, 3:2, 정사각형, 세로 3:4, 9:16, 2:3)
STD_RATIOS = (4 / 3, 16 / 9, 3 / 2, 1.0, 3 / 4, 9 / 16, 2 / 3)
SNAP_TOL = 0.08  # 8% 이내로 어긋난 사진만 표준 틀에 맞춤 (가장자리를 아주 조금만 다듬음)


def _snap_ratio(im):
    """비율이 표준 비율과 거의 같으면 가운데 기준으로 살짝 다듬어 정확한 표준 틀로 맞춥니다.
    파노라마·캡처 화면처럼 특이한 비율은 그대로 둡니다 (잘리지 않음)."""
    r = im.width / im.height
    best = min(STD_RATIOS, key=lambda t: abs(r / t - 1))
    off = abs(r / best - 1)
    if off < 0.005 or off > SNAP_TOL:
        return im
    if r > best:  # 너무 넓음 → 좌우를 조금
        w = round(im.height * best)
        x = (im.width - w) // 2
        return im.crop((x, 0, x + w, im.height))
    h = round(im.width / best)
    y = (im.height - h) // 2
    return im.crop((0, y, im.width, y + h))


def save_photo(ph: Photo, dest: Path) -> tuple[str, int, int]:
    """사진을 회전 보정 + 크기 줄여 저장하고 (가로/세로 구분 l/p/s, 폭, 높이)를 돌려줍니다."""
    im = Image.open(io.BytesIO(ph.data))
    im = ImageOps.exif_transpose(im)
    if im.mode not in ("RGB", "L"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    im = im.convert("RGB")
    im = _snap_ratio(im)
    im.thumbnail((MAX_PX, MAX_PX), Image.LANCZOS)
    im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
    r = im.width / im.height
    return ("l" if r > 1.15 else ("p" if r < 0.87 else "s")), im.width, im.height


def _img(src: str, w: int, h: int) -> str:
    return f'<img src="{src}" width="{w}" height="{h}" alt="">'


def _cover_frame(cover) -> str:
    """대표 사진: 틀이 사진 모양을 그대로 따라가므로 잘리지 않습니다."""
    src, ar, cap, w, h = cover
    return f'<div class="frame">{_img(src, w, h)}</div>'


# ---------------------------------------------------------------------------
# HTML 만들기
# ---------------------------------------------------------------------------

def _logo(white: bool = False) -> str:
    return f'<img class="logo" src="assets/logo-{"white" if white else "color"}.svg" alt="기아대책">'


def _sub(letter: Letter) -> str:
    bits = [b for b in (letter.country, letter.sender) if b]
    return " · ".join(bits)


def _issue(letter: Letter) -> str:
    return letter.subtitle or letter.date


def info_pairs(letter: Letter, with_sender: bool) -> list[tuple[str, str]]:
    """기본정보(연락처·계좌 등)를 (이름, 내용) 목록으로"""
    pairs = []
    if with_sender:
        if letter.sender:
            pairs.append(("선교사", letter.sender))
        if letter.country:
            pairs.append(("사역지", letter.country))
    for ln in letter.contact:
        m = re.match(r"^\s*([^:：]{1,14}?)\s*[:：]\s*(.+)$", ln)
        if m:
            pairs.append((m.group(1).strip(), m.group(2).strip()))
        elif ln.strip():
            pairs.append(("", ln.strip()))
    return pairs


def _dl(pairs) -> str:
    return "<dl>" + "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in pairs) + "</dl>"


def info_strip(letter: Letter) -> str:
    pairs = info_pairs(letter, with_sender=False)
    if not pairs:
        return ""
    return f'<div class="info info-strip">{_dl(pairs)}</div>'


def info_box(letter: Letter) -> str:
    pairs = info_pairs(letter, with_sender=True)
    if not letter.contact:
        return ""
    return (f'<div class="blk info info-box"><div><span class="eyebrow">보내는 곳 · 후원 안내</span>{_dl(pairs)}</div>'
            f'{_logo()}</div>')


def build_mast(t: dict, letter: Letter, cover: tuple | None) -> str:
    mast = t["mast"]
    # 가로로 넓은 사진(약 16:10 이상)만 위쪽 가득 채우고, 아니면 기본 머리로 (자르지 않기 위해)
    if mast == "hero" and (not cover or cover[3] / cover[4] < 1.6):
        mast = "classic"
    title, issue, sub = esc(letter.title), esc(_issue(letter)), esc(_sub(letter))
    strip = info_strip(letter) if t["info"] == "first" else ""
    iss = f'<div class="issue">{issue}</div>' if issue else ""
    tag = f'<div class="tag">{esc(t["tag"])}</div>' if t.get("tag") else ""
    subd = f'<div class="sub">{sub}</div>' if sub else ""
    cov = ""
    if cover:
        cap = cover[2]
        cov = f'<figure class="cover" style="--r:{cover[3] / cover[4]:.4f}">{_cover_frame(cover)}{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>'
    if mast == "classic":
        return (f'<header class="mast mast-classic"><div class="mc-top">{_logo()}{iss}</div>'
                f'{tag}<h1>{title}</h1>{subd}{strip}{cov}</header>')
    if mast == "band":
        mbsub = f'<div class="mb-sub sub">{sub}</div>' if sub else ""
        return (f'<header class="mast mast-band"><div class="mb-bar"><div>{iss}{tag}<h1>{title}</h1></div>{_logo(True)}</div>'
                f'{mbsub}{strip}{cov}</header>')
    if mast == "hero":
        return (f'<header class="mast mast-hero">{cov}<div class="mh-row"><div>{iss}{tag}<h1>{title}</h1>{subd}</div>{_logo()}</div>'
                f'{strip}</header>')
    if mast == "center":
        return (f'<header class="mast mast-center">{_logo()}{iss}{tag}<h1>{title}</h1>{subd}<div class="rule"></div>'
                f'{strip}{cov}</header>')
    if mast == "split":
        cls = "" if cover else " nocover"
        return (f'<header class="mast mast-split{cls}"><div class="sp-grid"><div class="sp-txt">{_logo()}'
                f'<div>{iss}{tag}<h1>{title}</h1></div>'
                f'<div class="sp-bottom sub">{sub or "&nbsp;"}</div></div>{cov}</div>{strip}</header>')
    if mast == "news":
        meta_bits = [b for b in (_issue(letter), letter.country, letter.sender) if b]
        meta = "".join(f"<span>{esc(b)}</span>" for b in meta_bits)
        return (f'<header class="mast mast-news"><div class="nw-top"><span class="issue">PRAYER LETTER</span>{_logo()}</div>'
                f'{tag}<h1>{title}</h1><div class="nw-meta">{meta}</div>{strip}{cov}</header>')
    if mast == "air":
        cls = "" if cover else " nocover"
        stamp = f'<div class="stamp" style="--r:{cover[3] / cover[4]:.4f}">{_cover_frame(cover)}</div>' if cover else ""
        return (f'<header class="mast mast-air{cls}"><div class="air-grid"><div>{_logo()}{iss}{tag}<h1>{title}</h1>{subd}</div>'
                f'{stamp}</div>{strip}</header>')
    raise ValueError(mast)


def _paras(ps: list[str], cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<p{c}>{esc(p)}</p>" for p in ps)


def build_blocks(letter: Letter, photos: dict, info_last: bool = True) -> str:
    out = []
    if letter.verse:
        out.append(f'<div class="blk verse">{esc(letter.verse)}</div>')
    if letter.greeting:
        out.append(f'<div class="blk greet" data-split="1"><div class="flow">{_paras(letter.greeting)}</div></div>')
    for i, sec in enumerate(letter.sections):
        figs = photos.get(sec.number, [])
        n = len(figs)
        cls = ["blk", "sec", f"ph-{min(n, 6)}" if n else "nomedia"]
        if i % 2 == 1:
            cls.append("alt")
        if n == 1 and figs[0][1] != "l":
            cls.append("pv")
        media = ""
        if figs:
            sr = sum(w / h for _, _, _, w, h in figs)
            media = '<div class="sec-media" style="--n:%d;--sr:%.4f">%s</div>' % (
                n, sr,
                "".join(
                    f'<figure class="ar-{ar}" style="--r:{w / h:.4f}">{_img(src, w, h)}'
                    f'{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>'
                    for src, ar, cap, w, h in figs
                ),
            )
        head = ""
        if sec.title:
            head = f'<div class="sec-head"><span class="sec-num">STORY {i + 1:02d}</span><h2 class="sec-title">{esc(sec.title)}</h2></div>'
        out.append(f'<section class="{" ".join(cls)}" data-split="1">{head}{media}<div class="flow">{_paras(sec.paragraphs)}</div></section>')
    if letter.prayers:
        items = []
        k = 0
        for g in letter.prayers:
            if g.title:
                items.append(f'<div class="ghead">{esc(g.title)}</div>')
            for it in g.items:
                k += 1
                items.append(f'<div class="pitem"><span class="pn">{k}</span><span class="pt">{esc(it)}</span></div>')
        out.append('<div class="blk prayer" data-split="1"><div class="pr-head"><span class="eyebrow">Prayer</span><h2>함께 기도해 주세요</h2></div>'
                   f'<div class="flow">{"".join(items)}</div></div>')
    sign = ""
    if letter.sender or letter.date:
        who = letter.sender
        if who and not re.search(r"(드림|올림)$", who):
            who = (f"{letter.country}에서 " if letter.country and letter.country not in who else "") + who + " 드림"
        date = f'<span class="d">{esc(letter.date)}</span>' if letter.date else ""
        sign = f'<p class="sign">{date}{esc(who)}</p>'
    if letter.closing or sign:
        out.append(f'<div class="blk closing" data-split="1"><div class="flow">{_paras(letter.closing)}{sign}</div></div>')
    if info_last:
        box = info_box(letter)
        if box:
            out.append(box)
    return "\n".join(out)


def build_html(letter: Letter, tno: int, work: Path) -> Path:
    """work 폴더에 HTML 과 사진/글꼴을 만들고 HTML 경로를 돌려줍니다."""
    t = BY_NO[tno]
    work.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS, work / "assets", dirs_exist_ok=True)
    pdir = work / "photos"
    pdir.mkdir(exist_ok=True)

    photos: dict[int, list] = {}
    for sec in letter.sections:
        for j, ph in enumerate(sec.photos, 1):
            name = f"s{sec.number}_{j}.jpg"
            if not (pdir / name).exists() or not hasattr(ph, "_info"):
                ph._info = save_photo(ph, pdir / name)
            ar, w, h = ph._info
            photos.setdefault(sec.number, []).append((f"photos/{name}", ar, ph.caption, w, h))
    cover = None
    if letter.cover:
        if not hasattr(letter.cover, "_info") or not (pdir / "cover.jpg").exists():
            letter.cover._info = save_photo(letter.cover, pdir / "cover.jpg")
        ar, w, h = letter.cover._info
        cover = ("photos/cover.jpg", ar, letter.cover.caption, w, h)

    root_vars = "".join(f"{k}:{v};" for k, v in t["vars"].items())
    cls = [f"L-{t['layout']}", f"M-{t['motif']}", f"P-{t['pray']}", f"V-{t['verse']}", f"I-{t['info']}", "dens-0"]
    if t.get("zig"):
        cls.append("Z")
    if t.get("cards"):
        cls.append("C")
    if t.get("tape"):
        cls.append("W")
    if t.get("polaroid"):
        cls.append("Pol")
    stk = t.get("stickers") or []
    stk1 = f'<div class="stickers">{sticker_deco(stk, True)}</div>' if stk else ""
    stk2 = f'<div class="stickers">{sticker_deco(stk, False)}</div>' if stk else ""
    fr = [b for b in (esc(letter.title), esc(_issue(letter))) if b]
    fr_html = "".join(f'<span>{b}</span><i class="sep"></i>' for b in fr)
    foot = f'<footer class="foot">{_logo()}<div class="fr">{fr_html}<span class="pno"></span></div></footer>'
    doc = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>{esc(letter.title)} - 템플릿 {tno:02d} {esc(t['name'])}</title>
<link rel="stylesheet" href="assets/base.css">
<style>:root{{{root_vars}}}</style>
</head>
<body class="{' '.join(cls)}">
<div id="src">
{build_blocks(letter, photos, info_last=(t['info'] == 'last' or not info_strip(letter)))}
</div>
<template id="tpl-first"><div class="page"><div class="deco"></div>{build_mast(t, letter, cover)}<main class="body"></main>{foot}{stk1}</div></template>
<template id="tpl-page"><div class="page"><div class="deco"></div><main class="body"></main>{foot}{stk2}</div></template>
<div id="pages"></div>
<script src="assets/paginate.js"></script>
</body></html>
"""
    out = work / f"letter_{tno:02d}.html"
    out.write_text(doc, encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# HTML -> PDF (Edge / Chrome)
# ---------------------------------------------------------------------------

def find_browser() -> str | None:
    cands = []
    if os.name == "nt":
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LocalAppData")):
            if base:
                cands.append(Path(base) / "Microsoft/Edge/Application/msedge.exe")
                cands.append(Path(base) / "Google/Chrome/Application/chrome.exe")
    else:
        for name in ("microsoft-edge", "google-chrome", "chromium", "chromium-browser"):
            p = shutil.which(name)
            if p:
                cands.append(Path(p))
        cands += sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome"))
        cands.append(Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"))
        cands.append(Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"))
    for c in cands:
        if c and c.exists():
            return str(c)
    return None


def html_to_pdf(browser: str, html_path: Path, pdf_path: Path) -> None:
    profile = tempfile.mkdtemp(prefix="prayer_letter_")
    try:
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", "--disable-background-networking", "--disable-component-update", "--disable-sync", f"--user-data-dir={profile}", "--no-pdf-header-footer",
            "--print-to-pdf-no-header", "--virtual-time-budget=30000",
            "--run-all-compositor-stages-before-draw", "--allow-file-access-from-files",
            f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri(),
        ]
        if os.name != "nt" and hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        if pdf_path.exists():
            pdf_path.unlink()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        if not pdf_path.exists() or pdf_path.stat().st_size < 1000:
            raise RuntimeError("브라우저가 PDF 를 만들지 못했습니다.")
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def pdf_to_jpgs(pdf_path: Path, out_dir: Path, stem: str, dpi: int = 150) -> list[Path]:
    import pymupdf

    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))
    paths = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=dpi)
        p = out_dir / f"{stem}_{i}쪽.jpg"
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        im.save(p, "JPEG", quality=90, optimize=True)
        paths.append(p)
    doc.close()
    return paths


def pdf_page_count(pdf_path: Path) -> int:
    import pymupdf

    with pymupdf.open(str(pdf_path)) as d:
        return d.page_count
