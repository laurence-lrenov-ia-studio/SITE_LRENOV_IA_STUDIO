#!/usr/bin/env python3
"""Pages du site dans le style vivant : Accueil (/) et Agents IA et automatisation (/agents-ia-automatisation)."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vivant as B
import espace as E

SITE = B.SITE
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
CAL = B.CALENDLY


def ic(name, i=0):
    return B.pastille(name, i)


def carte(ic_name, titre, texte, i=0, extra="", classes="", tag="div", href=""):
    attr = f' href="{href}"' if href else ""
    tag_open = f'<{tag} class="verre carte{classes}"{attr} style="flex:1">'
    return (f'<div class="anim" style="--i:{i};display:flex">{tag_open}{ic(ic_name, i) if ic_name else ""}'
            f'<h3>{B.e(titre)}</h3><p>{texte}</p>{extra}</{tag}></div>')


def fdate(iso):
    d = datetime.date.fromisoformat(iso)
    return d.day, MOIS[d.month - 1], d.year, JOURS[d.weekday()]


def libelle_pass(sess):
    d1, m1, y1, _ = fdate(sess[0]); d2, m2, y2, _ = fdate(sess[-1])
    jours = [fdate(x) for x in sess]
    def j(x):
        return f'{x[0]}{"er" if x[0] == 1 else ""}'
    if len({(x[1], x[2]) for x in jours}) == 1:
        txt = f'{j(jours[0])}, {j(jours[1])} et {j(jours[2])} {jours[0][1]} {jours[0][2]}'
    else:
        txt = ", ".join(f'{j(x)} {x[1]}' for x in jours[:-1]) + f' et {j(jours[-1])} {jours[-1][1]} {jours[-1][2]}'
    return txt


def hh(t):
    h, m = t.split(":")
    return f"{int(h)} h" + ("" if m == "00" else f" {m}")


# ---------- accueil ----------

def accueil(domaines, ctx):
    today = ctx["today"].isoformat()
    p_acc = ('<section class="page" id="accueil"><div class="accc">'
             '<h1 class="kick anim" style="--i:0">L\'IA au service de votre activité</h1>'
             '<p class="titre">Je forme à l\'IA et je construis les outils<span>qui manquent à votre activité.</span></p>'
             '<p class="acc-sous">Artisans, agents immobiliers, assureurs, notaires, communicants, formateurs, assistantes indépendantes…<br>'
             'Depuis Blanquefort, à Bordeaux, en Gironde et à distance.</p>'
             '<div class="actions" style="margin-top:30px"><a class="bouton" href="/formations">Voir les formations</a>'
             f'<a class="bouton contour" href="{CAL}" target="_blank" rel="noopener">Réserver 30 minutes</a></div></div>'
             '<div class="acc-cit"><span>« Je ne vous apprends pas l\'IA. Je la mets au travail dans votre métier. » — Laurence Borras</span>'
             '<span>Blanquefort, Gironde</span></div></section>')

    se_former = carte("people", "Se former à l'IA", "Vous travaillez sur vos propres documents, pas sur des exemples génériques.", 1,
                      '<ul><li>Pass IA 360° en petit groupe</li><li>Formation dans votre entreprise</li><li>Parcours certifiant CPF</li>'
                      '<li>Parcours FAFCEA pour le bâtiment</li></ul><a class="bouton" href="/formations">Voir les formations</a>', classes=" ")
    construire = carte("case", "Faire construire ses outils", "Prêts à l'emploi, sans rien à configurer, construits sur votre façon de travailler.", 3,
                       '<ul><li>Agents et assistants IA</li><li>Automatisations</li><li>Tâches planifiées et veilles</li>'
                       '<li>Outils de pilotage</li></ul><a class="bouton" href="/agents-ia-automatisation">Découvrir les agents IA</a>', classes=" dore")
    p_offres = ('<section class="page" id="offres" hidden><div class="sur">Ce que je propose</div><h2>Deux façons de travailler ensemble</h2>'
                '<p class="chapo">Dans les deux cas, on part de votre métier, de vos documents et de vos clients.</p>'
                f'<div class="duo" style="max-height:372px">{se_former}<div class="lien" style="--i:1"></div>{construire}</div>'
                '<p class="compl anim" style="--i:5">Les deux se complètent : on apprend à construire ses premiers outils, puis je construis ceux qui demandent plus de temps.</p></section>')

    p_dom = ('<section class="page" id="domaines" hidden><div class="sur">Pour qui</div><h2 class="idx-h1">L\'IA adaptée à <span>votre domaine.</span></h2>'
             '<p class="chapo">Sept domaines d\'activité : dans chacun, vos situations de travail, vos outils et la formation.</p>'
             f'<div class="idx-grille">{E.cartes_domaines(domaines)}</div></section>')

    fin = (carte("shield", "Parcours certifiant CPF", "Améliorer l'efficacité de sa TPE à l'aide de l'IA (RS7311). Possible via le CPF.", 1) +
           carte("people", "FAFCEA · FIF PL · AGEFICE", "Indépendants et dirigeants : artisans, professions libérales, commerçants, gérants. Votre fonds de formation peut prendre en charge votre formation (prise en charge estimée).", 2, classes=" dore") +
           carte("case", "OPCO", "Une formation créée pour votre équipe, avec une prise en charge estimée par votre OPCO ou votre fonds de formation.", 3))
    p_fin = ('<section class="page" id="financement" hidden><div class="sur">Financement</div><h2>Des formations finançables</h2>'
             '<p class="chapo">Selon votre statut, votre formation peut être prise en charge. On estime ensemble votre situation.</p>'
             f'<div class="grille" style="--c:3;max-height:300px">{fin}</div>'
             f'<div class="actions" style="justify-content:center"><a class="bouton" href="{CAL}" target="_blank" rel="noopener">Vérifier ma situation en 30 minutes</a></div></section>')

    # dates
    pass_s = [s for s in ctx["pass_sessions"] if s[-1] >= today][:3]
    lignes_pass = "".join(
        f'<div class="dline" data-fin="{s[-1]}"><div><b>{B.e(libelle_pass(s))}</b><small>3 journées</small></div></div>' for s in pass_s) \
        or '<p class="vide">Prochaines sessions à venir.</p>'
    ate = [a for a in ctx["ateliers"] if a["date"] >= today][:3]
    lignes_ate = "".join(
        f'<div class="dline" data-fin="{a["date"]}"><div><b>{B.e(a["titre"])}</b><small>{fdate(a["date"])[3].capitalize()} {fdate(a["date"])[0]}{"er" if fdate(a["date"])[0] == 1 else ""} {fdate(a["date"])[1]}, {hh(a["debut"])} · en ligne · {a["prix"]} €</small></div>'
        f'<a class="bouton contour" href="{B.ea(a["url"] or ctx["billetweb"])}" target="_blank" rel="noopener">S\'inscrire</a></div>' for a in ate) \
        or '<p class="vide">Nouvelles dates à venir.</p>'
    pass_card = carte(None, "Pass IA 360°", "Trois journées en petit groupe, six personnes maximum.", 1,
                      f'<div class="gros">690 € net par jour</div><p>1 920 € net les trois jours</p>{lignes_pass}'
                      '<a class="bouton" href="/pass-ia-360">Voir le Pass IA 360°</a>', classes=" dore")
    ate_card = carte(None, "Ateliers en ligne", "Une séance courte, un résultat utilisable.", 2,
                     f'{lignes_ate}<a class="bouton contour" href="{B.ea(ctx["billetweb"])}" target="_blank" rel="noopener">Voir tous les ateliers</a>')
    p_dates = ('<section class="page" id="dates" hidden><div class="sur">Calendrier</div><h2>Prochaines dates</h2>'
               '<p class="chapo">Les séances passées disparaissent toutes seules.</p>'
               f'<div class="dates">{pass_card}{ate_card}</div></section>')

    faq = [
        ("Quelle formation choisir si je débute avec l'IA ?",
         "Commencez par un atelier en ligne, par exemple « Personnaliser son IA » : vous repartez avec un outil réglé pour votre activité. Si vous hésitez, 30 minutes d'échange suffisent pour choisir le bon format."),
        ("Ma formation peut-elle être financée ?",
         "Le parcours certifiant est possible via le CPF. Les indépendants et dirigeants passent par leur fonds de formation (FAFCEA, FIF PL, AGEFICE), les salariés par l'OPCO de leur entreprise. La prise en charge est estimée avec vous."),
        ("Intervenez-vous dans mon entreprise ?",
         "Oui : dans vos locaux à Bordeaux et en Gironde, en petit groupe en présentiel, ou à distance."),
        ("Faut-il des connaissances techniques ?",
         "Non. On part de votre métier et de vos dossiers, pas de la technique. Les outils que je construis sont livrés prêts à l'emploi."),
    ]
    cartes_faq = "".join(carte(None, q, B.e(r), n + 1, classes=" q") for n, (q, r) in enumerate(faq))
    nota = '<p class="apreuve">À valider par Laurence : réponses provisoires.</p>' if ctx["mode"] == "preview" else ""
    p_faq = ('<section class="page" id="questions" hidden><div class="sur">Questions fréquentes</div><h2>Vos questions</h2>'
             f'<div class="grille" style="--c:2;max-height:420px">{cartes_faq}</div>{nota}</section>')
    return "".join([p_acc, p_offres, p_dom, p_fin, p_dates, p_faq, E.vue_contact(domaines)]), faq


ONGLETS_ACCUEIL = [("accueil", "Accueil"), ("offres", "Offres"), ("domaines", "Pour qui"), ("financement", "Financement"),
                   ("dates", "Dates"), ("questions", "Questions"), ("contact", "Contact")]


# ---------- agents IA et automatisation ----------

def agents(domaines, ctx):
    p_acc = ('<section class="page" id="accueil"><div class="accc">'
             '<h1 class="kick anim" style="--i:0">Agents IA et automatisation</h1>'
             '<p class="titre">Des outils qui travaillent<span>pendant que vous travaillez.</span></p>'
             '<p class="acc-sous">Assistants dans vos IA, automatisations, tâches planifiées et veilles :<br>construits sur vos situations de travail, prêts à l\'emploi.</p>'
             '<p class="acc-q">Quand la formation ne suffit plus ?</p>'
             '<button type="button" class="bouton acc-go" data-aller="construire">Voir ce qu\'on peut construire →</button></div>'
             '<div class="acc-cit"><span>« Je ne vous apprends pas l\'IA. Je la mets au travail dans votre métier. » — Laurence Borras</span>'
             '<span>Blanquefort, Gironde</span></div></section>')
    items = [
        ("chat", "Assistants dans vos IA", "Dans Claude, ChatGPT ou Copilot : des agents internes réglés avec vos règles, vos documents et votre vocabulaire, pour rédiger, synthétiser, préparer. Vous gardez la main."),
        ("doc", "Automatisations", "Formulaire, e-mail, agenda, base clients : vos outils se parlent. Relances, transferts de données, notifications, comptes rendus : les tâches sans valeur disparaissent."),
        ("cal", "Tâches planifiées", "Une IA qui travaille à heure fixe : synthèse du lundi, relances, préparation de dossiers, sans y penser."),
        ("search", "Veilles", "Réglementation, concurrence, actualité de votre métier : une veille régulière, résumée et triée pour vous."),
        ("case", "Outils de pilotage", "Tableaux de bord, suivi des échéances, générateurs de devis ou de propositions : un outil simple, fait pour votre façon de travailler."),
        ("people", "Audit de votre activité", "On observe vos tâches, vos outils et vos irritants pour repérer ce qui mérite vraiment d'être amélioré, et ce qui ne vaut pas la peine."),
    ]
    cc = "".join(carte(i, t, B.e(p), n + 1, classes=" dore" if n in (0, 3) else "") for n, (i, t, p) in enumerate(items))
    p_cons = ('<section class="page" id="construire" hidden><div class="sur">Ce qu\'on peut construire</div><h2>Six façons de gagner du temps</h2>'
              '<p class="chapo">Des pistes concrètes, choisies ensemble : vous gardez celles qui comptent pour vous.</p>'
              f'<div class="grille serre" style="--c:3">{cc}</div></section>')
    steps = [("1", "30 minutes", "On clarifie votre besoin et vos priorités."),
             ("2", "Audit, si besoin", "On observe vos tâches, vos outils, vos irritants."),
             ("3", "Construction", "Sur vos données réelles, ajustée ensemble."),
             ("4", "Mise en place", "Livré prêt à l'emploi, avec une prise en main pour vous et votre équipe.")]
    sp = ""
    for n, (num, t, p) in enumerate(steps):
        sp += (f'<div class="anim" style="--i:{n * 2};display:flex"><div class="verre carte{" dore" if n == 3 else ""}" style="flex:1">'
               f'<div class="n">{num}</div><h3>{B.e(t)}</h3><p>{B.e(p)}</p></div></div>')
        if n < 3:
            sp += f'<div class="lien" style="--i:{n}"></div>'
    p_meth = ('<section class="page" id="methode" hidden><div class="sur">Comment on travaille</div><h2>De votre besoin à l\'outil en service</h2>'
              '<p class="chapo">Quatre étapes, sans jargon.</p>'
              f'<div class="pas">{sp}</div>'
              '<p class="note anim" style="--i:8">Artisan ? Un outil peut être co-construit dans le cadre d\'une formation financée par le FAFCEA (prise en charge estimée).</p></section>')
    ex = ""
    for n, d in enumerate(domaines):
        o = d["metiers"][0]["outils"][0]
        ex += (f'<div class="anim" style="--i:{n};display:flex"><a class="verre carte" href="/domaines/{d["slug"]}/" style="flex:1">'
               f'<span class="dom">{B.e(d["domaine"])}</span><h3>{B.e(o["h"])}</h3><p>{B.e(o["p"])}</p>'
               f'<span class="gain">{B.e(o["gain"])}</span></a></div>')
    ex += ('<div class="anim" style="--i:8;display:flex"><div class="verre dore carte" style="flex:1"><h3>Votre besoin est ailleurs ?</h3>'
           '<p>C\'est justement là qu\'on commence.</p>'
           f'<a class="bouton" href="{CAL}" target="_blank" rel="noopener">Réserver 30 minutes</a></div></div>')
    p_ex = ('<section class="page" id="exemples" hidden><div class="sur">Exemples</div><h2>Un exemple dans chaque domaine</h2>'
            '<p class="chapo">Un outil parmi beaucoup d\'autres : cliquez pour voir le domaine.</p>'
            f'<div class="grille" style="--c:4">{ex}</div></section>')
    dn = (carte("shield", "Vos données restent sous contrôle", "La protection des données clients et le RGPD sont pris en compte dès la conception.", 1) +
          carte("people", "L'IA prépare, vous décidez", "Chaque outil vous laisse relire, corriger et valider avant tout envoi.", 2, classes=" dore") +
          carte("case", "Livré prêt à l'emploi", "Rien à configurer de votre côté : une prise en main, puis vous travaillez.", 3))
    p_don = ('<section class="page" id="donnees" hidden><div class="sur">Vos garanties</div><h2>Un outil qui reste le vôtre</h2>'
             '<p class="chapo">Pas de boîte noire : vous savez ce que fait l\'outil et ce qu\'il ne fait pas.</p>'
             f'<div class="grille" style="--c:3;max-height:300px">{dn}</div></section>')
    return "".join([p_acc, p_cons, p_meth, p_ex, p_don, E.vue_contact(domaines)])


ONGLETS_AGENTS = [("accueil", "Accueil"), ("construire", "Ce qu'on construit"), ("methode", "Méthode"), ("exemples", "Exemples"),
                  ("donnees", "Garanties"), ("contact", "Contact")]


# ---------- coque commune ----------

def coque(canon, titre, desc, jsonld_blocks, onglets, pages, mode, og_slug, bouton_site=True):
    robots = ('<meta name="robots" content="noindex,nofollow">' if mode == "preview"
              else '<meta name="robots" content="index,follow,max-image-preview:large">')
    og = f"{SITE}/assets/vivant/apercu-{og_slug}.png"
    nav = "".join(f'<button role="tab" data-p="{i}" aria-selected="{"true" if n == 0 else "false"}">{B.e(t)}</button>'
                  for n, (i, t) in enumerate(onglets))
    barre = ('<div class="barre"><img class="logo" src="/assets/vivant/logo.png" alt="L\'Rénov IA Studio"><div class="marque">L\'Rénov<br><span>IA</span> Studio</div>'
             f'<nav role="tablist">{nav}</nav></div>')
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
            f'<body><div class="scene">{E.AMBIANCE}{barre}<div class="pages">{pages}</div>{B.piedsite()}</div>{E.SCRIPT}</body>\n</html>\n')


ORG = {"@type": "ProfessionalService", "@id": SITE + "/#organisation", "name": "L'Rénov IA Studio", "url": SITE + "/",
       "logo": SITE + "/assets/img/logo.png", "image": SITE + "/assets/img/logo.png",
       "description": "Formation IA, agents IA et automatisations sur mesure pour TPE et indépendants.",
       "email": "contact@lrenov-ia.studio", "telephone": "+33609225711",
       "founder": {"@type": "Person", "name": "Laurence Borras"},
       "address": {"@type": "PostalAddress", "streetAddress": "35 rue du Maréchal Leclerc", "postalCode": "33290",
                   "addressLocality": "Blanquefort", "addressCountry": "FR"},
       "areaServed": [{"@type": "AdministrativeArea", "name": "Gironde"}, {"@type": "City", "name": "Bordeaux"}, {"@type": "City", "name": "Blanquefort"}]}


def generer_pages(out, mode, domaines, ctx):
    ctx = dict(ctx, mode=mode)
    pages, faq = accueil(domaines, ctx)
    titre = "Formation IA et agents IA pour TPE · Bordeaux | L'Rénov IA Studio"
    desc = ("Formations IA finançables (CPF, FAFCEA) et création d'agents IA et d'automatisations sur mesure pour TPE et indépendants. "
            "Bordeaux, Gironde et à distance.")
    ld = [{"@context": "https://schema.org", "@graph": [
        ORG,
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "L'Rénov IA Studio", "inLanguage": "fr-FR"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}]}]
    E.ecrire(os.path.join(out, "index.html"), coque(SITE + "/", titre, desc, ld, ONGLETS_ACCUEIL, pages, mode, "accueil"))

    t2 = "Création d'agents IA et automatisations pour TPE | L'Rénov IA Studio"
    d2 = ("Création d'agents IA, d'automatisations, de tâches planifiées et d'outils de pilotage sur mesure pour TPE et indépendants : "
          "audit, construction, mise en place. Bordeaux, Gironde.")
    can2 = SITE + "/agents-ia-automatisation"
    ld2 = [{"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": "Agents IA et automatisation sur mesure", "serviceType": "Création d'agents IA et d'automatisations",
         "url": can2, "description": d2, "areaServed": "FR", "provider": {"@id": SITE + "/#organisation"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Agents IA et automatisation", "item": can2}]}]}]
    E.ecrire(os.path.join(out, "agents-ia-automatisation.html"),
             coque(can2, t2, d2, ld2, ONGLETS_AGENTS, agents(domaines, ctx), mode, "agents-ia-automatisation"))
    return ["/", "/agents-ia-automatisation"]
