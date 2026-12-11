"""Assemble index.html à partir de index.src.html et des chemins générés."""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "index.src.html").read_text()
clip = (root / "marques" / "_clip-p1.txt").read_text().strip()
(root / "index.html").write_text(src.replace("{{CLIP1}}", clip))
print("index.html écrit")
