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

import creation
import regles as R
import ui
from ui import Champ, Option, m

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.expanduser("~/monos/jdr")
TITRE = "LA TOUR DE CENDRE"
ANCIENNES = {  # héros créés avec les toutes premières versions
    "Guerrier": {"vie": 14, "force": 4, "ruse": 1, "magie": 0},
    "Mage": {"vie": 9, "force": 0, "ruse": 2, "magie": 4},
    "Voleur": {"vie": 11, "force": 1, "ruse": 4, "magie": 1},
}
OBJETS = {  # objets de l'histoire : (description, caractéristique du jeu, bonus)
    "Potion": ("Une potion de soins : rend 6 PV.", "soin", 6),
    "Epee courte": ("+1 en force.", "force", 1),
    "Baton de frene": ("+1 en magie.", "magie", 1),
    "Dague fine": ("+1 en ruse.", "ruse", 1),
    "Croc de loup": ("Un trophée qui donne du cœur au ventre : +1 en force.", "force", 1),
    "Amulette usee": ("Elle vibre doucement : +1 en magie.", "magie", 1),
}
PARTIE = {"n": None, "p": None}


# ------------------------------------------------------------------ fichiers

def lire(chemin, defaut):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defaut


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(contenu, f, ensure_ascii=False)
    os.replace(chemin + ".tmp", chemin)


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
    ui.reinitialiser()


def emplacement(n):
    return "%s/partie%d.json" % (DONNEES, n)


def charger(n):
    """La partie, None si l'emplacement est vide, False si le fichier est illisible."""
    if not os.path.exists(emplacement(n)):
        return None
    p = lire(emplacement(n), False)
    return p if isinstance(p, dict) and {"nom", "classe", "vie", "scene"} <= set(p) else False


def sauver(n, p):
    p["maj"] = time.strftime("%Y-%m-%d %H:%M")
    ecrire(emplacement(n), p)


def completer(p):
    """Ajoute aux anciennes sauvegardes les champs qui leur manquent."""
    ancien = ANCIENNES.get(p["classe"], ANCIENNES["Guerrier"])
    if "base" in p and p.get("version") != 2:
        p.setdefault("potion_offerte", True)  # la version précédente l'offrait déjà
    p.setdefault("base", {k: ancien[k] for k in ("force", "ruse", "magie")})
    p.setdefault("pvmax", ancien["vie"])
    p.setdefault("sac", [])
    p.setdefault("recus", [])
    if not p.get("potion_offerte"):
        p["sac"].append("Potion")
        p["potion_offerte"] = True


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
CHIFFRES = {
    "0": ["█▀█", "█ █", "▀▀▀"], "1": [" ▀█", "  █", "  ▀"], "2": ["▀▀█", "█▀▀", "▀▀▀"],
    "3": ["▀▀█", " ▀█", "▀▀▀"], "4": ["█ █", "▀▀█", "  ▀"], "5": ["█▀▀", "▀▀█", "▀▀▀"],
    "6": ["█▀▀", "█▀█", "▀▀▀"], "7": ["▀▀█", "  █", "  ▀"], "8": ["█▀█", "█▀█", "▀▀▀"],
    "9": ["█▀█", "▀▀█", "▀▀▀"],
}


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
    return {n: charger(n) for n in (1, 2, 3)}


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
    lieu = histoire.get(p["scene"], {}).get("lieu", "?")
    lignes = [m("b") + p["nom"] + m("d") + "  ·  %s %s" % (p["classe"], p.get("espece", "")),
              kv("PV", "%d / %d" % (p["vie"], p.get("pvmax", p["vie"]))) + "    " + kv("Lieu", lieu)]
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
            label, tag = "Emplacement %d" % n, ui.couper("%s · %s" % (p["nom"], p["classe"]), 26)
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
    sauver(n, p)
    jouer(n, p, histoire)


def continuer(histoire):
    choix = choisir_emplacement(histoire, nouvelle=False)
    if not choix:
        return
    n, p = choix
    if not p or p["scene"] not in histoire:
        ui.annonce("CONTINUER", m("r") + "Cette partie ne peut pas être reprise.")
        return
    jouer(n, p, histoire)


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
    ]
    for c, cle in zip(champs, ("couleur", "fond", "effets", "vitesse")):
        c.regler(ui.OPTIONS[cle])

    def changer(_):
        for c, cle in zip(champs, ("couleur", "fond", "effets", "vitesse")):
            ui.OPTIONS[cle] = c.cle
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
    m("a") + "Ctrl + C" + m("t") + "    quitter",
    "",
    m("A") + "CRÉATION DU HÉROS",
    m("t") + "Chaque choix montre sa description pendant que vous parcourez la liste : il "
             "n'y a jamais de « Valider ? Oui / Non ». Revenez en arrière à tout moment ; "
             "vos choix sont gardés.",
    m("t") + "Sur les écrans à cases, Entrée coche ou décoche. Sur les réglages, ◀ ▶ "
             "change la valeur et Échap revient.",
    "",
    m("A") + "AVENTURE",
    m("t") + "La partie est sauvegardée à chaque scène. Un jet de d20 décide des actions "
             "risquées : 20 réussit toujours, 1 échoue toujours.",
    "",
    m("A") + "RÈGLES",
    m("d") + "This work includes material from the System Reference Document 5.2.1 "
             "(« SRD 5.2.1 ») by Wizards of the Coast LLC, available at "
             "https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative "
             "Commons Attribution 4.0 International License, available at "
             "https://creativecommons.org/licenses/by/4.0/legalcode.",
    m("d") + "Termes du SRD 5.2.1 français ; descriptions résumées librement.",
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


def gros_nombre(n):
    lignes = ["", "", ""]
    for c in str(n):
        for i in range(3):
            lignes[i] += CHIFFRES[c][i] + " "
    return [l.rstrip() for l in lignes]


def lancer_de(stat, bonus, objectif, chanceux=False):
    de = random.randint(1, 20)
    relance = False
    if de == 1 and chanceux:
        de, relance = random.randint(1, 20), True
    W = ui.largeur_utile()

    def ecran(valeur, final, flash=False):
        haut = ui.entete("JET DE " + stat.upper(), droite="objectif %d" % objectif)
        role = "b"
        if final:
            role = "v" if reussi else "r"
        chiffres = gros_nombre(valeur)
        corps = ["", ""]
        corps.append(m("f") + ui.centrer("╭" + "─" * 11 + "╮", W))
        for l in chiffres:
            corps.append(m("f") + ui.centrer("│" + m(role) + l.center(11) + m("f") + "│", W))
        corps.append(m("f") + ui.centrer("╰" + "─" * 11 + "╯", W))
        corps.append(m("d") + ui.centrer("d20", W))
        corps.append("")
        if final:
            corps.append(m("t") + ui.centrer("%d %s %d = %d" % (de, "+" if bonus >= 0 else "−",
                                                                abs(bonus), de + bonus), W))
            corps.append("")
            corps.append(m("H" if flash else role) + ui.centrer(verdict, W))
            if relance:
                corps += ["", m("d") + ui.centrer("Chance : votre 1 a été relancé.", W)]
        return ui._composer(haut, corps, ui.pied(("Entrée", "continuer")) if final else "")

    reussi = de == 20 or (de != 1 and de + bonus >= objectif)
    verdict = ("RÉUSSITE CRITIQUE !" if de == 20 else "ÉCHEC CRITIQUE !" if de == 1
               else "RÉUSSITE" if reussi else "ÉCHEC")
    if ui.OPTIONS.get("effets"):
        ui.transition(ecran(random.randint(1, 20), False))
        for i in range(14):
            ui.peindre(ecran(random.randint(1, 20), False))
            ui.pause(0.03 + i * 0.012)
        ui._eclair(ecran(de, True, flash=True))
        ui.peindre(ecran(de, True))
    else:
        ui.transition(ecran(de, True))
    ui.vider()
    while ui.touche() not in ui.VALIDER + ui.DROITE + ui.RETOUR + ui.GAUCHE:
        pass
    return reussi


def apercu_objet(nom):
    base, n = R.nom_objet(nom)
    if base in OBJETS:
        return (base.upper(), m("t") + OBJETS[base][0])
    arme = R.arme_de(base)
    if arme:
        a = R.ARMES[arme]
        texte = kv("Dégâts", "%s %s" % (a["des"], a["type"])) + "\n" + kv(
            "Propriétés", ", ".join(a["props"]) or "aucune") + "\n" + kv("Botte", a["botte"])
        return (base.upper(), texte)
    if base in R.ARMURES:
        ca, cat, plafond, force = R.ARMURES[base]
        txt = "Armure %s : CA %d%s." % (cat, ca, " + Dextérité" if plafond == 99 else (
            " + Dextérité (max %d)" % plafond if plafond else ""))
        return (base.upper(), m("t") + txt + ("\nForce %d conseillée." % force if force else ""))
    if base == "Bouclier":
        return ("BOUCLIER", m("t") + "+2 à la CA.")
    return (base.upper(), m("t") + "Un objet de votre équipement.")


def inventaire():
    n, p = PARTIE["n"], PARTIE["p"]
    if not p:
        return
    defaut = 0
    while True:
        peut_boire = "Potion" in p["sac"] and 0 < p["vie"] < p["pvmax"]
        opts = []
        if "choix" in p:
            opts.append(Option("Fiche du personnage", "", apercu=(
                "FICHE", m("t") + "Toutes vos valeurs : caractéristiques, compétences, "
                                  "attaques, sorts.")))
        for o in p["sac"]:
            tag = "boire" if o == "Potion" and peut_boire else ""
            opts.append(Option(o, tag, apercu=lambda o=o: apercu_objet(o)))
        opts.append(Option("Refermer le sac", ""))
        i = ui.choisir("INVENTAIRE", opts, defaut=defaut,
                       droite="PV %d / %d · %d po" % (p["vie"], p["pvmax"], p.get("po", 0)))
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        label = opts[i].label
        if label == "Fiche du personnage":
            ui.lire("FICHE · " + p["nom"].upper(), creation.texte_fiche(
                p["choix"], vie=p["vie"], sac=p["sac"], po=p.get("po", 0)))
        elif label == "Potion" and peut_boire:
            p["sac"].remove("Potion")
            avant = p["vie"]
            p["vie"] = min(p["pvmax"], p["vie"] + OBJETS["Potion"][2])
            sauver(n, p)
            ui.annonce("POTION", m("v") + "Vous récupérez %d PV." % (p["vie"] - avant))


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
                          [("Retour au menu principal", "")])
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
        elif lancer_de(c["jet"], total(p, c["jet"]), c["difficulte"],
                       p.get("espece") == "Halfelin"):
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
