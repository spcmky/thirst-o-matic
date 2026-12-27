#!/usr/bin/env python3
"""Build the step-by-step tutorials as PDFs (US Letter), one per job, next to this file.

Needs Google Chrome. Run from the enclosure project so the box sizes can be read:
    cd enclosure && uv run python ../docs/tutorials/build.py          # all of them
    cd enclosure && uv run python ../docs/tutorials/build.py 01 03    # only these
"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import write_pdf  # noqa: E402

MODULES = ["t00_skills", "t01_main_board", "t02_lid_board", "t03_panel", "t04_mount", "t05_power",
           "t06_signals", "t07_lid", "t08_speaker", "t09_first_power", "t10_gx12", "t11_12v_input"]

if __name__ == "__main__":
    want = sys.argv[1:]
    for name in MODULES:
        if want and not any(name[1:].startswith(w) for w in want):
            continue
        if not (HERE / f"{name}.py").exists():
            continue
        m = importlib.import_module(name)
        write_pdf(m.NAME, m.TITLE, m.sections())
