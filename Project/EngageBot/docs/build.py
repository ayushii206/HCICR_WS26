"""Rebuild the Checkpoint 2 documents (needs pdflatex, pdftoppm and pypdf).

    python docs/build.py
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
OUT = ROOT / "submission"


def latex(name, workdir):
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                    f"-output-directory={workdir}", f"{name}.tex"],
                   cwd=DOCS, check=True, stdout=subprocess.DEVNULL)
    return Path(workdir) / f"{name}.pdf"


def main():
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as workdir:
        sketch = latex("architecture", workdir)
        shutil.copy(sketch, OUT / "EngageBot_architecture.pdf")
        subprocess.run(["pdftoppm", "-png", "-r", "220", "-singlefile", str(sketch),
                        str(OUT / "EngageBot_architecture")], check=True)
        merged = PdfWriter()
        for part in (ROOT / "HCICR_Project_proposal.pdf", latex("checkpoint2", workdir)):
            merged.append(PdfReader(str(part)))
        with open(OUT / "HCICR_Project_proposal_checkpoint2.pdf", "wb") as handle:
            merged.write(handle)
    print("Written to", OUT)


if __name__ == "__main__":
    main()
