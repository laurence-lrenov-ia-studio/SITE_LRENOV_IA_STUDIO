#!/usr/bin/env python3
"""Espace formation : page /formations (accueil, domaines, contact), pages domaines, pages ressources.

generer(out, mode) écrit dans `out` :
  formations.html · domaines/<slug>/index.html · pass-ia-360.html
  domaines/batiment/parcours-fafcea/index.html · domaines/batiment/formation-entreprise/index.html
  assets/vivant/{vivant.css, fonts/, logo.png, apercu-*.png}
mode : preview (noindex, site provisoire) ou prod (indexable).
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vivant as B

HERE = B.HERE
ORDRE = ["batiment", "immobilier", "assurance-finance", "droit-patrimoine", "communication", "formation", "administratif-pilotage"]

PAGES_RESSOURCES = {
    "pass-ia-360.html": dict(
        sortie="pass-ia-360.html", canon="/pass-ia-360", retour=("/formations", "← Les formations"),
        titre="Pass IA 360° : formation IA en petit groupe | L'Rénov IA Studio", nom="Pass IA 360°",
        fil=[("Formations", "/formations")],
        desc="Pass IA 360° : 3 journées de formation IA en petit groupe (6 personnes maximum), 690 € net par jour. Dates 2027 et inscription en ligne."),
    "parcours-fafcea.html": dict(
        sortie="domaines/batiment/parcours-fafcea/index.html", canon="/domaines/batiment/parcours-fafcea/", retour=("/domaines/batiment/", "← Bâtiment"),
        titre="Parcours FAFCEA : formation IA pour artisans du bâtiment | L'Rénov IA Studio", nom="Parcours FAFCEA",
        fil=[("Formations", "/formations"), ("Bâtiment", "/domaines/batiment/")],
        desc="Parcours FAFCEA pour les artisans du bâtiment : 40 heures de formation IA en 2 thèmes de 20 heures, prise en charge estimée selon votre contribution."),
    "formation-sur-mesure.html": dict(
        sortie="domaines/batiment/formation-entreprise/index.html", canon="/domaines/batiment/formation-entreprise/", retour=("/domaines/batiment/", "← Bâtiment"),
        titre="Formation IA dans votre entreprise du bâtiment | L'Rénov IA Studio", nom="Formation dans votre entreprise",
        fil=[("Formations", "/formations"), ("Bâtiment", "/domaines/batiment/")],
        desc="Formation IA dans votre entreprise du bâtiment : audit d'une demi-journée puis deux journées, pour 2 à 4 personnes (5 à 10 sur devis)."),
}


def lire(chemin):
    with open(chemin, encoding="utf-8") as fh:
        return fh.read()


def cartes_domaines(domaines):
    cartes = ""
    for n, d in enumerate(domaines):
        lis = "".join(f"<li>{B.e(m['label'])}</li>" for m in d["metiers"])
        cartes += (f'<div class="anim" style="--i:{n + 1};display:flex"><a class="verre idx-carte" style="flex:1" '
                   f'href="/domaines/{d["slug"]}/"><h3>{B.e(d["domaine"])}</h3>'
                   f'<ul>{lis}</ul><span class="voir">Voir les formations →</span></a></div>')
    cartes += (f'<div class="anim" style="--i:8;display:flex"><div class="verre dore idx-carte idx-cta" style="flex:1">'
               '<h3>Votre domaine n\'est pas là ?</h3><p>Chaque formation se construit sur votre activité et vos propres situations de travail.</p>'
               f'<a class="bouton" href="{B.CALENDLY}" target="_blank" rel="noopener">Réserver 30 minutes</a></div></div>')
    return cartes


def vue_contact(domaines):
    opts = "".join(f'<option>{B.e(d["domaine"])}</option>' for d in domaines)
    return ('<section class="page" id="contact" hidden><div class="sur">Contact</div>'
        '<h2 class="idx-h1">Parlons de <span>votre activité.</span></h2>'
        '<p class="chapo">Dites-moi votre domaine et votre besoin : on regarde ensemble la formule qui vous correspond.</p>'
        '<div class="ct"><div class="verre dore ct-info"><h3>Laurence Borras</h3><div class="role">Consultante et formatrice IA</div>'
        '<div><a href="tel:+33609225711">06 09 22 57 11</a></div><div><a href="mailto:contact@lrenov-ia.studio">contact@lrenov-ia.studio</a></div>'
        '<div>35 rue du Maréchal Leclerc<br>33290 Blanquefort</div>'
        f'<a class="bouton" href="{B.CALENDLY}" target="_blank" rel="noopener">Réserver 30 minutes</a></div>'
        '<form class="verre ct-form" id="form-contact" action="/contact.php" method="POST">'
        '<p class="ct-piege" aria-hidden="true"><input name="_gotcha" tabindex="-1" autocomplete="off"></p>'
        '<label>Prénom et nom<input name="nom" required autocomplete="name"></label>'
        '<label>E-mail<input name="email" type="email" required autocomplete="email"></label>'
        '<label>Téléphone (facultatif)<input name="telephone" type="tel" autocomplete="tel"></label>'
        f'<label>Domaine d\'activité<select name="domaine"><option value="" selected>Choisir…</option>{opts}<option>Autre</option></select></label>'
        '<label class="full">Vous travaillez<select name="structure"><option value="" selected>Choisir…</option><option>Seul(e)</option><option>En équipe de 2 à 4 personnes</option><option>En équipe de 5 à 10 personnes</option><option>En équipe de plus de 10 personnes</option></select></label>'
        '<label class="full">Votre besoin<textarea name="message" required placeholder="En deux lignes : ce qui vous prend du temps aujourd\'hui"></textarea></label>'
        '<label class="full accord"><input type="checkbox" name="consent" required><span>J\'accepte que ces informations servent à me répondre. <a href="/confidentialite" target="_blank" rel="noopener">Politique de confidentialité</a></span></label>'
        '<div class="full envoi"><button type="submit" class="bouton">Envoyer le message</button></div>'
        '<div class="ct-retour" id="ct-retour" hidden></div></form></div></section>')


def page_index(domaines):
    cartes = cartes_domaines(domaines)
    accueil = ('<section class="page" id="accueil"><div class="accc">'
               '<h1 class="kick anim" style="--i:0">L\'IA au service de votre métier</h1>'
               '<p class="titre">Vos concurrents ne travaillent pas forcément mieux que vous.<span>Ils commencent à travailler autrement.</span></p>'
               '<p class="acc-sous">L\'IA, c\'est le supermarché du « waouh » <span class="wow" aria-hidden="true">👀</span><br>Tout donne envie, peu de choses vous serviront vraiment.</p>'
               '<p class="acc-q">On commence par quoi ?</p>'
               '<button type="button" class="bouton acc-go" data-aller="formations">Choisir mon domaine →</button>'
               '<p class="acc-note">N\'attendez pas d\'avoir du retard pour commencer à avancer.</p></div>'
               '<div class="acc-cit"><span>« Je ne vous apprends pas l\'IA. Je la mets au travail dans votre métier. » — Laurence Borras</span><span>Blanquefort, Gironde</span></div></section>')
    domaines_page = ('<section class="page" id="formations" hidden><div class="sur">Vos domaines d\'activité</div>'
            '<h2 class="idx-h1">Choisissez <span>votre domaine.</span></h2>'
            '<p class="chapo">Dans chaque domaine : ce qu\'on peut faire dans votre quotidien, les outils, la formation.</p>'
            f'<div class="idx-grille">{cartes}</div></section>')
    import pagesorig
    return accueil + domaines_page + pagesorig.p_formats() + vue_contact(domaines)

SCRIPT = """<script>(function(){function a(){var e=document.documentElement.clientWidth<820;document.body.classList.toggle('etroit',e);
document.documentElement.style.setProperty('--s',e?1:Math.min(window.innerWidth/1280,window.innerHeight/720))}
function aller(id,maj){document.querySelectorAll('nav button').forEach(function(b){b.setAttribute('aria-selected',b.dataset.p===id)});
document.querySelectorAll('.page').forEach(function(p){p.hidden=p.id!==id});window.scrollTo(0,0);var r=document.getElementById('retour-acc');if(r)r.hidden=id==='accueil';
if(maj!==false){try{history.pushState(null,'',id==='accueil'?location.pathname+location.search:'#'+id)}catch(e){}}}
document.addEventListener('click',function(ev){var t=ev.target.closest('[data-p],[data-aller]');if(!t)return;ev.preventDefault();aller(t.dataset.p||t.dataset.aller)});
window.addEventListener('resize',a);a();
function depuisHash(){var h=location.hash.replace('#','');if(h==='domaines')h='formations';var ok=h&&document.querySelector('nav [data-p="'+h+'"]');aller(ok?h:document.querySelector('nav [data-p]').dataset.p,false)}
window.addEventListener('hashchange',depuisHash);window.addEventListener('popstate',depuisHash);depuisHash();
var F=document.getElementById('form-contact');
if(F)F.addEventListener('submit',function(ev){ev.preventDefault();
var R=document.getElementById('ct-retour'),btn=F.querySelector('button[type=submit]');btn.disabled=true;
var D=new FormData(F);D.append('ajax','1');
var mail='mailto:contact@lrenov-ia.studio?subject='+encodeURIComponent('Contact formation IA')+'&body='+encodeURIComponent((F.nom.value||'')+'\\n'+(F.message.value||''));
fetch('/contact.php',{method:'POST',body:D}).then(function(r){return r.json()}).then(function(j){
if(!j||!j.ok)throw 0;
F.querySelectorAll('label,.envoi').forEach(function(e){e.hidden=true});
R.hidden=false;R.innerHTML='<strong>Merci, votre message est bien parti.</strong><br>Je reviens vers vous rapidement.'}).catch(function(){
btn.disabled=false;R.hidden=false;R.innerHTML='L\\'envoi n\\'a pas abouti. <a href="'+mail+'">Écrivez-moi directement</a>, ou <a href="https://calendly.com/laurence-lrenov-ia/30min" target="_blank" rel="noopener">réservez 30 minutes</a>.'})});
document.addEventListener('pointermove',function(ev){var c=ev.target.closest&&ev.target.closest('.verre');if(!c)return;var q=c.getBoundingClientRect();
c.style.setProperty('--mx',((ev.clientX-q.left)/q.width*100)+'%');c.style.setProperty('--my',((ev.clientY-q.top)/q.height*100)+'%')});})();</script>"""


TITRE = "Formation IA par domaine d'activité | L'Rénov IA Studio"
DESC = ("Formation IA pour les professionnels : bâtiment, immobilier, assurance et finance, droit et patrimoine, communication, "
        "formation, administratif. Choisissez votre domaine, seul ou en équipe.")


def jsonld_formations(domaines):
    canon = B.SITE + "/formations"
    g = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": canon + "#page", "url": canon, "name": TITRE, "description": DESC, "inLanguage": "fr-FR",
         "isPartOf": {"@type": "WebSite", "name": "L'Rénov IA Studio", "url": B.SITE + "/"},
         "breadcrumb": {"@id": canon + "#fil"}, "mainEntity": {"@id": canon + "#domaines"}},
        {"@type": "BreadcrumbList", "@id": canon + "#fil", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": B.SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Formations", "item": canon}]},
        {"@type": "ItemList", "@id": canon + "#domaines", "name": "Domaines d'activité", "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": d["domaine"], "url": f'{B.SITE}/domaines/{d["slug"]}/'}
            for n, d in enumerate(domaines)]}]}
    return '<script type="application/ld+json">' + json.dumps(g, ensure_ascii=False) + "</script>"


AMBIANCE = ('<div class="ambiance" aria-hidden="true"><i></i><i></i><i></i>'
            '<svg viewBox="0 0 200 200"><polygon points="100,5 182,52 182,148 100,195 18,148 18,52"/></svg>'
            '<svg viewBox="0 0 200 200"><polygon points="100,5 182,52 182,148 100,195 18,148 18,52"/></svg>'
            '<svg viewBox="0 0 200 200"><polygon points="100,5 182,52 182,148 100,195 18,148 18,52"/></svg>'
            + "".join(f'<b style="left:{l}%;top:{t}%;animation-delay:-{a}s"></b>' for l, t, a in
                      [(8, 70, 1), (19, 92, 6), (33, 55, 3), (47, 96, 8), (58, 64, 2), (71, 88, 9), (83, 52, 5), (93, 80, 7)])
            + "</div>")


def page_formations(domaines, mode):
    canon = B.SITE + "/formations"
    og = f"{B.SITE}/assets/vivant/apercu-formations.png"
    robots = ('<meta name="robots" content="noindex,nofollow">' if mode == "preview"
              else '<meta name="robots" content="index,follow,max-image-preview:large">')
    barre = ('<div class="barre"><img class="logo" src="/assets/vivant/logo.png" alt="L\'Rénov IA Studio"><div class="marque">L\'Rénov<br><span>IA</span> Studio</div>'
             '<a class="site" id="retour-acc" href="#" data-aller="accueil" hidden>← Accueil</a>'
             '<nav role="tablist"><button role="tab" data-p="accueil" aria-selected="true">Accueil</button>'
             '<button role="tab" data-p="formations" aria-selected="false">Domaines</button>'
             '<button role="tab" data-p="formats" aria-selected="false">Formats</button>'
             '<button role="tab" data-p="contact" aria-selected="false">Contact</button></nav>'
             '<a class="site" href="/">Voir le site</a></div>')
    return ('<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, minimum-scale=1">\n'
            f'<title>{B.e(TITRE)}</title>\n<meta name="description" content="{B.ea(DESC)}">\n{robots}\n<link rel="canonical" href="{canon}">\n'
            '<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="L\'Rénov IA Studio">\n'
            f'<meta property="og:title" content="{B.ea(TITRE)}"><meta property="og:description" content="{B.ea(DESC)}"><meta property="og:url" content="{canon}">'
            f'<meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og}">\n'
            f'{jsonld_formations(domaines)}\n'
            '<link rel="preload" href="/assets/vivant/fonts/lrm-400.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/vivant/fonts/lrm-700.woff2" as="font" type="font/woff2" crossorigin>'
            f'<link rel="stylesheet" href="/assets/vivant/vivant.css?v={B.VERSION}">\n</head>\n'
            f'<body><div class="scene">{AMBIANCE}{barre}<div class="pages">{page_index(domaines)}</div>{B.piedsite()}</div>{SCRIPT}</body>\n</html>\n')


def page_ressource(src, cfg, mode):
    h = lire(os.path.join(HERE, "ressources", src))
    robots = "noindex,nofollow" if mode == "preview" else "index,follow,max-image-preview:large"
    canon = B.SITE + cfg["canon"]
    ancien_titre = h[h.index("<title>"):h.index("</title>") + 8]
    titre = cfg["titre"]
    h = h.replace(ancien_titre, f"<title>{B.e(titre)}</title>", 1)
    fil = [("Accueil", "/")] + cfg["fil"] + [(cfg["nom"], cfg["canon"])]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": canon + "#page", "url": canon, "name": titre, "description": cfg["desc"], "inLanguage": "fr-FR",
         "isPartOf": {"@type": "WebSite", "name": "L'Rénov IA Studio", "url": B.SITE + "/"}, "breadcrumb": {"@id": canon + "#fil"}},
        {"@type": "BreadcrumbList", "@id": canon + "#fil", "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": t, "item": B.SITE + u} for n, (t, u) in enumerate(fil)]}]}
    meta = (f'<meta name="description" content="{B.ea(cfg["desc"])}"><meta name="robots" content="{robots}">'
            f'<link rel="canonical" href="{canon}"><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">'
            f'<meta property="og:title" content="{B.ea(titre)}"><meta property="og:description" content="{B.ea(cfg["desc"])}"><meta property="og:url" content="{canon}">'
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    assert "<head>" in h
    h = h.replace("<head>", "<head>" + meta, 1)
    ancien = '<a class="retour" href="index.html#formations">← Les formations</a>'
    assert ancien in h, src
    h = h.replace(ancien, f'<a class="retour" href="{cfg["retour"][0]}">{cfg["retour"][1]}</a>')
    return h


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as fh:
        fh.write(contenu)


def generer(out, mode="preview", ctx=None):
    out = str(out)
    domaines = [json.load(open(os.path.join(HERE, "content", s + ".json"), encoding="utf-8")) for s in ORDRE]
    # feuille de style unique : polices + styles communs + styles de l'espace
    faces = "".join(
        f"@font-face{{font-family:'LRM';font-weight:{w};font-display:swap;src:url(/assets/vivant/fonts/lrm-{w}.woff2) format('woff2')}}\n"
        for w in (400, 600, 700))
    css = (faces + lire(os.path.join(HERE, "assets", "vivant.css")) + "\n" + lire(os.path.join(HERE, "assets", "espace.css"))
           + "\n" + lire(os.path.join(HERE, "assets", "pagessite.css")) + "\n" + lire(os.path.join(HERE, "assets", "pagesorig.css")))
    dest = os.path.join(out, "assets", "vivant")
    ecrire(os.path.join(dest, "vivant.css"), css)
    shutil.rmtree(os.path.join(dest, "fonts"), ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "assets", "fonts"), os.path.join(dest, "fonts"))
    shutil.copy(os.path.join(HERE, "assets", "logo.png"), os.path.join(dest, "logo.png"))
    apercus = os.path.join(HERE, "assets", "apercus")
    if os.path.isdir(apercus):
        for f in os.listdir(apercus):
            shutil.copy(os.path.join(apercus, f), os.path.join(dest, f))
    ecrire(os.path.join(out, "formations.html"), page_formations(domaines, mode))
    for d in domaines:
        ecrire(os.path.join(out, "domaines", d["slug"], "index.html"), B.build(d, mode))
    for src, cfg in PAGES_RESSOURCES.items():
        ecrire(os.path.join(out, cfg["sortie"]), page_ressource(src, cfg, mode))
    pages_site = []
    if ctx is not None:
        import pagessite
        pages_site = pagessite.generer_pages(out, mode, domaines, ctx)
    return (pages_site + [(f'/domaines/{d["slug"]}/', "0.8") for d in domaines] + [("/formations", "0.9"), ("/pass-ia-360", "0.8"),
            ("/domaines/batiment/parcours-fafcea/", "0.7"), ("/domaines/batiment/formation-entreprise/", "0.7")])


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="/tmp/vivant_out"); ap.add_argument("--mode", default="preview")
    a = ap.parse_args()
    shutil.rmtree(a.out, ignore_errors=True)
    print(generer(a.out, a.mode))
