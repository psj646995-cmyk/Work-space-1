"""개발용: 검토/배포용 'B_기도편지 디자인 프로그램.zip' 을 저장소 맨 위에 만듭니다.

    python3 prayer-letter/dev/build_zip.py
"""
import zipfile
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
REPO = SRC.parent
TOP = "B_기도편지 디자인 프로그램"
SKIP = {"dev", "__pycache__", ".gitignore", ".gitkeep", "log.txt"}
EMPTY_DIRS = {"input", "output"}

out = REPO / f"{TOP}.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(zipfile.ZipInfo(f"{TOP}/"), "")
    for p in sorted(SRC.rglob("*")):
        rel = p.relative_to(SRC)
        if any(part in SKIP for part in rel.parts):
            continue
        if rel.parts[0] in EMPTY_DIRS:
            if len(rel.parts) == 1:
                z.writestr(zipfile.ZipInfo(f"{TOP}/{rel.as_posix()}/"), "")
            continue
        arc = f"{TOP}/{rel.as_posix()}"
        if p.is_dir():
            z.writestr(zipfile.ZipInfo(arc + "/"), "")
        elif p.suffix == ".txt" and rel.parts[0] != "assets":
            text = p.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\n", "\r\n")
            z.writestr(arc, ("﻿" + text).encode("utf-8"))  # 메모장용
        else:
            z.write(p, arc)
print(out, round(out.stat().st_size / 1e6, 1), "MB")
