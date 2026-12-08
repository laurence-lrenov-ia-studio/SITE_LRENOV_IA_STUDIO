#!/usr/bin/env python3
"""Génère les images de partage (1200×630) des pages de l'espace formation. À relancer si un titre change.

python3 _src/vivant/apercus.py   (nécessite playwright + Chrome)
"""
import json, os, sys, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import espace, vivant as B
from playwright.sync_api import sync_playwright

HERE = B.HERE
FOND, OR, OR2, BLANC, CREME = "#1a2229", "#d4893a", "#e8aa5c", "#faf8f4", "#f2ead8"


def b64(p):
    return base64.b64encode(open(p, "rb").read()).decode()


def carte(l1, l2, sous):
    faces = "".join(f"@font-face{{font-family:LRM;font-weight:{w};src:url(data:font/woff2;base64,{b64(os.path.join(HERE, 'assets', 'fonts', f'lrm-{w}.woff2'))}) format('woff2')}}" for w in (400, 700))
    logo = "data:image/png;base64," + b64(os.path.join(HERE, "assets", "logo.png"))
    return f"""<html><head><style>{faces}
body{{margin:0;width:1200px;height:630px;background:{FOND};font-family:LRM,sans-serif;position:relative;overflow:hidden}}
.bar{{position:absolute;left:0;top:0;bottom:0;width:14px;background:{OR}}}
.logo{{position:absolute;left:70px;top:58px;display:flex;align-items:center;gap:28px;color:{BLANC};font-weight:700;font-size:32px}}
.logo img{{width:108px}}
h1{{position:absolute;left:70px;top:226px;margin:0;font-size:84px;line-height:1.15;color:{BLANC};font-weight:700}}
h1 span{{display:block;color:{OR2}}}
.sous{{position:absolute;left:70px;top:470px;font-size:27px;color:{CREME}}}
.url{{position:absolute;left:70px;top:560px;font-size:26px;color:{OR};font-weight:700}}
</style></head><body><div class="bar"></div><div class="logo"><img src="{logo}">L'Rénov IA Studio</div>
<h1 style="font-size:{min(84, int(1060 / (max(len(l1), len(l2)) * 0.56)))}px">{l1}<span>{l2}</span></h1><div class="sous">{sous}</div><div class="url">lrenov-ia.studio</div></body></html>"""


def main():
    dest = os.path.join(HERE, "assets", "apercus")
    os.makedirs(dest, exist_ok=True)
    items = [("formations", "L'IA au service", "de votre métier.", "Formation IA par domaine d'activité"),
             ("accueil", "L'IA au service", "de votre activité.", "Formation IA et agents IA pour TPE et indépendants"),
             ("agents-ia-automatisation", "Agents IA et", "automatisation.", "Des outils qui travaillent pendant que vous travaillez")]
    for s in espace.ORDRE:
        d = json.load(open(os.path.join(HERE, "content", s + ".json"), encoding="utf-8"))
        items.append((s, d["h1a"], d["h1b"], d["soustitre"]))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        for slug, l1, l2, sous in items:
            pg.set_content(carte(l1, l2, sous)); pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(dest, f"apercu-{slug}.png"))
            print("ok", slug)
        b.close()


if __name__ == "__main__":
    main()
