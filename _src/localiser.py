#!/usr/bin/env python3
"""Fabrique _APERCU_LOCAL : le site provisoire avec des liens relatifs, qui s'ouvre par double-clic (index.html), sans serveur.

python3 _src/localiser.py   (à lancer après `python3 _src/build.py preview`)
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / '_NOUVEAU_SITE', ROOT / '_APERCU_LOCAL'
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('_headers'))

def cible(u, prefix):
    chemin, frag = (u.split('#', 1) + [''])[:2]
    chemin = chemin.split('?')[0]
    frag = '#' + frag if u.count('#') else ''
    rel = chemin.lstrip('/')
    if rel == '' or rel.endswith('/'):
        rel += 'index.html'
    elif not (OUT / rel).exists() and (OUT / (rel + '.html')).exists():
        rel += '.html'
    return prefix + rel + frag

pat = re.compile(r'''(\b(?:href|src)=)(["'])(/(?!/)[^"']*)\2''')
n = 0
for f in OUT.rglob('*.html'):
    prefix = '../' * len(f.relative_to(OUT).parts[:-1])
    h = f.read_text(encoding='utf-8')
    h2 = pat.sub(lambda m: f'{m.group(1)}{m.group(2)}{cible(m.group(3), prefix)}{m.group(2)}', h)
    # les liens d'un fichier à l'autre : /agents-ia-automatisation -> agents-ia-automatisation.html (fait par cible)
    if h2 != h:
        f.write_text(h2, encoding='utf-8', newline=''); n += 1
css = OUT / 'assets' / 'vivant' / 'vivant.css'
css.write_text(css.read_text(encoding='utf-8').replace('url(/assets/vivant/fonts/', 'url(fonts/'), encoding='utf-8')
(OUT / 'LISEZ-MOI.txt').write_text("Aperçu du site L'Rénov IA Studio (provisoire).\nOuvrir le fichier index.html par double-clic (dans Chrome).\nLe formulaire de contact et les redirections ne fonctionnent qu'une fois le site sur Hostinger.\n", encoding='utf-8')
print(n, 'pages adaptées ->', OUT)
