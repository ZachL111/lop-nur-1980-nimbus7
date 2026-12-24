"""Build paper/paper.pdf from paper/paper.typ."""
import pathlib

import typst

ROOT = pathlib.Path(__file__).resolve().parent.parent
typst.compile(str(ROOT / "paper" / "paper.typ"), output=str(ROOT / "paper" / "paper.pdf"), root=str(ROOT), ignore_system_fonts=True)
print("paper/paper.pdf", (ROOT / "paper" / "paper.pdf").stat().st_size, "bytes")
