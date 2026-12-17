# -*- coding: utf-8 -*-
"""Succès et titres : des compteurs qui suivent le héros toute sa vie, des succès qui se
débloquent avec une annonce, et des titres à porter, affichés sur la fiche et sur la carte."""
import time

import ui
from ui import Option, m

# (identifiant, nom, comment l'obtenir, titre accordé ou None, compteur, seuil)
SUCCES = [
    ("arrivee", "Bienvenue au Refuge", "Terminer le prologue.", "Recrue", None, 0),
    ("premier_contrat", "Premier contrat", "Toucher une première prime d'Ysolde.",
     "Mercenaire", "contrats", 1),
    ("chasseur_primes", "Chasseur de primes", "Remplir 5 contrats du tableau.",
     "Chasseur-de-Primes", "contrats", 5),
    ("flaneur", "Flâneur", "Faire 3 balades aux alentours du Refuge.", "Promeneur",
     "balades", 3),
    ("campeur", "Feu de camp", "Monter le camp 3 fois en pleine aventure.", "Campeur",
     "camps", 3),
    ("marmotte", "Marmotte", "Dormir dans 3 lits trouvés en chemin.", "Marmotte", "lits", 3),
    ("premier_sang", "Premier sang", "Gagner un premier combat.", None, "victoires", 1),
    ("fouille_tout", "Fouille-tout", "Fouiller 30 lieux.", "Fouille-Tout", "fouilles", 30),
    ("oeil_lynx", "Œil de lynx", "Remarquer 5 trouvailles sans même les chercher.",
     "Œil-de-Lynx", "passives", 5),
    ("rat_biblio", "Rat de bibliothèque", "Noter 10 indices dans le journal.",
     "Rat-de-Bibliothèque", "indices", 10),
    ("pas_velours", "Pas de velours", "Réussir 3 embuscades.", "Pas-de-Velours",
     "embuscades", 3),
    ("prepare", "Préparé à tout", "Faire 3 préparatifs avant un même combat.", None, None, 0),
    ("rossignol", "Rossignol", "Crocheter 3 serrures.", "Rossignol", "serrures", 3),
    ("levier", "Levier universel", "Forcer 3 cachettes au pied-de-biche.", "Pied-de-Biche",
     "leviers", 3),
    ("bonne_etoile", "Bonne étoile", "Faire 5 réussites critiques aux tests.", "Bonne-Étoile",
     "critiques", 5),
    ("porte_poisse", "Porte-poisse", "Faire 5 échecs critiques aux tests.", "Porte-Poisse",
     "fumbles", 5),
    ("imprevisible", "Rien ne se passe comme prévu", "Vivre 5 imprévus.", None, "imprevus", 5),
    ("ventre", "Ventre sur pattes", "Manger 5 fois pendant les aventures.",
     "Ventre-sur-Pattes", "repas", 5),
    ("cartographe", "Cartographe", "Visiter tous les lieux d'une aventure.", "Cartographe",
     None, 0),
    ("pipelette", "Pipelette", "Bavarder 10 fois avec Brunehilde.", "Pipelette",
     "bavardages", 10),
    ("oreille", "L'oreille qui traîne", "Écouter 3 rumeurs à la taverne.", None, "rumeurs", 3),
    ("pigeon", "Pigeon", "Perdre 3 parties de dés contre Pépin.", "Pigeon", "des_perdus", 3),
    ("bourse", "Bourse pleine", "Posséder 300 pièces d'or.", "Bourse-Pleine", None, 0),
    ("dur_a_cuire", "Dur à cuire", "Gagner la bagarre du Refuge.", "Dur-à-Cuire", None, 0),
    ("langue_argent", "Langue d'argent", "Jouer l'inspecteur des auberges jusqu'au bout.",
     "Langue-d'Argent", None, 0),
    ("main_leste", "Main leste", "Tricher ou faire les poches sans se faire prendre.",
     "Main-Leste", None, 0),
    ("fantome", "Fausse note", "Faire taire le fantôme de la cave du Refuge.",
     "Chasse-Fantôme", None, 0),
    ("murmure_rats", "Murmure aux rats", "Se faire un ami d'un rat.", "Murmure-aux-Rats",
     None, 0),
    ("chat_noir", "Béni des ténèbres", "Gagner l'affection du Seigneur des Ténèbres.",
     "Chat-Noir", None, 0),
    ("tete_brulee", "Tête brûlée", "Ouvrir un coffre sans réfléchir. Il mordait.",
     "Tête-Brûlée", None, 0),
    ("pille_tombes", "Pille-tombes", "Terminer la Tombe des Rois-Serpents.", "Pille-Tombes",
     None, 0),
    ("brise_goule", "Le repos du loup", "Terminer le Tertre de Gilliard.", "Brise-Goule",
     None, 0),
    ("plombier", "Plombier héroïque", "Réparer la fontaine de Fontvive.", "Plombier",
     None, 0),
]
PAR_ID = {s[0]: s for s in SUCCES}
FIN_AVENTURE = {"01-tombe-rois-serpents": "pille_tombes", "02-tertre-gilliard": "brise_goule",
                "03-crypte-mecanique": "plombier"}
ATTENTE = []  # succès à annoncer au prochain moment calme


def debloquer(p, ident):
    s = p.setdefault("succes", {})
    if ident in s or ident not in PAR_ID:
        return False
    s[ident] = time.strftime("%Y-%m-%d")
    ATTENTE.append(ident)
    return True


def compter(p, cle, n=1):
    c = p.setdefault("compteurs", {})
    c[cle] = c.get(cle, 0) + n
    for ident, nom, desc, titre, compteur, seuil in SUCCES:
        if compteur == cle and c[cle] >= seuil:
            debloquer(p, ident)


def verifier(p):
    if p.get("po", 0) >= 300:
        debloquer(p, "bourse")


def annoncer(p=None):
    """Annonce les succès débloqués depuis la dernière fois."""
    if p is not None:
        verifier(p)
    while ATTENTE:
        ident = ATTENTE.pop(0)
        _, nom, desc, titre, _, _ = PAR_ID[ident]
        texte = m("A") + "✦ " + nom + "\n" + m("t") + desc
        if titre:
            texte += "\n\n" + m("v") + "Nouveau titre : « %s »" % titre + "\n" + m("d") + \
                "À porter depuis votre chambre, au Refuge (coffre à souvenirs)."
        ui.annonce("SUCCÈS DÉBLOQUÉ", texte)


def titre(p):
    return p.get("titre")


def entete_fiche(p):
    """Les premières lignes de la fiche : titre porté et nombre de succès."""
    t = titre(p)
    nb = len(p.get("succes", {}))
    lignes = []
    if t:
        lignes.append(m("A") + "« %s »" % t)
    lignes.append(m("d") + "Succès : %d sur %d" % (nb, len(SUCCES)))
    return "\n".join(lignes) + "\n\n"


def ecran(n, p):
    import heros as H
    defaut = 0
    while True:
        obtenus = p.get("succes", {})
        c = p.get("compteurs", {})
        opts, rangs = [], []
        for ident, nom, desc, ttr, compteur, seuil in SUCCES:
            if ident in obtenus:
                texte = m("v") + "Obtenu le %s." % obtenus[ident] + "\n" + m("t") + desc
                if ttr:
                    texte += "\n\n" + m("a") + "Titre : « %s »" % ttr + (
                        m("v") + "  (porté)" if p.get("titre") == ttr else m("d") +
                        "  (Entrée : le porter)")
                opts.append(Option("✓ " + nom, "« %s »" % ttr if ttr else "", apercu=(
                    nom.upper(), texte)))
            else:
                prog = "%d/%d" % (min(c.get(compteur, 0), seuil), seuil) if compteur else ""
                opts.append(Option("· " + nom, prog, apercu=(
                    nom.upper(), m("d") + "Pas encore obtenu." + "\n" + m("t") + desc + (
                        "\n\n" + m("d") + "Titre : « %s »" % ttr if ttr else ""))))
            rangs.append(ident)
        opts.append(Option("Ne porter aucun titre", actif=bool(p.get("titre"))))
        opts.append(Option("Retour"))
        i = ui.choisir("SUCCÈS ET TITRES", opts, defaut=min(defaut, len(opts) - 1),
                       droite="%d / %d" % (len(obtenus), len(SUCCES)),
                       intro=m("d") + "Choisissez un succès obtenu pour porter son titre.")
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        if i == len(opts) - 2:
            p["titre"] = None
            H.sauver(n, p)
            continue
        ident = rangs[i]
        ttr = PAR_ID[ident][3]
        if ident in obtenus and ttr:
            p["titre"] = ttr
            H.sauver(n, p)
            ui.annonce("TITRE", m("t") + "On vous appellera désormais " + m("A") + "%s « %s »"
                       % (p["nom"], ttr) + m("t") + ". Brunehilde l'a déjà gravé sur votre "
                       "chope.")
