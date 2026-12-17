"""Aventures : lecture des fichiers .txt, vérification et déroulement des scènes.

Format d'un fichier d'aventure (UTF-8) :

    titre: La Tombe des Rois-Serpents
    original: Tomb of the Serpent Kings
    auteur: Skerples
    licence: CC BY-NC-SA 4.0
    lien: https://...
    niveau: 1
    lieu: Tombe
    resume: Une phrase ou deux.
    debut: entree

    monstre Gardien d'os = Squelette | PV 20
    monstre Momie-serpent | CA 11 | PV 40 | px 450 | type mort-vivant | att Poing +5 1d10+3 contondants +2d6 nécrotiques | nb 2 | vul feu | imm poison

    == entree | Entrée de la tombe
    Texte de la scène. Une ligne vide sépare les paragraphes.
    !objet Potion de soins          (effets : combat, degats, soin, or, objet, perd, xp,
    !drapeau porte_vue               drapeau, efface, repos, si, fin, prep, objectif,
                                     accompli, indice, pnj, journal, succes, quete)
    * Descendre l'escalier -> escalier
    * Examiner les dalles [Perception 12] -> dalles_ok / dalles_rate
    * {drapeau:porte_vue, !objet:Clé} Forcer la porte [Athlétisme 13] -> ok / rate
"""
import copy
import os
import random
import re
import time

import bestiaire as B
import combat as CB
import exploration as EX
import heros as H
import journal as JO
import progression as PG
import regles as R
import succes as SU
import ui
import vue as VU
from ui import m

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(ICI, "aventures")
CARAC = ("FOR", "DEX", "CON", "INT", "SAG", "CHA")
COMPS = set(R.CARAC_COMP)
CHIFFRES = {
    "0": ["█▀█", "█ █", "▀▀▀"], "1": [" ▀█", "  █", "  ▀"], "2": ["▀▀█", "█▀▀", "▀▀▀"],
    "3": ["▀▀█", " ▀█", "▀▀▀"], "4": ["█ █", "▀▀█", "  ▀"], "5": ["█▀▀", "▀▀█", "▀▀▀"],
    "6": ["█▀▀", "█▀█", "▀▀▀"], "7": ["▀▀█", "  █", "  ▀"], "8": ["█▀█", "█▀█", "▀▀▀"],
    "9": ["█▀█", "▀▀█", "▀▀▀"],
}


# ------------------------------------------------------------------ lecture

class Erreur(Exception):
    pass


def _test(txt):
    mots = txt.split()
    if len(mots) >= 3 and mots[0].lower() == "sauv":
        return ("sauv", mots[1].upper(), int(mots[2]))
    dd = int(mots[-1])
    quoi = " ".join(mots[:-1])
    if quoi.upper() in CARAC:
        return ("carac", quoi.upper(), dd)
    return ("comp", [c.strip() for c in quoi.split("/")], dd)


def _conditions(txt):
    out = []
    for c in txt.split(","):
        c = c.strip()
        if not c:
            continue
        neg = c.startswith("!")
        c = c.lstrip("!").strip()
        cle, _, val = c.partition(":")
        out.append((neg, cle.strip(), val.strip()))
    return out


def _liste_monstres(txt):
    out = []
    for morceau in txt.split(","):
        morceau = morceau.strip()
        if not morceau:
            continue
        nb = 1
        if "*" in morceau:
            morceau, n = morceau.rsplit("*", 1)
            nb = int(n)
        out.append((morceau.strip(), nb))
    return out


RE_ATT = re.compile(r"^(?P<nom>.+?) \+(?P<b>\d+) (?P<d>[\dd+\-]+) (?P<t>\S+)"
                    r"(?: \+(?P<d2>[\dd+]+) (?P<t2>\S+))?(?P<reste>.*)$")


def _monstre(ligne):
    corps = ligne[len("monstre "):]
    morceaux = [x.strip() for x in corps.split("|")]
    tete = morceaux[0]
    base = None
    base_nom = None
    if "=" in tete:
        nom, base_nom = [x.strip() for x in tete.split("=", 1)]
        base = B.chercher(base_nom)
        if not base:
            raise Erreur("monstre de base inconnu : %s" % base_nom)
    else:
        nom = tete
    d = dict(base) if base else dict(nom=nom, ca=10, pv=10, px=10, fp=0, type="monstruosité",
                                     attaques=[], nb=1, res=[], imm=[], vul=[], sp=None,
                                     regen=0, sauv=None, init=1, feminin=False)
    d = dict(d)
    d["nom"] = nom
    if base_nom:
        d["modele"] = base["nom"]
    nouvelles = []
    for mc in morceaux[1:]:
        cle, _, val = mc.partition(" ")
        cle = cle.lower()
        val = val.strip()
        if cle == "ca":
            d["ca"] = int(val)
        elif cle == "pv":
            d["pv"] = int(val)
        elif cle == "px":
            d["px"] = int(val)
        elif cle == "type":
            d["type"] = val
        elif cle == "nb":
            d["nb"] = int(val)
        elif cle in ("res", "imm", "vul"):
            d[cle] = [x.strip() for x in val.split(",") if x.strip()]
        elif cle == "regen":
            d["regen"] = int(val)
        elif cle == "sauv":
            d["sauv"] = int(val)
        elif cle == "init":
            d["init"] = int(val)
        elif cle == "f":
            d["feminin"] = True
        elif cle == "m":
            d["feminin"] = False
        elif cle == "propre":
            d["propre"] = True
        elif cle == "att":
            mt = RE_ATT.match(val)
            if not mt:
                raise Erreur("attaque illisible : %s" % val)
            reste = mt.group("reste").split()
            etat = None
            dist = "dist" in reste
            reste = [x for x in reste if x != "dist"]
            if len(reste) >= 3:
                etat = (reste[0], reste[1].upper(), int(reste[2]))
            plus = (mt.group("d2"), mt.group("t2")) if mt.group("d2") else None
            nouvelles.append(B.A(mt.group("nom"), int(mt.group("b")), mt.group("d"),
                                 mt.group("t"), plus=plus, etat=etat, portee=dist))
        elif cle == "sp":
            x = val.split()
            # sp Souffle de feu 5 DEX 13 7d6 feu
            i = next(k for k, mot in enumerate(x) if mot.upper() in CARAC)
            d["sp"] = B.S(" ".join(x[:i - 1]), int(x[i - 1]), x[i].upper(), int(x[i + 1]),
                          x[i + 2], x[i + 3] if len(x) > i + 3 else "")
        else:
            raise Erreur("champ de monstre inconnu : %s" % cle)
    if nouvelles:
        d["attaques"] = nouvelles
    if d.get("sauv") is None:
        fp = d.get("fp") or B.FP_PX.get(d["px"], 1)
        d["sauv"] = (2 if fp < 5 else 3 if fp < 9 else 4) - 1 + (2 if fp >= 10 else 0)
    if not d["attaques"]:
        raise Erreur("monstre sans attaque : %s" % nom)
    return nom, d


def lire_aventure(chemin):
    meta = {"fichier": os.path.basename(chemin)}
    scenes, monstres, ordre, objets, valeurs = {}, {}, [], {}, {}
    sc = None
    num = 0
    with open(chemin, encoding="utf-8") as f:
        lignes = f.read().split("\n")
    for brut in lignes:
        num += 1
        s = brut.strip()
        try:
            if s.startswith("#"):
                continue
            if s.startswith("== "):
                tete = s[3:]
                ident, _, lieu = tete.partition("|")
                ident = ident.strip()
                if ident in scenes:
                    raise Erreur("scène en double : %s" % ident)
                sc = dict(id=ident, lieu=lieu.strip() or None, texte=[], choix=[], effets=[],
                          ligne=num)
                scenes[ident] = sc
                ordre.append(ident)
                continue
            if sc is None:
                if not s:
                    continue
                if s.startswith("monstre "):
                    nom, d = _monstre(s)
                    monstres[nom] = d
                    continue
                if s.startswith("objet "):
                    nom, _, desc = s[len("objet "):].partition(":")
                    nom = nom.strip()
                    mv = re.match(r"(.*?)\s*\((\d+) po\)$", nom)
                    if mv:  # « objet Rubis (50 po): … » : objet de valeur, revendable
                        nom = mv.group(1)
                        valeurs[nom] = int(mv.group(2))
                    objets[nom] = desc.strip()
                    continue
                cle, _, val = s.partition(":")
                meta[cle.strip()] = val.strip()
                continue
            if s.startswith("* "):
                mt = re.match(r"^\*\s*(?:\{(?P<cond>[^}]*)\}\s*)?(?P<texte>.+?)\s*"
                              r"(?:\[(?P<test>[^\]]+)\])?\s*->\s*(?P<cibles>.+)$", s)
                if not mt:
                    raise Erreur("choix illisible : %s" % s)
                cibles = [c.strip() for c in mt.group("cibles").split("/")]
                choix = dict(texte=mt.group("texte"), cond=_conditions(mt.group("cond") or ""),
                             test=_test(mt.group("test")) if mt.group("test") else None,
                             cibles=cibles)
                if choix["test"] and len(cibles) != 2:
                    raise Erreur("un test demande deux issues (réussite / échec) : %s" % s)
                sc["choix"].append(choix)
                continue
            if s.startswith("!"):
                cmd, _, val = s[1:].partition(" ")
                cmd = cmd.lower()
                val = val.strip()
                if cmd == "combat":
                    liste, _, issues = val.partition("->")
                    victoire, _, fuite = issues.partition("|")
                    fuite = fuite.strip()
                    if fuite.startswith("fuite"):
                        fuite = fuite.partition("->")[2].strip()
                    sc["effets"].append(("combat", dict(liste=_liste_monstres(liste),
                                                        victoire=victoire.strip(),
                                                        fuite=fuite or None)))
                elif cmd == "degats":
                    expr, _, sauv = val.partition("|")
                    mots = expr.split()
                    d = dict(des=mots[0], type=" ".join(mots[1:]) or "contondants", sauv=None)
                    if sauv.strip():
                        x = sauv.split()
                        d["sauv"] = (x[1].upper(), int(x[2]), x[3] if len(x) > 3 else "moitié")
                    sc["effets"].append(("degats", d))
                elif cmd == "si":
                    cond, _, cible = val.partition("->")
                    sc["effets"].append(("si", (_conditions(cond), cible.strip())))
                elif cmd in ("or", "xp"):
                    sc["effets"].append((cmd, int(val)))
                elif cmd in ("soin", "objet", "perd", "drapeau", "efface", "fin", "retenir"):
                    sc["effets"].append((cmd, val))
                elif cmd == "repos":
                    sc["effets"].append(("repos", True))
                elif cmd == "lit":
                    sc["effets"].append(("lit", True))
                elif cmd in ("objectif", "pnj"):  # !objectif cle | Texte  ·  !pnj Nom | Texte
                    cle, _, texte = val.partition("|")
                    if not texte.strip():
                        raise Erreur("!%s demande « nom | texte »" % cmd)
                    sc["effets"].append((cmd, (cle.strip(), texte.strip())))
                elif cmd in ("accompli", "indice", "journal", "succes", "quete"):
                    sc["effets"].append((cmd, val))
                elif cmd == "prep":  # !prep surprise | init 3 | toucher 1 | pvt 5
                    mots = val.split()
                    if mots[0] not in ("surprise", "init", "toucher", "pvt"):
                        raise Erreur("préparation inconnue : %s" % val)
                    sc["effets"].append(("prep", (mots[0], int(mots[1]) if len(mots) > 1
                                                  else 1)))
                else:
                    raise Erreur("effet inconnu : !%s" % cmd)
                continue
            sc["texte"].append(s)
        except (Erreur, ValueError, IndexError, StopIteration) as e:
            raise Erreur("%s, ligne %d : %s" % (meta["fichier"], num, e))
    for sc in scenes.values():
        paras, cur = [], []
        for l in sc["texte"]:
            if not l:
                if cur:
                    paras.append(" ".join(cur))
                    cur = []
            else:
                cur.append(l)
        if cur:
            paras.append(" ".join(cur))
        sc["texte"] = "\n\n".join(paras)
    adv = dict(meta=meta, scenes=scenes, monstres=monstres, ordre=ordre, objets=objets,
               valeurs=valeurs)
    H.DESCRIPTIONS.update(objets)
    H.VALEURS.update(valeurs)
    adv["id"] = meta.get("id") or os.path.splitext(meta["fichier"])[0]
    adv["titre"] = meta.get("titre", adv["id"])
    adv["niveau"] = int(meta.get("niveau", "1"))
    adv["ordre_cat"] = int(meta.get("ordre", "9"))
    adv["xp"] = int(meta["xp"]) if meta.get("xp") else max(0, PG.ecart(adv["niveau"]) // 2)
    adv["debut"] = meta.get("debut") or (ordre[0] if ordre else None)
    adv["lieu"] = meta.get("lieu", adv["titre"])
    return adv


def verifier(adv):
    """Liste des problèmes d'une aventure (vide si tout va bien)."""
    pb = []
    sc = adv["scenes"]
    if adv["debut"] not in sc:
        pb.append("scène de début introuvable : %s" % adv["debut"])
    fins = 0
    for ident, s in sc.items():
        cibles = []
        for c in s["choix"]:
            cibles += c["cibles"]
            if c["test"]:
                t = c["test"]
                if t[0] == "comp":
                    for x in t[1]:
                        if x not in COMPS:
                            pb.append("%s : compétence inconnue « %s »" % (ident, x))
                elif t[1] not in CARAC:
                    pb.append("%s : caractéristique inconnue « %s »" % (ident, t[1]))
            for neg, cle, val in c["cond"]:
                if cle not in ("drapeau", "objet", "classe", "espece", "historique", "sort",
                               "or", "comp", "niveau", "lumiere", "souvenir", "hasard"):
                    pb.append("%s : condition inconnue « %s »" % (ident, cle))
        effets = dict()
        for cmd, val in s["effets"]:
            effets.setdefault(cmd, []).append(val)
            if cmd == "combat":
                cibles.append(val["victoire"])
                if val["fuite"]:
                    cibles.append(val["fuite"])
                for nom, nb in val["liste"]:
                    if nom not in adv["monstres"] and not B.chercher(nom):
                        pb.append("%s : monstre inconnu « %s »" % (ident, nom))
            elif cmd == "si":
                cibles.append(val[1])
            elif cmd == "fin":
                fins += 1
                if val not in ("victoire", "echec", "fuite", "retour"):
                    pb.append("%s : fin inconnue « %s »" % (ident, val))
        for c in cibles:
            if c not in sc:
                pb.append("%s : scène inconnue « %s »" % (ident, c))
        if not s["choix"] and "combat" not in effets and "fin" not in effets and \
                "si" not in effets:
            pb.append("%s : impasse (aucun choix)" % ident)
    if not fins:
        pb.append("aucune fin")
    vues, pile = set(), [adv["debut"]]
    while pile:
        x = pile.pop()
        if x in vues or x not in sc:
            continue
        vues.add(x)
        for c in sc[x]["choix"]:
            pile += c["cibles"]
        for cmd, val in sc[x]["effets"]:
            if cmd == "combat":
                pile.append(val["victoire"])
                if val["fuite"]:
                    pile.append(val["fuite"])
            elif cmd == "si":
                pile.append(val[1])
    for ident in sc:
        if ident not in vues:
            pb.append("scène inaccessible : %s" % ident)
    if not any(v in ("victoire", "retour") for x in vues for cmd, v in sc[x]["effets"]
               if cmd == "fin"):
        pb.append("aucune fin « victoire » accessible")
    return pb


_CACHE = {}


def catalogue():
    """Toutes les aventures jouables, triées par niveau puis par ordre."""
    if "liste" in _CACHE:
        return _CACHE["liste"]
    out = []
    if os.path.isdir(DOSSIER):
        for nom in sorted(os.listdir(DOSSIER)):
            if nom.endswith(".txt") and not nom.startswith("_"):
                try:
                    out.append(lire_aventure(os.path.join(DOSSIER, nom)))
                except (Erreur, OSError, ValueError):
                    continue
    out.sort(key=lambda a: (a["niveau"], a["ordre_cat"], a["titre"]))
    _CACHE["liste"] = out
    return out


def a_venir():
    """Aventures prévues mais pas encore adaptées : [(niveau, titre, auteur, licence)]."""
    chemin = os.path.join(DOSSIER, "_a_venir.txt")
    out = []
    try:
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#"):
                    continue
                x = [c.strip() for c in ligne.split("|")]
                if len(x) >= 4 and x[0].isdigit():
                    out.append((int(x[0]), x[1], x[2], x[3], x[4] if len(x) > 4 else ""))
    except OSError:
        pass
    return out


def par_id(ident):
    if ident and ident.startswith("_"):
        return cachee(ident)
    for a in catalogue():
        if a["id"] == ident:
            return a
    return None


def cachee(ident):
    """Aventure cachée, jouée hors du tableau des contrats (_prologue, _alentours…)."""
    cle = "cachee " + ident
    if cle not in _CACHE:
        try:
            _CACHE[cle] = lire_aventure(os.path.join(DOSSIER, ident + ".txt"))
        except (Erreur, OSError, ValueError):
            _CACHE[cle] = None
    return _CACHE[cle]


def prologue():
    """L'arrivée du héros au Refuge : une aventure cachée, jouée après la création."""
    return cachee("_prologue")


def alentours():
    """Les alentours du Refuge : la balade libre, sans contrat."""
    return cachee("_alentours")


# ------------------------------------------------------------------ jets de dés

def gros_nombre(n):
    lignes = ["", "", ""]
    for c in str(n):
        for i in range(3):
            lignes[i] += CHIFFRES[c][i] + " "
    return [l.rstrip() for l in lignes]


DERNIER = {"de": 0}  # le dernier d20 gardé (20 : réussite critique, 1 : échec critique)
LANCERS = {"liste": None, "action": ""}
LITS = [
    "Le lit craque, gémit, se plaint, mais il tient. Vous dormez d'un sommeil de pierre, l'arme "
    "à portée de main.",
    "Vous chassez trois araignées, retournez le matelas, et dormez comme un loir. Un loir "
    "armé jusqu'aux dents.",
    "Ce n'est pas le Refuge, mais c'est un lit. Vous fermez les yeux, et quand vous les "
    "rouvrez, quelques heures ont passé et votre dos vous pardonne presque.",
]  # jets groupés : notés ici au lieu d'être animés
BRAVO = ["Les dieux du hasard applaudissent.", "Même le dé est impressionné.",
         "Un barde, quelque part, prend des notes.", "On racontera ça en taverne.",
         "Votre ancêtre le plus vantard serait fier.", "Le destin vous fait un clin d'œil."]
AIE = ["Les dieux du hasard détournent le regard.", "Le dé roule sous un meuble, honteux.",
       "Quelque part, un gobelin ricane.", "On fera comme si personne n'avait rien vu.",
       "Votre dignité fait un jet de sauvegarde. Raté.", "Le destin a un humour douteux."]


def jet(titre, bonus, objectif, avantage=0, chanceux=False, plancher=0):
    """Jet de d20 animé ; renvoie True si réussi."""
    d1, d2 = random.randint(1, 20), random.randint(1, 20)
    if chanceux and d1 == 1:
        d1 = random.randint(1, 20)
    if chanceux and d2 == 1:
        d2 = random.randint(1, 20)
    de = max(d1, d2) if avantage > 0 else (min(d1, d2) if avantage < 0 else d1)
    garde = de
    if plancher and de < plancher:
        de = plancher
    W = ui.largeur_utile()
    reussi = garde == 20 or (garde != 1 and de + bonus >= objectif)
    verdict = ("RÉUSSITE CRITIQUE !" if garde == 20 else "ÉCHEC CRITIQUE !" if garde == 1
               else "RÉUSSITE" if reussi else "ÉCHEC")
    DERNIER["de"] = garde
    if LANCERS["liste"] is not None:  # « tout faire d'un coup » : les dés rouleront ensemble
        LANCERS["liste"].append(dict(action=LANCERS["action"], titre=titre, bonus=bonus,
                                     objectif=objectif, de=de, garde=garde, d1=d1, d2=d2,
                                     avantage=avantage, reussi=reussi))
        return reussi
    mot = random.choice(BRAVO) if garde == 20 else random.choice(AIE) if garde == 1 else None

    def ecran(valeur, final, flash=False):
        haut = ui.entete(titre.upper(), droite="objectif %d" % objectif)
        role = "b"
        if final:
            role = "v" if reussi else "r"
        corps = ["", ""]
        corps.append(m("f") + ui.centrer("╭" + "─" * 11 + "╮", W))
        for l in gros_nombre(valeur):
            corps.append(m("f") + ui.centrer("│" + m(role) + l.center(11) + m("f") + "│", W))
        corps.append(m("f") + ui.centrer("╰" + "─" * 11 + "╯", W))
        corps.append(m("d") + ui.centrer("d20", W))
        corps.append("")
        if final:
            if avantage:
                corps.append(m("d") + ui.centrer("%s : %d et %d" % (
                    "avantage" if avantage > 0 else "désavantage", d1, d2), W))
            if plancher and garde < plancher:
                corps.append(m("d") + ui.centrer("Savoir-faire : %d devient %d" % (
                    garde, plancher), W))
            corps.append(m("t") + ui.centrer("%d %s %d = %d" % (
                de, "+" if bonus >= 0 else "−", abs(bonus), de + bonus), W))
            corps.append("")
            corps.append(m("H" if flash else role) + ui.centrer(verdict, W))
            if mot:
                corps.append(m("d") + ui.centrer(mot, W))
        return ui._composer(haut, corps, ui.pied(("Entrée", "continuer")) if final else "")

    if ui.OPTIONS.get("effets"):
        ui.transition(ecran(random.randint(1, 20), False))
        for i in range(12):
            ui.peindre(ecran(random.randint(1, 20), False))
            ui.pause(0.03 + i * 0.012)
        ui._eclair(ecran(garde, True, flash=True))
        ui.peindre(ecran(garde, True))
    else:
        ui.transition(ecran(garde, True))
    ui.vider()
    while ui.touche() not in ui.VALIDER + ui.DROITE + ui.RETOUR + ui.GAUCHE:
        pass
    return reussi


def faire_test(p, test):
    """Résout un test de l'aventure avec la fiche du héros."""
    ok = _faire_test(p, test)
    compter_de(p)
    return ok


def compter_de(p):
    if DERNIER["de"] == 20:
        SU.compter(p, "critiques")
    elif DERNIER["de"] == 1:
        SU.compter(p, "fumbles")


def _faire_test(p, test):
    P = H.fiche(p)
    genre, quoi, dd = test
    chanceux = p.get("espece") == "Halfelin"
    av, plancher = 0, 0
    if genre == "sauv":
        bonus = P["bonus_sauv"][quoi]
        titre = "Sauvegarde de " + R.NOMS_CARAC[quoi]
        if quoi == "DEX" and p["classe"] == "Barbare" and P["niveau"] >= 2:
            av = 1
    elif genre == "carac":
        bonus = P["mods"][quoi]
        titre = "Test de " + R.NOMS_CARAC[quoi]
    else:
        meilleur = max(quoi, key=lambda c: P["bonus_comp"][c])
        bonus = P["bonus_comp"][meilleur]
        titre = meilleur
        if p["classe"] == "Roublard" and P["niveau"] >= 7 and meilleur in P["comps"]:
            plancher = 10
        if meilleur == "Athlétisme" and p["classe"] == "Guerrier" and P["niveau"] >= 3:
            av = 1
    return jet(titre, bonus, dd, av, chanceux, plancher)


def bonus_test(p, test):
    P = H.fiche(p)
    genre, quoi, dd = test
    if genre == "sauv":
        return "sauv. %s %s" % (quoi, R.signe(P["bonus_sauv"][quoi]))
    if genre == "carac":
        return "%s %s" % (quoi, R.signe(P["mods"][quoi]))
    meilleur = max(quoi, key=lambda c: P["bonus_comp"][c])
    return "%s %s" % (meilleur, R.signe(P["bonus_comp"][meilleur]))


# ------------------------------------------------------------------ conditions

def sorts_connus(p):
    P = H.fiche(p)
    out = set()
    mg = P["magie"]
    if mg:
        out.update(mg["tours"] + mg["sorts"] + mg["toujours"] + mg["grimoire"])
    for _, _, liste in P["autres_sorts"]:
        out.update(liste)
    return out


def niveau_sort(nom):
    if nom in R.SORTS:
        return R.SORTS[nom]["niv"]
    for listes in PG.LISTES_COMPLETES.values():
        for nv, noms in listes.items():
            if nom in noms:
                return nv
    return 1


def emplacement_libre(p, nv):
    P = H.fiche(p)
    mg = P["magie"]
    if not mg:
        return None
    u = p.setdefault("res", {}).setdefault("empl", [])
    for i, nb in enumerate(mg["emplacements"]):
        if i + 1 >= nv and nb - (u[i] if i < len(u) else 0) > 0:
            return i + 1
    return None


def condition(p, st, cond):
    for neg, cle, val in cond:
        if cle == "drapeau":
            ok = val in st["drapeaux"]
        elif cle == "objet":
            ok = any(H.possede(p, x.strip()) for x in val.split("|"))
        elif cle == "lumiere":
            ok = EX.a_de_la_lumiere(p)
        elif cle == "classe":
            ok = p["classe"] in [x.strip() for x in val.split("|")]
        elif cle == "espece":
            ok = p.get("espece") in [x.strip() for x in val.split("|")]
        elif cle == "historique":
            ok = p.get("historique") in [x.strip() for x in val.split("|")]
        elif cle == "sort":
            ok = val in sorts_connus(p) and (niveau_sort(val) == 0 or val not in R.SORTS
                                             or emplacement_libre(p, niveau_sort(val)))
        elif cle == "or":
            ok = p.get("po", 0) >= int(val)
        elif cle == "comp":
            ok = val in H.fiche(p)["comps"]
        elif cle == "niveau":
            ok = H.niveau_de(p) >= int(val)
        elif cle == "souvenir":
            ok = val in p.get("memoire", [])
        elif cle == "hasard":  # « hasard:35 » (par scène) ou « hasard:35:nom » (partagé)
            des = st.setdefault("hasards", {})
            pct, _, nom = val.partition(":")
            k = nom.strip() or "%s:%s" % (st.get("scene"), pct)
            if k not in des:  # tiré une seule fois par sortie
                des[k] = random.random() * 100 < int(pct)
            ok = des[k]
        else:
            ok = False
        if ok == neg:
            return False
    return True


# ------------------------------------------------------------------ écran de scène

def entete(p, lieu, rangees=None):
    """Bandeau du lieu, barre de vie, puis l'image du lieu ou la ligne du héros."""
    W = ui.largeur_utile()
    haut = [ui.bandeau(lieu.upper(), "PV %d / %d" % (p["vie"], p["pvmax"]))]
    vie, maxi = p["vie"], max(1, p["pvmax"])
    plein = int(round(W * float(vie) / maxi))
    haut.append(m("r" if vie * 3 <= maxi else "a") + "━" * plein + m("f") + "─" * (W - plein))
    if rangees:
        return haut + list(rangees) + [""]
    g = m("b") + p["nom"] + m("d") + " · %s niv %d" % (p["classe"], H.niveau_de(p))
    d = m("d") + "CA %s · %d po" % (p.get("ca", "-"), p.get("po", 0))
    if ui.largeur(g) + ui.largeur(d) + 2 <= W:
        haut.append(g + " " * (W - ui.largeur(g) - ui.largeur(d)) + d)
    else:
        haut += [ui.couper(g, W), d]
    return haut + [""]


def scene_choisir(n, p, lieu, texte, options, defaut=0, image=None, contexte="aventure",
                  carte=True, taper=True):
    """Image du lieu, texte écrit lettre à lettre puis liste de choix ; i ouvre le sac.
    contexte : celui du sac (« refuge » permet d'y vendre) ; carte : touche c du donjon ;
    taper : texte écrit lettre à lettre (sinon simple fondu, pour un lieu déjà vu)."""
    W = ui.largeur_utile()
    pos, premier = defaut, True
    touches = [("↑↓", "choisir"), ("→", "valider"), ("i", "sac"), ("j", "journal")]
    if carte:
        touches.append(("c", "carte"))
    aide = ui.pied(*touches)

    def ecran(flash=False):
        corps = ui.envelopper(m("t") + texte, W) + [""]
        rows = ui.taille()[1]
        nb = VU.place(rows, 3 + len(corps) + len(options) + 2) if image else 0
        haut = entete(p, lieu, VU.rangees(image, nb))
        place = rows - 1 - len(haut) - len(options) - 1
        if len(corps) > place:  # texte trop long : on garde la fin lisible
            corps = corps[:max(0, place - 1)] + [m("d") + "… (i : sac · le texte continue)"]
        for i, (label, tag) in enumerate(options):
            corps.append(ui._rangee("%d  %s" % (i + 1, label), tag, i == pos, flash))
        return ui._composer(haut, corps, aide), len(haut), len(haut) + len(corps) - len(
            options) - 1

    while True:
        lignes, debut, fin = ecran()
        if premier:
            if taper:
                ui.taper(lignes, debut, fin)
            else:
                ui.transition(lignes)
            premier = False
        else:
            ui.peindre(lignes)
        k = ui.touche()
        if k in ("i", "I"):
            H.inventaire(n, p, contexte=contexte)
            ui.transition(ecran()[0])
        elif k in ("j", "J"):
            JO.ouvrir(n, p)
            ui.transition(ecran()[0])
        elif k in ("c", "C") and carte:
            import plan as PL
            PL.ouvrir(n, p)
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


def lire_long(titre, texte):
    """Affiche un texte trop long pour l'écran de scène."""
    ui.lire(titre, m("t") + texte)


# ------------------------------------------------------------------ déroulement

# Ce que le monde d'une aventure garde d'une tentative à l'autre : les portes ouvertes, les
# trésors pris, les monstres tombés (et ceux qui attendent encore), les lieux explorés et
# fouillés, les indices, et tout ce que les PNJ ont déjà dit ou fait.
MEMOIRE = ("drapeaux", "faits", "vaincus", "pertes", "visites", "explo", "caches", "visible",
           "ramasses", "passifs", "objectifs", "indices", "journal", "xp_explo", "curiosite")


def nouvel_etat(adv, p=None):
    """L'état d'une nouvelle tentative ; avec le héros p, le monde se souvient de lui."""
    st = {"id": adv["id"], "scene": adv["debut"], "drapeaux": [], "faits": [],
          "vaincus": [], "xp": 0, "or": 0, "objets": [], "repos": [],
          "debut": time.strftime("%Y-%m-%d %H:%M")}
    mem = (p or {}).get("mondes", {}).get(adv["id"]) if not adv["id"].startswith("_") else None
    if mem:
        for cle in MEMOIRE:
            if cle in mem:
                st[cle] = copy.deepcopy(mem[cle])
        rendre_objets_de_quete(p, adv, st)
        st["explo_depart"] = len(st.get("explo", []))
        st["retour_monde"] = True
    return st


def rendre_objets_de_quete(p, adv, st):
    """Un objet de quête perdu ou vendu entre deux tentatives se retrouve là où on l'avait
    pris : sinon, l'aventure serait bloquée."""
    utiles = set()
    for sc in adv["scenes"].values():
        for c in sc["choix"]:
            for neg, cle, val in c["cond"]:
                if cle == "objet" and not neg:
                    utiles.update(val.split("|"))
        for cmd, val in sc["effets"]:
            if cmd == "si":
                for neg, cle, v in val[0]:
                    if cle == "objet" and not neg:
                        utiles.update(v.split("|"))
    for sc in adv["scenes"].values():
        for k, (cmd, val) in enumerate(sc["effets"]):
            if cmd == "objet":
                nom = R.nom_objet(val)[0]
                cle = "%s#%d" % (sc["id"], k)
                if nom in utiles and cle in st["faits"] and not H.possede(p, nom):
                    st["faits"].remove(cle)


def memoriser(p, st):
    """À la fin d'une tentative, le monde de l'aventure garde la trace du héros."""
    if not st or st.get("id", "_").startswith("_"):
        return
    p.setdefault("mondes", {})[st["id"]] = {cle: copy.deepcopy(st[cle]) for cle in MEMOIRE
                                            if cle in st}


def restants(liste, pertes):
    """Les monstres d'un combat qui n'ont pas encore été tués : [(nom, nombre)]."""
    out = []
    for nom, nb in liste:
        reste = nb - pertes.get(nom, 0)
        if reste > 0:
            out.append((nom, reste))
    return out


def resume_monde(adv, st):
    """Ce que le héros retrouve en revenant : lieux, combats, ennemis qui l'attendent."""
    morceaux = []
    lieux = len(set(st.get("visites", [])))
    if lieux:
        morceaux.append("%d lieu%s exploré%s" % (lieux, "x" if lieux > 1 else "",
                                                 "s" if lieux > 1 else ""))
    gagnes = len(st.get("vaincus", []))
    if gagnes:
        morceaux.append("%d combat%s gagné%s" % (gagnes, "s" if gagnes > 1 else "",
                                                 "s" if gagnes > 1 else ""))
    fouilles = len(st.get("explo", []))
    if fouilles:
        morceaux.append("%d fouille%s" % (fouilles, "s" if fouilles > 1 else ""))
    attendent = sum(nb for sid, pertes in st.get("pertes", {}).items()
                    for nom, nb in restants(_combat_de(adv, sid), pertes))
    return morceaux, attendent


def _combat_de(adv, sid):
    sc = adv["scenes"].get(sid)
    combat = next((v for c, v in sc["effets"] if c == "combat"), None) if sc else None
    return combat["liste"] if combat else []


def appliquer(n, p, adv, st, sc):
    """Effets uniques de la scène ; renvoie les lignes à ajouter au texte."""
    lignes = []
    for k, (cmd, val) in enumerate(sc["effets"]):
        cle = "%s#%d" % (sc["id"], k)
        if cmd in ("combat", "si", "fin", "repos", "lit"):
            continue
        if cle in st["faits"]:
            continue
        st["faits"].append(cle)
        if cmd == "or":
            p["po"] = max(0, p.get("po", 0) + val)
            st["or"] += val
            lignes.append(m("A") + ("Vous gagnez %d pièces d'or." % val if val >= 0 else
                                    "Vous dépensez %d pièces d'or." % -val))
        elif cmd == "objet":
            H.ajouter_objet(p, val)
            st["objets"].append(val)
            JO.noter(st, "objet", "Trouvé : " + val)
            lignes.append(m("A") + "Objet obtenu : " + val)
        elif cmd == "objectif":
            if JO.objectif(st, val[0], val[1]):
                lignes.append(m("a") + "Nouvel objectif : " + m("t") + val[1])
        elif cmd == "accompli":
            fait = JO.accomplir(st, val)
            if fait:
                lignes.append(m("v") + "Objectif accompli : " + fait)
        elif cmd == "indice":
            if JO.indice(st, val):
                SU.compter(p, "indices")
                lignes.append(m("d") + "✎ Indice noté dans le journal (j).")
        elif cmd == "pnj":
            nom, texte = val
            if JO.pnj(p, nom, texte):
                lignes.append(m("d") + "✎ %s : noté dans le journal (j)." % nom)
        elif cmd == "journal":
            JO.noter(st, "recit", val)
        elif cmd == "retenir":
            memoire = p.setdefault("memoire", [])
            if val not in memoire:
                memoire.append(val)
        elif cmd == "quete":
            p["quete"] = val
            lignes.append(m("a") + "Votre but : " + m("t") + val)
        elif cmd == "succes":
            SU.debloquer(p, val)
        elif cmd == "perd":
            if H.retirer_objet(p, val):
                lignes.append(m("d") + "Objet perdu : " + val)
        elif cmd == "xp":
            st["xp"] += val
            lignes.append(m("v") + "+%d XP" % val)
        elif cmd == "drapeau":
            if val not in st["drapeaux"]:
                st["drapeaux"].append(val)
        elif cmd == "efface":
            if val in st["drapeaux"]:
                st["drapeaux"].remove(val)
        elif cmd == "soin":
            avant = p["vie"]
            p["vie"] = p["pvmax"] if val == "tout" else min(p["pvmax"], p["vie"] + H.des(val))
            if p["vie"] > avant:
                lignes.append(m("v") + "Vous récupérez %d PV." % (p["vie"] - avant))
        elif cmd == "degats":
            v = H.des(val["des"])
            if val["sauv"]:
                car, dd, mode = val["sauv"]
                H.sauver(n, p)
                if faire_test(p, ("sauv", car, dd)):
                    v = 0 if mode.startswith("annule") or (
                        car == "DEX" and esquive_totale(p)) else v // 2
                elif car == "DEX" and esquive_totale(p):
                    v //= 2
            P = H.fiche(p)
            if val["type"] in P["resist"]:
                v //= 2
            p["vie"] = max(0, p["vie"] - v)
            if v:
                lignes.append(m("r") + "Vous perdez %d PV (%s)." % (v, val["type"]))
            else:
                lignes.append(m("v") + "Vous évitez le danger.")
            if p["vie"] <= 0 and p.get("espece") == "Orc" and not p.get("acharne"):
                p["vie"], p["acharne"] = 1, True
                lignes.append(m("A") + "Acharnement : vous restez debout avec 1 PV !")
        elif cmd == "prep":
            cle_p, v = val
            pr = st.setdefault("prep", {})
            if cle_p == "surprise":
                pr["surprise"] = True
                lignes.append(m("v") + "Vous aurez l'avantage de la surprise.")
            elif cle_p == "toucher":
                pr["toucher"] = pr.get("toucher", 0) + v
                lignes.append(m("v") + "Prochain combat : +%d pour toucher." % v)
            else:
                pr[cle_p] = max(pr.get(cle_p, 0), v)
                lignes.append(m("v") + ("Prochain combat : +%d à l'initiative." % v if
                                        cle_p == "init" else
                                        "Prochain combat : %d PV temporaires." % v))
    return lignes


def esquive_totale(p):
    return p["classe"] in ("Roublard", "Moine") and H.niveau_de(p) >= 7


def jouer(n, p, adv):
    """Joue l'aventure en cours du héros ; renvoie 'fin' ou 'menu'."""
    st = p["aventure"]
    scenes = adv["scenes"]
    defaut = 0
    if st.pop("retour_monde", False):
        morceaux, attendent = resume_monde(adv, st)
        texte = "Vous revenez sur les lieux. Tout est tel que vous l'avez laissé : les portes " \
                "ouvertes le sont restées, les trésors pris ne sont pas revenus, et ceux que " \
                "vous avez vaincus ne se sont pas relevés."
        if attendent:
            texte += " Mais ceux que vous n'avez pas achevés vous attendent toujours."
        if morceaux:
            texte += "\n\n" + m("d") + "Déjà fait : " + ", ".join(morceaux) + "."
        if attendent:
            texte += "\n" + m("r") + "Ennemis qui vous attendent : %d." % attendent
        ui.annonce("DE RETOUR · " + adv["titre"].upper(), m("t") + texte)
        H.sauver(n, p)
    while True:
        if st["scene"] not in scenes:
            st["scene"] = adv["debut"]
        sc = scenes[st["scene"]]
        sauts = 0
        while sauts < 20:
            cible = None
            for cmd, val in sc["effets"]:
                if cmd == "si" and condition(p, st, val[0]):
                    cible = val[1]
                    break
            combat = next((v for c, v in sc["effets"] if c == "combat"), None)
            if cible is None and combat and sc["id"] in st["vaincus"]:
                cible = combat["victoire"]
            if cible is None or cible == sc["id"]:
                break
            st["scene"] = cible
            sc = scenes[cible]
            sauts += 1
        lieu = sc["lieu"] or adv["lieu"]
        image = VU.decor(adv["id"], lieu)
        st["lieu_courant"] = lieu
        if lieu not in st.setdefault("visites", []):
            st["visites"].append(lieu)
            JO.noter(st, "lieu", lieu)
            SU.compter(p, "lieux")
        SU.annoncer(p)
        if st.pop("evt_attente", False) and adv["meta"].get("evenements") != "non":
            try:
                chance = (float(adv["meta"]["evenements"]),)
            except (KeyError, ValueError):
                chance = ()
            if EX.peut_etre(n, p, adv, st, sc, lieu, image, *chance) == "defaite":
                return defaite(n, p, adv, "")
            H.sauver(n, p)
        extra = appliquer(n, p, adv, st, sc)
        H.sauver(n, p)
        texte = sc["texte"]
        if extra:
            texte += ("\n\n" if texte else "") + "\n".join(extra)
        if p["vie"] <= 0:
            return defaite(n, p, adv, texte)
        fin = next((v for c, v in sc["effets"] if c == "fin"), None)
        if fin:
            return terminer(n, p, adv, fin, texte, lieu)
        combat = next((v for c, v in sc["effets"] if c == "combat"), None)
        pertes = st.get("pertes", {}).get(sc["id"], {}) if combat else {}
        if combat and pertes:
            reste = restants(combat["liste"], pertes)
            if not reste:  # tous tombés au fil des tentatives : le combat est gagné
                st["vaincus"].append(sc["id"])
                st["pertes"].pop(sc["id"], None)
                st["scene"] = combat["victoire"]
                continue
            tombes = sum(pertes.values())
            texte += ("\n\n" if texte else "") + m("d") + (
                "Un adversaire tombé lors de votre dernier passage gît encore là." if tombes == 1
                else "%d adversaires tombés lors de vos derniers passages gisent encore là." %
                tombes) + " Il reste : " + ", ".join(
                    "%s%s" % (nom, " ×%d" % nb if nb > 1 else "") for nom, nb in reste) + "."
            combat = dict(combat, liste=reste)
        trouve = None
        if not combat:
            ligne, trouve = EX.coup_d_oeil(n, p, adv, st, lieu)
            if ligne:
                texte += ("\n\n" if texte else "") + ligne
        explo = EX.actions(n, p, adv, st, sc, lieu)
        options, actions = [], []
        if combat:
            noms = ", ".join("%s%s" % (nom, " ×%d" % nb if nb > 1 else "")
                             for nom, nb in combat["liste"])
            options.append(("Combattre !", ui.couper(noms, 24)))
            actions.append(("combat", combat))
            if explo:
                options.append(("Se préparer, observer…", "%d action%s" % (
                    len(explo), "s" if len(explo) > 1 else "")))
                actions.append(("explorer", None))
        for c in sc["choix"]:
            if not condition(p, st, c["cond"]):
                continue
            tag = bonus_test(p, c["test"]) if c["test"] else ""
            sort = next((val for neg, cle, val in c["cond"] if cle == "sort" and not neg), None)
            if sort and not tag:
                tag = "sort" if niveau_sort(sort) == 0 else "sort · emplacement"
            options.append((c["texte"], tag))
            actions.append(("choix", c))
        if trouve:
            options.append(("Ramasser : " + trouve, "trouvaille"))
            actions.append(("ramasser", trouve))
        if explo and not combat:
            options.append(("Explorer les lieux…", "%d action%s" % (
                len(explo), "s" if len(explo) > 1 else "")))
            actions.append(("explorer", None))
        if any(cmd == "lit" for cmd, _ in sc["effets"]) and sc["id"] not in st["repos"]:
            options.append(("Dormir quelques heures", "repos · repas"))
            actions.append(("lit", None))
        elif any(cmd == "repos" for cmd, _ in sc["effets"]) and sc["id"] not in st["repos"]:
            options.append(("Faire une pause (repos court)", "dés de vie"))
            actions.append(("repos", None))
        options.append(("Menu principal (partie sauvée)", ""))
        actions.append(("menu", None))
        i = scene_choisir(n, p, lieu, texte, options, defaut, image)
        defaut = 0
        genre, val = actions[i]
        if genre == "menu":
            return "menu"
        if genre == "explorer":
            EX.menu(n, p, adv, st, sc, lieu)
            H.sauver(n, p)
            defaut = i
            continue
        if genre == "ramasser":
            EX.ramasser(n, p, st, lieu, val)
            H.sauver(n, p)
            continue
        if genre == "repos":
            st["repos"].append(sc["id"])
            gain = H.repos_court(p)
            EX.apres_repos(st)
            H.sauver(n, p)
            ui.annonce("REPOS COURT", m("v") + "Vous soufflez un moment et récupérez %d PV." %
                       gain + "\n" + m("d") + "Certaines aptitudes reviennent aussi, et vous "
                                               "pouvez de nouveau manger une ration.",
                       droite="PV %d / %d" % (p["vie"], p["pvmax"]))
            continue
        if genre == "lit":
            st["repos"].append(sc["id"])
            avant = p["vie"]
            H.repos_court(p)
            p["vie"] = min(p["pvmax"], p["vie"] + H.des("1d8") + H.niveau_de(p))
            EX.apres_repos(st)
            SU.compter(p, "lits")
            H.sauver(n, p)
            ui.annonce("QUELQUES HEURES DE SOMMEIL", m("t") + random.choice(LITS) + "\n\n" +
                       m("v") + "+%d PV" % (p["vie"] - avant) + "\n" + m("d") +
                       "Certaines aptitudes reviennent, et vous pouvez de nouveau manger une "
                       "ration.", droite="PV %d / %d" % (p["vie"], p["pvmax"]))
            continue
        if genre == "combat":
            prep = st.pop("prep", None)
            st.pop("prep_faites", None)
            issue = CB.combattre(n, p, val["liste"], lieu, bool(val["fuite"]), adv["monstres"],
                                 vue=image, prep=prep)
            if issue == "victoire":
                st["vaincus"].append(sc["id"])
                st.get("pertes", {}).pop(sc["id"], None)
                st["scene"] = val["victoire"]
                victoire(p, st, val["liste"])
            else:  # ceux qui sont tombés ne se relèveront pas
                pertes = st.setdefault("pertes", {}).setdefault(sc["id"], {})
                for mo in CB.DERNIER:
                    if mo.pv <= 0:
                        pertes[mo.espece] = pertes.get(mo.espece, 0) + 1
                if not pertes:
                    st["pertes"].pop(sc["id"], None)
                if issue == "fuite":
                    st["scene"] = val["fuite"] or st["scene"]
                else:
                    H.sauver(n, p)
                    return defaite(n, p, adv, "")
            H.sauver(n, p)
            continue
        c = val
        for neg, cle, v in c["cond"]:
            if cle == "objet" and not neg:
                for nom in v.split("|"):
                    if nom in H.UNIQUES and H.possede(p, nom):
                        H.servir(p, nom)
                        break
        sort = next((v for neg, cle, v in c["cond"] if cle == "sort" and not neg), None)
        if sort and niveau_sort(sort) > 0 and sort in R.SORTS or (
                sort and niveau_sort(sort) > 0):
            nv = emplacement_libre(p, niveau_sort(sort))
            if nv:
                u = p.setdefault("res", {}).setdefault("empl", [])
                while len(u) < nv:
                    u.append(0)
                u[nv - 1] += 1
        if c["test"]:
            H.sauver(n, p)
            st["scene"] = c["cibles"][0] if faire_test(p, c["test"]) else c["cibles"][1]
        else:
            st["scene"] = c["cibles"][0]
        suite = scenes.get(st["scene"])
        if suite and (suite["lieu"] or adv["lieu"]) != lieu:
            st["evt_attente"] = True  # on change de lieu : un imprévu peut survenir
        H.sauver(n, p)


def victoire(p, st, liste):
    """Un combat gagné : une ligne au journal, un point au compteur."""
    JO.noter(st, "combat", "Victoire : " + ", ".join(
        "%s%s" % (nom, " ×%d" % nb if nb > 1 else "") for nom, nb in liste))
    SU.compter(p, "victoires")


def defaite(n, p, adv, texte):
    W = ui.largeur_utile()
    p["vie"] = 1
    st = p["aventure"]
    msg = (texte + "\n\n" if texte else "") + m("r") + "Vous perdez connaissance." + "\n\n" + \
        m("t") + "Quand vous rouvrez les yeux, vous êtes au refuge, couvert de bandages. Un " \
                 "voyageur vous a ramené. L'aventure est un échec, mais vous êtes en vie."
    if st and st.get("xp"):
        msg += "\n\n" + m("v") + "Vous gardez %d XP de vos découvertes." % st["xp"]
    return terminer(n, p, adv, "echec", msg, "Refuge", defaite=True)


def terminer(n, p, adv, issue, texte, lieu, defaite=False):
    """Fin d'aventure : expérience, souvenirs, montée de niveau ; renvoie 'fin'."""
    import montee
    st = p.get("aventure") or nouvel_etat(adv)
    gain = st.get("xp", 0)
    balade = issue == "retour"
    deja = p.get("faites", {}).get(adv["id"], {}).get("fois", 0) if not \
        adv["id"].startswith("_") else 0
    if issue == "victoire" and not deja:
        gain += adv["xp"]
    curieux = EX.bonus_curiosite(st, adv)
    st["curiosite"] = st.get("curiosite", 0) + curieux
    gain += curieux
    prologue = adv["id"] == "_prologue"
    JO.chroniquer(p, adv, st, issue, time.strftime("%Y-%m-%d"))
    if issue == "victoire":
        if not deja:
            SU.compter(p, "aventures")
        if adv["id"] in SU.FIN_AVENTURE:
            SU.debloquer(p, SU.FIN_AVENTURE[adv["id"]])
    import plan as PL
    if set(PL.graphe(adv)[0]) <= set(st.get("visites", [])):
        SU.debloquer(p, "cartographe")
    if prologue:
        p["prologue"] = True
        SU.debloquer(p, "arrivee")
    elif balade:
        SU.compter(p, "balades")
    else:
        faites = p.setdefault("faites", {})
        rec = faites.setdefault(adv["id"], {"fois": 0, "tentatives": 0})
        rec["tentatives"] = rec.get("tentatives", 0) + 1
        if issue == "victoire":
            rec["fois"] = rec.get("fois", 0) + 1
            rec["date"] = time.strftime("%Y-%m-%d")
    titres = {"victoire": "PROLOGUE TERMINÉ" if prologue else "AVENTURE ACCOMPLIE",
              "echec": "AVENTURE ÉCHOUÉE", "fuite": "RETOUR AU REFUGE",
              "retour": "FIN DE LA BALADE"}
    resume = []
    carnet = EX.carnet(st)
    if carnet:
        resume.append(m("d") + carnet)
    if curieux:
        resume.append(m("v") + "Curiosité récompensée : +%d XP" % curieux)
    if issue == "victoire" and deja:
        resume.append(m("d") + "Aventure déjà accomplie : pas d'expérience de fin, seulement "
                               "ce que vous avez découvert de nouveau.")
    if gain:
        resume.append(m("v") + "+%d XP" % gain + m("d") + "  (total %d)" % (p.get("xp", 0) +
                                                                           gain))
    if st.get("or"):
        resume.append(m("A") + "%+d pièces d'or" % st["or"])
    for o in st.get("objets", []):
        resume.append(m("A") + "▸ " + o)
    niveaux = H.gagner_xp(p, gain)
    memoriser(p, st)
    p["aventure"] = None
    p["retour"] = {"id": adv["id"], "issue": issue, "ko": bool(defaite)}  # pour le Refuge
    H.sauver(n, p)
    corps = texte
    if resume:
        corps += "\n\n" + m("A") + titres[issue] + "\n" + "\n".join(resume)
    else:
        corps += "\n\n" + m("A") + titres[issue]
    if niveaux:
        corps += "\n\n" + m("A") + "Vous avez assez d'expérience pour monter de niveau !"
    scene_choisir(n, p, lieu, corps, [("Se réveiller au Refuge" if prologue or defaite else
                                       "Rentrer au Refuge", "")])
    SU.annoncer(p)
    for _ in range(niveaux):
        montee.monter(n, p)
    H.repos_long(p)
    H.sauver(n, p)
    return "fin"
