"""
편지지 꾸밈용 스티커 (SVG).

색은 템플릿의 --st1(주색) --st2(보조색) --st3(포인트색) 을 따라가고,
흰 테두리를 둘러 진짜 스티커처럼 보이게 합니다.
"""

from __future__ import annotations

import math


def _f(var: str, extra: str = "") -> str:
    return f'style="fill:var({var}){";" + extra if extra else ""}"'


def _star_points(cx, cy, R, r, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        rad = R if i % 2 == 0 else r
        a = math.radians(rot + i * 180 / n)
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return " ".join(pts)


HL = 'style="fill:#fff;opacity:.45"'  # 반짝이는 하이라이트

SHAPES = {
    "heart": f'<path {_f("--st1")} d="M50 90C19 67 5 51 5 32 5 17 17 7 30 7c9 0 16 5 20 12 4-7 11-12 20-12 13 0 25 10 25 25 0 19-14 35-45 58z"/>'
             f'<ellipse {HL} cx="28" cy="27" rx="9" ry="6" transform="rotate(-30 28 27)"/>',
    "star": f'<polygon {_f("--st3")} points="{_star_points(50, 54, 47, 21)}"/>'
            f'<ellipse {HL} cx="40" cy="40" rx="6" ry="4" transform="rotate(-30 40 40)"/>',
    "sparkle": f'<path {_f("--st3")} d="M50 3Q55 45 97 50 55 55 50 97 45 55 3 50 45 45 50 3z"/>',
    "flower": "".join(
        f'<circle {_f("--st1")} cx="{50 + 25 * math.cos(math.radians(-90 + k * 72)):.1f}" '
        f'cy="{50 + 25 * math.sin(math.radians(-90 + k * 72)):.1f}" r="20"/>' for k in range(5))
        + f'<circle {_f("--st3")} cx="50" cy="50" r="14"/><circle {HL} cx="45" cy="45" r="4"/>',
    "leaf": f'<path {_f("--st2")} d="M47 97c-2-25 0-55 8-88l5 1c-7 32-9 61-7 87z"/>'
            f'<path {_f("--st2")} d="M53 30C35 30 20 20 14 6c18-2 34 6 39 24z"/>'
            f'<path {_f("--st2")} d="M55 48c16-4 30-18 33-34-19 1-33 14-33 34z"/>'
            f'<path {_f("--st2")} d="M51 66C35 68 19 60 10 46c17-4 34 3 41 20z"/>'
            f'<path {_f("--st2")} d="M53 82c15-6 26-20 27-35-17 3-28 17-27 35z"/>',
    "sun": "".join(
        f'<rect {_f("--st3")} x="46" y="1" width="8" height="18" rx="4" transform="rotate({k * 45} 50 50)"/>' for k in range(8))
        + f'<circle {_f("--st3")} cx="50" cy="50" r="26"/><circle {HL} cx="41" cy="41" r="7"/>',
    "cloud": f'<path {_f("--st2")} d="M24 80C12 80 4 71 4 61c0-10 8-18 18-19 2-15 15-26 30-26 13 0 24 8 28 20 10 1 17 9 17 19 0 14-10 25-23 25z"/>'
             f'<ellipse {HL} cx="38" cy="38" rx="10" ry="6" transform="rotate(-20 38 38)"/>',
    "plane": f'<path {_f("--st1")} d="M4 45 96 8 62 92 47 62z"/>'
             f'<path {_f("--st2")} d="M47 62 96 8 40 74z"/>',
    "envelope": f'<rect {_f("--st2")} x="6" y="22" width="88" height="60" rx="7"/>'
                f'<path {_f("--st1")} d="M8 26 50 58 92 26 88 22H12z"/>'
                f'<path {_f("--st3")} d="M50 72c-9-6-13-11-13-16 0-4 3-7 7-7 3 0 5 2 6 4 1-2 3-4 6-4 4 0 7 3 7 7 0 5-4 10-13 16z"/>',
    "cross": f'<rect {_f("--st1")} x="40" y="4" width="20" height="92" rx="6"/>'
             f'<rect {_f("--st1")} x="16" y="26" width="68" height="20" rx="6"/>'
             f'<rect {HL} x="44" y="9" width="5" height="30" rx="2.5"/>',
    "tree": f'<rect {_f("--st1")} x="43" y="78" width="14" height="18" rx="3"/>'
            f'<path {_f("--st2")} d="M50 14 84 82H16z"/><path {_f("--st2")} d="M50 8 76 52H24z"/>'
            f'<polygon {_f("--st3")} points="{_star_points(50, 12, 12, 5)}"/>'
            f'<circle style="fill:var(--st1)" cx="40" cy="62" r="4"/><circle style="fill:var(--st3)" cx="60" cy="70" r="4"/>'
            f'<circle style="fill:var(--st3)" cx="52" cy="42" r="3.5"/>',
    "snow": "".join(
        f'<g transform="rotate({k * 60} 50 50)"><rect {_f("--st2")} x="46" y="4" width="8" height="92" rx="4"/>'
        f'<rect {_f("--st2")} x="46" y="10" width="7" height="22" rx="3.5" transform="rotate(40 50 22)"/>'
        f'<rect {_f("--st2")} x="47" y="10" width="7" height="22" rx="3.5" transform="rotate(-40 50 22)"/></g>' for k in range(3)),
    "bird": f'<path {_f("--st1")} d="M14 58c0-20 16-34 36-34 14 0 24 7 30 16l16-4-10 12c2 20-14 36-38 36-20 0-34-10-34-26z"/>'
            f'<path {_f("--st2")} d="M30 56c10-12 26-14 36-8-6 14-22 22-36 8z"/>'
            f'<circle style="fill:#333" cx="68" cy="40" r="3.4"/>',
    "egg": f'<path {_f("--st2")} d="M50 5C71 5 86 37 86 61 86 81 70 95 50 95 30 95 14 81 14 61 14 37 29 5 50 5z"/>'
           f'<path {_f("--st1")} d="M16 50 26 43 36 50 46 43 56 50 66 43 76 50 85 44 86 57 76 64 66 57 56 64 46 57 36 64 26 57 15 64z"/>'
           f'<circle {_f("--st3")} cx="38" cy="28" r="5"/><circle {_f("--st3")} cx="60" cy="24" r="4"/>'
           f'<circle {_f("--st3")} cx="34" cy="80" r="4.5"/><circle {_f("--st3")} cx="58" cy="83" r="5"/><circle {_f("--st3")} cx="74" cy="75" r="3.5"/>',
    "wheat": f'<rect {_f("--st1")} x="47.5" y="30" width="5" height="66" rx="2.5"/>'
             + "".join(f'<ellipse {_f("--st3")} cx="{50 + side * 9}" cy="{14 + k * 12}" rx="6" ry="10" '
                       f'transform="rotate({side * 28} {50 + side * 9} {14 + k * 12})"/>'
                       for k in range(4) for side in (-1, 1))
             + f'<ellipse {_f("--st3")} cx="50" cy="8" rx="5.5" ry="9"/>',
    "maple": f'<rect {_f("--st1")} x="47" y="62" width="6" height="34" rx="3"/>'
             f'<polygon {_f("--st1")} points="{_star_points(50, 46, 46, 22, n=5)}"/>'
             f'<polygon {_f("--st1")} points="{_star_points(50, 46, 34, 26, n=10, rot=-72)}"/>'
             f'<path style="fill:#fff;opacity:.35" d="M49 18h2v50h-2z"/>',
    "acacia": f'<path {_f("--st1")} d="M46 96c2-18 2-34 0-48l-14-16 4-3 13 14 2-12 4 1-2 14 13-15 4 3-16 19c-1 14-1 29 1 43z"/>'
              f'<ellipse {_f("--st2")} cx="50" cy="26" rx="46" ry="13"/>'
              f'<ellipse {_f("--st2")} cx="30" cy="34" rx="20" ry="8"/><ellipse {_f("--st2")} cx="72" cy="33" rx="22" ry="8"/>',
    "baobab": f'<path {_f("--st1")} d="M30 96c4-16 6-34 6-52 0-6-6-14-14-20l4-4 12 12c0-6-2-14-4-20h6l3 18 6-22h6l-2 22 8-16 5 3-9 19c8-6 14-12 18-18l4 4c-6 8-14 16-18 26 0 18 2 34 6 48z"/>'
              f'<circle {_f("--st2")} cx="18" cy="20" r="11"/><circle {_f("--st2")} cx="40" cy="8" r="9"/>'
              f'<circle {_f("--st2")} cx="62" cy="10" r="10"/><circle {_f("--st2")} cx="84" cy="22" r="11"/>',
    "drop": f'<path {_f("--st1")} d="M50 4C46 14 16 44 16 64a34 34 0 0 0 68 0C84 44 54 14 50 4z"/>'
            f'<ellipse {HL} cx="36" cy="62" rx="6" ry="11" transform="rotate(20 36 62)"/>',
}


def sticker(name: str, cls: str) -> str:
    body = SHAPES[name]
    gid = f"stk-{name}"
    return (f'<svg class="stk {cls}" viewBox="-8 -8 116 116" aria-hidden="true">'
            f'<defs><g id="{gid}">{body}</g></defs>'
            f'<use href="#{gid}" style="stroke:#fff;stroke-width:12;stroke-linejoin:round;stroke-linecap:round"/>'
            f'<use href="#{gid}"/></svg>')


def deco(names: list[str], first: bool) -> str:
    """첫 쪽: 오른쪽 위에 큰 스티커 하나 / 다음 쪽: 위 모서리에 작은 스티커 하나 (쪽마다 번갈아)"""
    if not names:
        return ""
    if first:
        return sticker(names[0], "s-tr big")
    a = names[1] if len(names) > 1 else names[0]
    b = names[2] if len(names) > 2 else a
    return sticker(a, "s-tr pg-a") + sticker(b, "s-tr pg-b")
