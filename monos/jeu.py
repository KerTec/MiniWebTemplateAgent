#!/usr/bin/env python3
"""La Tour de Cendre : jeu de rôle textuel pour iSH.

Règles : SRD 5.2.1 de Wizards of the Coast LLC, licence CC BY 4.0
(https://www.dndbeyond.com/srd, https://creativecommons.org/licenses/by/4.0/legalcode).
"""
import json
import os
import random
import sys
import time

import aventures as AV
import carte  # noqa: F401  (ancienne carte, pour les tout premiers héros)
import refuge
import creation
import heros as H
import progression as PG
import regles as R
import ui
import vue as VU
from ui import Champ, Option, m

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = H.DONNEES
TITRE = "LA TOUR DE CENDRE"
OBJETS = H.ANCIENS_OBJETS
PARTIE = {"n": None, "p": None}


# ------------------------------------------------------------------ fichiers

lire = H.lire
ecrire = H.ecrire


def charger_options():
    o = lire(DONNEES + "/options.json", {})
    couleur = ui.ANCIENS.get(o.get("couleur"), o.get("couleur"))
    if couleur in [t[0] for t in ui.THEMES]:
        ui.OPTIONS["couleur"] = couleur
    if o.get("fond") in ("noir", "blanc"):
        ui.OPTIONS["fond"] = o["fond"]
    if o.get("vitesse") in ui.FACTEURS:
        ui.OPTIONS["vitesse"] = o["vitesse"]
    if isinstance(o.get("effets"), bool):
        ui.OPTIONS["effets"] = o["effets"]
    if o.get("difficulte") in DIFFICULTES:
        ui.OPTIONS["difficulte"] = o["difficulte"]
    if o.get("vue") in [c for c, _ in VU.MODES]:
        ui.OPTIONS["vue"] = o["vue"]
    appliquer_difficulte()
    ui.reinitialiser()


DIFFICULTES = {"solo": 2.0, "heroique": 1.5, "srd": 1.0}


def appliquer_difficulte():
    R.FACTEUR_PV = DIFFICULTES.get(ui.OPTIONS.get("difficulte", "solo"), 2.0)


charger = H.charger
sauver = H.sauver
completer = H.completer


def total(p, stat):
    bonus = sum(OBJETS[o][2] for o in p.get("sac", []) if o in OBJETS and OBJETS[o][1] == stat)
    return p["base"][stat] + bonus


# ------------------------------------------------------------------ dessins

TOUR = [  # la tour : ▒ = fenêtre allumée, ▲ = flèche
    "          ▲          ",
    "         ▐█▌         ",
    "         ███         ",
    "        ▐█▒█▌        ",
    "        ▐███▌        ",
    "        ▐█▒█▌        ",
    "       ▐█████▌       ",
    "       ▐██▀██▌       ",
    "  ▁▂▃▄▅███▌▐███▅▄▃▂▁  ",
]
PETITE_TOUR = [
    "     ▲     ",
    "    ▐▒▌    ",
    "   ▐███▌   ",
    " ▂▄██▌▐██▄▂ ",
]
def toile(art, largeur, hauteur, particules, lueur):
    """Art de la tour centré, avec cendres et braises, en lignes balisées."""
    grille = [[(" ", "t")] * largeur for _ in range(hauteur)]
    x0 = (largeur - max(len(l) for l in art)) // 2
    y0 = hauteur - len(art)
    for y, ligne in enumerate(art):
        for x, c in enumerate(ligne):
            if c != " ":
                role = "d"
                if c == "▒":
                    c, role = "█", ("A" if lueur else "a")
                elif c in "▁▂▃▄▅" and y == len(art) - 1:
                    role = "f"
                elif c == "▲":
                    role = "o"
                grille[y0 + y][x0 + x] = (c, role)
    for x, y, c, role in particules:
        if 0 <= y < hauteur and 0 <= x < largeur and grille[y][x][0] == " ":
            grille[y][x] = (c, role)
    lignes = []
    for rangee in grille:
        s, courant = "", None
        for c, role in rangee:
            if role != courant:
                s += m(role)
                courant = role
            s += c
        lignes.append(s)
    return lignes


def animer(particules, largeur, hauteur, art):
    """Fait tomber la cendre et monter les braises d'un cran."""
    suite = []
    for x, y, c, role in particules:
        if role == "x":
            y += 1
            x += random.choice((0, 0, 0, -1, 1))
        else:
            y -= 1
            x += random.choice((0, 0, -1, 1))
        if 0 <= y < hauteur and 0 <= x < largeur:
            suite.append((x, y, c, role))
    if random.random() < 0.7:
        suite.append((random.randrange(largeur), 0, random.choice("·.˙"), "x"))
    if art and random.random() < 0.5:
        haut = hauteur - len(art)
        suite.append((largeur // 2 + random.choice((-1, 0, 1)), haut, random.choice("·'"), "a"))
    return suite


# ------------------------------------------------------------------ menu principal

def parties():
    return H.parties()


def ecran_menu(options, pos, particules, lueur, revele=None, flash=False):
    W = ui.largeur_utile()
    cols, rows = ui.taille()
    art = TOUR if rows >= 27 else (PETITE_TOUR if rows >= 21 else [])
    ciel = 2 if art else 0
    lignes = toile(art, W, len(art) + ciel, particules, lueur) if art else []
    titre = " ".join(TITRE).replace("   ", "   ")
    if revele is not None:
        titre = titre[:revele]
    lignes += ["", m("A") + ui.centrer(titre, W),
               m("f") + ui.centrer("───  " + m("d") + "jeu de rôle textuel" + m("f") + "  ───", W), ""]
    largeur_menu = 26
    gauche = (W - largeur_menu) // 2
    if revele is None:
        for i, o in enumerate(options):
            if i == pos:
                role = "H" if flash else "S"
                txt = m(role) + ui.remplir(" ▶ " + o.label, largeur_menu) + m("t")
            elif o.actif:
                txt = m("t") + "   " + o.label
            else:
                txt = m("x") + "   " + o.label
            lignes.append(" " * gauche + txt)
        lignes += ["", m("d") + ui.centrer(options[pos].tag, W)]
    haut = max(0, (rows - 1 - len(lignes)) // 3)
    lignes = [""] * haut + lignes
    return ui._composer(lignes, [], ui.pied(("↑↓", "choisir"), ("→", "valider")))


def menu_principal(histoire, premiere_fois):
    sauvees = parties()
    existe = any(p for p in sauvees.values())
    options = [
        Option("Nouvelle partie", "Créez un héros et commencez l'aventure."),
        Option("Continuer", "Reprenez une partie sauvegardée." if existe
               else "Aucune partie sauvegardée pour l'instant.", actif=existe),
        Option("Paramètres", "Couleurs, fond, effets et vitesse."),
        Option("Aide", "Les touches et les règles du jeu."),
        Option("Quitter", "Retour au terminal MonOS."),
    ]
    pos = 1 if existe else 0
    particules, lueur, tic = [], True, 0
    W = ui.largeur_utile()
    rows = ui.taille()[1]
    art = TOUR if rows >= 27 else (PETITE_TOUR if rows >= 21 else [])
    hauteur = len(art) + 2 if art else 0
    if premiere_fois and ui.OPTIONS.get("effets"):
        for _ in range(12):  # la cendre commence à tomber
            particules = animer(particules, W, hauteur, art)
        ui.fondu(ecran_menu(options, pos, particules, lueur, revele=0))
        titre = len(" ".join(TITRE))
        for r in range(0, titre + 1, 2):
            particules = animer(particules, W, hauteur, art)
            ui.peindre(ecran_menu(options, pos, particules, lueur, revele=r))
            if ui._attendre(0.03):
                break
        ui.vider()
        ui.peindre(ecran_menu(options, pos, particules, lueur))
    else:
        ui.transition(ecran_menu(options, pos, particules, lueur))
    while True:
        ui.peindre(ecran_menu(options, pos, particules, lueur))
        anime = ui.OPTIONS.get("effets") and art and tic < 700  # s'arrête après ~2 minutes
        k = ui.touche(0.16 if anime else None)
        if k is None:
            particules = animer(particules, W, hauteur, art)
            tic += 1
            if tic % 7 == 0 or random.random() < 0.05:
                lueur = not lueur
            continue
        tic = 0
        if k in ui.HAUT or k in ui.BAS:
            sens = -1 if k in ui.HAUT else 1
            i = pos
            for _ in range(len(options)):
                i = (i + sens) % len(options)
                if options[i].actif:
                    break
            pos = i
        elif k in ui.VALIDER or k in ui.DROITE or (len(k) == 1 and k in "12345"):
            if k.isdigit():
                if not options[int(k) - 1].actif:
                    continue
                pos = int(k) - 1
            ui._eclair(ecran_menu(options, pos, particules, lueur, flash=True))
            return pos


# ------------------------------------------------------------------ emplacements

def apercu_partie(n, p, histoire, nouvelle):
    if p is None:
        return ("EMPLACEMENT %d" % n, m("t") + "Emplacement libre : une nouvelle histoire peut "
                                              "commencer ici.")
    if p is False:
        return ("EMPLACEMENT %d" % n, m("r") + "Ce fichier est illisible." + (
            m("t") + "\nUne nouvelle partie le remplacera." if nouvelle else ""))
    if H.moderne(p):
        adv = AV.par_id(p["aventure"]["id"]) if p.get("aventure") else None
        lieu = adv["titre"] if adv else "au refuge"
        lignes = [m("b") + p["nom"] + m("d") + "  ·  %s %s niv %d" % (
            p["classe"], p.get("espece", ""), H.niveau_de(p)),
            kv("PV", "%d / %d" % (p["vie"], p.get("pvmax", p["vie"]))) + "    " + kv(
                "XP", "%d" % p.get("xp", 0)), kv("Lieu", lieu)]
    else:
        lieu = histoire.get(p.get("scene"), {}).get("lieu", "?")
        lignes = [m("b") + p["nom"] + m("d") + "  ·  %s %s" % (p["classe"], p.get("espece", "")),
                  kv("PV", "%d / %d" % (p["vie"], p.get("pvmax", p["vie"]))) + "    " + kv(
                      "Lieu", lieu)]
    maj = p.get("maj") or ""
    if len(maj) == 16:
        lignes.append(kv("Sauvegardée le", "%s/%s à %s" % (maj[8:10], maj[5:7], maj[11:])))
    if nouvelle:
        lignes += ["", m("r") + "Sera remplacée quand votre nouveau héros partira à l'aventure."]
    return ("EMPLACEMENT %d" % n, "\n".join(lignes))


def kv(cle, valeur):
    return m("d") + cle + " " + m("t") + valeur


def choisir_emplacement(histoire, nouvelle):
    sauvees = parties()
    opts = []
    for n in (1, 2, 3):
        p = sauvees[n]
        if p is None:
            label, tag = "Emplacement %d" % n, "libre"
        elif p is False:
            label, tag = "Emplacement %d" % n, "illisible"
        else:
            label, tag = "Emplacement %d" % n, ui.couper("%s · niv %d" % (
                p["nom"], H.niveau_de(p)), 26)
        opts.append(Option(label, tag, actif=nouvelle or bool(p),
                           apercu=apercu_partie(n, p, histoire, nouvelle)))
    libres = [i for i, n in enumerate((1, 2, 3)) if sauvees[n] is None]
    defaut = (libres[0] if libres else 0) if nouvelle else 0
    if not nouvelle:
        dates = [(sauvees[n].get("maj", ""), i) for i, n in enumerate((1, 2, 3)) if sauvees[n]]
        defaut = max(dates)[1] if dates else 0
    i = ui.choisir("NOUVELLE PARTIE" if nouvelle else "CONTINUER", opts, defaut=defaut,
                   intro=m("d") + ("Où enregistrer votre nouveau héros ?" if nouvelle
                                   else "Quelle aventure reprendre ?"))
    return None if i is None else (i + 1, sauvees[i + 1])


def nouvelle_partie(histoire):
    choix = choisir_emplacement(histoire, nouvelle=True)
    if not choix:
        return
    n, ancienne = choix
    info = {"emplacement": n, "remplace": ancienne["nom"] if ancienne else None}
    E = creation.creer(info)
    if E is None:
        return
    p = creation.finaliser(E)
    H.completer(p)
    sauver(n, p)
    adv = AV.prologue()
    if adv:  # le héros arrive au Refuge avant tout le reste
        p["aventure"] = AV.nouvel_etat(adv)
        sauver(n, p)
        if AV.jouer(n, p, adv) == "menu":
            return
    lancer_hub(n, p, histoire)


def continuer(histoire):
    choix = choisir_emplacement(histoire, nouvelle=False)
    if not choix:
        return
    n, p = choix
    if not p:
        ui.annonce("CONTINUER", m("r") + "Cette partie ne peut pas être reprise.")
        return
    H.completer(p)
    if not H.moderne(p):
        if p.get("scene") not in histoire:
            ui.annonce("CONTINUER", m("r") + "Cette partie ne peut pas être reprise.")
            return
        jouer(n, p, histoire)
        return
    if p.get("aventure"):
        adv = AV.par_id(p["aventure"]["id"])
        if adv and AV.jouer(n, p, adv) == "menu":
            return
    lancer_hub(n, p, histoire)


def lancer_hub(n, p, histoire):
    def test(n2, p2):
        p2.setdefault("scene", "debut")
        if p2["scene"] not in histoire or "fin" in histoire[p2["scene"]]:
            p2["scene"], p2["recus"] = "debut", []
        jouer(n2, p2, histoire)
        H.repos_long(p2)
        sauver(n2, p2)
    refuge.hub(n, p, test)


# ------------------------------------------------------------------ paramètres et aide

def parametres():
    themes = [(t[0], t[1]) for t in ui.THEMES]
    champs = [
        Champ("Couleur", themes, 0, apercu=lambda c: (
            "COULEUR", m("t") + "La couleur des titres, de la sélection et des barres. "
                                "L'écran change en direct.")),
        Champ("Fond", [("noir", "Noir"), ("blanc", "Blanc")], 0, apercu=lambda c: (
            "FOND", m("t") + "Le fond de l'écran pendant le jeu.")),
        Champ("Effets", [(True, "Activés"), (False, "Désactivés")], 0, apercu=lambda c: (
            "EFFETS", m("t") + "Fondus, texte lettre à lettre, dés qui roulent et cendre qui "
                               "tombe. Désactivez-les si iSH rame.")),
        Champ("Vitesse", ui.VITESSES, 1, apercu=lambda c: (
            "VITESSE", m("t") + "La vitesse des animations et du texte.")),
        Champ("Difficulté", [("solo", "Solo"), ("heroique", "Héroïque"), ("srd", "SRD")], 0,
              apercu=lambda c: ("DIFFICULTÉ", m("t") + {
                  "solo": "Votre héros affronte seul des dangers prévus pour un groupe : ses "
                          "points de vie sont doublés. Conseillé.",
                  "heroique": "Points de vie multipliés par 1,5. Pour les joueurs aguerris.",
                  "srd": "Les points de vie exacts du SRD. Très dangereux en solo."}[c])),
        Champ("Vue", VU.MODES, 0, apercu=lambda c: ("VUE À LA PREMIÈRE PERSONNE", m("t") + {
            "16m": "Une image en pixel art du lieu où vous vous trouvez, en haut de l'écran, "
                   "et les monstres face à vous pendant les combats.",
            "256": "La même image en 256 couleurs, pour les terminaux qui n'affichent pas "
                   "les 16 millions de couleurs (pierres plus grises).",
            "non": "Pas d'image : plus de place pour le texte."}[c])),
    ]
    cles = ("couleur", "fond", "effets", "vitesse", "difficulte", "vue")
    ui.OPTIONS.setdefault("difficulte", "solo")
    ui.OPTIONS.setdefault("vue", "16m")
    for c, cle in zip(champs, cles):
        c.regler(ui.OPTIONS[cle])

    def changer(_):
        for c, cle in zip(champs, cles):
            ui.OPTIONS[cle] = c.cle
        appliquer_difficulte()
        ui.reinitialiser()
        ecrire(DONNEES + "/options.json", ui.OPTIONS)

    ui.formulaire("PARAMÈTRES", champs, bouton="Retour au menu", au_changement=changer,
                  intro=m("d") + "La taille du texte se règle dans les réglages d'iSH.",
                  apercu_bouton=lambda: ("APERÇU", m("A") + "Titre" + m("t") + " · texte · "
                                         + m("d") + "détail" + m("t") + " · " + m("v")
                                         + "réussite" + m("t") + " · " + m("r") + "échec"))


AIDE = "\n".join([
    m("A") + "TOUCHES",
    m("a") + "↑ ↓" + m("t") + "  ou  " + m("a") + "z s" + m("t") + "    parcourir",
    m("a") + "→  Entrée" + m("t") + "  ou  " + m("a") + "d" + m("t") + "    choisir, valider",
    m("a") + "←  Échap" + m("t") + "  ou  " + m("a") + "q" + m("t") + "    revenir en arrière",
    m("a") + "1 à 9" + m("t") + "    choisir directement",
    m("a") + "i" + m("t") + "    inventaire et fiche (pendant l'aventure)",
    m("a") + "j" + m("t") + "    journal de quête (aventure et carte)",
    m("a") + "c" + m("t") + "    carte du donjon (pendant l'aventure)",
    m("a") + "Ctrl + C" + m("t") + "    quitter",
    "",
    m("A") + "CRÉATION DU HÉROS",
    m("t") + "Chaque choix montre sa description pendant que vous parcourez la liste : il "
             "n'y a jamais de « Valider ? Oui / Non ». Revenez en arrière à tout moment ; "
             "vos choix sont gardés.",
    m("t") + "Sur les écrans à cases, Entrée coche ou décoche. Sur les réglages, ◀ ▶ "
             "change la valeur et Échap revient.",
    "",
    m("A") + "PROLOGUE",
    m("t") + "Un nouveau héros commence par une soirée au Refuge, l'auberge au pied de la "
             "Tour de Cendre : son arrivée dépend de son historique, et chaque rencontre "
             "réagit à sa classe, son espèce et ses compétences. Il s'endort, et se "
             "réveille au Refuge, le lendemain matin.",
    "",
    m("A") + "LA VIE AU REFUGE",
    m("t") + "Entre deux aventures, vous vivez au Refuge. Dans la salle commune : le "
             "tableau des contrats, Ysolde au coin du feu, Brunehilde au comptoir (rumeurs, "
             "bière, échoppe), Pépin et ses dés, votre chambre, et la porte.",
    m("t") + "Le tableau des contrats affiche trois contrats par niveau, du niveau 1 au "
             "niveau 20 (✕ : verrouillé tant qu'aucun de vos héros n'a le niveau). Choisissez "
             "une affiche : Ysolde vous explique le problème, son histoire, qui le demande "
             "et combien c'est payé. Acceptez, puis sortez du Refuge pour partir.",
    m("t") + "En rentrant, Ysolde paie la prime si le contrat est rempli (une seule fois par "
             "contrat). En cas d'échec, pas d'inquiétude : le contrat reste à votre nom.",
    m("t") + "Sortir sans contrat, c'est partir en balade (mode libre) : la forêt, la "
             "rivière et son péage, la ferme des Merle, la chapelle en ruine, des "
             "rencontres et des petits travaux. Rentrez quand vous voulez.",
    m("t") + "Une sortie prend la journée : on rentre le soir, et Mâchefer ne laisse "
             "sortir personne la nuit. Montez dormir : la nuit soigne, fait progresser "
             "d'un niveau si vous avez l'expérience, et le matin revient.",
    m("t") + "Chaque aventure terminée rapporte la moitié de l'expérience d'un niveau : "
             "deux aventures font monter d'un niveau.",
    "",
    m("A") + "UN MONDE QUI SE SOUVIENT",
    m("t") + "Quand vous retournez dans une aventure (après une fuite, un échec, ou même "
             "après l'avoir réussie), tout est tel que vous l'avez laissé : portes ouvertes, "
             "coffres vidés, lieux explorés et fouillés, monstres tués. Ceux que vous n'avez "
             "pas achevés vous attendent, les PNJ aussi : tout ce qui n'est pas fait reste à "
             "faire. Au tableau, « ◐ » marque un contrat commencé.",
    m("t") + "L'expérience de fin d'aventure ne se gagne qu'une fois : en y retournant, "
             "seules vos nouvelles découvertes rapportent. Les alentours du Refuge, eux, se "
             "renouvellent chaque jour (mais n'oublient pas tout).",
    m("t") + "L'échoppe du refuge vend potions, matériel d'aventurier, armes et armures, et "
             "rachète vos trésors (gemmes, bijoux, curiosités…) à leur valeur ; le reste à "
             "moitié prix.",
    "",
    m("A") + "AVENTURE",
    m("t") + "La partie est sauvegardée à chaque scène. Les tests utilisent votre fiche : "
             "compétences, caractéristiques, sauvegardes. Un 20 réussit toujours, un 1 "
             "échoue toujours.",
    "",
    m("A") + "EXPLORER, SE PRÉPARER",
    m("t") + "Dans chaque lieu, « Explorer les lieux… » ouvre des actions qui ne se font "
             "qu'une fois par lieu : fouiller (Investigation : or, objets, curiosités à "
             "revendre, indices), tendre l'oreille (Perception : savoir ce qui vous attend), "
             "examiner (Histoire, Nature, Intuition… : indices et expérience).",
    m("t") + "✦ marque les actions secrètes de votre classe ou de votre espèce : cachettes "
             "du roublard, traces du rôdeur, magie détectée par le magicien, pierre qui "
             "parle au nain, et bien d'autres.",
    m("t") + "Avant un combat, « Se préparer, observer… » : embuscade (les ennemis perdent "
             "leur premier tour), points faibles (+2 pour toucher), courage (PV "
             "temporaires), arme enflammée à l'huile, eau bénite, pierre à aiguiser…",
    m("t") + "Pour aller plus vite, « Tout faire d'un coup », en tête de ces menus, "
             "lance toutes les actions et tous les préparatifs en une fois. Tous les dés "
             "roulent ensemble, puis vous lisez le bilan d'une traite. Le repas, lui, reste "
             "un choix à part.",
    m("t") + "Parfois, votre œil accroche une trouvaille sans chercher (Perception "
             "passive). En changeant de lieu, un imprévu peut survenir. Chaque action "
             "d'exploration rapporte aussi de l'expérience en fin d'aventure (« Curiosité "
             "récompensée ») : prendre son temps paie.",
    "",
    m("A") + "JOURNAL ET CARTE DU DONJON",
    m("t") + "j ouvre le journal : votre but, les objectifs de l'aventure, les indices "
             "trouvés, le récit de ce qui s'est passé, les personnages croisés et la "
             "chronique de vos aventures.",
    m("t") + "c ouvre la carte : les lieux visités, numérotés dans l'ordre de visite, et "
             "« [ ?] » pour les sorties aperçues mais pas encore explorées. ↑↓ parcourt les "
             "lieux et montre leurs sorties.",
    "",
    m("A") + "OBJETS UTILES",
    m("t") + "Les paquetages de départ sont déballés dans le sac : corde, torches, lanterne, "
             "pied-de-biche, huile, rations… Certains choix n'apparaissent que si vous avez "
             "le bon objet : descendre à la corde, forcer au pied-de-biche, crocheter avec "
             "des outils de voleur, éclairer un recoin.",
    m("t") + "Au départ d'une aventure, une torche (ou une lanterne, une lampe, un sort de "
             "lumière) s'allume : dans les lieux sombres, vos fouilles se font avec "
             "avantage. La lanterne éclaire plus loin : +2 en Perception passive.",
    m("t") + "À l'échoppe, un objet durable coûte plus cher que sa version à usage unique : "
             "torche (1 po, une aventure) ou lampe (8 po, pour toujours) ; pierre à aiguiser "
             "friable (1 po) ou durable (10 po) ; crochet de fortune (3 po, casse après "
             "usage) ou outils de voleur (25 po) ; bandages (2 po) ou trousse de soins "
             "(15 po, une fois par aventure).",
    "",
    m("A") + "REPOS, REPAS ET CAMPEMENT",
    m("t") + "Une ration se mange une fois entre deux repos. Après une pause (repos "
             "court), quelques heures dans un lit trouvé en chemin (« Dormir quelques "
             "heures ») ou un campement, on peut remanger.",
    m("t") + "L'échoppe vend trois campements, à monter dans « Explorer les lieux… », "
             "n'importe où sauf en plein combat : bivouac de fortune (3 po, usage unique, "
             "repos court, souvent réveillé), tente de voyage (15 po, une fois par "
             "aventure, repos court + 1d8 + niveau PV) et grand campement (60 po, une fois par "
             "aventure, vrai repos long : tous les PV et les sorts, presque sans risque).",
    "",
    m("A") + "ÉQUIPER, UTILISER, VENDRE",
    m("t") + "Dans le sac (touche i), choisissez un objet : vous pouvez le prendre en main, "
             "l'endosser ou le porter, l'utiliser (boire, manger, lire, allumer, jouer un "
             "air…) et, au Refuge, le vendre. Seuls l'armure, le bouclier et les bijoux "
             "portés comptent pour la CA et leurs pouvoirs.",
    m("t") + "Une arme à deux mains et un bouclier ne vont pas ensemble. Deux anneaux au "
             "plus, un seul objet au cou, au dos, aux mains, sur la tête. Les objets maudits "
             "ne se portent jamais tout seuls.",
    m("t") + "En combat, l'arme en main est proposée en premier, et « Lancer un objet » "
             "envoie une jarre explosive, une fiole d'huile enflammée ou de l'eau bénite.",
    m("t") + "Tout se revend à l'échoppe : trésors à leur valeur, le reste à moitié prix. "
             "Attention aux objets de quête : ils ouvrent parfois un passage.",
    "",
    m("A") + "SUCCÈS ET TITRES",
    m("t") + "Des succès récompensent vos exploits, petits et grands. Beaucoup donnent un "
             "titre, à porter depuis votre chambre (coffre à souvenirs) : il s'affiche "
             "en tête de votre fiche.",
    "",
    m("A") + "VUE À LA PREMIÈRE PERSONNE",
    m("t") + "En haut de l'écran, une image en pixel art du lieu où vous êtes ; en combat, "
             "les monstres se dressent face à vous et rougissent quand vous les touchez. "
             "Paramètres, Vue : 16 millions de couleurs, 256 couleurs (terminaux plus "
             "anciens) ou désactivée. Si l'écran est trop petit, l'image se réduit puis "
             "s'efface pour laisser la place au texte.",
    "",
    m("A") + "COMBAT",
    m("t") + "À votre tour : une action (attaque, sort, aptitude, fuite). Les actions bonus "
             "(Rage, Second souffle, potion…) se prennent avant l'action. Vos attaques "
             "supplémentaires, votre attaque sournoise et vos bottes d'arme s'appliquent "
             "toutes seules.",
    m("t") + "À 0 PV, vous perdez connaissance : on vous ramène au refuge et l'aventure "
             "échoue, mais votre héros survit.",
    "",
    m("A") + "MONTÉE DE NIVEAU",
    m("t") + "Points de vie, dons, compétences, sorts : chaque choix montre sa description. "
             "Un récapitulatif permet de revoir ses choix avant de valider.",
    "",
    m("A") + "RÈGLES",
    m("d") + "This work includes material from the System Reference Document 5.2.1 "
             "(« SRD 5.2.1 ») by Wizards of the Coast LLC, available at "
             "https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative "
             "Commons Attribution 4.0 International License, available at "
             "https://creativecommons.org/licenses/by/4.0/legalcode.",
    m("d") + "Termes du SRD 5.2.1 français ; descriptions résumées librement.",
    "",
    m("A") + "AVENTURES",
    m("d") + "Chaque aventure est une adaptation française libre d'une œuvre sous licence "
             "Creative Commons : auteur, titre original et licence sont affichés dans son "
             "aperçu, au tableau des contrats, et en tête de son fichier dans le dossier "
             "aventures.",
])


# ------------------------------------------------------------------ aventure

def barre_vie(p):
    W = ui.largeur_utile()
    vie, maxi = p["vie"], max(1, p["pvmax"])
    plein = int(round(W * float(vie) / maxi))
    role = "r" if vie * 3 <= maxi else "a"
    return m(role) + "━" * plein + m("f") + "─" * (W - plein)


def entete_scene(p, lieu):
    W = ui.largeur_utile()
    haut = [ui.bandeau(lieu.upper(), "PV %d / %d" % (p["vie"], p["pvmax"])), barre_vie(p)]
    gauche = m("b") + p["nom"] + m("d") + " · %s · CA %s" % (p["classe"], p.get("ca", "-"))
    if H.moderne(p):
        gauche = m("b") + p["nom"] + m("d") + " · %s niv %d · CA %s" % (
            p["classe"], H.niveau_de(p), p.get("ca", "-"))
    droite = m("d") + "FOR %+d  RUS %+d  MAG %+d" % tuple(total(p, k) for k in (
        "force", "ruse", "magie"))
    if ui.largeur(gauche) + ui.largeur(droite) + 2 <= W:
        haut.append(gauche + " " * (W - ui.largeur(gauche) - ui.largeur(droite)) + droite)
    else:
        haut += [ui.couper(gauche, W), droite]
    return haut + [""]


def scene_choisir(p, lieu, texte, options):
    """Scène : texte écrit lettre à lettre puis liste de choix ; i ouvre l'inventaire."""
    W = ui.largeur_utile()
    pos, premier = 0, True
    aide = ui.pied(("↑↓", "choisir"), ("→", "valider"), ("i", "inventaire"))

    def ecran(flash=False):
        haut = entete_scene(p, lieu)
        corps = ui.envelopper(m("t") + texte, W) + [""]
        for i, (label, tag) in enumerate(options):
            corps.append(ui._rangee("%d  %s" % (i + 1, label), tag, i == pos, flash))
        return ui._composer(haut, corps, aide), len(haut), len(haut) + len(corps) - len(options) - 1

    while True:
        lignes, debut, fin = ecran()
        if premier:
            ui.taper(lignes, debut, fin)
            premier = False
        else:
            ui.peindre(lignes)
        k = ui.touche()
        if k in ("i", "I"):
            inventaire()
            ui.transition(ecran()[0])
        elif k in ui.HAUT:
            pos = (pos - 1) % len(options)
        elif k in ui.BAS:
            pos = (pos + 1) % len(options)
        elif k in ui.VALIDER or k in ui.DROITE or (len(k) == 1 and k.isdigit()):
            if k.isdigit():
                if not 1 <= int(k) <= len(options):
                    continue
                pos = int(k) - 1
            ui._eclair(ecran(True)[0])
            return pos


def inventaire():
    n, p = PARTIE["n"], PARTIE["p"]
    if p:
        AV.catalogue()  # charge les descriptions et valeurs des objets d'aventure
        H.inventaire(n, p)


def jouer(n, p, histoire):
    completer(p)
    PARTIE.update(n=n, p=p)
    try:
        aventure(n, p, histoire)
    finally:
        PARTIE.update(n=None, p=None)


def aventure(n, p, histoire):
    while True:
        scene = histoire[p["scene"]]
        texte = scene["texte"]
        objet = scene.get("objet")
        if objet and p["scene"] not in p["recus"]:
            p["recus"].append(p["scene"])
            p["sac"].append(objet)
        if objet:
            texte += "\n\n" + m("A") + "Objet obtenu : " + objet
        sauver(n, p)
        if "fin" in scene:
            scene_choisir(p, scene["lieu"], texte + "\n\n" + m("A") + "FIN : " + scene["fin"],
                          [("Retour", "")])
            if H.moderne(p):
                p["scene"], p["recus"] = "debut", []
                p["vie"] = max(1, p["vie"])
                sauver(n, p)
            return
        possibles = scene["choix"]
        options = []
        for c in possibles:
            tag = ("%s %+d" % (c["jet"], total(p, c["jet"]))) if "jet" in c else ""
            options.append((c["texte"], tag))
        options.append(("Menu principal (partie sauvée)", ""))
        i = scene_choisir(p, scene["lieu"], texte, options)
        if i == len(possibles):
            return
        c = possibles[i]
        if "jet" not in c:
            p["scene"] = c["vers"]
        elif AV.jet("Jet de " + c["jet"], total(p, c["jet"]), c["difficulte"],
                    chanceux=p.get("espece") == "Halfelin"):
            p["scene"] = c["vers"]
        else:
            p["vie"] = max(0, p["vie"] - c["degats"])
            perte = m("r") + "Vous perdez %d PV." % c["degats"]
            if not p["vie"] and p.get("espece") == "Orc" and not p.get("acharne"):
                p["vie"], p["acharne"] = 1, True
                perte += "\n" + m("A") + "Acharnement : vous restez debout avec 1 PV !"
            p["scene"] = c["echec"] if p["vie"] > 0 else "mort"
            ui.annonce("AÏE", perte, droite="PV %d / %d" % (p["vie"], p["pvmax"]))


# ------------------------------------------------------------------ lancement

def main():
    if not sys.stdin.isatty():
        sys.exit("Lancez le jeu dans un terminal.")
    histoire = lire(os.path.join(ICI, "histoire.json"), None)
    if not histoire:
        sys.exit("histoire.json introuvable ou mal écrit.")
    charger_options()
    with ui.Session():
        premiere = True
        while True:
            i = menu_principal(histoire, premiere)
            premiere = False
            if i == 0:
                nouvelle_partie(histoire)
            elif i == 1:
                continuer(histoire)
            elif i == 2:
                parametres()
            elif i == 3:
                ui.lire("AIDE", AIDE)
            else:
                ui.fondu(ui._ECRAN["lignes"], entree=False)
                return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
