#!/usr/bin/env python3
"""Génère la plaquette d'un domaine (gabarit commun + un fichier de contenu par domaine).

Usage : python3 build_domaine.py content/batiment.json --mode preview|prod --out out/

Module de génération du site : les pages sont légères, la feuille de style, les polices et le logo
sont partagés dans /assets/vivant/. preview = noindex (site provisoire), prod = indexable.
"""
import argparse, base64, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1"
SITE = "https://lrenov-ia.studio"
CALENDLY = "https://calendly.com/laurence-lrenov-ia/30min"

ICONS = {
    "doc": '<path d="M7 3h7l4 4v14H7z"></path><path d="M14 3v4h4M10 12h5M10 16h5"></path>',
    "cal": '<rect x="4" y="5" width="16" height="15" rx="2"></rect><path d="M4 10h16M9 3v4M15 3v4M9 15l2 2 4-4"></path>',
    "chat": '<path d="M4 5h16v11H11l-5 4v-4H4z"></path><path d="M8 9h8M8 12h5"></path>',
    "people": '<circle cx="9" cy="9" r="3"></circle><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"></path><path d="M15.5 6.5a3 3 0 0 1 0 5.6M17 14.5c2 .6 3.2 2.1 3.6 4.5"></path>',
    "case": '<rect x="3" y="8" width="18" height="12" rx="2"></rect><path d="M9 8V5h6v3M3 13h18"></path>',
    "search": '<circle cx="11" cy="11" r="6"></circle><path d="M15.5 15.5 20 20"></path>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.3 7.7-8 9-4.7-1.3-8-4.5-8-9V6z"></path><path d="M9 12l2 2 4-4"></path>',
}

LIENS_SVG = (
    '<svg class="liens" viewBox="0 0 1168 440" preserveAspectRatio="none" aria-hidden="true">'
    + "".join(
        f'<path d="{d}"></path><path class="flux-or" d="{d}"></path>'
        for d in [
            "M584 220 C500 220 505 70 418 70", "M584 220 C520 220 480 220 418 220",
            "M584 220 C500 220 505 370 418 370", "M584 220 C668 220 663 70 750 70",
            "M584 220 C648 220 688 220 750 220", "M584 220 C668 220 663 370 750 370",
        ]
    )
    + "</svg>"
)

MENU_SITE = [
    ("Accueil", "/"), ("Formations", "/formations"),
    ("Agents IA et automatisation", "/agents-ia-automatisation"),
    ("Radar IA", "/radar-ia"), ("À propos", "/a-propos"), ("Contact", "/contact"),
]
MENU_LEGAL = [("Mentions légales", "/mentions-legales"), ("CGV", "/cgv"), ("Confidentialité", "/confidentialite")]

ONGLETS = [
    ("couverture", "Accueil"), ("quotidien", "Votre quotidien"), ("usages", "Ce qu'on peut faire"),
    ("outils", "Les outils"), ("formation", "La formation"), ("contact", "Contact"),
]
LEGAL_NDA = ("SIRET 912 942 869 00013 · Déclaration d'activité enregistrée sous le n° 75331795533 auprès du "
             "préfet de la région Nouvelle-Aquitaine. Cet enregistrement ne vaut pas agrément de l'État.")


def e(s):
    return html.escape(s, quote=False)


def ea(s):
    return html.escape(s, quote=True)


def pastille(ic, i=0):
    return f'<span class="pastille" style="--i:{i}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[ic]}</svg></span>'


def chips(metiers):
    out = '<div class="metiers" role="group" aria-label="Votre métier">'
    for n, m in enumerate(metiers):
        out += (f'<button type="button" class="chip" data-metier="{m["cle"]}" '
                f'aria-pressed="{"true" if n == 0 else "false"}">{e(m["label"])}</button>')
    return out + "</div>"


def bloc_m(metiers, classes, contenu_fn):
    out = ""
    for n, m in enumerate(metiers):
        hid = "" if n == 0 else " hidden"
        out += f'<div class="m corps {classes}" data-m="{m["cle"]}"{hid}>{contenu_fn(m)}</div>'
    return out


# ---------- onglets ----------

def p_couverture(d):
    ch = ""
    for n, m in enumerate(d["metiers"]):
        ch += (f'<div class="anim" style="--i:{n + 2}"><a class="chiffre verre" href="#quotidien" data-aller="quotidien" '
               f'data-metier="{m["cle"]}"><b>{e(m["chiffre"])}</b><span>{e(m["chiffre_p"])}</span></a></div>')
    return (
        '<section class="page" id="couverture"><div class="couv"><div class="anim">'
        f'<div class="pour"><span>Domaine <strong>{e(d["domaine"])}</strong> · {e(d["soustitre"])}</span></div>'
        f'<h1 class="court">{e(d["h1a"])} <span style="white-space:nowrap;font-size:{min(1, 760 / (len(d["h1b"]) * 29.6)):.2f}em">{e(d["h1b"])}</span></h1>'
        f'<p class="accroche">{e(d["accroche"])}</p>' + (f'<p class="heures">{e(d["bandeau"])}</p>' if d.get("bandeau") else "") + (
        '<div class="actions"><button type="button" class="bouton" data-aller="usages">Voir ce qu\'on peut faire</button>'
        f'<a class="bouton contour" href="{CALENDLY}" target="_blank" rel="noopener">Réserver 30 minutes</a></div></div>'
        f'<div class="chiffres">{ch}</div></div>'
        '<div class="signature anim" style="--i:5"><span><em>« Je ne vous apprends pas l\'IA. Je la mets au travail dans '
        'votre métier. »</em> — Laurence Borras</span><span>lrenov-ia.studio</span></div></section>')
    )


def p_quotidien(d):
    def corps(m):
        out = '<div class="colonnes anim"><span>Sur le terrain</span><span>Ce que l\'IA prépare</span></div>'
        for n, s in enumerate(m["situations"]):
            out += (f'<div class="rang anim" style="--i:{n * 2}"><article class="verre situ">{pastille(s["ic"], n)}'
                    f'<div><h3>{e(s["h"])}</h3><p>{e(s["p"])}</p></div></article><div class="lien" style="--i:{n}"></div>'
                    f'<article class="verre dore prep"><p>{e(s["prep"])}</p></article></div>')
        if m.get("aussi"):
            out += '<p class="aussi anim" style="--i:7"><b>Et aussi :</b> ' + " · ".join(e(x) for x in m["aussi"]) + "</p>"
        return out
    return ('<section class="page" id="quotidien" hidden><div class="sur">Votre quotidien</div><h2>Là où le temps part</h2>'
            '<p class="chapo">Quelques situations, parmi beaucoup d\'autres, où l\'IA peut préparer le travail, sans prendre votre place.</p>'
            + chips(d["metiers"]) + bloc_m(d["metiers"], "jour", corps) + "</section>")


def p_usages(d):
    def usage(u, n, i):
        return (f'<div class="anim" style="--i:{i};flex:1;display:flex"><article class="verre usage">{pastille(u["ic"], n)}'
                f'<div><h3>{e(u["h"])}</h3><p>{e(u["p"])}</p></div></article></div>')

    def corps(m):
        g = "".join(usage(u, n, n + 1) for n, u in enumerate(m["usages"][:3]))
        r = "".join(usage(u, n, n + 4) for n, u in enumerate(m["usages"][3:]))
        return ('<div class="hub2"><div class="corps hub">' + LIENS_SVG + f'<div class="pile">{g}</div>'
                '<div class="centre"><div class="anim"><div class="noyau"><b>Vos outils</b><span>construits pour vous</span></div></div></div>'
                f'<div class="pile">{r}</div></div><div class="anim" style="--i:7"><div class="garde verre">{pastille("shield")}'
                f'<span>{e(d["garde"])}</span></div></div></div>')
    return ('<section class="page" id="usages" hidden><div class="sur">Ce qu\'on peut faire</div>'
            '<h2>Ce qu\'on peut faire dans votre métier</h2>'
            '<p class="chapo">Des pistes concrètes, choisies ensemble : vous gardez celles qui comptent pour vous.</p>'
            + chips(d["metiers"]) + bloc_m(d["metiers"], "coffre2", corps) + "</section>")


def p_outils(d):
    def corps(m):
        cards = ""
        for n, o in enumerate(m["outils"]):
            li = "".join(f"<li>{e(x)}</li>" for x in o["li"])
            cards += (f'<div class="anim" style="--i:{n};display:flex"><article class="verre outilc">{pastille(o["ic"], n)}'
                      f'<h3>{e(o["h"])}</h3><p>{e(o["p"])}</p><ul>{li}</ul><p class="gain">{e(o["gain"])}</p></article></div>')
        return (f'<div class="atelier">{cards}</div><div class="voies anim" style="--i:4">'
                '<div class="voie verre"><b>Pendant la formation</b>Vous apprenez à construire vos propres outils, sur vos situations.</div>'
                '<div class="voie verre dore"><b>Pas le temps, ou un outil plus poussé ?</b>Je le construis pour vous, à part de la formation, sur devis.</div></div>')
    return ('<section class="page" id="outils" hidden><div class="sur">Vos outils sur mesure</div><h2>Des outils à votre mesure</h2>'
            '<p class="chapo">Des exemples de ce qui peut être construit, seul ou en équipe : c\'est votre besoin qui décide.</p>'
            + chips(d["metiers"]) + bloc_m(d["metiers"], "deroule", corps) + "</section>")


def offre(o, classes, style, forte=False):
    rows = "".join(
        f'<tr><td>{e(a)}</td><td class="prix{" pt" if c == "pt" else ""}">{e(b)}</td></tr>' for a, b, c in o["rows"])
    li = "".join((f'<li class="sub">{e(x[2:])}</li>' if x.startswith("- ") else f'<li class="sans">{e(x[2:])}</li>' if x.startswith("~ ") else f"<li>{x_li(x)}</li>") for x in o["li"])
    mini = "".join(
        f'<a class="bouton{" contour" if m["c"] else ""} petit" href="{ea(lien_interne(m["u"]))}"{"" if m["u"].startswith(SITE) else " target=_blank rel=noopener"}>{e(m["t"])}</a>'
        for m in o["mini"])
    return (f'<div class="anim" style="{style}display:flex"><div class="offre verre{classes}" style="flex:1">'
            f'<h3>{e(o["titre"])}</h3><p class="sous">{e(o["sous"])}</p><p class="heures alur">{e(o["heures"])}</p>'
            f'<ul>{li}</ul><table><tbody>{rows}</tbody></table><div class="mini">{mini}</div></div></div>')


def lien_interne(u):
    """Les liens vers lrenov-ia.studio deviennent des liens du site (même onglet)."""
    return u[len(SITE):] or "/" if u.startswith(SITE) else u


def x_li(x):
    return e(x)


def p_formation(d):
    f = d["formation"]
    cartes = offre(f["solo"], "", "") + offre(f["equipe"], " dore forte", "--i:2;")
    plus = f.get("plus", [])
    for k, c in enumerate(plus):
        cartes += offre(c, " dore", f"--i:{3 + k};")
    n = 2 + len(plus)
    cl = {2: "", 3: " trois", 4: " quatre"}[n]
    return ('<section class="page" id="formation" hidden><div class="sur">La formation</div><h2>Choisissez votre format</h2>'
            f'<p class="chapo">{e(f["chapo"])}</p><div class="corps deroule"><div style="flex:1;min-height:0">'
            f'<div class="offres{cl}" style="--n:{n}">{cartes}</div></div>'
            f'<p class="finance anim" style="--i:6">{f["note"]}</p></div></section>')


def p_contact(d):
    return (
        '<section class="page" id="contact" hidden><div class="couv"><div class="anim"><div class="sur">La prochaine étape</div>'
        '<h2 class="grand">Parlons de votre activité.</h2><div class="etapes3">'
        '<div class="verre"><i>1</i><span>30 minutes d\'échange sur votre activité et vos priorités</span></div>'
        '<div class="verre"><i>2</i><span>Une proposition adaptée : seul en groupe, ou toute votre équipe</span></div>'
        '<div class="verre"><i>3</i><span>La formation, avec vos propres situations de travail</span></div></div>'
        f'<div class="actions"><a class="bouton" href="{CALENDLY}" target="_blank" rel="noopener">Réserver 30 minutes</a>'
        '<a class="bouton contour" href="mailto:contact@lrenov-ia.studio">M\'écrire</a></div>'
        '<div class="actions bas"><button type="button" class="bouton contour petit" id="partager">Partager à un collègue</button>'
        '<button type="button" class="bouton contour petit" data-imprimer>Résumé PDF</button>'
        f'<a class="bouton contour petit" href="/formations#domaines">Tous les domaines</a></div></div>'
        '<div class="anim" style="--i:3"><div class="fiche verre"><img data-l alt="L\'Rénov IA Studio"><h3>Laurence Borras</h3>'
        '<p>Consultante et formatrice IA</p><p style="margin-top:12px"><strong>06 09 22 57 11</strong><br>contact@lrenov-ia.studio<br>'
        'lrenov-ia.studio<br>35 rue du Maréchal Leclerc<br>33290 Blanquefort</p></div></div></div>'
        f'<div class="legal">{LEGAL_NDA}</div></section>'
    )


def resume(d, logo_tag):
    def g2_liste(champ):
        out = ""
        for m in d["metiers"]:
            li = "".join(f'<li><strong>{e(s["h"])}</strong> : {e(s["prep"])}</li>' for s in m["situations"]) if champ == "q" else \
                 "".join(f'<li><strong>{e(o["h"])}</strong> : {e(o["p"])}</li>' for o in m["outils"])
            out += f'<div class="bloc"><b>{e(m["label"])}</b><ul>{li}</ul></div>'
        return out
    usages = "".join(f'<div class="bloc"><b>{e(m["label"])}</b>{e(" · ".join(u["h"] for u in m["usages"]))}</div>' for m in d["metiers"])
    pied = (f'<div class="pied"><strong>L\'Rénov IA Studio</strong> · Laurence Borras · 35 rue du Maréchal Leclerc, 33290 Blanquefort · '
            f'06 09 22 57 11 · contact@lrenov-ia.studio · lrenov-ia.studio<br>{LEGAL_NDA}</div>')
    f = d["formation"]

    def carte(o, tout=False):
        li = "".join(f"<li>{e(x[2:] if x[:2] in ('- ','~ ') else x)}</li>" for x in o["li"] if tout or (not x.startswith("Pratique") and not x.startswith("Vous repartez")))
        rows = "".join(f'<tr><td>{e(a)}</td><td class="prix">{e(b)}</td></tr>' for a, b, c in o["rows"] if tout or c != "pt" or "FAFCEA" in a or "certifiant" in a)
        return (f'<div class="bloc"><b>{e(o["titre"])}</b>{e(o["sous"])}<br><strong>{e(o["heures"].lstrip("✓ "))}</strong>'
                f'<ul>{li}</ul><table>{rows}</table></div>')
    return (
        f'<div id="resume" aria-hidden="true"><div class="feuille"><div class="bandeau">{logo_tag}<div><div class="tt">{e(d["h1a"])} {e(d["h1b"])}</div>'
        f'<div>Domaine {e(d["domaine"])} · {e(d["soustitre"])}</div></div></div>'
        f'<p>{e(d["accroche"])}<br><strong>{e(d["bandeau_print"])}</strong></p><h2>Votre quotidien, selon votre métier</h2>'
        f'<div class="g2">{g2_liste("q")}</div><h2>Ce qu\'on peut faire</h2><div class="g2">{usages}</div>'
        f'<div class="garde">{e(d["garde"])}</div>{pied}</div>'
        f'<div class="feuille"><div class="bandeau">{logo_tag}<div><div class="tt">Outils et formation</div><div>Domaine {e(d["domaine"])} · prix nets</div></div></div>'
        f'<h2>Des outils sur mesure</h2><div class="g2">{g2_liste("o")}</div>'
        '<p style="margin-top:2mm">Construits en formation, ou par mes soins, à part de la formation et sur devis.</p>'
        f'<h2>La formation</h2><div class="g2">{carte(f["solo"])}{carte(f["equipe"])}{"".join(carte(c, True) for c in f.get("plus", []))}</div>'
        f'<p style="margin-top:3mm;font-size:8pt">{e(f["note_print"])}</p><h2>La prochaine étape</h2>'
        '<p>30 minutes d\'échange sur votre activité et vos priorités, puis une proposition adaptée : seul en groupe, ou toute votre équipe.<br>'
        f'<strong>Prendre rendez-vous : calendly.com/laurence-lrenov-ia/30min</strong> · Dates du Pass : lrenov-ia.studio/pass-ia-360</p>{pied}</div></div>'
    )


def piedsite():
    haut = "".join(f'<a href="{u}">{e(t)}</a>' for t, u in MENU_SITE)
    bas = "".join(f'<a href="{u}">{e(t)}</a>' for t, u in MENU_LEGAL)
    return f'<div class="piedsite" role="navigation" aria-label="Menu du site"><div>{haut}</div><div>{bas}</div></div>'


# ---------- script ----------

def script(d):
    cles = json.dumps([m["cle"] for m in d["metiers"]])
    txt = json.dumps(d["share_txt"], ensure_ascii=False)
    return """<script>
(function(){
var $=function(s){return document.querySelector(s)};
var CLES=%s;
function metier(k){
  if(CLES.indexOf(k)<0) return;
  document.querySelectorAll('.m').forEach(function(e){e.hidden=e.dataset.m!==k});
  document.querySelectorAll('.chip').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.metier===k)});
}
function aller(id,maj){
  document.querySelectorAll('nav button').forEach(function(b){b.setAttribute('aria-selected',b.dataset.p===id)});
  document.querySelectorAll('.page').forEach(function(p){p.hidden=p.id!==id});
  window.scrollTo(0,0);
  if(maj!==false){try{history.replaceState(null,'',(id==='couverture'?location.pathname+location.search:location.search+'#'+id))}catch(e){}}
}
document.addEventListener('click',function(ev){
  var t=ev.target.closest('[data-p],[data-aller],[data-imprimer],[data-metier]');if(!t) return;
  if(t.dataset.metier) metier(t.dataset.metier);
  if(t.hasAttribute('data-imprimer')) window.print();
  else if(t.dataset.p||t.dataset.aller){ev.preventDefault();aller(t.dataset.p||t.dataset.aller)}
});
document.addEventListener('pointermove',function(ev){
  var c=ev.target.closest&&ev.target.closest('.verre');if(!c) return;
  var q=c.getBoundingClientRect();
  c.style.setProperty('--mx',((ev.clientX-q.left)/q.width*100)+'%%');c.style.setProperty('--my',((ev.clientY-q.top)/q.height*100)+'%%');
});
document.addEventListener('keydown',function(ev){
  if(/INPUT|TEXTAREA|SELECT/.test(ev.target.tagName)||(ev.key!=='ArrowRight'&&ev.key!=='ArrowLeft')) return;
  var ids=[].map.call(document.querySelectorAll('nav button'),function(b){return b.dataset.p});
  var i=ids.indexOf($('.page:not([hidden])').id)+(ev.key==='ArrowRight'?1:-1);
  if(ids[i]) aller(ids[i]);
});
function ajuster(){
  var etroit=document.documentElement.clientWidth<820;
  document.body.classList.toggle('etroit',etroit);
  document.documentElement.style.setProperty('--s',etroit?1:Math.min(window.innerWidth/1280,window.innerHeight/720));
}
window.addEventListener('resize',ajuster);ajuster();
try{var qm=new URLSearchParams(location.search).get('m');if(qm) metier(qm)}catch(e){}
var h=location.hash.replace('#','');if(h&&document.getElementById(h)&&document.querySelector('nav [data-p="'+h+'"]')) aller(h,false);
document.querySelectorAll('img[data-l]').forEach(function(i){i.src=$('.barre img.logo').src});
var b=$('#partager');
if(b) b.addEventListener('click',function(){
  var url=$('link[rel=canonical]').href, titre=document.title, txt=%s;
  var fait=function(){var o=b.textContent;b.textContent='Lien copié ✓';setTimeout(function(){b.textContent=o},2500)};
  var copie=function(){
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(fait,function(){fallback()})}else fallback();
  };
  var fallback=function(){var t=document.createElement('textarea');t.value=url;t.style.cssText='position:fixed;opacity:0';document.body.appendChild(t);t.select();try{document.execCommand('copy');fait()}catch(e){window.prompt('Copiez ce lien :',url)}t.remove()};
  if(navigator.share){navigator.share({title:titre,text:txt,url:url}).catch(function(e){if(e&&e.name!=='AbortError') copie()})}else copie();
});
})();
</script>""" % (cles, txt)


# ---------- page ----------

def jsonld(d, canon):
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": canon + "#page", "url": canon, "name": d["title"], "description": d["description"],
             "inLanguage": "fr-FR", "isPartOf": {"@type": "WebSite", "name": "L'Rénov IA Studio", "url": SITE + "/"},
             "breadcrumb": {"@id": canon + "#fil"}},
            {"@type": "BreadcrumbList", "@id": canon + "#fil", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Formations", "item": SITE + "/formations"},
                {"@type": "ListItem", "position": 3, "name": d["domaine"], "item": canon}]},
            {"@type": "Service", "name": d["service"], "serviceType": "Formation professionnelle", "areaServed": "FR",
             "description": d["description"], "url": canon,
             "provider": {"@type": "Organization", "name": "L'Rénov IA Studio", "url": SITE + "/",
                          "telephone": "+33609225711", "email": "contact@lrenov-ia.studio",
                          "address": {"@type": "PostalAddress", "streetAddress": "35 rue du Maréchal Leclerc",
                                      "postalCode": "33290", "addressLocality": "Blanquefort", "addressCountry": "FR"}}},
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False) + "</script>"


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def build(d, mode):
    slug = d["slug"]
    canon = f"{SITE}/domaines/{slug}/"
    og_img = f"{SITE}/assets/vivant/apercu-{slug}.png"
    chemin_css = f"/assets/vivant/vivant.css?v={VERSION}"
    style = ('<link rel="preload" href="/assets/vivant/fonts/lrm-400.woff2" as="font" type="font/woff2" crossorigin>'
             '<link rel="preload" href="/assets/vivant/fonts/lrm-700.woff2" as="font" type="font/woff2" crossorigin>'
             f'<link rel="stylesheet" href="{chemin_css}">')
    logo_src = "/assets/vivant/logo.png"
    robots = ('<meta name="robots" content="noindex,nofollow">' if mode == "preview"
              else '<meta name="robots" content="index,follow,max-image-preview:large">')
    logo_tag = f'<img data-l alt="">'
    head = (
        '<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, minimum-scale=1">\n'
        f'<title>{e(d["title"])}</title>\n<meta name="description" content="{ea(d["description"])}">\n{robots}\n'
        f'<link rel="canonical" href="{canon}">\n'
        '<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="L\'Rénov IA Studio">\n'
        f'<meta property="og:title" content="{ea(d["og_title"])}"><meta property="og:description" content="{ea(d["description"])}">\n'
        f'<meta property="og:url" content="{canon}"><meta property="og:image" content="{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og_img}">\n'
        f'{jsonld(d, canon)}\n{style}\n</head>\n'
    )
    nav = "".join(
        f'<button role="tab" data-p="{i}" aria-selected="{"true" if n == 0 else "false"}">{e(t)}</button>'
        for n, (i, t) in enumerate(ONGLETS))
    ambiance = ('<div class="ambiance" aria-hidden="true"><i></i><i></i><i></i>'
                '<svg viewBox="0 0 200 200"><polygon points="100,5 182,52 182,148 100,195 18,148 18,52"/></svg>'
                '<svg viewBox="0 0 200 200"><polygon points="100,5 182,52 182,148 100,195 18,148 18,52"/></svg>'
                + "".join(f'<b style="left:{l}%;top:{t}%;animation-delay:-{a}s"></b>' for l, t, a in
                          [(8, 70, 1), (19, 92, 6), (33, 55, 3), (47, 96, 8), (58, 64, 2), (71, 88, 9), (83, 52, 5), (93, 80, 7)])
                + "</div>")
    barre = (f'<div class="barre"><img class="logo" src="{logo_src}" alt="L\'Rénov IA Studio"><div class="marque">L\'Rénov<br><span>IA</span> Studio</div>'
             f'<nav role="tablist">{nav}</nav><a class="site" href="/formations#domaines">← Tous les domaines</a></div>')
    pages = ('<div class="pages">' + p_couverture(d) + p_quotidien(d) + p_usages(d) + p_outils(d) + p_formation(d) + p_contact(d) + "</div>")
    body = (f'<body><div class="scene">{ambiance}{barre}{pages}{piedsite()}</div>{resume(d, logo_tag)}{script(d)}</body>\n</html>\n')
    return head + body
