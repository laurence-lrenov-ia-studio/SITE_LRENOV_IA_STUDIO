#!/usr/bin/env python3
"""Pages d'origine du site (Accueil, Agents IA & automatisations, Ateliers, Financer, Formation sur mesure, CPF,
FAFCEA, À propos, Contact), refaites dans le design vivant. Les textes sont ceux du site en ligne, mot pour mot.

Chaque page = onglets qui tiennent dans un écran. Le contenu est dans les fonctions ci-dessous ; le design est dans
assets/vivant.css, espace.css, pagessite.css et pagesorig.css.
"""
import datetime, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vivant as B
import espace as E
import pagessite as S

SITE = B.SITE
CAL = B.CALENDLY
EMAIL, TEL, TEL_INTL = "contact@lrenov-ia.studio", "06 09 22 57 11", "+33609225711"
PHOTO = "/image/laurence-borras-lrenov-ia-studio.webp"
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


# ---------- petites briques ----------

def bt(label, href, contour=False, externe=None):
    ext = href.startswith("http") if externe is None else externe
    cible = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="bouton{" contour" if contour else ""}" href="{href}"{cible}>{label}</a>'


def K(titre, texte="", i=0, tag="", extra="", cls="", icon=None, href="", h="h3"):
    """Carte de verre. `titre`, `texte`, `extra` sont du HTML déjà sûr."""
    t = f'<span class="dom">{tag}</span>' if tag else ""
    ico = B.pastille(icon, i) if icon else ""
    corps = f"<p>{texte}</p>" if texte else ""
    if href:
        ouv = f'<a class="verre carte{cls}" href="{href}" style="flex:1">'
        fer = "</a>"
    else:
        ouv = f'<div class="verre carte{cls}" style="flex:1">'
        fer = "</div>"
    return f'<div class="anim" style="--i:{i};display:flex">{ouv}{ico}{t}<{h}>{titre}</{h}>{corps}{extra}{fer}</div>'


def grille(cartes, cols=3, cls="", style=""):
    return f'<div class="grille{(" " + cls) if cls else ""}" style="--c:{cols};{style}">{"".join(cartes)}</div>'


def page(pid, sur, h2, chapo, corps, premier=False):
    s = f'<div class="sur">{sur}</div>' if sur else ""
    c = f'<p class="chapo">{chapo}</p>' if chapo else ""
    return f'<section class="page" id="{pid}"{"" if premier else " hidden"}>{s}<h2>{h2}</h2>{c}{corps}</section>'


def hero(pid, kick, h1, lead, boutons, puces=(), droite="", premier=True):
    pz = ""
    if puces:
        pz = '<ul class="puces">' + "".join(f"<li>{p}</li>" for p in puces) + "</ul>"
    gauche = (f'<div class="hero-t"><div class="sur anim" style="--i:0">{kick}</div><h1 class="anim" style="--i:1">{h1}</h1>'
              f'<p class="accroche anim" style="--i:2">{lead}</p>{pz}'
              f'<div class="actions anim" style="--i:3">{"".join(boutons)}</div></div>')
    if droite:
        corps = f'<div class="hero-g">{gauche}{droite}</div>'
    else:
        corps = f'<div class="hero-1">{gauche}</div>'
    return f'<section class="page" id="{pid}"{"" if premier else " hidden"}>{corps}</section>'


def etapes(items, cols=3):
    """Étapes reliées par des flèches animées. items = [(titre, texte)]."""
    out = ""
    for n, (t, p) in enumerate(items):
        out += (f'<div class="anim" style="--i:{n * 2};display:flex"><div class="verre carte{" dore" if n == len(items) - 1 else ""}" style="flex:1">'
                f'<div class="n">{n + 1}</div><h3>{t}</h3><p>{p}</p></div></div>')
        if n < len(items) - 1:
            out += f'<div class="lien" style="--i:{n}"></div>'
    return f'<div class="pas t{cols}">{out}</div>'


def liste(items, cls=""):
    return f'<ul class="lst{(" " + cls) if cls else ""}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def a_valider(texte, mode):
    return f'<p class="apreuve">{texte}</p>' if mode == "preview" else ""


def cta(pid, titre, texte, boutons, sur="Rendez-vous"):
    coord = (f'<p class="coord"><a href="tel:{TEL_INTL}">{TEL}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>')
    t = f"<p>{texte}</p>" if texte else ""
    return (f'<section class="page" id="{pid}" hidden><div class="sur">{sur}</div>'
            f'<div class="cta-c"><div class="verre dore cta-b anim" style="--i:1"><h2>{titre}</h2>{t}'
            f'<div class="actions" style="justify-content:center">{"".join(boutons)}</div>{coord}</div></div></section>')


def jj(d, long=True):
    d = datetime.date.fromisoformat(d) if isinstance(d, str) else d
    s = f"{d.day}{'er' if d.day == 1 else ''} {MOIS[d.month - 1]}"
    return (JOURS[d.weekday()].capitalize() + " " + s) if long else s


def court(d):
    d = datetime.date.fromisoformat(d)
    return f"{d.day}{'er' if d.day == 1 else ''} {MS[d.month - 1]}"


def hh(t):
    h, m = t.split(":")
    return f"{int(h)} h" + ("" if m == "00" else f" {m}")


# ---------- calendrier ----------

def seances(ctx, jours=31, limite=4, tout=False):
    today = ctx["today"].isoformat()
    items = [s for s in ctx["ateliers"] if s["date"] >= today]
    if tout:
        soon = items
    else:
        fin = (ctx["today"] + datetime.timedelta(days=jours)).isoformat()
        soon = [s for s in items if s["date"] <= fin][:limite] or items[:limite]
    lignes = ""
    for s in soon:
        lien = s["url"] or ctx["billetweb"]
        lignes += (f'<div class="dline" data-date="{s["date"]}"><div><b>{B.e(jj(s["date"]))} · {hh(s["debut"])} – {hh(s["fin"])} · {B.e(s["format"])}</b>'
                   f'<span class="tt">{B.e(s["titre"])}</span><small>{s["prix"]} € · atelier en ligne</small></div>'
                   f'<a class="bouton contour" href="{B.ea(lien)}" target="_blank" rel="noopener">S\'inscrire</a></div>')
    attr = f' data-glissant="{3650 if tout else jours}" data-limit="{5 if tout else limite}"'
    vide = ("Les prochaines dates seront publiées très prochainement." if tout
            else "Pas de séance dans les prochaines semaines : consultez le calendrier complet.")
    return (f'<div class="cal-list"{attr}>{lignes}</div>'
            f'<p class="vide"{"" if not soon else " hidden"}>{vide}</p>')


def prochaine(ctx, aid):
    today = ctx["today"].isoformat()
    ss = [s for s in ctx["ateliers"] if s["atelier"] == aid and s["date"] >= today]
    if not ss:
        return '<p class="nd"><span>Prochaine séance</span>Dates à venir</p>'
    s0 = ss[0]
    d = datetime.date.fromisoformat(s0["date"])
    n = len(ss) - 1
    autres = f" · {n} autre{'s' if n > 1 else ''} date{'s' if n > 1 else ''}" if n else ""
    lien = s0["url"] or ctx["billetweb"]
    data = " ".join(x["date"] + "|" + x["debut"] for x in ss)
    return (f'<p class="nd" data-dates="{data}"><span>Prochaine séance</span>{JOURS[d.weekday()].capitalize()} {court(s0["date"])}, {hh(s0["debut"])}{autres}</p>'
            f'<a class="voir" href="{B.ea(lien)}" target="_blank" rel="noopener">Voir les dates et s\'inscrire →</a>')


# ---------- ACCUEIL ----------

FAQ = [
    ("Quelle formation choisir si je débute avec l'IA ?",
     "Commencez par un atelier en ligne, par exemple « Personnaliser son IA » : vous repartez avec un outil réglé pour votre activité. Si vous hésitez, un rendez-vous de 30 minutes suffit pour choisir le bon format."),
    ("Ma formation peut-elle être financée ?",
     "Le parcours certifiant est accessible avec le CPF. Les indépendants et dirigeants peuvent passer par leur fonds de formation : FAFCEA pour les artisans, FIF PL pour les professions libérales, AGEFICE pour les dirigeants du commerce et des services. Les salariés passent par l'OPCO de leur entreprise. La prise en charge dépend de votre situation : on la vérifie ensemble."),
    ("Intervenez-vous dans mon entreprise, à Bordeaux ou en Gironde ?",
     "Oui. J'interviens dans vos locaux à Bordeaux et en Gironde, en petit groupe en présentiel, ou à distance."),
    ("Faut-il des connaissances techniques ?",
     "Non. On part de votre métier et de vos dossiers, pas de la technique. Les agents IA et automatisations que je construis sont livrés prêts à l'emploi."),
]


def p_index(ctx, mode):
    p1 = hero("accueil", "L'Rénov IA Studio · Laurence Borras",
              "Formation IA, agents et automatisations <em>pour les TPE et les indépendants</em>",
              "Je forme les professionnels à l'IA et je construis les agents IA et les automatisations qui manquent à leur activité. "
              "Artisans, agents immobiliers, assureurs, architectes d'intérieur, assistantes indépendantes… "
              "Depuis Blanquefort, j'interviens à Bordeaux, en Gironde et à distance.",
              [bt("Voir les formations", "/formations"), bt("Prendre rendez-vous", CAL, True)])

    p2 = page("offres", "Ce que je propose", "Deux façons de travailler ensemble", "",
              grille([
                  K("Se former à l'IA",
                    "Ateliers en ligne, journées en petit groupe, parcours certifiant CPF, et formations sur mesure : si votre formation n'existe pas, je la crée. "
                    "Vous travaillez sur vos propres documents, pas sur des exemples génériques.", 1, "Formations",
                    extra=bt("Voir les formations", "/formations"), icon="people", cls=" gr"),
                  K("Agents IA et automatisations",
                    "Je construis les outils qui vous font gagner du temps : suivi d'activité, tableaux de bord, devis, relances, "
                    "assistants IA qui connaissent votre métier. Prêts à l'emploi, sans rien à configurer.", 3, "Sur mesure",
                    extra=bt("Découvrir les agents IA", "/assistant"), icon="case", cls=" gr dore"),
              ], 2, "gdeux"))

    p3 = page("financement", "Financement", "Des formations <em>finançables</em>",
              "Selon votre statut, votre formation peut être prise en charge. On vérifie ensemble votre situation lors d'un rendez-vous de 30 minutes.",
              grille([
                  K("Parcours certifiant", "Améliorer l'efficacité de sa TPE à l'aide de l'IA (RS7311). 30 heures, accompagnées.", 1, "CPF",
                    href="/formation-cpf", icon="shield"),
                  K("Indépendants et dirigeants",
                    "Artisans, professions libérales, commerçants, gérants : votre fonds de formation peut prendre en charge votre formation.", 2,
                    "FAFCEA · FIF PL · AGEFICE", href="/financer-sa-formation", icon="people", cls=" dore"),
                  K("Sur mesure", "Une formation créée pour votre équipe, prise en charge par votre OPCO ou votre fonds de formation.", 3, "OPCO",
                    href="/formation-ia-entreprise", icon="case"),
              ], 3, "fin3", "max-height:340px")
              + f'<div class="actions" style="justify-content:center">{bt("Tous les financements →", "/financer-sa-formation", True)}</div>')

    p4 = page("dates", "Calendrier", "Prochaines dates", "",
              f'<div class="verre carte dates-c anim" style="--i:1">{seances(ctx)}</div>'
              f'<div class="actions" style="justify-content:center">{bt("Voir tout le calendrier", "/ateliers#calendrier", True)}</div>')

    pq = ('<div class="anim" style="--i:1;display:flex"><div class="verre carte" style="flex:1;justify-content:center;padding:30px 34px">'
          '<p class="gp pq-g">Artisans du bâtiment, agents immobiliers, agents et courtiers d\'assurance, architectes d\'intérieur, '
          'assistantes administratives indépendantes, commerçants, professions libérales… Je pars de votre façon de travailler, '
          f'de vos documents et de vos clients. Votre métier n\'est pas dans la liste ? <a href="{CAL}" target="_blank" rel="noopener">Parlons-en</a>.</p></div></div>')
    qui = ('<div class="anim" style="--i:3;display:flex"><div class="verre dore carte pers" style="flex:1">'
           f'<img src="{PHOTO}" alt="Laurence Borras, fondatrice de L\'Rénov IA Studio" width="240" height="240" loading="lazy">'
           '<div><span class="dom">Qui je suis</span><h3 class="gt">Laurence Borras</h3>'
           '<p class="role">Fondatrice de L\'Rénov IA Studio · Blanquefort, Gironde</p>'
           '<p>Je forme les professionnels à l\'IA et je construis de petits outils sur mesure pour piloter leur activité. '
           'Mon point de départ n\'est jamais l\'outil : c\'est votre métier, vos documents et vos habitudes de travail.</p>'
           f'{bt("En savoir plus", "/a-propos", True)}</div></div></div>')
    p5 = page("pour-qui", "Pour qui · Qui je suis", "L'IA adaptée à <em>votre métier</em>", "", f'<div class="duo2">{pq}{qui}</div>')

    cartes_faq = "".join(K(B.e(q), B.e(r), n + 1, cls=" q") for n, (q, r) in enumerate(FAQ))
    p6 = page("questions", "Questions fréquentes", "Vos questions", "",
              f'<div class="grille faq" style="--c:2">{cartes_faq}</div>'
              + a_valider("À valider par Laurence : réponses provisoires.", mode))

    p7 = page("radar", "Radar IA", "Ce qui buzze. <em>Ce qui compte vraiment.</em>", "",
              '<div class="radar-l"><div class="radar anim" style="--i:1" aria-hidden="true"><i></i><i></i><i></i><b></b></div>'
              '<div class="verre carte anim" style="--i:2;flex:1;justify-content:center"><p class="gp">Chaque semaine, une nouveauté de l\'IA passée au crible : '
              'ce qu\'elle change pour votre activité, ce qu\'il faut tester, ce qui peut attendre.</p>'
              f'{bt("Lire le Radar IA", "/radar-ia")}</div></div>')

    p8 = cta("contact", "Parlons de votre activité", "30 minutes pour faire le point sur vos besoins et choisir la bonne formule.",
             [bt("Prendre rendez-vous", CAL), bt("Écrire un message", "/contact", True)], "Contact")
    onglets = [("accueil", "Accueil"), ("offres", "Offres"), ("financement", "Financement"), ("dates", "Dates"),
               ("pour-qui", "Pour qui"), ("questions", "Questions"), ("radar", "Radar IA"), ("contact", "Contact")]
    return onglets, p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8


# ---------- AGENTS IA & AUTOMATISATIONS ----------

def p_assistant(ctx, mode):
    p1 = hero("accueil", "Sur mesure", "Agents IA et automatisations <em>sur mesure</em>",
              "Quand la formation ne suffit plus, je construis les outils qui manquent à votre activité : des assistants IA qui connaissent "
              "votre métier, des automatisations qui suppriment les tâches répétitives, des tableaux de bord pour piloter.",
              [bt("Parler de mon besoin", CAL)])
    p2 = page("construire", "Ce que je construis", "Quatre façons de gagner du temps", "",
              grille([
                  K("Audit IA de votre activité", "On observe vos tâches, vos outils et vos irritants, sur place ou à distance, pour repérer ce qui mérite vraiment d'être amélioré, et ce qui ne vaut pas la peine.", 1, "Comprendre", icon="search"),
                  K("Outils de pilotage", "Tableaux de bord, suivi des missions et des échéances, générateurs de devis ou de propositions : un outil simple, fait pour votre façon de travailler.", 2, "Piloter", icon="case", cls=" dore"),
                  K("Automatisations", "Relances, transferts de données, notifications, routines : vos outils se parlent et les tâches sans valeur disparaissent.", 3, "Automatiser", icon="doc", cls=" dore"),
                  K("Agents et assistants IA", "Un assistant qui connaît vos règles, vos documents et votre vocabulaire, pour rédiger, synthétiser, préparer ou répondre à votre place, sous votre contrôle.", 4, "Assister", icon="chat"),
              ], 2, "gdeux g4"))
    p3 = page("methode", "Comment on travaille", "Comment on travaille", "",
              etapes([("Comprendre", "Un rendez-vous pour clarifier votre besoin, puis un audit si nécessaire."),
                      ("Construire", "Je construis l'outil avec vous, sur vos données réelles, et on l'ajuste ensemble."),
                      ("Mettre en place", "Livré prêt à l'emploi, avec une prise en main pour vous et votre équipe.")], 3)
              + '<p class="note anim" style="--i:6">Vos données restent sous contrôle : la protection des données clients et le RGPD sont pris en compte dès la conception.</p>'
              + '<p class="note anim" style="--i:7">Artisan ? Un outil peut être co-construit dans le cadre d\'une <a href="/formations-fafcea">formation financée par le FAFCEA</a>.</p>')
    p4 = cta("contact", "Votre besoin ne rentre pas dans une case ?", "C'est justement là qu'on commence.",
             [bt("Prendre rendez-vous", CAL), bt("Écrire un message", "/contact", True)], "Contact")
    return [("accueil", "Accueil"), ("construire", "Ce que je construis"), ("methode", "Comment on travaille"), ("contact", "Contact")], p1 + p2 + p3 + p4


# ---------- ATELIERS ----------

ATELIERS_1 = [
    ("Personnaliser son IA", "Enregistrer votre métier, votre ton et vos consignes pour obtenir des réponses adaptées, sans tout répéter.", "personnaliser-son-ia"),
    ("Créer ses documents professionnels", "Courriers, comptes rendus, propositions : produire des documents fiables et à votre image.", "documents-professionnels"),
    ("Créer ses contenus", "Publications, newsletters, textes de site : une méthode pour produire vite sans perdre votre style.", "creer-ses-contenus"),
    ("Créer ses visuels", "Des visuels professionnels pour vos réseaux et vos supports, sans logiciel compliqué.", "creer-ses-visuels"),
    ("Exploiter ses données", "Analyser un tableau, faire une synthèse chiffrée, repérer ce qui compte dans vos données.", "exploiter-ses-donnees"),
    ("Découvrir Notion", "Créer votre première base pour organiser clients, tâches ou projets.", "decouvrir-notion"),
    ("Alléger son quotidien", "Transformer une liste de tâches dispersée en routine claire, avec l'IA comme assistant d'organisation.", None),
    ("Stratégie de communication", "Poser vos messages, vos cibles et votre calendrier, pour que vos contenus servent un objectif.", None),
]
ATELIERS_2 = [
    ("Gérer une mission client de A à Z avec l'IA", "De la demande au compte rendu final : un circuit complet pour vos missions.", "mission-client"),
    ("Construire son tableau de bord avec l'IA", "Un tableau de bord pour piloter votre activité, dans Notion ou Google Workspace, au choix.", "tableau-de-bord"),
    ("Organiser ses priorités, échéances et relances", "Un système simple pour ne plus rien laisser filer : priorités, échéances et relances au même endroit.", None),
]
ATELIERS_3 = [
    ("IA &amp; Méthodes", "Transformer des usages IA dispersés en méthodes partagées, avec des responsabilités et des validations claires."),
    ("Communication &amp; IA", "Un système éditorial complet : stratégie, production, diffusion et relecture de vos contenus."),
    ("Pilotage &amp; IA", "Relier données, indicateurs et décisions dans un cadre commun pour piloter votre activité."),
]


def p_ateliers(ctx, mode):
    p1 = hero("accueil", "Ateliers en ligne · méthode SHIFT", "Ateliers IA <em>en ligne</em>",
              "Un sujet, une séance, un résultat que vous réutilisez dès le lendemain. Les ateliers suivent ma méthode SHIFT : d'abord "
              "<strong>prendre le contrôle</strong> de son IA, puis <strong>construire</strong> ses propres outils, et enfin <strong>organiser</strong> durablement son activité.",
              [bt("Voir les prochaines dates", "#calendrier"), bt("Prendre rendez-vous", CAL, True)],
              ["En visio", "De 1 h 30 à 3 h 30", "Formations d'une journée", "ChatGPT, Claude ou Gemini"])

    def cartes(items, tag, cols, extra_dates=True):
        out = []
        for n, it in enumerate(items):
            titre, texte = it[0], it[1]
            aid = it[2] if len(it) > 2 else None
            ex = (prochaine(ctx, aid) if aid else '<p class="nd"><span>Prochaine séance</span>Dates à venir</p>') if extra_dates else \
                 '<p class="nd"><span>Prochaine séance</span>Dates à venir</p>'
            out.append(K(titre, texte, n + 1, tag, extra=ex, cls=" dore" if n % 5 == 2 else ""))
        return grille(out, cols, "serre ate" + (" ate3" if cols == 3 else ""))

    p2 = page("controle", "Prendre le contrôle", "Bien utiliser son IA au quotidien", "", cartes(ATELIERS_1, "1 h 30 · 79 €", 4))
    p3 = page("construire", "Construire", "Construire ses propres outils",
              "Pour ceux qui maîtrisent déjà les bases : vous repartez avec un outil construit pendant la séance.", cartes(ATELIERS_2, "2 h 30 · 119 €", 3))
    p4 = page("organiser", "Organiser · formations d'une journée", "Mettre l'IA au cœur de son organisation",
              "Des formations de 7 heures pour passer des usages isolés à un fonctionnement organisé.",
              cartes(ATELIERS_3, "7 h · 399 €", 3, False)
              + a_valider("À compléter : liens Billetweb et dates des ateliers marqués « Dates à venir », dès que leurs fiches sont en ligne.", mode))
    p5 = page("calendrier", "Calendrier", "Prochains ateliers en ligne",
              "Inscription directe en ligne. Tarif membre In10pensables disponible lors de l'inscription.",
              f'<div class="verre carte dates-c compact anim" style="--i:1">{seances(ctx, tout=True)}</div>'
              f'<div class="actions" style="justify-content:center">{bt("Voir toutes les dates →", ctx["billetweb"], True)}</div>'
              + a_valider("À contrôler : liens Billetweb de chaque atelier (Mission client et Tableau de bord renvoient vers la page générale).", mode))
    p6 = cta("contact", "Un atelier pour votre équipe ?", "Tous les ateliers peuvent être organisés sur mesure pour votre entreprise.",
             [bt("Formation sur mesure", "/formation-ia-entreprise"), bt("Prendre rendez-vous", CAL, True)], "Sur mesure")
    return [("accueil", "Accueil"), ("controle", "Prendre le contrôle"), ("construire", "Construire"), ("organiser", "Organiser"),
            ("calendrier", "Calendrier"), ("contact", "Sur mesure")], p1 + p2 + p3 + p4 + p5 + p6


# ---------- FINANCER SA FORMATION ----------

def p_financer(ctx, mode):
    p1 = hero("accueil", "Financement", "Financer votre <em>formation IA</em>",
              "Indépendant, artisan, profession libérale, dirigeant ou salarié : chaque statut a son fonds de formation, et mes formations sur mesure "
              "peuvent être prises en charge par tous les OPCO et fonds de formation. On identifie le vôtre et on prépare la demande ensemble, "
              "avant le début de la formation.", [bt("Vérifier mon financement", CAL)])
    p2 = page("fonds", "Financement", "Quel fonds selon votre statut ?", "",
              grille([
                  K("FAFCEA", "Pour les chefs d'entreprise artisanale inscrits à la Chambre de métiers. Sa particularité : le <strong>parcours individualisé</strong>, une formatrice pour un participant, sur les besoins réels de l'entreprise.", 1, "Artisans", extra=bt("Les parcours FAFCEA", "/formations-fafcea", True)),
                  K("FIF PL", "Pour les professionnels libéraux (hors médecins), y compris en micro-entreprise. La prise en charge dépend des critères de votre profession.", 2, "Professions libérales", cls=" dore"),
                  K("AGEFICE", "Pour les dirigeants non salariés du commerce, de l'industrie et des services : gérants majoritaires, entrepreneurs individuels, conjoints collaborateurs.", 3, "Dirigeants"),
                  K("OPCO", "Pour former vos salariés, quel que soit votre OPCO. Si la formation dont vous avez besoin n'existe pas, je la crée sur mesure.", 4, "Salariés", extra=bt("Formation sur mesure", "/formation-ia-entreprise", True), cls=" dore"),
                  K("CPF", "Votre compte personnel de formation finance le parcours certifiant « Améliorer l'efficacité de sa TPE à l'aide de l'IA » (RS7311).", 5, "Tout le monde", extra=bt("Le parcours CPF", "/formation-cpf", True)),
              ], 3, "serre fonds"))
    p3 = page("savoir", "Bon à savoir", "Bon à savoir", "",
              grille([
                  K("Avant la formation", "La demande de prise en charge se fait <strong>avant</strong> le début de la formation.", 1, icon="cal"),
                  K("Montants et conditions", "Les montants et les conditions varient selon le fonds, votre profession et votre statut : on les vérifie ensemble.", 2, icon="doc", cls=" dore"),
                  K("Organisme certifié", "Les formations financées sont portées par un organisme certifié Qualiopi.", 3, icon="shield"),
                  K("Positionnement", "Pour une inscription financée, un entretien de positionnement a lieu avant l'inscription.", 4, icon="chat", cls=" dore"),
              ], 2, "gdeux g4s")
              + a_valider("À valider : formations éligibles par fonds (Pass IA 360°, journées, ateliers en ligne ?) et nom de l'organisme Qualiopi porteur.", mode))
    p4 = cta("contact", "Votre formation peut-elle être financée ?", "On vérifie en 30 minutes votre statut, votre fonds et les démarches.",
             [bt("Prendre rendez-vous", CAL)], "Contact")
    return [("accueil", "Accueil"), ("fonds", "Quel fonds ?"), ("savoir", "Bon à savoir"), ("contact", "Contact")], p1 + p2 + p3 + p4


# ---------- FORMATION SUR MESURE ----------

def p_sur_mesure(ctx, mode):
    p1 = hero("accueil", "Intra ou inter-entreprise", "Votre formation n'existe pas encore ? <em>Je la crée.</em>",
              "Une formation IA construite pour vous : vos outils, vos documents, vos obligations et vos tâches répétitives. Pour votre équipe (intra) "
              "ou avec d'autres professionnels (inter-entreprise), dans vos locaux, en Gironde ou à distance.",
              [bt("Construire ma formation", CAL)],
              ["Programme sur mesure", "Intra ou inter-entreprise", "Sur site ou à distance", "Prise en charge par votre OPCO ou fonds"])
    p2 = page("activite", "Sur mesure", "Une formation adaptée à votre activité", "",
              '<div class="cta-c"><div class="verre carte gcarte anim" style="--i:1"><p class="gp">Vous avez un besoin précis et aucune formation existante n\'y répond ? '
              'Je conçois le programme avec vous, et il est pris en charge par votre OPCO ou votre fonds de formation. Par exemple, une formation à l\'IA '
              'qui s\'inscrit dans les heures de formation continue obligatoires de votre profession (ALUR pour l\'immobilier, DDA pour l\'assurance).</p></div></div>')
    p3 = page("gains", "Ce que votre équipe y gagne", "Ce que votre équipe y gagne", "",
              grille([
                  K("Un cadre commun", "Des règles claires : quoi confier à l'IA, comment vérifier, quelles données ne jamais transmettre.", 1, icon="shield"),
                  K("Des usages concrets", "Courriers, comptes rendus, synthèses, relances, contenus : chaque exercice part de vos documents réels.", 2, icon="doc", cls=" dore"),
                  K("Des outils qui restent", "Des assistants et des modèles réutilisables, paramétrés pendant la formation, que l'équipe garde ensuite.", 3, icon="case"),
              ], 3, "", "max-height:340px"))
    p4 = page("methode", "Comment on construit la formation", "Comment on construit la formation", "",
              etapes([("Échange de cadrage", "On repère vos besoins, vos outils et le niveau des participants."),
                      ("Programme sur mesure", "Durée, contenus et exercices adaptés. Le dossier de prise en charge est préparé avec vous."),
                      ("Formation et suivi", "Des séances pratiques, puis un bilan pour vérifier ce qui est réellement utilisé.")], 3))
    p5 = cta("contact", "Un besoin de formation précis ?", "", [bt("Prendre rendez-vous", CAL), bt("Écrire un message", "/contact", True)], "Contact")
    return [("accueil", "Accueil"), ("activite", "Votre activité"), ("gains", "Ce que l'équipe y gagne"), ("methode", "Méthode"), ("contact", "Contact")], \
        p1 + p2 + p3 + p4 + p5


# ---------- CPF ----------

def p_cpf(ctx, mode):
    mcf = "https://www.moncompteformation.gouv.fr/espace-prive/html/#/formation/recherche/98248941100016_AETAIA/98248941100016_AETPEIA?contexteFormation=ACTIVITE_PROFESSIONNELLE"
    lab = "https://labacademie.qualiobee.fr/qualiobee/formation/1991d821-8e33-4b00-b5c8-c6ef01a25b40/registration"
    p1 = hero("accueil", "Parcours certifiant · éligible CPF", "Améliorer l'efficacité de sa TPE <em>à l'aide de l'IA</em>",
              "Une formation IA certifiante pour intégrer concrètement l'IA dans votre activité : produire, analyser, automatiser et structurer "
              "vos méthodes de travail, autour d'un projet réel.",
              [bt("S'inscrire sur Mon Compte Formation", mcf), bt("Voir la formation sur Lab Académie", lab, True)],
              ["30 heures", "3 visios individuelles", "2 ateliers de groupe", "24 h en autonomie", "Éligible CPF", "RS7311"])
    apprendre = liste([
        "Identifier les usages de l'IA réellement utiles dans votre activité.",
        "Cartographier vos processus et repérer les tâches chronophages.",
        "Automatiser des tâches avec des outils sans code.",
        "Produire des contenus professionnels avec l'IA.",
        "Personnaliser votre environnement et vos assistants IA.",
        "Analyser et synthétiser des données.",
        "Fiabiliser les résultats et garder une validation humaine.",
        "Construire des tableaux de bord et outils de pilotage simples.",
        "Construire un plan d'intégration adapté à votre activité."])
    p2 = page("apprendre", "Programme", "Ce que vous allez apprendre", "",
              grille([K("Ce que vous allez apprendre", "", 1, extra=apprendre, cls=" dore")], 1, "serre un"))
    modules = ('<ol class="lst lnum">'
               '<li><strong>Comprendre l\'impact de l\'IA</strong> sur la performance d\'une TPE : usages, limites, RGPD.</li>'
               '<li><strong>Cartographier et automatiser</strong> les tâches récurrentes.</li>'
               '<li><strong>Produire efficacement</strong> : contenus, documents, visuels.</li>'
               '<li><strong>Analyser, synthétiser et piloter</strong> avec l\'IA.</li>'
               '<li><strong>Intégrer l\'IA</strong> dans son organisation et son équipe.</li>'
               '<li><strong>Projet certifiant</strong> : construire, documenter et présenter un projet concret.</li></ol>')
    p3 = page("modules", "Programme", "Les 6 modules", "", grille([K("Les 6 modules", "", 1, extra=modules)], 1, "serre un"))
    p4 = page("certification", "Certification", "La certification", "",
              grille([
                  K("La certification",
                    "Le parcours prépare à la certification <strong>« Améliorer l'efficacité de sa TPE à l'aide de l'IA »</strong>, enregistrée au Répertoire spécifique de France Compétences "
                    "sous le numéro <strong>RS7311</strong>, détenue par CréActifs. Vous constituez un dossier à partir de votre projet (contenus produits avec l'IA, analyse de données, "
                    "paramétrage d'automatisation), puis vous le présentez devant un jury.", 1, icon="shield"),
                  K("Public et prérequis",
                    "Dirigeants de TPE, collaborateurs directs du dirigeant et indépendants ayant un projet concret d'intégration de l'IA. Il faut utiliser les outils numériques courants, "
                    "avoir déjà testé une IA générative, et disposer d'un ordinateur et d'une connexion Internet.", 2, icon="people", cls=" dore"),
              ], 2, "gdeux"))
    p5 = cta("contact", "Prêt à vous lancer ?", "On vérifie ensemble votre éligibilité et votre projet en 30 minutes.", [bt("Prendre rendez-vous", CAL)], "Contact")
    return [("accueil", "Accueil"), ("apprendre", "Ce que vous apprenez"), ("modules", "Les 6 modules"), ("certification", "Certification"),
            ("contact", "Contact")], p1 + p2 + p3 + p4 + p5


# ---------- FAFCEA ----------

def p_fafcea(ctx, mode):
    p1 = hero("accueil", "Artisans · financement FAFCEA", "Formation IA pour les artisans, <em>financée par le FAFCEA</em>",
              "Un parcours individualisé : une formatrice, un participant, et les vrais documents, outils et situations de votre entreprise. "
              "Chaque parcours dure 20 heures et associe deux thématiques du référentiel FAFCEA.",
              [bt("Étudier mon dossier en 30 min", CAL), bt("Voir la plaquette", "https://parcours-fafcea-btp.lrenov-ia.studio", True)],
              ["1 participant · 1 formatrice", "20 h ou 40 h", "Sur votre activité réelle"])
    p2 = page("parcours", "Les parcours", "Deux parcours de 20 heures", "",
              grille([
                  K("IA professionnelle + temps et priorités",
                    "<strong>Développer le digital dans son activité (10 h)</strong> : diagnostic de vos usages, personnalisation de l'IA, modèles métier réutilisables, méthode de vérification, confidentialité des données.</p>"
                    "<p><strong>Gérer son temps et ses priorités (10 h)</strong> : audit du temps, matrice de priorisation, semaine type, échéances et relances, l'IA comme assistant d'organisation.",
                    1, "Parcours 1 · 20 h"),
                  K("Stratégie + allègement de la charge mentale",
                    "<strong>Stratégie de développement (10 h)</strong> : diagnostic de l'activité, objectifs prioritaires, tableau de bord simple, plan d'action à 90 jours.</p>"
                    "<p><strong>Réduire sa charge mentale (10 h)</strong> : point de capture unique, organisation des documents, procédures, répartition entre vous, l'IA et l'automatisation.",
                    2, "Parcours 2 · 20 h", cls=" dore"),
              ], 2, "gdeux serre fafc", "max-height:330px")
              + '<p class="note anim" style="--i:4">Les deux parcours peuvent être suivis séparément ou ensemble (40 heures). Le choix entre 20 h et 40 h se fait au départ. '
                "La prise en charge reste soumise à l'éligibilité de l'entreprise et à l'accord du FAFCEA. Des formations FAFCEA classiques, sur une thématique précise, sont aussi possibles.</p>"
              + '<p class="note anim" style="--i:5">Vous n\'êtes pas artisan ? Les professions libérales passent par le FIF PL, les dirigeants du commerce et des services par l\'AGEFICE : '
                '<a href="/financer-sa-formation">voir tous les financements</a>.</p>')
    p3 = page("deroule", "Comment ça se passe", "Comment ça se passe", "",
              etapes([("Rendez-vous de 30 min", "On fait ensemble l'autodiagnostic FAFCEA en ligne, première étape du parcours."),
                      ("Montage du dossier", "On choisit le parcours et on prépare la demande de prise en charge."),
                      ("La formation", "Des séances réparties dans le temps, sur vos vrais dossiers, pour que ça reste utile après.")], 3))
    p4 = cta("contact", "Vous êtes artisan ?", "Vérifions en 30 minutes si votre formation peut être financée.", [bt("Prendre rendez-vous", CAL)], "Contact")
    return [("accueil", "Accueil"), ("parcours", "Les parcours"), ("deroule", "Comment ça se passe"), ("contact", "Contact")], p1 + p2 + p3 + p4


# ---------- À PROPOS ----------

def p_apropos(ctx, mode):
    droite = (f'<div class="verre dore photo anim" style="--i:3"><img src="{PHOTO}" alt="Laurence Borras" width="240" height="240"></div>')
    p1 = hero("accueil", "À propos", "Laurence Borras",
              "Je forme les professionnels à l'IA et je construis les agents IA et les outils sur mesure qui manquent à leur activité.",
              [bt("Prendre rendez-vous", CAL)], droite=droite)
    p1 = p1.replace('<h1 class="anim" style="--i:1">Laurence Borras</h1>',
                    '<h1 class="anim" style="--i:1">Laurence Borras</h1><p class="role anim" style="--i:1">Fondatrice de L\'Rénov IA Studio · Blanquefort, Gironde</p>')
    p2 = page("facon", "Ma façon de travailler", "Ma façon de travailler", "",
              grille([
                  K("Ma façon de travailler",
                    "Mon point de départ n'est jamais l'outil. C'est votre métier, vos documents, vos clients et vos habitudes de travail. "
                    "Une IA utile, c'est une IA qui s'insère dans ce que vous faites déjà, pas une application de plus.</p>"
                    "<p>Je travaille avec des TPE et des indépendants de métiers très différents : artisans du bâtiment, agents immobiliers, professionnels de l'assurance, "
                    "architectes d'intérieur, assistantes administratives indépendantes, commerçants… Chaque formation et chaque outil partent de cas réels.", 1, icon="people"),
                  K("Ma méthode : SHIFT",
                    "J'ai construit ma propre méthode pour passer d'un usage ponctuel de l'IA à une vraie méthode de travail : d'abord <strong>prendre le contrôle</strong> de son IA, "
                    "puis <strong>construire</strong> ses propres outils, enfin <strong>transformer</strong> durablement son organisation.", 2, icon="case", cls=" dore"),
              ], 2, "gdeux apropos"))
    p3 = page("engagements", "Mes engagements", "Mes engagements", "",
              grille([
                  K("Vos documents réels", "Des formations sur vos documents réels, jamais sur des exemples génériques.", 1, icon="doc"),
                  K("Validation humaine", "Une validation humaine systématique : l'IA prépare, vous décidez.", 2, icon="people", cls=" dore"),
                  K("Vos données protégées", "La protection des données de vos clients prise en compte dès le départ.", 3, icon="shield"),
                  K("Formations finançables", "Des formations finançables (CPF, FAFCEA, FIF PL, AGEFICE, OPCO), portées par un organisme certifié Qualiopi.", 4, icon="case", cls=" dore"),
              ], 2, "gdeux g4s")
              + a_valider("À valider : mentions de qualifications à afficher (numéro de déclaration d'activité, formatrice validée FAFCEA, habilitation RS7311, nom de l'organisme Qualiopi porteur).", mode))
    p4 = cta("contact", "Faisons connaissance", "30 minutes pour parler de votre activité.", [bt("Prendre rendez-vous", CAL)], "Contact")
    return [("accueil", "Accueil"), ("facon", "Ma façon de travailler"), ("engagements", "Mes engagements"), ("contact", "Contact")], p1 + p2 + p3 + p4


# ---------- CONTACT ----------

def p_contact(ctx, mode):
    p1 = hero("accueil", "Contact", "Parlons de <em>votre activité</em>",
              "Le plus simple : un rendez-vous de 30 minutes pour faire le point sur vos besoins, votre financement et la bonne formule.",
              [bt("Prendre rendez-vous", CAL), bt("Écrire un message", "#message", True)],
              droite=('<div class="verre dore ct-info anim" style="--i:3"><h3>Me joindre</h3>'
                      f'<div><strong>E-mail :</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></div>'
                      f'<div><strong>Téléphone :</strong> <a href="tel:{TEL_INTL}">{TEL}</a></div>'
                      f'<div><strong>Rendez-vous :</strong> <a href="{CAL}" target="_blank" rel="noopener">réserver 30 minutes</a></div>'
                      '<div><strong>Où :</strong> Blanquefort (Gironde). Interventions à Bordeaux, en Gironde et à distance.</div></div>'))
    form = ('<section class="page" id="message" hidden><div class="sur">Contact</div><h2>Écrire un message</h2>'
            '<div class="ct-un"><form class="verre ct-form" id="form-contact" action="/contact.php" method="POST">'
            '<p class="ct-piege" aria-hidden="true"><input name="_gotcha" tabindex="-1" autocomplete="off"></p>'
            '<label>Nom *<input name="nom" required autocomplete="name"></label>'
            '<label>E-mail *<input name="email" type="email" required autocomplete="email"></label>'
            '<label>Téléphone<input name="telephone" type="tel" autocomplete="tel"></label>'
            '<label>Entreprise<input name="entreprise" autocomplete="organization"></label>'
            '<label class="full">Votre métier<input name="secteur"></label>'
            '<label class="full">Votre message *<textarea name="message" required></textarea></label>'
            '<label class="full accord"><input type="checkbox" name="consent" required><span>J\'accepte que mes données soient utilisées pour répondre à ma demande '
            '(voir la <a href="/confidentialite" target="_blank" rel="noopener">politique de confidentialité</a>).</span></label>'
            '<div class="full envoi"><button type="submit" class="bouton">Envoyer</button></div>'
            '<div class="ct-retour" id="ct-retour" hidden></div></form></div></section>')
    return [("accueil", "Me joindre"), ("message", "Écrire un message")], p1 + form


# ---------- onglet « Formats » de la page Formations (contenu de l'ancienne page Formations) ----------

def p_formats():
    cartes = [
        K("Ateliers en ligne", "Un sujet précis, un résultat concret : personnaliser son IA, documents, contenus, visuels, tableau de bord, et des formations d'une journée pour organiser son activité.",
          1, "En ligne · 1 h 30 à 7 h", extra='<p class="prix">dès 79 € <small>par atelier</small></p>' + bt("Voir les ateliers", "/ateliers", True)),
        K("Pass IA 360° ou journée seule", "Trois journées en petit groupe, six personnes maximum, ou une journée à l'unité. Le programme s'adapte au groupe. Bilan à 21 jours.",
          2, "Présentiel · Blanquefort", extra='<p class="prix">690 € net <small>la journée · 1 920 € net le Pass</small></p>' + bt("Détails et dates", "/pass-ia-360", True), cls=" dore"),
        K("Parcours certifiant", "Améliorer l'efficacité de sa TPE à l'aide de l'IA (RS7311) : un projet réel, des visios individuelles et des ateliers de groupe.",
          3, "CPF · 30 heures", extra=bt("Le parcours CPF", "/formation-cpf", True)),
        K("Parcours individualisé FAFCEA", "La spécificité du FAFCEA : une formatrice pour un participant, sur les situations réelles de votre entreprise.",
          4, "Artisans · 20 ou 40 heures", extra=bt("Les parcours FAFCEA", "/formations-fafcea", True)),
        K("Formation sur mesure", "Votre formation n'existe pas encore ? Je la crée pour votre équipe ou pour un groupe de professionnels.",
          5, "Intra ou inter-entreprise", extra=bt("Formation sur mesure", "/formation-ia-entreprise", True), cls=" dore"),
        K("Financer votre formation", "OPCO, FAFCEA, FIF PL, AGEFICE ou CPF : chaque statut a son fonds de formation. On trouve le vôtre ensemble.",
          6, "Prise en charge", extra=bt("Financer ma formation", "/financer-sa-formation", True)),
    ]
    return page("formats", "Choisir votre format", "Les formats de formation", "", grille(cartes, 3, "serre fmt"))


# ---------- pages ----------

PAGES = {
    "index": dict(f=p_index, canon="/", title="Formation IA et agents IA pour TPE · Bordeaux | L'Rénov IA Studio", ld="org", og="accueil",
                  desc="Formations IA finançables (CPF, FAFCEA) et création d'agents IA et d'automatisations sur mesure pour TPE et indépendants. Bordeaux, Gironde et à distance.",
                  crumbs=None, h="Accueil", prio="1.0", sortie="index.html"),
    "assistant": dict(f=p_assistant, title="Création d'agents IA et automatisations pour TPE | L'Rénov IA Studio", og="assistant",
                      desc="Création d'agents IA, d'automatisations et d'outils de pilotage sur mesure pour TPE et indépendants : audit, construction, mise en place. Bordeaux, Gironde.",
                      crumbs=[], h="Agents IA & automatisations", prio="0.9"),
    "ateliers": dict(f=p_ateliers, title="Ateliers IA en ligne de 1 h 30 à 7 h · dès 79 € | L'Rénov IA Studio",
                     desc="Ateliers IA en ligne de 1 h 30 à 3 h 30, et formations d'une journée : personnaliser son IA, documents, contenus, visuels, données, tableau de bord, méthodes.",
                     crumbs=[("Formations", "formations")], h="Ateliers en ligne", prio="0.8"),
    "financer-sa-formation": dict(f=p_financer, title="Financer sa formation IA : FAFCEA, FIF PL, AGEFICE | L'Rénov IA Studio",
                                  desc="Formation IA financée selon votre statut : FAFCEA (artisans), FIF PL (professions libérales), AGEFICE (dirigeants), OPCO (salariés) ou CPF.",
                                  crumbs=[("Formations", "formations")], h="Financer sa formation", prio="0.8"),
    "formation-ia-entreprise": dict(f=p_sur_mesure, title="Formation IA sur mesure, intra ou inter-entreprise | L'Rénov IA Studio",
                                    desc="Formation IA sur mesure, en intra ou inter-entreprise : votre formation n'existe pas ? Je la crée. Prise en charge par votre OPCO ou votre fonds.",
                                    crumbs=[("Formations", "formations")], h="Formation sur mesure", prio="0.8"),
    "formation-cpf": dict(f=p_cpf, title="Formation IA CPF certifiante RS7311 · TPE | L'Rénov IA Studio", ld="course",
                          course={"name": "Améliorer l'efficacité de sa TPE à l'aide de l'IA (RS7311)", "time": "PT30H"},
                          desc="Formation IA éligible CPF : « Améliorer l'efficacité de sa TPE à l'aide de l'IA » (RS7311). 30 h accompagnées sur un projet réel, avec certification.",
                          crumbs=[("Formations", "formations")], h="Parcours certifiant CPF", prio="0.9"),
    "formations-fafcea": dict(f=p_fafcea, title="Formation IA artisans · parcours FAFCEA | L'Rénov IA Studio",
                              desc="Formation IA pour artisans financée par le FAFCEA : parcours individualisés de 20 h ou 40 h, sur les besoins réels de votre entreprise. Gironde et à distance.",
                              crumbs=[("Formations", "formations")], h="Parcours individualisé FAFCEA", prio="0.8"),
    "a-propos": dict(f=p_apropos, title="Laurence Borras · formatrice IA en Gironde | L'Rénov IA Studio", ld="person",
                     desc="Laurence Borras, fondatrice de L'Rénov IA Studio à Blanquefort : formatrice IA pour les professionnels et créatrice d'agents IA et d'outils sur mesure.",
                     crumbs=[], h="À propos", prio="0.6"),
    "contact": dict(f=p_contact, title="Contact · rendez-vous de 30 min | L'Rénov IA Studio",
                    desc="Contactez Laurence Borras, L'Rénov IA Studio : rendez-vous de 30 minutes, téléphone, e-mail ou formulaire. Blanquefort, Bordeaux, Gironde et à distance.",
                    crumbs=[], h="Contact", prio="0.6"),
}


def canon(slug):
    return SITE + ("/" if slug == "index" else "/" + slug)


def jsonld(slug, cfg):
    blocks = []
    if cfg.get("ld") == "org":
        blocks.append({"@context": "https://schema.org", "@graph": [
            S.ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "L'Rénov IA Studio", "inLanguage": "fr-FR"},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]}]})
    if cfg.get("ld") == "person":
        blocks.append({"@context": "https://schema.org", "@type": "Person", "name": "Laurence Borras",
                       "jobTitle": "Formatrice IA et fondatrice de L'Rénov IA Studio", "worksFor": {"@id": SITE + "/#organisation"},
                       "url": canon(slug), "image": SITE + PHOTO,
                       "sameAs": ["https://www.linkedin.com/in/laurence-borras-l-renov-ia-studio-31b0992a2"]})
    if cfg.get("ld") == "course":
        c = cfg["course"]
        blocks.append({"@context": "https://schema.org", "@type": "Course", "name": c["name"], "description": cfg["desc"],
                       "provider": {"@type": "Organization", "name": "L'Rénov IA Studio", "sameAs": SITE + "/"}, "inLanguage": "fr",
                       "timeRequired": c["time"]})
    if slug != "index":
        fil = [("Accueil", "index")] + list(cfg["crumbs"]) + [(cfg["h"], slug)]
        blocks.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": t, "item": canon(s)} for n, (t, s) in enumerate(fil)]})
    return blocks


def generer(out, mode, domaines, ctx):
    ctx = dict(ctx, mode=mode)
    urls = []
    for slug, cfg in PAGES.items():
        onglets, corps = cfg["f"](ctx, mode)
        retour = None
        if cfg["crumbs"]:
            s, t = cfg["crumbs"][-1][1], cfg["crumbs"][-1][0]
            retour = ("/" + s, "← " + t)
        og = (SITE + "/assets/vivant/apercu-" + cfg["og"] + ".png") if cfg.get("og") else SITE + PHOTO
        html_page = S.coque(canon(slug), cfg["title"], cfg["desc"], jsonld(slug, cfg), onglets, corps, mode, cfg.get("og"),
                            retour=retour, og_url=og)
        E.ecrire(os.path.join(out, cfg.get("sortie", slug + ".html")), html_page)
        urls.append((canon(slug)[len(SITE):] or "/", cfg["prio"]))
    return urls
