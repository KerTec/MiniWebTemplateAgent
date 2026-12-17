# -*- coding: utf-8 -*-
"""Équiper, utiliser et vendre tous les objets du jeu.

L'équipement porté (arme en main, armure, bouclier, bijoux et objets magiques) est rangé dans
p["equipe"] ; seuls les objets portés comptent pour la CA et leurs pouvoirs. Chaque objet a
aussi un usage (boire, manger, lire, allumer, lancer…) et un prix de revente.
"""
import random

import heros as H
import regles as R
import ui
from ui import Option, m

# ----------------------------------------------------------------------------- portables
SLOTS = {"anneau": 2, "cou": 1, "dos": 1, "mains": 1, "tete": 1, "oreille": 1}
NOMS_SLOTS = {"anneau": "doigt", "cou": "cou", "dos": "dos", "mains": "mains", "tete": "tête",
              "oreille": "oreille"}
OU_SLOTS = {"anneau": "Au doigt", "cou": "Au cou", "dos": "Sur le dos", "mains": "Aux mains",
            "tete": "Sur la tête", "oreille": "À l'oreille"}
PORTABLES = {  # nom : (emplacement, effet)
    "Anneau de protection": ("anneau", "+1 à la CA et aux sauvegardes."),
    "Cape de protection": ("dos", "+1 à la CA et aux sauvegardes."),
    "Amulette de santé": ("cou", "Votre Constitution passe à 19."),
    "Gantelets de puissance d'ogre": ("mains", "Votre Force passe à 19."),
    "Anneau de vue": ("anneau", "+2 en Perception : votre œil de verre voit tout."),
    "Anneau de marche sur l'eau": ("anneau", "Vous marchez sur l'eau comme sur la terre ferme."),
    "Anneau-croc d'argent": ("anneau", "Votre ongle devient un croc venimeux : une attaque "
                                       "de plus, à mains nues, qui empoisonne (1d4 poison)."),
    "Couronne des Rois-Serpents": ("tete", "+2 en Intimidation. Les humains qui la portent "
                                           "entendent des serpents leur murmurer des choses."),
    "Amulette sacrée d'Ulérish": ("cou", "+1 aux sauvegardes, tant que vous la portez."),
    "Amulette de Mazmul": ("cou", "Aucun pouvoir connu. Elle pèse lourd sur la conscience."),
    "Médaillon de Fernand": ("cou", "+1 en Représentation : une voix lointaine vous souffle "
                                    "les notes justes."),
    "Médaillon terni": ("cou", "Aucun pouvoir. Mais il va avec tout."),
    "Bague en cuivre": ("anneau", "Aucun pouvoir. Votre doigt devient vert."),
    "Boucle d'oreille en argent": ("oreille", "Aucun pouvoir. Elle se sent moins seule."),
}
MAUDITS = ("Anneau-croc d'argent", "Couronne des Rois-Serpents")  # jamais portés d'office
QUETE = ("Serpent de pierre", "Clé du basilic", "Amulette de Mazmul",
         "Amulette sacrée d'Ulérish", "Jarre explosive")

# ----------------------------------------------------------------------------- prix
PRIX = {  # prix d'achat en po ; l'échoppe rachète à moitié prix (1 po au moins)
    "Corde": 2, "Torche": 1, "Lanterne": 12, "Lampe": 8, "Pied-de-biche": 3,
    "Outils de voleur": 25, "Crochet de fortune": 3, "Fiole d'huile": 1,
    "Ration de voyage": 1, "Eau bénite": 25, "Pierre à aiguiser": 10,
    "Pierre à aiguiser friable": 1, "Trousse de soins": 15, "Bandages": 2,
    "Bivouac de fortune": 3, "Tente de voyage": 15, "Grand campement": 60,
    "Tenue de voyage": 2, "Robe": 1,
    "Symbole sacré": 5, "Livre (prières)": 25, "Livre (histoire)": 25,
    "Livre (savoir occulte)": 25, "Grimoire": 50, "Parchemin": 1, "Bourse": 1, "Carquois": 1,
    "Matériel de calligraphe": 10, "Matériel d'herboriste": 5,
    "Focaliseur arcanique (bâton de combat)": 5, "Focaliseur arcanique (cristal)": 10,
    "Focaliseur arcanique (orbe)": 20, "Focaliseur druidique (branche de gui)": 1,
    "Focaliseur druidique (bâton de combat)": 5,
    "Chalemie": 2, "Cor": 3, "Cornemuse": 30, "Flûte": 2, "Flûte de pan": 12, "Luth": 35,
    "Lyre": 30, "Tambour": 6, "Tympanon": 25, "Viole": 30,
    "Cartes à jouer": 1, "Dés": 1, "Échecs draconiques": 1, "Jeu des dragons": 1,
    "Matériel d'alchimiste": 50, "Matériel de brasseur": 20, "Matériel de peintre": 10,
    "Outils de bricoleur": 50, "Outils de cartographe": 15, "Outils de charpentier": 8,
    "Outils de cordonnier": 5, "Outils de forgeron": 20, "Outils de joaillier": 25,
    "Outils de maçon": 10, "Outils de menuisier": 1, "Outils de potier": 10,
    "Outils de souffleur de verre": 30, "Outils de tanneur": 5, "Outils de tisserand": 1,
    "Ustensiles de cuisinier": 1, "Accessoires de déguisement": 25,
    "Instruments de navigateur": 25, "Matériel d'empoisonneur": 50,
    "Matériel de contrefaçon": 15,
    "Fléchette": 1, "Fouet": 2, "Lance d'arçon": 10, "Arbalète de poing": 75, "Mousquet": 500,
    "Pistolet": 250, "Sarbacane": 10,
}
TRESORS = {  # objets magiques et objets d'aventure : revendus à cette valeur
    "Anneau de protection": 400, "Cape de protection": 400, "Amulette de santé": 800,
    "Gantelets de puissance d'ogre": 800, "Anneau-croc d'argent": 60, "Anneau de vue": 150,
    "Anneau de marche sur l'eau": 400, "Couronne des Rois-Serpents": 500,
    "Œuf de pierre": 80, "Tome des engrenages": 200, "Bourse de gemmes": 150,
    "Lampe éternelle": 200, "Perle noire": 250, "Corde d'escalade": 200,
    "Amulette de Mazmul": 30, "Amulette sacrée d'Ulérish": 50, "Serpent de pierre": 10,
    "Clé du basilic": 5, "Jarre explosive": 20, "Dague d'argent": 50,
}
MUNITIONS = ("Flèche", "Carreau", "Bille de fronde", "Aiguille de sarbacane")
LUMIERES = ("Lanterne", "Lampe", "Torche", "Lampe éternelle")
_CHARGE = []


def charger():
    """Lit une fois les objets des aventures, du prologue et des imprévus (prix, textes)."""
    if _CHARGE:
        return
    _CHARGE.append(True)
    try:
        import aventures as AV
        import exploration as EX
        AV.catalogue()
        AV.prologue()
        AV.alentours()
        EX.evenements()
    except Exception:
        pass


def prix_vente(objet):
    """Prix de rachat d'un exemplaire (ou du paquet, pour les munitions)."""
    charger()
    base, nb = R.nom_objet(objet)
    if base in H.VALEURS:
        return H.VALEURS[base]
    if base in TRESORS:
        return TRESORS[base]
    if base in MUNITIONS:
        return max(1, nb // 40)
    import carte
    for nom, prix in carte.MARCHANDISES:
        if nom == base:
            return prix // 2
    nom, bonus = R.bonus_magique(base)
    arme = R.arme_de(base)
    if bonus and (arme or nom in carte.PRIX_ARMURES):
        return {1: 250, 2: 1000}.get(bonus, 4000)
    for table in (carte.PRIX_ARMES, carte.PRIX_ARMURES, PRIX):
        if arme in table or nom in table:
            return max(1, table.get(arme, table.get(nom, 0)) // 2)
    return 1


# ----------------------------------------------------------------------------- équipement
def _vide():
    return {"armure": None, "bouclier": None, "arme": None, "bijoux": []}


def equipement(p):
    """L'équipement porté, vérifié (un objet vendu ou perdu n'est plus porté)."""
    eq = p.get("equipe")
    if not isinstance(eq, dict):
        p["equipe"] = _vide()
        if H.moderne(p):
            auto(p, tout=True)
        return p["equipe"]
    noms = [R.nom_objet(o)[0] for o in p.get("sac", [])]
    for cle in ("armure", "bouclier", "arme"):
        if eq.get(cle) and eq[cle] not in noms:
            eq[cle] = None
    eq["bijoux"] = [b for b in eq.get("bijoux", []) if b in noms]
    return eq


def genre(base):
    nom = R.bonus_magique(base)[0]
    if nom in R.ARMURES:
        return "armure"
    if nom == "Bouclier":
        return "bouclier"
    if R.arme_de(base):
        return "arme"
    if base in PORTABLES:
        return "bijou"
    return "objet"


def sac_effectif(p):
    """Le sac tel que la fiche le voit : armure, bouclier et bijoux seulement s'ils sont
    portés (les armes restent toutes à portée de main)."""
    eq = equipement(p)
    out = []
    for o in p.get("sac", []):
        base = R.nom_objet(o)[0]
        g = genre(base)
        if g == "armure" and base != eq["armure"]:
            continue
        if g == "bouclier" and base != eq["bouclier"]:
            continue
        if g == "bijou" and base not in eq["bijoux"]:
            continue
        out.append(o)
    return out


def deux_mains(base):
    a = R.ARMES.get(R.arme_de(base) or "")
    return bool(a) and "Deux mains" in a["props"]


def bouclier_equipe(p):
    return bool(equipement(p)["bouclier"])


def etiquette_arme(p):
    """Le nom de l'arme en main tel qu'il apparaît dans la liste des attaques."""
    arme = equipement(p)["arme"]
    return R.etiquette_arme(arme) if arme else None


def maitrise_armure(p, base):
    E = R.valides(p["choix"])
    nom = R.bonus_magique(base)[0]
    cat = "bouclier" if nom == "Bouclier" else R.ARMURES[nom][1]
    return cat in R.armures_maitrisees(E)


def _ca(p, armure, bouclier):
    eq = p["equipe"]
    avant = (eq["armure"], eq["bouclier"])
    eq["armure"], eq["bouclier"] = armure, bouclier
    try:
        return H.fiche(p)["ca"]
    finally:
        eq["armure"], eq["bouclier"] = avant


def _score_arme(p, base, P=None):
    P = P or H.fiche(p)
    lab = R.etiquette_arme(base) if base else "Mains nues"
    for a in P["attaques"]:
        if a[0] == lab:
            return H.moyenne(a[2].split(" (")[0]) + 0.6 * a[1]
    return -1


def auto(p, tout=False, nouveau=None):
    """Remplit les emplacements vides avec ce que le héros porte de mieux (tout : à la
    première ouverture du sac ; sinon seulement pour l'objet qui vient d'arriver)."""
    eq = p["equipe"]
    noms = []
    for o in p.get("sac", []):
        b = R.nom_objet(o)[0]
        if b not in noms:
            noms.append(b)
    nouveau_genre = genre(nouveau) if nouveau else None
    if not eq["armure"] and (tout or nouveau_genre == "armure"):
        armures = [b for b in noms if genre(b) == "armure" and maitrise_armure(p, b)]
        meilleure, ca = None, _ca(p, None, eq["bouclier"])
        for b in armures:
            c = _ca(p, b, eq["bouclier"])
            if c > ca:
                meilleure, ca = b, c
        eq["armure"] = meilleure
    # le bouclier avant l'arme : la CA compte plus qu'une arme à deux mains
    if not eq["bouclier"] and not (eq["arme"] and deux_mains(eq["arme"])) and (
            tout or nouveau_genre == "bouclier"):
        boucliers = [b for b in noms if genre(b) == "bouclier" and maitrise_armure(p, b)]
        if boucliers:
            eq["bouclier"] = max(boucliers, key=lambda b: R.bonus_magique(b)[1])
    if not eq["arme"] and (tout or nouveau_genre == "arme"):
        armes = [b for b in noms if genre(b) == "arme" and not (
            eq["bouclier"] and deux_mains(b))]
        if armes:
            P = H.fiche(p)
            meilleure = max(armes, key=lambda b: _score_arme(p, b, P))
            if _score_arme(p, meilleure, P) >= _score_arme(p, None, P):
                eq["arme"] = meilleure
    for b in noms:
        if genre(b) == "bijou" and b not in eq["bijoux"] and b not in MAUDITS and \
                (tout or b == nouveau) and place_libre(eq, PORTABLES[b][0]):
            eq["bijoux"].append(b)


def place_libre(eq, slot):
    return sum(1 for b in eq["bijoux"] if PORTABLES[b][0] == slot) < SLOTS[slot]


def apres_ajout(p, base):
    """Un objet arrive dans le sac : on l'équipe s'il y a une place libre."""
    if not H.moderne(p) or "equipe" not in p:
        return
    equipement(p)
    auto(p, nouveau=base)


def appliquer(P, p):
    """Les pouvoirs des bijoux et objets magiques portés (en plus de ceux de la fiche)."""
    eq = equipement(p)
    for b in eq["bijoux"]:
        if b in ("Anneau de protection", "Cape de protection", "Amulette sacrée d'Ulérish"):
            for k in P["bonus_sauv"]:
                P["bonus_sauv"][k] += 1
        elif b == "Anneau de vue":
            P["bonus_comp"]["Perception"] += 2
        elif b == "Couronne des Rois-Serpents":
            P["bonus_comp"]["Intimidation"] += 2
        elif b == "Médaillon de Fernand":
            P["bonus_comp"]["Représentation"] += 1
        elif b == "Anneau-croc d'argent":
            mains = [a for a in P["attaques"] if a[0] == "Mains nues"]
            if mains:
                fr = P["mods"]["FOR"]
                P["attaques"].append(("Ongle-croc", mains[0][1], "1d4%s" % (
                    "%+d" % fr if fr else ""), "poison", None))
    return P


# ----------------------------------------------------------------------------- équiper
def equiper(p, base):
    """Prend, endosse ou porte l'objet ; renvoie le message à afficher."""
    eq = equipement(p)
    g = genre(base)
    if g == "arme":
        eq["arme"] = base
        msg = "Vous prenez %s en main." % _le(base)
        if deux_mains(base) and eq["bouclier"]:
            eq["bouclier"] = None
            msg += " Il faut deux mains : vous rangez votre bouclier."
        return msg
    if g in ("armure", "bouclier"):
        if not maitrise_armure(p, base):
            return "Vous ne savez pas %s. Vous seriez aussi à l'aise qu'un gobelin en " \
                   "robe de bal." % ("porter cette armure" if g == "armure" else
                                     "manier un bouclier")
        avant = H.fiche(p)["ca"]
        if g == "armure":
            eq["armure"] = base
            msg = "Vous endossez %s, sangle après sangle." % _le(base)
        else:
            eq["bouclier"] = base
            msg = "Vous passez le bouclier à votre bras."
            if eq["arme"] and deux_mains(eq["arme"]):
                msg += " Votre arme à deux mains retourne au fourreau."
                eq["arme"] = None
        apres = H.fiche(p)["ca"]
        return msg + " CA %d → %d." % (avant, apres)
    if g == "bijou":
        slot = PORTABLES[base][0]
        if not place_libre(eq, slot):
            ancien = next(b for b in eq["bijoux"] if PORTABLES[b][0] == slot)
            eq["bijoux"].remove(ancien)
            msg = "Vous retirez %s pour faire de la place. " % _le(ancien)
        else:
            msg = ""
        eq["bijoux"].append(base)
        msg += PORTER.get(base, "Vous portez %s." % _le(base))
        if base == "Couronne des Rois-Serpents" and p.get("espece") == "Humain":
            import aventures as AV
            if not AV.faire_test(p, ("sauv", "SAG", 13)):
                v = H.des("1d6")
                p["vie"] = max(1, p["vie"] - v)
                msg += "\n\nDes voix sifflantes envahissent votre tête et vous expliquent, très " \
                       "en détail, comment gouverner un empire de serpents. -%d PV (psychiques)." \
                       % v
        return msg + "\n\n" + PORTABLES[base][1]
    return None


def retirer(p, base):
    eq = equipement(p)
    g = genre(base)
    if g == "arme" and eq["arme"] == base:
        eq["arme"] = None
        return "Vous rangez %s. Vous voilà les mains nues, et la bagarre ne vous fait pas peur." % _le(base)
    if g == "armure" and eq["armure"] == base:
        avant = H.fiche(p)["ca"]
        eq["armure"] = None
        return "Vous retirez %s. Vous respirez mieux, et vous êtes nettement plus vulnérable. " \
               "CA %d → %d." % (_le(base), avant, H.fiche(p)["ca"])
    if g == "bouclier" and eq["bouclier"] == base:
        eq["bouclier"] = None
        return "Vous accrochez le bouclier dans votre dos."
    if g == "bijou" and base in eq["bijoux"]:
        eq["bijoux"].remove(base)
        if base == "Anneau-croc d'argent":
            return "Vous arrachez l'anneau. Votre ongle met trois jours à redevenir un ongle."
        return "Vous retirez %s." % _le(base)
    return None


def porte(p, base):
    eq = equipement(p)
    return base in (eq["armure"], eq["bouclier"], eq["arme"]) or base in eq["bijoux"]


def _le(base):
    b = base[0].lower() + base[1:]
    if b[0] in "aeiouyéèêàâîôœh":
        return "l'" + b
    feminins = ("armure", "chemise", "cotte", "épée", "dague", "hache", "masse", "lance",
                "arbalète", "hachette", "javeline", "massue", "serpe", "fronde", "pique",
                "rapière", "hallebarde", "coutille", "cape", "couronne", "amulette", "bague",
                "boucle", "fléchette", "sarbacane")
    return ("la " if b.split()[0] in feminins else "le ") + b


PORTER = {
    "Anneau-croc d'argent": "Vous passez l'anneau. Votre ongle s'allonge, durcit et se recourbe "
                            "en un croc qui suinte. C'est dégoûtant. C'est formidable.",
    "Couronne des Rois-Serpents": "Vous posez la couronne sur votre tête. Elle est froide, "
                                  "lourde, et vous vous tenez soudain beaucoup plus droit.",
    "Anneau de vue": "Votre œil gauche devient de verre. Vous voyez mieux qu'avant. Les gens, "
                     "eux, évitent votre regard.",
    "Bague en cuivre": "Vous passez la bague. Votre doigt verdit doucement, avec fierté.",
}


# ----------------------------------------------------------------------------- utiliser
def _en_aventure(contexte, p):
    return contexte == "aventure" and p.get("aventure")


def _une_fois(p, cle):
    st = p.get("aventure")
    faits = st.setdefault("usages", [])
    if cle in faits:
        return False
    faits.append(cle)
    return True


def u_boire(p, base, contexte):
    if p["vie"] >= p["pvmax"]:
        return "Vous êtes en pleine forme. Gardez-la pour quand ça ira mal. Ça ira mal."
    gain = H.boire(p, base)
    return "Vous buvez %s : +%d PV. Ça a un goût de fraise et de métal." % (_le(base), gain)


def u_manger(p, base, contexte):
    import succes as SU
    if not _en_aventure(contexte, p):
        return "Vous n'avez pas faim : au Refuge, Brunehilde vous gave déjà de ragoût."
    st = p["aventure"]  # le même repas que « Manger un morceau » : un entre deux repos
    if st.get("a_mange"):
        return "Vous avez déjà mangé depuis votre dernier repos. Votre estomac proteste. " \
               "Une pause, un lit ou un campement, et il se laissera convaincre."
    st["a_mange"] = True
    H.retirer_objet(p, base)
    SU.compter(p, "repas")
    v = H.des("1d4")
    p["vie"] = min(p["pvmax"], p["vie"] + v)
    return "Pain dur, fromage plus dur, viande séchée d'origine incertaine. +%d PV." % v


def _prep(p):
    return p["aventure"].setdefault("prep", {})


def _enduire(p, de, type_, nb):
    """Ajoute un enduit à l'arme ; un second enduit du même genre ne fait que le raviver."""
    frappes = _prep(p).setdefault("frappes", [])
    for i, f in enumerate(frappes):
        if f[0] == de and f[1] == type_:
            frappes[i] = (de, type_, max(nb, f[2]))
            return False
    frappes.append((de, type_, nb))
    return True


def u_huile(p, base, contexte):
    if not _en_aventure(contexte, p):
        return "Gardez-la pour l'aventure : enduite sur une lame, enflammée, elle fait des " \
               "merveilles."
    if not _enduire(p, "1d4", "feu", 3):
        return "Votre arme est déjà enduite d'huile. Plus, ce serait du gâchis, et un " \
               "incendie."
    H.retirer_objet(p, base)
    return "Vous enduisez votre arme d'huile. Au premier combat, elle s'enflammera : vos " \
           "trois premiers coups infligent 1d4 dégâts de feu de plus."


def u_benite(p, base, contexte):
    if not _en_aventure(contexte, p):
        return "Gardez-la pour l'aventure : les morts-vivants la détestent."
    if not _enduire(p, "2d6", "radiants", 1):
        return "Votre arme est déjà bénie. Les dieux n'aiment pas qu'on insiste."
    H.retirer_objet(p, base)
    return "Vous aspergez votre arme d'eau bénite. Votre premier coup du prochain combat " \
           "infligera 2d6 dégâts radiants de plus."


def u_aiguiser(p, base, contexte):
    if not _en_aventure(contexte, p):
        return "Schling, schling. Votre arme est déjà affûtée. Vous aiguisez par plaisir."
    if _prep(p).get("aiguise"):
        return "Votre arme est déjà affûtée pour le prochain combat. Plus, et vous couperiez " \
               "le fourreau."
    usee = H.servir(p, "Pierre à aiguiser") == "Pierre à aiguiser friable"
    _prep(p)["aiguise"] = 1
    return "Schling, schling. Au prochain combat, chaque coup fera 1 dégât de plus." + (
        " La pierre friable s'effrite entre vos doigts." if usee else "")


def u_bandages(p, base, contexte):
    if p["vie"] >= p["pvmax"]:
        return "Vous n'avez aucune plaie à panser. Gardez-les pour un mauvais jour : il " \
               "viendra."
    H.retirer_objet(p, base)
    v = H.des("1d4+1")
    avant = p["vie"]
    p["vie"] = min(p["pvmax"], p["vie"] + v)
    return "Vous serrez le bandage en grimaçant. Ça tient. +%d PV." % (p["vie"] - avant)


def u_camp(p, base, contexte):
    import exploration as EX
    return "Le camp se monte pendant l'exploration : « Explorer les lieux… », puis « %s », " \
           "n'importe où sauf en plein combat.\n\n%s" % (EX.CAMP_LABEL[base],
                                                         EX.CAMPS[base][4])


def u_allumer(p, base, contexte):
    import exploration as EX
    if not _en_aventure(contexte, p):
        return "Vous allumez %s, puis l'éteignez aussitôt : au Refuge, il y a déjà le feu de " \
               "la cheminée." % _le(base)
    st = p["aventure"]
    if st.get("lumiere"):
        return "Vous avez déjà de la lumière. Deux, ce serait de la vanité."
    texte = EX.allumer(p, st)
    return texte or "Rien ne s'allume."


def u_outil(p, base, contexte):
    return "%s sert tout seul : quand une scène offre un choix où il est utile, ce choix " \
           "apparaît. Gardez l'œil ouvert." % _le(base).capitalize()


def u_oeuf(p, base, contexte):
    if not _en_aventure(contexte, p) or not _une_fois(p, "oeuf"):
        return "Vous frottez l'œuf. Il reste froid : il lui faut du sang frais, et une " \
               "aventure. Une fois par aventure."
    p["vie"] = max(1, p["vie"] - 1)
    v = H.des("1d6") + 1
    pr = _prep(p)
    pr["pvt"] = max(pr.get("pvt", 0), v)
    return "Une goutte de votre sang sur la pierre, et l'œuf se met à chauffer comme une " \
           "bouillotte. -1 PV, mais au prochain combat, %d PV temporaires." % v


def u_boule(p, base, contexte):
    if not _en_aventure(contexte, p) or not _une_fois(p, "boule"):
        return "Vous regardez dans la boule de cristal. Vous y voyez votre nez, très grand. " \
               "Elle ne montre plus rien d'autre, sauf peut-être une fois par aventure."
    import aventures as AV
    import plan as PL
    st = p["aventure"]
    adv = AV.par_id(st["id"])
    reste = len(PL.graphe(adv)[0]) - len(set(st.get("visites", [])))
    return "La brume se dissipe un instant. Vous voyez des couloirs, des portes, des salles : " \
           "il vous reste %d lieu%s à découvrir ici." % (reste, "x" if reste > 1 else "")


def u_lire(p, base, contexte):
    lus = p.setdefault("lus", [])
    textes = LECTURES.get(base) or LECTURES["*"]
    if base == "Tome des engrenages" and base not in lus:
        import aventures as AV
        lus.append(base)
        if AV.faire_test(p, ("comp", ["Investigation", "Arcanes"], 12)):
            p["xp"] = p.get("xp", 0) + 25
            return textes[0] + "\n\n" + m("v") + "+25 XP"
        return textes[1]
    if base not in lus:
        lus.append(base)
    return random.choice(textes)


LECTURES = {
    "Tome des engrenages": ["Vous comprenez un mécanisme sur trois, ce qui est un mécanisme "
                            "de plus que la plupart des gens. Votre cerveau fume un peu.",
                            "Des engrenages, des ressorts, des flèches, et une note en marge : "
                            "« évident ». Rien n'est évident. Vous refermez le tome."],
    "Livre de recettes gobelines": ["Chapitre 1 : faire bouillir un champignon. Chapitre 2 : "
                                    "faire bouillir un aventurier. Vous ne lisez pas le "
                                    "chapitre 2. Vous jetez quand même un œil à la sauce."],
    "Lettre d'amour jamais envoyée": ["« Ma Gertrude, tes yeux sont comme deux torches dans la "
                                      "crypte de mon cœur… » La suite parle de ses genoux. "
                                      "Vous repliez la lettre, gêné pour tout le monde."],
    "Carte au trésor douteuse": ["Une croix rouge, une flèche, le mot « ICI ». Vous tournez la "
                                 "carte dans tous les sens. Ici, c'est peut-être partout."],
    "Grimoire": ["Vous relisez vos sorts. Certains, vous les connaissez par cœur. D'autres "
                 "par l'estomac, à force de les rater."],
    "Livre (prières)": ["Vous lisez une prière pour les voyageurs. Puis une autre pour les "
                        "voyageurs qui ont perdu leur chemin. Vous en marquez la page."],
    "Livre (histoire)": ["Chapitre XII : la chute des hommes-serpents. Ils ont tout eu, puis "
                         "plus rien. Il y a une leçon là-dedans. Vous ne la trouvez pas."],
    "Livre (savoir occulte)": ["Les pages murmurent quand vous les tournez. Vous lisez plus "
                               "vite, pour ne pas les entendre."],
    "*": ["Vous relisez. C'est toujours aussi bien écrit, et toujours aussi long."],
}
CRANE = ["« Tu sais ce qui me manque ? Les épaules. Pour hausser les épaules. »",
         "« Psst. Le couloir de gauche. Non, l'autre gauche. Je n'ai plus de mains, je ne "
         "peux pas montrer. »",
         "« Il y a trois cents ans, j'étais beau. Bon, j'avais des joues, au moins. »",
         "« Si tu croises un coffre qui sourit, ne l'ouvre pas. Crois-en un crâne qui l'a "
         "fait. »",
         "« Ton sac sent le fromage. Je n'ai plus de nez et je le sens quand même. »",
         "« Tu me vendras, hein ? Je le sais. Vends-moi à quelqu'un qui aime parler. »",
         "« Les morts-vivants ont peur de la lumière. Et de la conversation. Surtout de la "
         "mienne. »",
         "« Avant, je chantais. Les autres crânes m'ont demandé d'arrêter. »"]


def u_crane(p, base, contexte):
    k = p.get("crane", 0)
    p["crane"] = k + 1
    return CRANE[k % len(CRANE)]


def u_de_pipe(p, base, contexte):
    return random.choice([
        "Vous lancez le dé : six. Vous le relancez : six. Une troisième fois : six. Pépin "
        "aurait-il un secret ? Oui. Celui-là.",
        "Six. Toujours six. Vous commencez à soupçonner que ce dé n'est pas honnête.",
    ])


FLAVEURS = {
    "Figurine de grenouille": ("Regarder la grenouille", [
        "La grenouille de jade vous fixe. Vous la fixez. Elle gagne.",
        "Vous lui racontez votre journée. Elle a l'air déçue."]),
    "Petit miroir de poche": ("Se regarder", [
        "Une tête d'aventurier : cernes, poussière, et un reste de ragoût sur le menton.",
        "Vous vous faites un clin d'œil. Votre reflet vous le rend, avec un temps de retard. "
        "Bizarre."]),
    "Chope cabossée": ("Boire dedans", ["Elle est vide. Elle l'a toujours été, au fond."]),
    "Bougie noire": ("Allumer la bougie", [
        "La flamme est violette et sent la réglisse. Quelque part, un sortilège raté soupire."]),
    "Médaillon de Fernand": ("Ouvrir le médaillon", [
        "Une petite mélodie s'en échappe, presque juste. Fernand serait fier."]),
    "Médaillon terni": ("Ouvrir le médaillon", [
        "Le portrait d'un homme moustachu. La moustache vous juge un peu."]),
    "Baguette de paralysie": ("Agiter la baguette", [
        "Rien. Pas même une étincelle. Ses charges sont épuisées depuis longtemps."]),
    "Jarre explosive": ("Secouer la jarre", [
        "Elle gronde. Vous arrêtez. Elle gronde encore un peu, pour le principe. En combat, "
        "elle se lance (« Lancer un objet »)."]),
    "Serpent de pierre": ("Examiner", [
        "Un petit serpent sculpté qui s'emboîte quelque part. Il servira le moment venu."]),
    "Clé du basilic": ("Examiner", [
        "Une clé lourde, faite pour une serrure très grosse et très bien gardée."]),
    "Pierre d'éclat": ("Admirer", ["Elle luit doucement. Un mage en donnerait un bon prix."]),
    "Bourse": ("Compter votre or", None),
    "Tenue de voyage": ("Se changer", [
        "Vous vous changez derrière un tonneau. Personne n'a rien vu. Presque personne."]),
    "Robe": ("Se changer", [
        "Vous enfilez la robe. Vous avez l'air sage. C'est un début."]),
    "Symbole sacré": ("Prier", [
        "Vous priez. Votre dieu prend note, et vous demande de rappeler plus tard."]),
    "Parchemin": ("Écrire", [
        "Vous écrivez une lettre à votre mère. Vous ne lui dites pas tout. Surtout pas "
        "l'histoire du coffre qui mord."]),
    "Matériel de calligraphe": ("Écrire", [
        "Vous calligraphiez votre nom. Il n'a jamais été aussi beau."]),
    "Trousse de soins": ("Panser vos plaies", None),
    "Champignon séché étrange": ("Manger", None),
    "Carquois": ("Compter vos flèches", None),
    "Dés": ("Jouer", ["Vous jouez contre vous-même. Vous perdez quand même."]),
    "Cartes à jouer": ("Faire une réussite", [
        "Il manque l'as de pique. Il manque toujours l'as de pique."]),
}
INSTRUMENT = ["Vous jouez un air. Quelque part, un barde pleure : d'émotion ou de douleur, "
              "difficile à dire.",
              "Vous jouez la Ballade de l'Intrépide. Vous ratez le refrain avec beaucoup de "
              "conviction."]


def u_flaveur(p, base, contexte):
    verbe, textes = FLAVEURS.get(base, (None, None))
    if base == "Bourse":
        return "Vous comptez votre or : %d pièces. Vous recomptez. Toujours %d." % (
            p.get("po", 0), p.get("po", 0))
    if base == "Carquois":
        nb = sum(R.nom_objet(o)[1] for o in p["sac"] if R.nom_objet(o)[0] in MUNITIONS)
        return "Vous comptez vos munitions : %d. Assez pour rater beaucoup de choses." % nb
    if base == "Trousse de soins":
        if not _en_aventure(contexte, p) or not _une_fois(p, "trousse"):
            return "Des bandages, du fil, une aiguille. Une fois par aventure, ils vous " \
                   "remettront d'aplomb."
        v = H.des("1d4") + 1
        p["vie"] = min(p["pvmax"], p["vie"] + v)
        return "Vous nettoyez et bandez vos plaies en serrant les dents. +%d PV." % v
    if base == "Champignon séché étrange":
        H.retirer_objet(p, base)
        if random.random() < 0.5:
            v = H.des("1d4")
            p["vie"] = min(p["pvmax"], p["vie"] + v)
            return "Il a un goût de terre et d'éternité. Les murs respirent un moment. " \
                   "Vous vous sentez étrangement bien. +%d PV." % v
        v = H.des("1d4")
        p["vie"] = max(1, p["vie"] - v)
        return "Il souriait pour une bonne raison : il est toxique. Vous passez dix minutes à " \
               "discuter avec votre propre ombre. -%d PV." % v
    if base in R.INSTRUMENTS:
        return random.choice(INSTRUMENT)
    if textes:
        return random.choice(textes)
    return None


NOURRITURE = {  # nom : (verbe, soin, texte)
    "Herbes médicinales": ("Appliquer un cataplasme", "1d4+1",
                           "Vous mâchez les herbes, vous les appliquez sur vos plaies, et vous "
                           "regrettez immédiatement de les avoir mâchées. Mais ça marche."),
    "Poisson frais": ("Le faire griller", "1d4",
                      "Grillé sur un feu de brindilles, le poisson est délicieux. Il a toujours "
                      "l'air vexé, mais délicieux."),
    "Œuf frais": ("Le gober", "1",
                  "Vous gobez l'œuf d'un coup. C'est cru, c'est gluant, c'est très héroïque."),
    "Fromage des Merle": ("Goûter le fromage", "1d6",
                          "Un fromage au goût de noisette, crémeux, parfait. Quelque part, "
                          "Pâquerette meugle de fierté."),
}


def u_nourrir(p, base, contexte):
    verbe, soin, texte = NOURRITURE[base]
    if p["vie"] >= p["pvmax"] and base == "Herbes médicinales":
        return "Vous n'avez aucune plaie à soigner. Gardez les herbes pour un mauvais jour."
    H.retirer_objet(p, base)
    v = H.des(soin)
    avant = p["vie"]
    p["vie"] = min(p["pvmax"], p["vie"] + v)
    gain = p["vie"] - avant
    return texte + (" +%d PV." % gain if gain else " Vous n'aviez pas faim, mais tant pis.")


USAGES = {}
for _n in NOURRITURE:
    USAGES[_n] = (NOURRITURE[_n][0], u_nourrir)
for _n in H.POTIONS:
    USAGES[_n] = ("Boire", u_boire)
USAGES.update({
    "Ration de voyage": ("Manger", u_manger),
    "Fiole d'huile": ("Enduire votre arme", u_huile),
    "Eau bénite": ("Bénir votre arme", u_benite),
    "Pierre à aiguiser": ("Aiguiser votre arme", u_aiguiser),
    "Pierre à aiguiser friable": ("Aiguiser votre arme", u_aiguiser),
    "Crochet de fortune": ("Utiliser", u_outil),
    "Bandages": ("Panser une plaie", u_bandages),
    "Bivouac de fortune": ("Monter le camp", u_camp),
    "Tente de voyage": ("Monter le camp", u_camp),
    "Grand campement": ("Monter le camp", u_camp),
    "Corde": ("Utiliser", u_outil), "Corde d'escalade": ("Utiliser", u_outil),
    "Pied-de-biche": ("Utiliser", u_outil), "Outils de voleur": ("Utiliser", u_outil),
    "Œuf de pierre": ("Réchauffer l'œuf", u_oeuf),
    "Boule de cristal": ("Regarder dans la boule", u_boule),
    "Crâne bavard": ("Parler au crâne", u_crane),
    "Dé pipé": ("Lancer le dé", u_de_pipe),
})
for _n in LUMIERES:
    USAGES[_n] = ("Allumer", u_allumer)
for _n in LECTURES:
    if _n != "*":
        USAGES[_n] = ("Lire", u_lire)
for _n, (_v, _t) in FLAVEURS.items():
    USAGES[_n] = (_v, u_flaveur)
for _n in R.INSTRUMENTS:
    USAGES[_n] = ("Jouer un air", u_flaveur)


def u_admirer(p, base, contexte):
    return random.choice([
        "Vous l'admirez à la lumière. Ça brille. Vous aussi, un peu.",
        "Magnifique. Et ça se revend, en plus.",
        "Vous le tournez entre vos doigts en imaginant tout ce qu'il pourrait vous acheter. "
        "Une chope. Beaucoup de chopes."])


def u_entrainer(p, base, contexte):
    return random.choice([
        "Vous faites quelques moulinets avec %s. Un pot de fleurs n'y survit pas." % _le(base),
        "Vous vous fendez contre un ennemi imaginaire. Il esquive. Vous perdez.",
        "Vous prenez une pose héroïque, %s brandi%s. Personne ne regarde. C'est dommage." % (
            _le(base), "e" if _le(base).startswith("la ") else ""),
        "Vous vérifiez le fil, l'équilibre, la poignée. Tout est en ordre. Vous, un peu moins."])


def u_astiquer(p, base, contexte):
    return random.choice([
        "Vous astiquez %s jusqu'à vous voir dedans. Vous avez une tache sur le nez." % _le(base),
        "Vous resserrez une sangle, recousez une boucle, chassez une araignée. Comme neuf.",
        "Vous frottez une tache tenace. C'est du sang de gobelin. Elle ne partira jamais."])


def u_compter(p, base, contexte):
    nb = sum(R.nom_objet(o)[1] for o in p["sac"] if R.nom_objet(o)[0] == base)
    return "Vous comptez : %d. Assez pour rater beaucoup de choses." % nb


def u_focaliser(p, base, contexte):
    return random.choice([
        "Vous canalisez votre magie dans %s. Il luit, satisfait, puis s'éteint." % _le(base),
        "Vous vous concentrez. Une étincelle. Une autre. Une odeur d'orage et de cheveux "
        "brûlés : les vôtres."])


def u_jouer(p, base, contexte):
    return random.choice([
        "Vous jouez contre vous-même. Vous perdez quand même.",
        "Vous expliquez les règles à un rat qui passait. Il gagne la première partie.",
        "Une partie rapide. Vous trichez, vous gagnez, vous vous sentez sale."])


def u_examiner(p, base, contexte):
    return random.choice([
        "Vous examinez %s sous toutes les coutures. C'est bien ce que vous pensiez." % _le(base),
        "Vous secouez %s près de votre oreille. Rien. Vous le rangez, rassuré." % _le(base)])


def _soin(p, cle, de, texte):
    if not _une_fois(p, cle):
        return None
    v = H.des(de)
    p["vie"] = min(p["pvmax"], p["vie"] + v)
    return texte + " +%d PV." % v


def u_outils(p, base, contexte):
    """Outils d'artisan et matériel : quelques-uns servent vraiment en aventure."""
    en_aventure = _en_aventure(contexte, p)
    if base == "Matériel d'herboriste" and en_aventure:
        r = _soin(p, "herboriste", "1d4+1", "Vous pilez des herbes et appliquez un cataplasme "
                  "qui pique, qui sent mauvais, et qui marche.")
        if r:
            return r
    if base == "Ustensiles de cuisinier" and en_aventure:
        r = _soin(p, "cuisine", "1d4", "Trois racines, un champignon et beaucoup de foi : "
                  "vous mitonnez un vrai repas chaud.")
        if r:
            return r
    if base == "Outils de forgeron" and en_aventure:
        _prep(p)["aiguise"] = 1
        return "Un coup de lime, un coup de marteau : votre arme n'a jamais été aussi bien " \
               "affûtée. Au prochain combat, chaque coup fera 1 dégât de plus."
    if base == "Matériel d'empoisonneur" and en_aventure and _une_fois(p, "poison"):
        _enduire(p, "1d4", "poison", 3)
        return "Vous enduisez votre lame d'une pâte verdâtre, en retenant votre souffle. Vos " \
               "trois premiers coups du prochain combat infligent 1d4 dégâts de poison de plus."
    if base == "Matériel de brasseur" and en_aventure and _une_fois(p, "brasseur"):
        v = H.des("1d4") + 1
        pr = _prep(p)
        pr["pvt"] = max(pr.get("pvt", 0), v)
        return "Vous filtrez une petite bière brune et l'avalez d'un trait. Le courage " \
               "liquide : %d PV temporaires au prochain combat." % v
    if base == "Matériel d'alchimiste" and en_aventure and _une_fois(p, "alchimie"):
        if random.random() < 0.6:
            H.ajouter_objet(p, "Fiole d'huile")
            return "Vous mélangez, chauffez, distillez. Une fiole d'huile inflammable sort de " \
                   "l'alambic, presque stable. +1 Fiole d'huile."
        p["vie"] = max(1, p["vie"] - 1)
        return "Vous mélangez, chauffez, distillez… PFOUF. Vous n'avez plus de sourcils. -1 PV."
    if base == "Outils de cartographe" and en_aventure:
        vus = len(set(p["aventure"].get("visites", [])))
        return "Vous dessinez la carte des lieux : %d endroit%s visité%s. Elle ressemble à la " \
               "carte du donjon (touche c), en plus joli." % (vus, "s" if vus > 1 else "",
                                                          "s" if vus > 1 else "")
    return random.choice(OUTILS.get(base, OUTILS["*"]))


OUTILS = {
    "Matériel d'herboriste": ["Vous triez vos herbes séchées. L'une d'elles vous fait éternuer "
                              "pendant une heure. Une fois par aventure, un cataplasme vous "
                              "soignera."],
    "Ustensiles de cuisinier": ["Vous astiquez votre marmite. En aventure, une fois, elle vous "
                                "fera un vrai repas chaud."],
    "Outils de forgeron": ["Vous redressez une boucle de ceinture. Puis une autre. Le forgeron "
                           "en vous est content. En aventure, ils affûtent votre arme."],
    "Matériel d'empoisonneur": ["Vous rangez vos fioles avec un soin extrême. En aventure, une "
                                "fois, elles empoisonneront votre lame."],
    "Matériel de brasseur": ["Vous rêvez d'une brasserie à votre nom. En aventure, une fois, "
                             "une petite bière vous donnera du courage."],
    "Matériel d'alchimiste": ["Vous rangez vos fioles par couleur. En aventure, une fois, vous "
                              "pourrez tenter de distiller une fiole d'huile."],
    "Outils de cartographe": ["Vous dessinez une carte du Refuge. La taverne y prend beaucoup "
                              "de place."],
    "Accessoires de déguisement": ["Vous collez une fausse moustache. Dans le miroir, un "
                                   "inconnu très louche vous regarde.",
                                   "Perruque, faux nez, voix grave : vous voilà méconnaissable. "
                                   "Sauf de dos. Et de face."],
    "Matériel de contrefaçon": ["Vous imitez la signature du bourgmestre. Elle est plus belle "
                                "que l'originale."],
    "Instruments de navigateur": ["Vous faites le point : vous êtes ici. À peu près. Sous "
                                  "terre, c'est déjà beaucoup."],
    "Matériel de peintre": ["Vous peignez votre portrait en héros. Le nez est raté, le reste "
                            "est très ressemblant."],
    "Outils de bricoleur": ["Vous bricolez un petit oiseau mécanique. Il fait trois pas, "
                            "chante faux et se démonte."],
    "Outils de menuisier": ["Vous sculptez un petit canard en bois. C'est votre douzième."],
    "*": ["Vous réparez une boucle de sac, un talon, une couture. Rien d'héroïque, mais vous "
          "êtes fier de vous.",
          "Vous rangez vos outils par taille, puis par couleur, puis par ordre d'affection."],
}


def usage(base):
    """(verbe, fonction) pour utiliser cet objet : tous les objets ont un usage."""
    if base in USAGES:
        return USAGES[base]
    g = genre(base)
    if g == "arme":
        return ("S'entraîner", u_entrainer)
    if g in ("armure", "bouclier"):
        return ("Astiquer", u_astiquer)
    if base in MUNITIONS:
        return ("Compter", u_compter)
    if base in R.OUTILS_ARTISAN or base in R.AUTRES_OUTILS:
        verbe = {"Matériel d'herboriste": "Préparer un cataplasme",
                 "Ustensiles de cuisinier": "Cuisiner", "Outils de forgeron": "Affûter votre arme",
                 "Matériel d'empoisonneur": "Empoisonner votre lame",
                 "Matériel de brasseur": "Brasser une bière",
                 "Matériel d'alchimiste": "Distiller", "Outils de cartographe": "Dessiner une carte",
                 "Accessoires de déguisement": "Se déguiser",
                 "Instruments de navigateur": "Faire le point",
                 "Matériel de peintre": "Peindre"}.get(base, "Bricoler")
        return (verbe, u_outils)
    if base in R.JEUX:
        return ("Jouer", u_jouer)
    if base.startswith("Focaliseur"):
        return ("Se concentrer", u_focaliser)
    if base in H.VALEURS or base in TRESORS or g == "bijou":
        return ("Admirer", u_admirer)
    return ("Examiner", u_examiner)


DESCRIPTIONS = {
    "Accessoires de déguisement": "Perruques, fausses moustaches et nez en cire. De quoi devenir "
                                  "quelqu'un d'autre, de loin, dans le noir.",
    "Bille de fronde": "Des billes de plomb pour votre fronde. Petites, rondes, et très "
                       "vexantes.",
    "Bourse": "Une bourse de cuir. Le seul objet du sac qui vous rend plus riche quand il est "
              "plein.",
    "Carquois": "Il garde vos flèches au sec et à portée de main. Il ne vise pas pour vous.",
    "Carreau": "Des carreaux d'arbalète. Courts, lourds, convaincants.",
    "Cartes à jouer": "Un jeu de cartes écorné. Il manque l'as de pique, comme dans tous les "
                      "jeux de cartes.",
    "Chalemie": "Un hautbois rustique au son nasillard. Idéal pour réveiller une taverne, ou un "
                "mort.",
    "Cor": "Un cor de chasse. Un seul souffle, et tout le donjon sait que vous arrivez.",
    "Cornemuse": "Une cornemuse. Les monstres fuient. Vos compagnons aussi.",
    "Flûte": "Une flûte de bois. Légère, douce, facile à perdre.",
    "Flûte de pan": "Des roseaux liés ensemble. Les satyres en sont jaloux.",
    "Luth": "L'instrument des bardes. Trois cordes sur six sont accordées, c'est déjà bien.",
    "Lyre": "Une lyre élégante. Elle donne l'air cultivé, même quand on joue faux.",
    "Tambour": "Un tambour. Parfait pour marquer le pas, ou pour prévenir tout le donjon.",
    "Tympanon": "Des cordes qu'on frappe avec de petits marteaux. Personne ne sait vraiment "
                "comment ça marche.",
    "Viole": "Une viole à archet. Elle pleure à merveille, et vous fait pleurer aussi.",
    "Dés": "Une paire de dés en os. Honnêtes, eux. Probablement.",
    "Flèche": "Des flèches empennées. Elles vont là où vous visez, en théorie.",
    "Focaliseur arcanique (cristal)": "Un cristal taillé qui concentre votre magie. Il fait "
                                      "aussi un très bon presse-papier.",
    "Focaliseur arcanique (orbe)": "Une orbe de verre où dansent des lueurs. Votre magie y "
                                   "passe comme dans un entonnoir.",
    "Focaliseur druidique (branche de gui)": "Une branche de gui cueillie à la serpe d'or. La "
                                             "nature vous écoute à travers elle.",
    "Grimoire": "Votre livre de sorts. Annoté, taché, corné : il vaut plus que votre vie, et il "
                "le sait.",
    "Instruments de navigateur": "Sextant, compas et cartes marines. Sous terre, ils servent "
                                 "surtout à avoir l'air savant.",
    "Jeu des dragons": "Un jeu de cartes aux effigies de dragons. Les règles changent selon "
                       "qui gagne.",
    "Échecs draconiques": "Un jeu d'échecs aux pièces en forme de dragons. Le roi est un "
                          "kobold, pour une raison inconnue.",
    "Livre (histoire)": "Un livre d'histoire, lourd comme un âne mort. Trois siècles de "
                        "guerres et une recette de tarte.",
    "Livre (prières)": "Un recueil de prières usé aux coins. Certaines pages collent : mieux "
                       "vaut ne pas savoir pourquoi.",
    "Livre (savoir occulte)": "Un traité de savoir occulte. Les pages murmurent quand on les "
                              "tourne.",
    "Matériel d'alchimiste": "Alambic, fioles et réactifs. Une fois par aventure, de quoi "
                             "distiller une fiole d'huile… ou perdre vos sourcils.",
    "Matériel d'empoisonneur": "Fioles, pipettes et gants épais. Une fois par aventure, de quoi "
                               "empoisonner votre lame (3 coups : +1d4 poison).",
    "Matériel d'herboriste": "Pilon, mortier et sachets d'herbes. Une fois par aventure, un "
                             "cataplasme qui soigne (1d4+1 PV).",
    "Matériel de brasseur": "Tout pour brasser de la bière. Une fois par aventure, un peu de "
                            "courage liquide (PV temporaires).",
    "Matériel de calligraphe": "Plumes, encres et parchemin. Pour écrire de belles lettres à "
                               "des gens qui ne savent pas lire.",
    "Matériel de contrefaçon": "Encres, sceaux et papiers officiels. Pour un usage strictement "
                               "artistique, bien sûr.",
    "Matériel de peintre": "Pinceaux, toiles et pigments. De quoi immortaliser vos exploits, en "
                           "plus beau.",
    "Outils de bricoleur": "Pinces, ressorts et petites vis. Vous réparez presque tout, sauf "
                           "votre réputation.",
    "Outils de cartographe": "Compas, règles et encre. Pour dessiner les lieux visités.",
    "Outils de charpentier": "Scie, marteau et clous. Les portes ont peur de vous.",
    "Outils de cordonnier": "Alênes, cuir et fil poissé. Vos bottes vous remercient.",
    "Outils de forgeron": "Marteau, pinces et lime. En aventure, de quoi affûter votre arme "
                          "(+1 dégât par coup au prochain combat).",
    "Outils de joaillier": "Loupe et pinces fines. Pour estimer une gemme, ou la desserrer de sa "
                           "monture.",
    "Outils de maçon": "Truelle, ciseau et marteau. Pour reconnaître un mur creux, ou un mur "
                       "plein, ce qui est moins drôle.",
    "Outils de menuisier": "Couteaux et gouges. Vous sculptez de petits canards en bois pendant "
                           "les pauses.",
    "Outils de potier": "Tournette et estèques. Vous savez dire si une jarre est ancienne, ou "
                        "juste sale.",
    "Outils de souffleur de verre": "Une canne et des pinces. Fragile, comme toute votre "
                                    "carrière.",
    "Outils de tanneur": "Grattoirs et couteaux. Vous savez ce que vaut une peau, même de "
                         "monstre.",
    "Outils de tisserand": "Navette, fil et aiguilles. Pour recoudre votre cape, encore une "
                           "fois.",
    "Ustensiles de cuisinier": "Marmite, louche et couteau. Une fois par aventure, un vrai "
                               "repas chaud (1d4 PV).",
    "Parchemin": "Quelques feuilles de parchemin vierge. Pour vos notes, vos lettres, vos "
                 "testaments.",
    "Robe": "Une robe ample. Elle donne l'air sage, ou au moins l'air d'avoir froid.",
    "Symbole sacré": "Le symbole de votre dieu. Il canalise votre magie divine et rassure les "
                     "villageois.",
    "Tenue de voyage": "Des vêtements solides, pleins de poches. Vous ne savez plus ce qu'il y "
                       "a dans la moitié.",
    "Trousse de soins": "Durable. Bandages, onguents et attelles. Une fois par aventure, de quoi panser "
                        "vos plaies (1d4+1 PV).",
    "Anneau de protection": "Un anneau d'argent gravé de runes. Porté : +1 à la CA et aux "
                            "sauvegardes.",
    "Cape de protection": "Une cape de laine fine qui dévie les coups. Portée : +1 à la CA et "
                          "aux sauvegardes.",
    "Amulette de santé": "Un rubis enchâssé qui bat comme un cœur. Portée : Constitution 19.",
    "Gantelets de puissance d'ogre": "De lourds gantelets de fer. Portés : Force 19, et une "
                                     "irrésistible envie d'arracher des portes.",
}
for _n, _d in DESCRIPTIONS.items():
    H.DESCRIPTIONS.setdefault(_n, _d)

FLAVEURS.update({
    "Pièce ancienne": ("Jouer à pile ou face", [
        "Pile. Vous ne savez plus ce que vous aviez parié, mais vous avez gagné.",
        "Face. Le vieux roi gravé dessus a l'air déçu de vous."]),
    "Dent en or": ("Mordre dedans", [
        "Vous mordez la dent pour vérifier. C'est bien de l'or. Votre propre dent, elle, n'est "
        "pas d'accord."]),
    "Crâne de rat sculpté": ("Examiner", [
        "Un rat sculpté dans un crâne de rat. L'artiste avait un humour très particulier."]),
})
for _n in ("Pièce ancienne", "Dent en or", "Crâne de rat sculpté"):
    USAGES[_n] = (FLAVEURS[_n][0], u_flaveur)


# ----------------------------------------------------------------------------- lancer (combat)
LANCER = {  # nom : (étiquette, description)
    "Jarre explosive": ("3d6 feu · zone", "Tous les ennemis : 3d6 dégâts de feu (DEX 13 : "
                                          "moitié)."),
    "Fiole d'huile": ("2d4 feu", "Attaque à distance : 2d4 dégâts de feu."),
    "Eau bénite": ("2d8 radiants", "Attaque à distance : 2d8 radiants contre un mort-vivant "
                                   "ou un fiélon."),
}


def lancables(p):
    return [n for n in LANCER if H.possede(p, n)]


# ----------------------------------------------------------------------------- écrans
def resume(p):
    eq = equipement(p)
    morceaux = [m("d") + "En main : " + m("t") + (eq["arme"] or "mains nues"),
                m("d") + "Armure : " + m("t") + (eq["armure"] or "aucune") + (
                    m("d") + " + " + m("t") + "bouclier" if eq["bouclier"] else "")]
    if eq["bijoux"]:
        morceaux.append(m("d") + "Porté : " + m("t") + ", ".join(eq["bijoux"]))
    return "\n".join(morceaux)


def etiquette(p, o):
    base = R.nom_objet(o)[0]
    eq = equipement(p)
    if base == eq["arme"]:
        return "en main"
    if base in (eq["armure"], eq["bouclier"]) or base in eq["bijoux"]:
        return "porté"
    if H.soin_objet(o) and 0 < p["vie"] < p["pvmax"]:
        return "boire"
    return ""


def apercu(p, o):
    titre, texte = H.apercu_objet(o)
    base = R.nom_objet(o)[0]
    g = genre(base)
    lignes = [texte]
    if g == "arme" and base in H.DESCRIPTIONS:
        a = R.ARMES[R.arme_de(base)]
        bonus = R.bonus_magique(base)[1]
        lignes.append(m("d") + "Arme : " + m("t") + "%s, %s%s %s" % (
            R.arme_de(base).lower(), a["des"], "+%d" % bonus if bonus else "", a["type"]) + (
            m("d") + " · " + ", ".join(a["props"]) if a["props"] else ""))
    if g == "bijou":
        lignes.append(m("d") + OU_SLOTS[PORTABLES[base][0]] + " : " + m("a") +
                      PORTABLES[base][1])
    if porte(p, base):
        lignes.append(m("v") + ("En main." if base == equipement(p)["arme"] else "Porté."))
    if base in QUETE:
        lignes.append(m("A") + "Objet de quête : il peut ouvrir un passage.")
    if base not in H.VALEURS:
        lignes.append(m("d") + "Revente : %d po" % prix_vente(o))
    return titre, "\n".join(l for l in lignes if l)


def actions(p, o, contexte):
    """[(libellé, étiquette, actif, fonction)] pour cet objet."""
    base, nb = R.nom_objet(o)
    g = genre(base)
    out = []
    if g in ("arme", "armure", "bouclier", "bijou"):
        if porte(p, base):
            verbe = {"arme": "Ranger l'arme", "armure": "Retirer l'armure",
                     "bouclier": "Ranger le bouclier", "bijou": "Retirer"}[g]
            out.append((verbe, "", contexte != "combat" or g == "arme",
                        lambda: retirer(p, base)))
        else:
            verbe = {"arme": "Prendre en main", "armure": "Endosser l'armure",
                     "bouclier": "Prendre le bouclier", "bijou": "Porter"}[g]
            actif = contexte != "combat" or g == "arme"
            tag = ""
            if g == "arme" and contexte == "combat" and deux_mains(base) and \
                    equipement(p)["bouclier"]:
                actif, tag = False, "bouclier au bras"
            elif g == "arme" and deux_mains(base):
                tag = "deux mains"
            if g in ("armure", "bouclier") and not maitrise_armure(p, base):
                tag = "non maîtrisé"
            elif g in ("armure", "bouclier") and actif:
                eq = equipement(p)
                ca = _ca(p, base if g == "armure" else eq["armure"],
                         base if g == "bouclier" else eq["bouclier"])
                tag = "CA %d → %d" % (H.fiche(p)["ca"], ca)
            elif g == "bijou":
                eq = equipement(p)
                slot = PORTABLES[base][0]
                if place_libre(eq, slot):
                    tag = NOMS_SLOTS[slot]
                else:
                    ancien = next(b for b in eq["bijoux"] if PORTABLES[b][0] == slot)
                    tag = "remplace " + ui.couper(ancien, 16)
            out.append((verbe, tag, actif, lambda: equiper(p, base)))
    u = usage(base)
    if u and contexte != "combat":
        verbe, fn = u
        tag = ""
        if fn is u_boire:
            tag = "+%s PV" % H.soin_objet(o)
        out.append((verbe, tag, True, lambda: fn(p, base, contexte)))
    if contexte == "refuge":
        out.append(("Vendre le paquet (%d)" % nb if base in MUNITIONS else "Vendre à l'échoppe",
                    "+%d po" % prix_vente(o), True, lambda: vendre(p, o, False)))
        if nb > 1 and base not in MUNITIONS:
            out.append(("Tout vendre (%d)" % nb, "+%d po" % (prix_vente(o) * nb), True,
                        lambda: vendre(p, o, True)))
    return out


def vendre(p, o, tout):
    base, nb = R.nom_objet(o)
    prix = prix_vente(o)
    fois = nb if (tout or base in MUNITIONS) else 1
    if base in MUNITIONS:
        p["sac"].remove(o)
        H.rafraichir(p)
        fois, total = nb, prix
    else:
        total = 0
        for _ in range(fois):
            if H.retirer_objet(p, base):
                total += prix
    p["po"] = p.get("po", 0) + total
    equipement(p)
    import succes as SU
    SU.verifier(p)
    return "Vendu : %s%s. +%d po.\n\n%s" % (base, " ×%d" % fois if fois > 1 else "", total,
                                           mot_du_marchand(base))


MARCHAND = {
    "Crâne bavard": "« Enfin un client qui parle moins que lui. » Le crâne, depuis l'étagère : "
                    "« Je t'avais dit qu'il me vendrait. »",
    "Anneau-croc d'argent": "« Maudit ? Non, non. Juste… mordant. » Le marchand le range avec "
                            "des pincettes.",
    "Couronne des Rois-Serpents": "« Elle me parle déjà. Elle dit que je suis un grand roi. » "
                                  "Il a l'air ravi. C'est inquiétant.",
    "Dé pipé": "« Un dé qui fait toujours six ? Je ne connais personne que ça intéresse. » Il "
               "regarde vers la taverne en souriant.",
    "Champignon séché étrange": "« Je le vendrai comme épice. Ou comme poison. Selon le "
                                "client. »",
    "Lettre d'amour jamais envoyée": "Il la lit, verse une larme, et vous la paie le double "
                                     "de ce qu'elle vaut. Non, en fait, le prix normal.",
}
MARCHAND_GENERIQUE = [
    "« Belle pièce. Enfin, pièce correcte. Enfin, c'est une pièce. »",
    "Le marchand mord une de vos pièces pour vérifier. Puis la sienne, par habitude.",
    "« Ça partira vite », dit-il en le posant au fond, derrière la poussière.",
    "« Vraiment ? » Vous hésitez. Il compte déjà l'or.",
    "« Toujours un plaisir de faire affaire avec un héros vivant. Les autres négocient "
    "moins bien. »",
]


def mot_du_marchand(base):
    return m("d") + MARCHAND.get(base, random.choice(MARCHAND_GENERIQUE))


def menu_objet(n, p, o, contexte, sauver_fn):
    base = R.nom_objet(o)[0]
    defaut = 0
    while True:
        objet = next((x for x in p["sac"] if R.nom_objet(x)[0] == base), None)
        if objet is None:
            return
        titre, texte = apercu(p, objet)
        acts = actions(p, objet, contexte)
        if contexte == "combat":
            texte += "\n" + m("d") + "En plein combat : on ne se change pas, et les objets " \
                                     "s'utilisent depuis le menu du tour."
        opts = [Option(l, t, actif=a) for l, t, a, f in acts] + [Option("Retour")]
        i = ui.choisir(titre, opts, defaut=min(defaut, len(opts) - 1), intro=texte,
                       droite="PV %d/%d · %d po" % (p["vie"], p["pvmax"], p.get("po", 0)))
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        msg = acts[i][3]()
        H.rafraichir(p)
        sauver_fn(n, p)
        if msg:
            ui.annonce(titre, m("t") + msg, droite="PV %d/%d · %d po" % (
                p["vie"], p["pvmax"], p.get("po", 0)))


def inventaire(n, p, sauver_fn=None, contexte=None):
    """Le sac : chaque objet s'équipe, s'utilise ou (au Refuge) se vend."""
    import creation
    import succes
    sauver_fn = sauver_fn or H.sauver
    contexte = contexte or "refuge"
    defaut = 0
    while True:
        moderne = H.moderne(p)
        if moderne:
            equipement(p)
        opts = []
        if moderne:
            opts.append(Option("Fiche du personnage", "niv %d" % H.niveau_de(p), apercu=(
                "FICHE", m("t") + "Toutes vos valeurs : caractéristiques, compétences, "
                                  "attaques, sorts, aptitudes.")))
        for o in p["sac"]:
            if moderne:
                opts.append(Option(o, etiquette(p, o), apercu=lambda o=o: apercu(p, o)))
            else:
                tag = "boire" if H.soin_objet(o) and 0 < p["vie"] < p["pvmax"] else ""
                opts.append(Option(o, tag, apercu=lambda o=o: H.apercu_objet(o)))
        opts.append(Option("Refermer le sac", ""))
        i = ui.choisir("INVENTAIRE", opts, defaut=min(defaut, len(opts) - 1),
                       droite="PV %d / %d · %d po" % (p["vie"], p["pvmax"], p.get("po", 0)),
                       intro=resume(p) if moderne else None)
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        label = opts[i].label
        if label == "Fiche du personnage" and moderne:
            ui.lire("FICHE · " + p["nom"].upper(), succes.entete_fiche(p) + resume(p) +
                    "\n\n" + creation.texte_fiche(
                        p["choix"], vie=p["vie"], sac=sac_effectif(p), po=p.get("po", 0),
                        niveau=H.niveau_de(p), prog=p.get("prog"), xp=p.get("xp", 0),
                        sac_affiche=p["sac"], P=H.fiche(p)))
        elif not moderne:
            if H.soin_objet(label) and 0 < p["vie"] < p["pvmax"]:
                gain = H.boire(p, label)
                sauver_fn(n, p)
                ui.annonce("POTION", m("v") + "Vous récupérez %d PV." % gain)
        else:
            menu_objet(n, p, label, contexte, sauver_fn)
