"""
필요한 프로그램(파이썬 패키지)이 있는지 확인하고, 없으면 설치합니다.
설치하는 동안 ■■■□□□ 45% 막대로 진행 상황을 보여 줍니다.
(이 파일은 파이썬 기본 기능만 써서, 아무것도 없는 컴퓨터에서도 돌아갑니다)
"""

from __future__ import annotations

import re
import subprocess
import sys
from importlib import metadata
from pathlib import Path

BASE = Path(__file__).resolve().parent

# (설치 이름, 화면에 보일 설명)
NICE = {
    "python-docx": "Word 원고 읽기",
    "olefile": "한글(HWP) 원고 읽기",
    "pillow": "사진 처리",
    "pymupdf": "PDF -> JPG 변환",
}


def bar(frac: float, label: str = "") -> None:
    frac = max(0.0, min(1.0, frac))
    pct = int(frac * 100)
    fill = pct // 5
    text = f"  [{'■' * fill}{'□' * (20 - fill)}] {pct:3d}%  {label}"[:72]
    sys.stdout.write("\r" + " " * 78 + "\r" + text)
    sys.stdout.flush()


def end_bar() -> None:
    sys.stdout.write("\n")
    sys.stdout.flush()


def vtuple(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def read_requirements() -> list[tuple[str, str, list[tuple[str, str]]]]:
    """[(줄 전체, 이름, [(연산자, 버전)...])]"""
    reqs = []
    for ln in (BASE / "requirements.txt").read_text(encoding="utf-8").splitlines():
        ln = ln.split("#")[0].strip()
        if not ln:
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*(.*)$", ln)
        name, rest = m.group(1), m.group(2)
        conds = re.findall(r"(>=|<=|==|<|>)\s*([0-9][0-9.]*)", rest)
        reqs.append((ln, name, conds))
    return reqs


def satisfied(name: str, conds) -> bool:
    try:
        ver = metadata.version(name)
    except metadata.PackageNotFoundError:
        return False
    v = vtuple(ver)
    for op, want in conds:
        w = vtuple(want)
        ok = {"<": v < w, "<=": v <= w, ">": v > w, ">=": v >= w, "==": v[:len(w)] == w}[op]
        if not ok:
            return False
    return True


def pip_install(spec: str, idx: int, total: int, label: str) -> tuple[bool, str]:
    """pip 로 하나 설치. 다운로드 진행률을 읽어 전체 막대에 반영합니다."""
    base = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-input"]
    for extra in (["--progress-bar", "raw"], []):
        cmd = base + extra + [spec]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace", bufsize=1)
        lines = []
        frac = 0.0
        for ln in p.stdout:
            lines.append(ln)
            m = re.search(r"Progress\s+(\d+)\s+of\s+(\d+)", ln)
            if m and int(m.group(2)) > 0:
                frac = int(m.group(1)) / int(m.group(2))
                bar((idx + 0.9 * frac) / total, f"{label} 받는 중")
            elif ln.startswith("Collecting") or ln.startswith("Downloading"):
                bar((idx + 0.05) / total, f"{label} 준비 중")
            elif ln.startswith("Installing"):
                bar((idx + 0.92) / total, f"{label} 설치 중")
        p.wait()
        out = "".join(lines)
        if p.returncode == 0:
            return True, out
        if extra and ("progress-bar" in out or "invalid choice" in out):
            continue  # 옛날 pip: 진행률 옵션 없이 다시
        return False, out
    return False, ""


def main() -> int:
    reqs = read_requirements()
    need = [(ln, name) for ln, name, conds in reqs if not satisfied(name, conds)]
    if not need:
        print("  필요한 프로그램이 모두 준비되어 있습니다.")
        return 0

    print(f"  설치할 프로그램 {len(need)}개: " + ", ".join(NICE.get(n.lower(), n) for _, n in need))
    print("  (처음 한 번만 설치합니다. 인터넷 속도에 따라 몇 분 걸릴 수 있어요)")
    failed = []
    for i, (spec, name) in enumerate(need):
        label = f"[{i + 1}/{len(need)}] {NICE.get(name.lower(), name)}"
        bar(i / len(need), f"{label} 준비 중")
        ok, out = pip_install(spec, i, len(need), label)
        if not ok:
            end_bar()
            print(f"  [오류] {name} 설치 실패. pip 메시지 마지막 부분:")
            for ln in out.strip().splitlines()[-8:]:
                print("     " + ln)
            failed.append(name)
    bar(1.0, "설치 완료" if not failed else "일부 실패")
    end_bar()
    if failed:
        print()
        print("  [오류] 설치하지 못한 프로그램: " + ", ".join(failed))
        print("         인터넷 연결을 확인하고 다시 실행해 주세요.")
        print("         회사 보안 프로그램이 막는 경우도 있습니다.")
        return 1
    print("  설치가 끝났습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
