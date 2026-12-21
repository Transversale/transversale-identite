"""Télécharge les fontes Google (sous-ensemble latin) dans fonts/ et écrit fonts/fonts.css. À lancer une fois."""
import re, urllib.request, pathlib
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
FAMS = [
 "Shrikhand",
 "Alegreya+Sans:wght@400;700;800",
 "Big+Shoulders+Display:wght@700;900",
 "Archivo:wdth,wght@62..125,100..900",
 "Atkinson+Hyperlegible:wght@400;700",
 "Young+Serif",
]
out = pathlib.Path("fonts"); out.mkdir(exist_ok=True)
css_all = []
for f in FAMS:
    url = f"https://fonts.googleapis.com/css2?family={f}&display=swap"
    css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read().decode()
    for sub, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", css, flags=re.S):
        if sub != "latin": continue
        u = re.search(r"url\((https://[^)]+)\)", block).group(1)
        name = re.sub(r"[^\w]+", "-", re.search(r"font-family: '([^']+)'", block).group(1)).lower()
        w = re.search(r"font-weight: ([\d ]+)", block).group(1).replace(" ", "-")
        fn = f"{name}-{w}-{hash(u) % 10000}.woff2"
        (out / fn).write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA})).read())
        css_all.append(block.replace(u, f"{fn}"))
(out / "fonts.css").write_text("\n".join(css_all))
print(len(css_all), "fontes")
