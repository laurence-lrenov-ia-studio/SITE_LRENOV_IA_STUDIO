#!/usr/bin/env python3
"""Générateur du site L'Rénov IA Studio — aucune dépendance (Python 3.8+).

Utilisation :
  python3 _src/build.py preview   -> génère _NOUVEAU_SITE/ : site complet provisoire (mêmes liens propres que la prod, non indexé)
  python3 _src/build.py hostinger -> génère _A_DEPOSER_HOSTINGER/ : le dossier unique à glisser-déposer sur Hostinger (indexable)
  python3 _src/build.py prod      -> génère les pages à la racine du dépôt (liens propres, prêtes pour Hostinger)

Un seul modèle (en-tête, menu, pied de page) pour toutes les pages : on corrige le menu une fois, pas 35.
Les pages du site sont dans _src/vivant/pagesorig.py (textes du site, design vivant) ; le calendrier dans _src/sessions.json.
"""
import json, re, sys, shutil, datetime, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'vivant'))
import espace  # espace formation vivant : /formations, /domaines/..., /pass-ia-360

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
OUT = {'preview': ROOT / '_NOUVEAU_SITE', 'hostinger': ROOT / '_A_DEPOSER_HOSTINGER'}.get(MODE, ROOT)
SITE = json.loads((SRC / 'site.json').read_text(encoding='utf-8'))
SESS = json.loads((SRC / 'sessions.json').read_text(encoding='utf-8'))
BASE = SITE['base']
TODAY = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date.today()
LEGACY = {'radar-ia', 'mentions-legales', 'cgv', 'confidentialite', 'panorama-ia/'}  # pages conservées hors générateur
MOIS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
JOURS = ['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche']

def url(slug):
    """Lien interne : toujours un lien propre depuis la racine (identique en aperçu et en production)."""
    slug, _, frag = slug.partition('#')
    frag = '#' + frag if frag else ''
    return ('/' if slug in ('', 'index') else '/' + slug) + frag

def canon(slug):
    return BASE + ('/' if slug == 'index' else '/' + slug)

def esc(s): return html.escape(s, quote=True)

def footer():
    y = TODAY.year
    return f'''<footer class="site-footer"><div class="wrap">
  <div class="foot-grid">
    <div><a class="logo" href="{url('index')}">L'Rénov <span>IA Studio</span></a>
      <p style="margin-top:12px">Formation IA, agents IA et automatisations pour les TPE et les indépendants. Blanquefort, Bordeaux, Gironde et à distance.</p></div>
    <div><h4>Formations</h4><ul>
      <li><a href="{url('formations')}">Formations par domaine d'activité</a></li><li><a href="{url('ateliers')}">Ateliers en ligne</a></li>
      <li><a href="{url('pass-ia-360')}">Pass IA 360° et journées</a></li><li><a href="{url('formation-cpf')}">Parcours certifiant CPF</a></li>
      <li><a href="{url('formations-fafcea')}">Parcours individualisé FAFCEA</a></li><li><a href="{url('formation-ia-entreprise')}">Formation sur mesure</a></li>
      <li><a href="{url('financer-sa-formation')}">Financer sa formation</a></li></ul></div>
    <div><h4>Le studio</h4><ul>
      <li><a href="{url('assistant')}">Agents IA &amp; automatisations</a></li><li><a href="{url('radar-ia')}">Radar IA</a></li>
      <li><a href="{url('panorama-ia/')}">Panorama des IA</a></li><li><a href="{url('a-propos')}">À propos</a></li></ul></div>
    <div><h4>Contact</h4><ul>
      <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li><li><a href="tel:{SITE['phone_intl']}">{SITE['phone']}</a></li>
      <li><a href="{SITE['calendly']}" target="_blank" rel="noopener">Rendez-vous de 30 min</a></li>
      <li><a href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn</a> · <a href="{SITE['instagram']}" target="_blank" rel="noopener">Instagram</a></li></ul></div>
  </div>
  <div class="foot-bottom"><span>© {y} L'Rénov IA Studio · {SITE['person']} · SIRET {SITE['siret']}</span>
    <span><a href="{url('mentions-legales')}">Mentions légales</a> · <a href="{url('cgv')}">CGV</a> · <a href="{url('confidentialite')}">Confidentialité</a></span></div>
</div></footer>'''


# ---------- Pages conservées (Radar, Panorama, pages légales, 404) ----------
# Elles gardent leur contenu et leur style, mais reçoivent le même en-tête et le même pied de page.
LEGACY_PAGES = {'radar-ia.html': 'radar-ia', 'mentions-legales.html': 'mentions-legales', 'cgv.html': 'cgv',
                'confidentialite.html': 'confidentialite', '404.html': '', 'panorama-ia/index.html': 'panorama-ia/'}

def abs_url(slug):
    return '/' if slug in ('', 'index') else '/' + slug

def legacy_header(current):
    cur = ' aria-current="page"'
    li = ''.join('<li><a href="%s"%s>%s</a></li>' % (abs_url(s), cur if s == current else '', esc(t)) for s, t in SITE['nav'])
    return ('<!--LR-HEADER--><header class="lrh"><div class="lrh-in">'
            '<a class="lrh-logo" href="/"><img src="/assets/img/logo.png" alt="" width="38" height="38">L\'Rénov <span>IA Studio</span></a>'
            '<button class="lrh-btn" type="button" aria-expanded="false" aria-controls="lrh-menu">Menu</button>'
            f'<div class="lrh-nav" id="lrh-menu" role="navigation" aria-label="Menu principal"><ul>{li}</ul></div>'
            f'<a class="lrh-cta" href="{SITE["calendly"]}" target="_blank" rel="noopener">Prendre rendez-vous</a>'
            '</div></header><!--/LR-HEADER-->')

def legacy_footer():
    f = footer().replace('site-footer', 'lrf').replace('class="wrap"', 'class="lrf-in"').replace('foot-grid', 'lrf-grid') \
                .replace('foot-bottom', 'lrf-bottom').replace('class="logo"', 'class="lrf-logo"')
    f = re.sub(r'href="(?!https?:|mailto:|tel:|/)([^"]*)"', lambda m: 'href="/' + m.group(1).replace('.html', '') + '"', f)
    js = ('<script>(function(){var b=document.querySelector(".lrh-btn"),n=document.getElementById("lrh-menu");'
          'if(b&&n)b.addEventListener("click",function(){var o=n.classList.toggle("open");b.setAttribute("aria-expanded",o)});})();</script>')
    return '<!--LR-FOOTER-->' + f + js + '<!--/LR-FOOTER-->'

LEGACY_HEAD = ('<!--LR-HEAD--><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700&family=DM+Sans:wght@400;500;600&display=swap">'
               '<link rel="stylesheet" href="/assets/chrome.css"><!--/LR-HEAD-->')

def patch_legacy(root):
    done = []
    for rel, slug in LEGACY_PAGES.items():
        p = root / rel
        if not p.exists(): continue
        s = p.read_text(encoding='utf-8')
        nl = '\r\n' if '\r\n' in s else '\n'
        # 1re fois : retirer l'ancien menu, l'ancien pied de page et leurs scripts
        s = re.sub(r'\s*<link rel="stylesheet" href="(?:\.\./)?assets/(?:global-footer|mobile-app|mobile-navigation|home-mobile)\.css">', '', s)
        s = re.sub(r'\s*<script src="(?:\.\./)?assets/(?:mobile-app|home-mobile)\.js" defer></script>', '', s)
        s = re.sub(r'<nav id="mainNav">.*?</nav>', '', s, count=1, flags=re.S)
        s = re.sub(r'<header class="site-header">.*?</header>',
                   '<button class="menu-toggle" type="button" hidden></button><nav id="main-nav" hidden></nav>', s, count=1, flags=re.S)
        s = re.sub(r'<footer class="global-footer">.*?</footer>', '', s, count=1, flags=re.S)
        s = re.sub(r'<script>(?:(?!</script>).){0,700}getElementById\(\'mainNav\'\)(?:(?!</script>).){0,700}</script>', '',
                   s, flags=re.S) if rel != 'radar-ia.html' else s
        # en-tête / pied de page communs (remplacés à chaque génération)
        head = LEGACY_HEAD
        if rel == '404.html':  # page centrée : on empile en-tête, contenu et pied de page
            head = head.replace('<!--/LR-HEAD-->', '<style>html{overflow-x:hidden}body{flex-direction:column;justify-content:flex-start;padding:0;overflow-x:hidden;overflow-y:auto}body>.wrap{margin:64px auto;padding:0 24px}</style><!--/LR-HEAD-->')
        for tag, block, anchor in (('HEAD', head, '</head>'), ('HEADER', legacy_header(slug), None), ('FOOTER', legacy_footer(), '</body>')):
            pat = re.compile(r'<!--LR-%s-->.*?<!--/LR-%s-->' % (tag, tag), re.S)
            if pat.search(s):
                s = pat.sub(lambda m: block, s, count=1)
            elif tag == 'HEADER':
                s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + nl + block, s, count=1)
            else:
                i = s.rfind(anchor); s = s[:i] + block + nl + s[i:]
        p.write_text(s, encoding='utf-8', newline='')
        done.append(rel)
    return done

def main():
    if MODE in ('preview', 'hostinger'):
        shutil.rmtree(OUT, ignore_errors=True)  # dossier reconstruit en entier à chaque fois
    OUT.mkdir(exist_ok=True)
    (OUT / 'assets').mkdir(exist_ok=True)
    for f in ('site.css', 'chrome.css'):  # feuilles de style des pages conservées (Radar, légales, 404)
        shutil.copy(SRC / 'assets' / f, OUT / 'assets' / f)
    if MODE in ('preview', 'hostinger'):  # dossier complet : mêmes fichiers qu'en production, rangés de la même façon
        copier_commun()
    ctx = {'today': TODAY, 'pass_sessions': SESS['pass']['sessions'], 'ateliers': SESS['ateliers'], 'billetweb': SESS['billetweb_general']}
    pages = espace.generer(OUT, 'preview' if MODE == 'preview' else 'prod', ctx)  # toutes les pages vivantes : (url, priorité)
    if MODE == 'prod':
        print('Pages conservées mises à jour :', ', '.join(patch_legacy(ROOT)))
    else:
        print('Pages conservées copiées :', ', '.join(patch_legacy(OUT)))
    # sitemap + robots
    urls = pages + [('/radar-ia', '0.6'), ('/panorama-ia/', '0.5')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u, p in urls: sm += f'  <url><loc>{BASE}{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>{p}</priority></url>\n'
    (OUT / 'sitemap.xml').write_text(sm + '</urlset>\n', encoding='utf-8')
    shutil.copy(SRC / 'llms.txt', OUT / 'llms.txt')
    if MODE == 'hostinger':
        shutil.copy(ROOT / '.htaccess', OUT / '.htaccess')
    if MODE == 'preview':  # le site provisoire ne doit jamais être indexé
        (OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf-8')
        (OUT / '_headers').write_text('/*\n  X-Robots-Tag: noindex, nofollow\n', encoding='utf-8')
    else:
        shutil.copy(SRC / 'robots.txt', OUT / 'robots.txt')
    print(f'{len(pages)} pages générées dans {OUT} (mode {MODE}, date de référence {TODAY})')

def copier_commun():
    """Aperçu : copie ce que les pages conservées et les pages générées utilisent (images, logos, Radar, Panorama, pages légales, 404)."""
    for d in ('image', 'panorama-ia'):
        dst = OUT / d
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(ROOT / d, dst, ignore=shutil.ignore_patterns('*.bak'))
    (OUT / 'assets' / 'img').mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / 'assets' / 'img' / 'logo.png', OUT / 'assets' / 'img' / 'logo.png')
    shutil.copy(ROOT / 'assets' / 'radar-mobile-top.css', OUT / 'assets' / 'radar-mobile-top.css')
    for f in list(ROOT.glob('logo-*')) + [ROOT / n for n in ('panorama.js', 'radar-ia.html', 'mentions-legales.html', 'cgv.html', 'confidentialite.html', '404.html', 'contact.php')]:
        if f.exists(): shutil.copy(f, OUT / f.name)

if __name__ == '__main__':
    main()
