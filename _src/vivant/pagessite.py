#!/usr/bin/env python3
"""Coque commune des pages du site dans le style vivant (barre d'onglets, SEO, pied de page). Le contenu est dans pagesorig.py."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vivant as B
import espace as E

SITE = B.SITE
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
CAL = B.CALENDLY


# ---------- coque commune ----------

PURGE = r"""<script>(function(){var t=new Date();t.setHours(0,0,0,0);
document.querySelectorAll('.dline[data-date]').forEach(function(l){if(new Date(l.dataset.date+'T23:59:59')<t)l.remove()});
document.querySelectorAll('[data-glissant]').forEach(function(u){var m=new Date(t);m.setDate(m.getDate()+(+u.dataset.glissant));var k=0;
[].slice.call(u.children).forEach(function(l){var d=new Date(l.dataset.date+'T00:00:00');if(d>m||k>=+u.dataset.limit)l.remove();else k++});
if(!u.children.length){u.hidden=true;var e=u.nextElementSibling;if(e)e.hidden=false}});
var J=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'],MS=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
document.querySelectorAll('.nd[data-dates]').forEach(function(p){var l=p.dataset.dates.split(' ').filter(function(x){return new Date(x.split('|')[0]+'T23:59:59')>=t});
if(!l.length){p.innerHTML='<span>Prochaine séance</span>Nouvelles dates à venir';return}
var a=l[0].split('|'),d=new Date(a[0]+'T12:00:00'),q=a[1].split(':'),h=(+q[0])+' h'+(q[1]==='00'?'':' '+q[1]),n=l.length-1;
p.innerHTML='<span>Prochaine séance</span>'+J[d.getDay()].charAt(0).toUpperCase()+J[d.getDay()].slice(1)+' '+d.getDate()+(d.getDate()==1?'er':'')+' '+MS[d.getMonth()]+', '+h+(n?' · '+n+' autre'+(n>1?'s':'')+' date'+(n>1?'s':''):'')});
var q=location.search,R=document.getElementById('ct-retour');
if(R&&q.indexOf('envoye=1')>-1){R.hidden=false;R.innerHTML='<strong>Merci, votre message est bien parti.</strong><br>Je vous réponds rapidement.'}
if(R&&q.indexOf('erreur=1')>-1){R.hidden=false;R.innerHTML='Le message n\'a pas pu être envoyé. Vérifiez les champs obligatoires, ou écrivez directement à contact@lrenov-ia.studio.'}
})();</script>"""


def coque(canon, titre, desc, jsonld_blocks, onglets, pages, mode, og_slug, retour=None, og_url=None):
    robots = ('<meta name="robots" content="noindex,nofollow">' if mode == "preview"
              else '<meta name="robots" content="index,follow,max-image-preview:large">')
    og = og_url or f"{SITE}/assets/vivant/apercu-{og_slug}.png"
    nav = "".join(f'<button role="tab" data-p="{i}" aria-selected="{"true" if n == 0 else "false"}">{B.e(t)}</button>'
                  for n, (i, t) in enumerate(onglets))
    ret = f'<a class="site" href="{retour[0]}">{B.e(retour[1])}</a>' if retour else ""
    barre = ('<div class="barre"><a class="logo-l" href="/" aria-label="Accueil"><img class="logo" src="/assets/vivant/logo.png" alt="L\'Rénov IA Studio"></a>'
             '<div class="marque">L\'Rénov<br><span>IA</span> Studio</div>'
             f'{ret}<nav role="tablist">{nav}</nav></div>')
    ld = "".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>" for b in jsonld_blocks)
    return ('<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, minimum-scale=1">\n'
            f'<title>{B.e(titre)}</title>\n<meta name="description" content="{B.ea(desc)}">\n{robots}\n<link rel="canonical" href="{canon}">\n'
            '<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="L\'Rénov IA Studio">\n'
            f'<meta property="og:title" content="{B.ea(titre)}"><meta property="og:description" content="{B.ea(desc)}"><meta property="og:url" content="{canon}">'
            f'<meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og}">\n{ld}\n'
            '<link rel="icon" href="/assets/img/logo.png">'
            '<link rel="preload" href="/assets/vivant/fonts/lrm-400.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/vivant/fonts/lrm-700.woff2" as="font" type="font/woff2" crossorigin>'
            f'<link rel="stylesheet" href="/assets/vivant/vivant.css?v={B.VERSION}">\n</head>\n'
            f'<body><div class="scene">{E.AMBIANCE}{barre}<div class="pages">{pages}</div>{B.piedsite()}</div>{E.SCRIPT}{PURGE}</body>\n</html>\n')


ORG = {"@type": "ProfessionalService", "@id": SITE + "/#organisation", "name": "L'Rénov IA Studio", "url": SITE + "/",
       "logo": SITE + "/assets/img/logo.png", "image": SITE + "/assets/img/logo.png",
       "description": "Formation IA, agents IA et automatisations sur mesure pour TPE et indépendants.",
       "email": "contact@lrenov-ia.studio", "telephone": "+33609225711",
       "founder": {"@type": "Person", "name": "Laurence Borras"},
       "address": {"@type": "PostalAddress", "streetAddress": "35 rue du Maréchal Leclerc", "postalCode": "33290",
                   "addressLocality": "Blanquefort", "addressCountry": "FR"},
       "areaServed": [{"@type": "AdministrativeArea", "name": "Gironde"}, {"@type": "City", "name": "Bordeaux"}, {"@type": "City", "name": "Blanquefort"}]}




def generer_pages(out, mode, domaines, ctx):
    import pagesorig
    return pagesorig.generer(out, mode, domaines, ctx)
