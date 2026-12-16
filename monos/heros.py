"""Les héros sauvegardés : fichiers, fiche au bon niveau, repos, objets et expérience."""
import json
import os
import random
import re
import time

import progression as PG
import regles as R
import ui
from ui import Option, m

DONNEES = os.path.expanduser("~/monos/jdr")
VERSION = 3
ANCIENNES = {  # héros créés avec les toutes premières versions
    "Guerrier": {"vie": 14, "force": 4, "ruse": 1, "magie": 0},
    "Mage": {"vie": 9, "force": 0, "ruse": 2, "magie": 4},
    "Voleur": {"vie": 11, "force": 1, "ruse": 4, "magie": 1},
}
POTIONS = {  # nom : dés de soins
    "Potion de soins": "2d4+2", "Potion de soins supérieurs": "4d4+4",
    "Potion de soins majeurs": "8d4+8", "Potion de soins suprêmes": "10d4+20",
    "Potion": "2d4+2",
}
OBJETS_SPECIAUX = {  # objets magiques simples : description
    "Anneau de protection": "+1 à la CA et aux sauvegardes.",
    "Cape de protection": "+1 à la CA et aux sauvegardes.",
    "Amulette de santé": "Votre Constitution passe à 19.",
    "Gantelets de puissance d'ogre": "Votre Force passe à 19.",
}
DESCRIPTIONS = {  # objets décrits par les aventures (et le matériel d'aventurier)
    "Corde": "Quinze mètres de chanvre solide. Pour descendre, grimper, attacher… ou "
             "déclencher un piège de loin. Certains choix n'existent que si vous en avez une.",
    "Torche": "Brûle une heure. Au départ d'une aventure, vous en allumez une : dans les "
              "lieux sombres, vos fouilles se font avec avantage.",
    "Lanterne": "Une lanterne à capote : dans les lieux sombres, vos fouilles se font avec "
                "avantage, et elle ne s'use pas.",
    "Lampe": "Une lampe à huile : dans les lieux sombres, vos fouilles se font avec "
             "avantage, et elle ne s'use pas.",
    "Pied-de-biche": "Pour forcer, soulever, faire levier : avantage aux tests de Force où "
                     "il sert. Certaines dalles cachent des trésors.",
    "Outils de voleur": "Crochets, limes et petits miroirs : pour ouvrir serrures et coffrets "
                        "verrouillés (Escamotage).",
}
PAQUETAGES = {  # paquetages de départ, déballés dans le sac (contenu utile en jeu)
    "Paquetage d'explorateur": ["Corde", "Torche ×10", "Fiole d'huile ×2",
                                "Ration de voyage ×10"],
    "Paquetage d'exploration souterraine": ["Corde", "Pied-de-biche", "Torche ×10",
                                            "Fiole d'huile ×2", "Ration de voyage ×10"],
    "Paquetage de cambrioleur": ["Corde", "Pied-de-biche", "Lanterne", "Fiole d'huile ×3",
                                 "Ration de voyage ×5"],
    "Paquetage d'artiste": ["Lanterne", "Fiole d'huile ×3", "Ration de voyage ×5"],
    "Paquetage d'ecclésiastique": ["Lampe", "Eau bénite", "Ration de voyage ×5"],
    "Paquetage d'érudit": ["Lampe", "Fiole d'huile ×3"],
}
VALEURS = {}  # objets de valeur des aventures (gemmes, bijoux…) : prix de revente en po
ANCIENS_OBJETS = {  # objets de l'histoire test : (description, caractéristique, bonus)
    "Potion": ("Une potion de soins : rend 2d4 + 2 PV.", "soin", 6),
    "Epee courte": ("+1 en force.", "force", 1),
    "Baton de frene": ("+1 en magie.", "magie", 1),
    "Dague fine": ("+1 en ruse.", "ruse", 1),
    "Croc de loup": ("Un trophée qui donne du cœur au ventre : +1 en force.", "force", 1),
    "Amulette usee": ("Elle vibre doucement : +1 en magie.", "magie", 1),
}


# ------------------------------------------------------------------ dés

def des(expr, maxi=False):
    """Lance « 2d6+3 », « 1d10+2d6 », « 5 » ; maxi = résultat maximal."""
    total = 0
    expr = str(expr).replace(" ", "").replace("−", "-")
    for signe, terme in re.findall(r"([+-]?)([^+-]+)", expr):
        k = -1 if signe == "-" else 1
        if "d" in terme:
            n, f = terme.split("d")
            n = int(n or 1)
            f = int(f)
            total += k * (n * f if maxi else sum(random.randint(1, f) for _ in range(n)))
        elif terme.isdigit():
            total += k * int(terme)
    return total


def moyenne(expr):
    total = 0.0
    expr = str(expr).replace(" ", "")
    for signe, terme in re.findall(r"([+-]?)([^+-]+)", expr):
        k = -1 if signe == "-" else 1
        if "d" in terme:
            n, f = terme.split("d")
            total += k * int(n or 1) * (int(f) + 1) / 2.0
        elif terme.isdigit():
            total += k * int(terme)
    return total


def multiplier_des(expr, facteur):
    """« 1d10 » × 2 → « 2d10 » (sorts mineurs qui gagnent en puissance)."""
    def rep(mt):
        return "%dd%s" % (int(mt.group(1) or 1) * facteur, mt.group(2))
    return re.sub(r"(\d*)d(\d+)", rep, expr)


# ------------------------------------------------------------------ fichiers

def lire(chemin, defaut):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defaut


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    try:  # iSH n'efface pas toujours un fichier qu'on réécrit : on repart d'un fichier neuf
        os.remove(chemin + ".tmp")
    except OSError:
        pass
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(contenu, f, ensure_ascii=False)
    os.replace(chemin + ".tmp", chemin)


def emplacement(n):
    return "%s/partie%d.json" % (DONNEES, n)


def charger(n):
    """La partie, None si l'emplacement est vide, False si le fichier est illisible."""
    if not os.path.exists(emplacement(n)):
        return None
    p = lire(emplacement(n), False)
    return p if isinstance(p, dict) and {"nom", "classe", "vie"} <= set(p) else False


def sauver(n, p):
    p["maj"] = time.strftime("%Y-%m-%d %H:%M")
    ecrire(emplacement(n), p)


def parties():
    out = {}
    for n in (1, 2, 3):
        p = charger(n)
        if p:
            completer(p)
        out[n] = p
    return out


# ------------------------------------------------------------------ héros

def moderne(p):
    """Vrai si le héros a été créé avec l'assistant complet (fiche SRD)."""
    return "choix" in p


def completer(p):
    """Ajoute aux anciennes sauvegardes les champs qui leur manquent."""
    ancien = ANCIENNES.get(p["classe"], ANCIENNES["Guerrier"])
    if "base" in p and p.get("version") not in (2, 3):
        p.setdefault("potion_offerte", True)  # la version précédente l'offrait déjà
    p.setdefault("base", {k: ancien[k] for k in ("force", "ruse", "magie")})
    p.setdefault("pvmax", ancien["vie"])
    p.setdefault("sac", [])
    p.setdefault("recus", [])
    p.setdefault("scene", "debut")
    if not p.get("potion_offerte"):
        p["sac"].append("Potion de soins" if "choix" in p else "Potion")
        p["potion_offerte"] = True
    p.setdefault("niveau", 1)
    p.setdefault("xp", 0)
    p.setdefault("prog", [])
    p.setdefault("res", {})
    p.setdefault("aventure", None)
    p.setdefault("faites", {})
    p.setdefault("po", 0)
    if moderne(p):
        p["version"] = VERSION
        deballer(p)
        P = fiche(p)
        p["pvmax"], p["ca"] = P["pv"], P["ca"]
        p["vie"] = min(p["vie"], p["pvmax"])
    return p


def fiche(p):
    """La fiche complète au niveau actuel du héros, avec son sac réel."""
    return R.calculer(p["choix"], p.get("niveau", 1), p.get("prog"), list(p.get("sac", [])),
                      p.get("po", 0))


def niveau_de(p):
    return p.get("niveau", 1) if moderne(p) else 1


def titre_heros(p):
    return "%s · %s niv %d" % (p["nom"], p["classe"], niveau_de(p))


def deballer(p):
    """Remplace les paquetages du sac par leur contenu (corde, torches, huile, rations…)."""
    if p.get("deballe") or "sac" not in p:
        return
    p["deballe"] = True
    for o in list(p["sac"]):
        base = R.nom_objet(o)[0]
        if base in PAQUETAGES:
            p["sac"].remove(o)
            for x in PAQUETAGES[base]:
                ajouter_objet(p, x)


def rafraichir(p):
    """Recalcule PV max et CA après un changement (niveau, objet...)."""
    if moderne(p):
        P = fiche(p)
        ecart = P["pv"] - p.get("pvmax", P["pv"])
        p["pvmax"], p["ca"] = P["pv"], P["ca"]
        if ecart > 0:
            p["vie"] += ecart
        p["vie"] = max(0, min(p["vie"], p["pvmax"]))


def repos_long(p):
    p["vie"] = p["pvmax"]
    p["res"] = {}
    for cle in ("acharne",):
        p.pop(cle, None)


def repos_court(p):
    """Dépense des dés de vie (jusqu'à la moitié du niveau) et récupère certaines aptitudes."""
    if not moderne(p):
        return 0
    P = fiche(p)
    res = p.setdefault("res", {})
    dispo = P["niveau"] - res.get("des_vie", 0)
    avant = p["vie"]
    utilises = 0
    while p["vie"] < p["pvmax"] and dispo > 0 and utilises < max(1, P["niveau"] // 2):
        p["vie"] = min(p["pvmax"], p["vie"] + max(1, random.randint(1, P["de_vie"])
                                                  + P["mods"]["CON"]))
        dispo -= 1
        utilises += 1
    res["des_vie"] = res.get("des_vie", 0) + utilises
    for cle in ("fougue", "credo", "pacte"):
        res.pop(cle, None)
    if res.get("souffle"):
        res["souffle"] -= 1
    if res.get("conduit"):
        res["conduit"] -= 1
    if P["niveau"] >= 5 and p["classe"] == "Barde":
        res.pop("inspiration", None)
    return p["vie"] - avant


# ------------------------------------------------------------------ expérience

def gagner_xp(p, xp):
    """Ajoute de l'expérience ; renvoie le nombre de niveaux à gagner."""
    p["xp"] = p.get("xp", 0) + int(xp)
    return max(0, PG.niveau_pour(p["xp"]) - p.get("niveau", 1))


def barre_xp(p, W=None):
    W = W or ui.largeur_utile()
    n = niveau_de(p)
    if n >= PG.NIVEAU_MAX:
        return m("a") + "━" * W
    bas, haut = PG.seuil(n), PG.seuil(n + 1)
    k = max(0, min(W, int(round(W * float(p.get("xp", 0) - bas) / max(1, haut - bas)))))
    return m("v") + "━" * k + m("f") + "─" * (W - k)


# ------------------------------------------------------------------ objets

def soin_objet(nom):
    base = R.nom_objet(nom)[0]
    return POTIONS.get(base)


def ajouter_objet(p, nom):
    """Ajoute un objet au sac, en regroupant les doubles (« Potion de soins ×2 »)."""
    base, n = R.nom_objet(nom)
    for i, o in enumerate(p["sac"]):
        b, k = R.nom_objet(o)
        if b == base and (b in POTIONS or b in VALEURS or k > 1 or n > 1
                          or b.startswith("Flèche")):
            p["sac"][i] = "%s ×%d" % (b, k + n)
            return
    p["sac"].append(nom if n == 1 else "%s ×%d" % (base, n))
    rafraichir(p)


def retirer_objet(p, nom):
    base = R.nom_objet(nom)[0]
    for i, o in enumerate(p["sac"]):
        b, k = R.nom_objet(o)
        if b == base:
            if k > 2:
                p["sac"][i] = "%s ×%d" % (b, k - 1)
            elif k == 2:
                p["sac"][i] = b
            else:
                del p["sac"][i]
            rafraichir(p)
            return True
    return False


def possede(p, nom):
    return any(R.nom_objet(o)[0] == nom for o in p.get("sac", []))


def potions(p):
    return [o for o in p.get("sac", []) if soin_objet(o)]


def boire(p, nom):
    """Boit une potion ; renvoie les PV récupérés."""
    expr = soin_objet(nom)
    if not expr or not retirer_objet(p, nom):
        return 0
    avant = p["vie"]
    p["vie"] = min(p["pvmax"], p["vie"] + des(expr))
    return p["vie"] - avant


def apercu_objet(nom):
    base, n = R.nom_objet(nom)
    if soin_objet(nom):
        return (base.upper(), m("t") + "Rend %s PV." % soin_objet(nom))
    if base in OBJETS_SPECIAUX:
        return (base.upper(), m("t") + OBJETS_SPECIAUX[base])
    if base in DESCRIPTIONS:
        texte = m("t") + DESCRIPTIONS[base]
        if base in VALEURS:
            texte += "\n" + m("A") + "Valeur : %d po" % VALEURS[base] + m("d") + (
                " · à vendre à l'échoppe du refuge.")
        return (base.upper(), texte)
    if base in ANCIENS_OBJETS:
        return (base.upper(), m("t") + ANCIENS_OBJETS[base][0])
    arme = R.arme_de(base)
    if arme:
        a = R.ARMES[arme]
        bonus = R.bonus_magique(base)[1]
        texte = m("d") + "Dégâts " + m("t") + "%s %s" % (a["des"] + ("+%d" % bonus if bonus
                                                                     else ""), a["type"])
        texte += "\n" + m("d") + "Propriétés " + m("t") + (", ".join(a["props"]) or "aucune")
        texte += "\n" + m("d") + "Botte " + m("t") + a["botte"]
        if bonus:
            texte += "\n" + m("A") + "Arme magique : +%d au toucher et aux dégâts." % bonus
        return (base.upper(), texte)
    nom_a, bonus = R.bonus_magique(base)
    if nom_a in R.ARMURES:
        ca, cat, plafond, force = R.ARMURES[nom_a]
        txt = "Armure %s : CA %d%s." % (cat, ca + bonus, " + Dextérité" if plafond == 99 else (
            " + Dextérité (max %d)" % plafond if plafond else ""))
        return (base.upper(), m("t") + txt + ("\nForce %d conseillée." % force if force else ""))
    if nom_a == "Bouclier":
        return (base.upper(), m("t") + "+%d à la CA." % (2 + bonus))
    return (base.upper(), m("t") + "Un objet de votre équipement.")


def inventaire(n, p, sauver_fn=None):
    """Sac et fiche ; les potions se boivent ici."""
    import creation
    sauver_fn = sauver_fn or sauver
    defaut = 0
    while True:
        opts = []
        if moderne(p):
            opts.append(Option("Fiche du personnage", "niv %d" % niveau_de(p), apercu=(
                "FICHE", m("t") + "Toutes vos valeurs : caractéristiques, compétences, "
                                  "attaques, sorts, aptitudes.")))
        for o in p["sac"]:
            tag = "boire" if soin_objet(o) and 0 < p["vie"] < p["pvmax"] else ""
            opts.append(Option(o, tag, apercu=lambda o=o: apercu_objet(o)))
        opts.append(Option("Refermer le sac", ""))
        i = ui.choisir("INVENTAIRE", opts, defaut=defaut,
                       droite="PV %d / %d · %d po" % (p["vie"], p["pvmax"], p.get("po", 0)))
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        label = opts[i].label
        if label == "Fiche du personnage" and moderne(p):
            import succes
            ui.lire("FICHE · " + p["nom"].upper(), succes.entete_fiche(p) + creation.texte_fiche(
                p["choix"], vie=p["vie"], sac=p["sac"], po=p.get("po", 0),
                niveau=niveau_de(p), prog=p.get("prog"), xp=p.get("xp", 0)))
        elif soin_objet(label) and 0 < p["vie"] < p["pvmax"]:
            gain = boire(p, label)
            sauver_fn(n, p)
            ui.annonce("POTION", m("v") + "Vous récupérez %d PV." % gain,
                       droite="PV %d / %d" % (p["vie"], p["pvmax"]))
            defaut = min(defaut, len(p["sac"]))
