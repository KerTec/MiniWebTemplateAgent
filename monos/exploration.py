# -*- coding: utf-8 -*-
"""Explorer les lieux : fouiller, tendre l'oreille, examiner, se préparer au combat, actions
secrètes de classe et d'espèce, trouvailles remarquées d'un coup d'œil, événements imprévus.

Prendre son temps paie : de l'or, des objets, des curiosités à revendre, de l'expérience…
et des avantages au combat suivant (surprise, points faibles, arme enflammée, courage).
"""
import os
import random
import zlib

import heros as H
import journal as JO
import regles as R
import succes as SU
import ui
from ui import Option, m

# ----------------------------------------------------------------------------- objets
CURIOS = {  # curiosités à revendre à l'échoppe : (valeur en po, description)
    "Dent en or": (8, "Une dent en or. Son ancien propriétaire n'en a plus l'usage, ni "
                      "d'ailleurs de mâchoire."),
    "Pièce ancienne": (12, "Frappée à l'effigie d'un roi oublié. Les collectionneurs adorent, "
                           "les rois oubliés beaucoup moins."),
    "Bague en cuivre": (6, "Elle laisse une trace verte au doigt. C'est presque une "
                           "décoration."),
    "Médaillon terni": (15, "À l'intérieur, le portrait d'un homme moustachu. La moustache est "
                            "la partie la mieux conservée."),
    "Figurine de grenouille": (5, "Une grenouille sculptée dans du jade. Elle a l'air de vous "
                                  "juger."),
    "Lettre d'amour jamais envoyée": (2, "« Ma Gertrude, tes yeux sont comme deux torches dans "
                                         "la crypte de mon cœur… » La suite est illisible. "
                                         "Heureusement."),
    "Dé pipé": (4, "Il tombe toujours sur six. Un peu trop souvent pour être honnête."),
    "Crâne de rat sculpté": (3, "Quelqu'un a passé des heures à sculpter un crâne de rat. "
                                "Vous ne voulez pas savoir pourquoi."),
    "Gemme brute": (25, "Un éclat de pierre rouge, mal taillé mais bien réel."),
    "Boucle d'oreille en argent": (10, "Seule. Sa jumelle est quelque part, dans une autre "
                                       "aventure."),
    "Petit miroir de poche": (5, "Vous vous y regardez. Vous avez une tête d'aventurier, ou "
                                 "de quelqu'un qui dort dans des cryptes. C'est pareil."),
    "Livre de recettes gobelines": (3, "Chapitre 1 : cuire un champignon. Chapitre 2 : cuire "
                                       "un aventurier. Vous ne lisez pas le chapitre 2."),
    "Carte au trésor douteuse": (1, "Une croix rouge, une flèche et le mot « ICI ». Ici où ? "
                                    "Mystère."),
    "Pépite d'or": (15, "Une pépite grosse comme un petit pois. Un très beau petit pois."),
    "Perle irisée": (20, "Une perle qui change de couleur selon l'humeur de celui qui la "
                         "tient. Elle est grise, là."),
    "Pierre d'éclat": (40, "Une pierre qui luit faiblement d'une magie résiduelle. Un mage "
                           "vous l'achètera sans poser de questions."),
    "Écaille de dragon": (30, "Noire, dure comme l'acier, encore tiède. Mieux vaut ne pas "
                              "penser au reste du dragon."),
    "Chope cabossée": (1, "Elle a connu des jours meilleurs et des bières pires."),
    "Bougie noire": (2, "Elle sent la réglisse et le sortilège raté."),
    "Champignon séché étrange": (2, "Il a une petite tête qui sourit. Les champignons ne "
                                    "devraient pas sourire."),
}
CONSOMMABLES = {
    "Fiole d'huile": "Versée sur une lame puis enflammée, elle fait des merveilles. "
                     "(Se préparer avant un combat : vos coups brûlent.)",
    "Eau bénite": "Une fiole bénie par un prêtre. Les morts-vivants la détestent. "
                  "(Se préparer face à des morts-vivants.)",
    "Pierre à aiguiser": "Durable : pour affûter votre arme avant chaque combat (Se "
                         "préparer : +1 aux dégâts de chaque coup). Elle ne s'use pas.",
    "Ration de voyage": "Usage unique : pain dur, fromage plus dur, viande séchée "
                        "d'origine incertaine. Rend 1d4 PV. Un repas entre deux repos : après "
                        "une pause, un lit ou un campement, on peut remanger.",
}
CAMPS = {  # nom : (durable, risque d'être réveillé, repos, bonus de PV, description)
    "Bivouac de fortune": (False, 0.35, "court", None,
                           "Usage unique : une couverture rêche et un briquet. Repos court "
                           "n'importe où (hors combat), puis on peut remanger. Risque d'être "
                           "réveillé en sursaut : 1 chance sur 3."),
    "Tente de voyage": (True, 0.2, "court", "1d8",
                        "Durable, une fois par aventure : repos court plus 1d8 + niveau PV, "
                        "puis on peut remanger. Risque d'être réveillé : 1 chance sur 5."),
    "Grand campement": (True, 0.08, "long", None,
                        "Durable, une fois par aventure : tente, matelas, réchaud et "
                        "clochettes d'alarme. Un vrai repos long (tous les PV et les "
                        "aptitudes), puis on peut remanger. Presque aucun risque."),
}
for _nom, _c in CAMPS.items():
    CONSOMMABLES[_nom] = _c[4]
for _nom, (_val, _desc) in CURIOS.items():
    H.DESCRIPTIONS.setdefault(_nom, _desc)
    H.VALEURS.setdefault(_nom, _val)
for _nom, _desc in CONSOMMABLES.items():
    H.DESCRIPTIONS.setdefault(_nom, _desc)

# ----------------------------------------------------------------------------- lieux
GENRES = (
    ("taverne", ("taverne", "auberge", "salle commune", "tableau des quêtes")),
    ("route", ("route", "en chemin")),
    ("village", ("village", "place", "campement", "retour au")),
    ("exterieur", ("surface", "chêne", "colline", "flanc", "porte du refuge")),
    ("maison", ("maison", "grange", "cave d", "cave a", "réserve", "atelier", "abri")),
    ("eau", ("citerne", "bassin", "source", "inondée", "cascade", "flaque", "corniche",
             "puits", "geyser")),
    ("grotte", ("grotte", "galerie", "caverne", "gouffre", "fissure", "éboulis", "tunnel",
                "nid de", "toiles", "repaire", "salle des os", "plateau", "champignons",
                "carrefour", "antre sucré", "fermes", "trappe", "bernacles", "chemin du gouffre",
                "fond du", "cristal")),
)


def genre(adv, lieu):
    l = (lieu or "").lower()
    for g, mots in GENRES:
        if any(mot in l for mot in mots):
            return g
    return adv.get("meta", {}).get("genre", "crypte")


SOMBRES = ("crypte", "grotte", "eau")
LUMIERES = ("Lanterne", "Lampe", "Torche")
SORTS_LUMIERE = ("lumière", "lumières dansantes", "flammes")


def _sorts(p):
    try:
        import aventures as AV
        return AV.sorts_connus(p)
    except Exception:
        return set()


def a_de_la_lumiere(p):
    """Une source de lumière, un sort qui éclaire, ou la vision dans le noir."""
    if any(H.possede(p, x) for x in LUMIERES) or set(SORTS_LUMIERE) & _sorts(p):
        return True
    return R.ESPECES.get(p.get("espece"), {}).get("vision", 0) > 0


def allumer(p, st):
    """Au départ d'une aventure : lanterne, lampe, torche (consommée) ou sort de lumière.
    Renvoie la phrase à afficher, ou None."""
    if st.get("lumiere"):
        return None
    for nom in ("Lanterne", "Lampe"):
        if H.possede(p, nom):
            st["lumiere"] = nom.lower()
            return "Vous allumez votre %s : dans les lieux sombres, vos fouilles se feront " \
                   "avec avantage." % nom.lower()
    if H.possede(p, "Torche"):
        H.retirer_objet(p, "Torche")
        st["lumiere"] = "torche"
        reste = sum(R.nom_objet(o)[1] for o in p["sac"] if R.nom_objet(o)[0] == "Torche")
        return "Vous allumez une torche (il vous en reste %d) : dans les lieux sombres, vos " \
               "fouilles se feront avec avantage." % reste
    sorts = set(SORTS_LUMIERE) & _sorts(p)
    if sorts:
        st["lumiere"] = "sort"
        return "Un sort de %s éclairera vos fouilles dans les lieux sombres." % sorted(sorts)[0]
    return None


def _hasard(*cles):
    """Hasard reproductible : la même cachette au même endroit pour la même partie."""
    return random.Random(zlib.crc32("|".join(str(c) for c in cles).encode("utf-8")))


# ----------------------------------------------------------------------------- textes
RIEN = {
    "crypte": [
        "Vous fouillez consciencieusement. Le seul trésor est une chaussette. Elle n'est même "
        "pas à votre taille.",
        "Des toiles d'araignée, de la poussière, et le squelette d'une souris qui a eu "
        "exactement la même idée que vous.",
        "Vous soulevez une dalle. Dessous : une autre dalle. Les bâtisseurs avaient un sens "
        "de l'humour bien à eux.",
        "Rien, à part la désagréable impression que les statues vous regardent fouiller.",
        "Une inscription : « Ci-gît Ulric, qui fouillait trop près des pièges. » Vous reculez "
        "d'un pas, par politesse.",
    ],
    "grotte": [
        "Des cailloux. Des cailloux humides. Des cailloux humides et légèrement visqueux. "
        "Vous vous essuyez les mains sur votre pantalon, avec dignité.",
        "Vous trouvez un os. Puis vous remarquez qu'il est encore un peu tiède. Vous le "
        "reposez très, très doucement.",
        "Rien, sinon une colonie de cloportes qui vous regarde comme un propriétaire regarde "
        "un locataire en retard.",
        "Une flaque, que vous fouillez du bout du pied. Elle était plus profonde que prévu. "
        "Votre chaussette s'en souviendra.",
    ],
    "eau": [
        "Vous plongez le bras dans l'eau froide jusqu'au coude. Vous en ressortez une algue, "
        "un frisson et aucune dignité.",
        "Le reflet dans l'eau vous fait un clin d'œil. Vous ne lui avez rien demandé.",
    ],
    "maison": [
        "Vous ouvrez tous les tiroirs. Le dernier contient une note : « Arrêtez de fouiller "
        "mes tiroirs. » Bien vu.",
        "De la vaisselle sale, un balai fatigué, et une souris qui vous dévisage, la bouche "
        "pleine.",
    ],
    "village": [
        "Vous fouillez un tonneau sous le regard réprobateur d'une grand-mère. Vous trouvez "
        "de l'eau de pluie et votre propre honte.",
        "Un chat vous suit pendant que vous cherchez. Il ne trouve rien non plus, mais lui, "
        "il s'en moque.",
    ],
    "taverne": [
        "Sous une table, vous trouvez des miettes, un clou et un nain endormi. Vous laissez "
        "le nain où il est.",
    ],
    "exterieur": [
        "Des herbes, des cailloux, une limace. La limace vous ignore superbement.",
        "Vous retournez une pierre. Dessous, un scarabée vous fixe, outré. Vous la remettez "
        "en vous excusant.",
    ],
    "route": [
        "Le bas-côté recèle une fortune en orties.",
    ],
}
TROUVE = {
    "": [
        "Sous une pierre branlante, vous trouvez : {x}.",
        "Coincé dans une fissure, quelque chose brille : {x}.",
        "Au fond d'une niche que personne n'avait vue depuis des siècles : {x}.",
        "Derrière un rideau de toiles d'araignée (merci à leurs anciennes propriétaires) : {x}.",
        "Vous fouillez méthodiquement, et la patience paie : {x}.",
        "Sous un tas de gravats, un petit sac de cuir oublié contient : {x}.",
    ],
    "taverne": [
        "Coincé entre deux lattes du plancher, sous une table : {x}.",
        "Sous le banc, au milieu des miettes et d'un os de poulet : {x}.",
        "Derrière une chope oubliée sur l'appui de la fenêtre : {x}.",
        "Dans la poche d'un manteau abandonné depuis des lustres : {x}.",
    ],
    "maison": [
        "Au fond d'un tiroir qui coince : {x}.",
        "Sous le matelas, là où tout le monde cache tout : {x}.",
        "Derrière une brique descellée du foyer : {x}.",
    ],
    "village": [
        "Dans la paille, derrière un tonneau : {x}.",
        "Entre deux pavés disjoints, quelque chose brille : {x}.",
    ],
    "exterieur": [
        "Sous une souche creuse : {x}.",
        "Au pied d'un rocher, à moitié enterré : {x}.",
    ],
    "route": ["Dans le fossé, au milieu des orties : {x}."],
}
INDICES = {
    "crypte": [
        "Les inscriptions parlent d'un « gardien qui ne dort jamais ». Charmant. Vous "
        "regardez désormais chaque statue avec méfiance.",
        "Des traces de pas dans la poussière : quelqu'un, ou quelque chose, est passé ici il "
        "y a peu. Et repassé. Et repassé encore.",
        "Les dalles autour de vous sont plus propres que les autres. Un piège ? Un balai "
        "très consciencieux ? Vous misez sur le piège.",
        "Une fresque montre des prêtres qui versent de l'eau sur des morts qui se relèvent. "
        "Ou qui fuient. Ou qui dansent. L'art ancien est ambigu.",
    ],
    "grotte": [
        "Des griffures fraîches sur la roche, à hauteur d'homme. Quelque chose vit ici, et ce "
        "n'est pas un lapin.",
        "Un courant d'air frais : il y a une autre sortie quelque part. Bon à savoir quand "
        "les choses tournent mal.",
        "Des restes de repas : os rongés, écailles, une botte. Juste une botte. Vous préférez "
        "ne pas chercher l'autre.",
    ],
    "eau": [
        "L'eau est trop calme. Dans les histoires, ça ne finit jamais bien.",
        "Des empreintes palmées mènent au bord de l'eau, puis disparaissent.",
    ],
    "maison": [
        "Un carnet de comptes : beaucoup de dettes, un nom souligné trois fois. Les gens "
        "écrivent toujours leurs secrets là où on les trouve.",
    ],
    "village": [
        "Les volets se ferment sur votre passage. Ici, on a peur de quelque chose, et ce "
        "n'est pas de vous. Enfin, pas seulement.",
    ],
    "exterieur": [
        "Des traces mènent vers l'entrée, aucune n'en revient. Rassurant.",
    ],
    "taverne": [
        "Un client vous glisse, sans lever les yeux : « Méfiez-vous de ce qui sourit trop. » "
        "Puis il retourne à sa bière, comme si de rien n'était.",
        "Les entailles sur le comptoir ne sont pas des décorations : chaque aventurier revenu "
        "vivant y grave une marque. Il y en a beaucoup. Il y a aussi beaucoup de place libre.",
        "Au-dessus de la cheminée, une hache tordue porte une étiquette : « Celui qui a voulu "
        "partir sans payer. » Le message est clair.",
        "Les habitués ne s'assoient jamais dos à la porte. Vous déplacez discrètement votre "
        "tabouret.",
    ],
    "route": ["Une borne indique le chemin. Quelqu'un a gratté le nom du village et écrit "
              "« PAS PAR LÀ ». Vous y allez quand même."],
}
EXAMEN_COMP = {"crypte": "Histoire", "grotte": "Nature", "eau": "Nature",
               "maison": "Investigation", "village": "Intuition", "taverne": "Intuition",
               "exterieur": "Survie", "route": "Survie"}
EXAMEN_RATE = [
    "Vous observez longuement. Très longuement. Vous en concluez que c'est un endroit. "
    "Avec des choses dedans.",
    "Vous examinez les lieux d'un air savant. Personne n'est dupe, pas même vous.",
    "Vous fixez un détail si intensément que vous en oubliez ce que vous cherchiez.",
]
ECOUTE_TAVERNE = [
    "« … et je te dis que le basilic avait des lunettes ! » « Les basilics n'ont pas de "
    "lunettes. » « Celui-là, si. C'est pour ça qu'il ratait tout le monde. »",
    "À la table voisine, deux nains parient sur le nombre de jours que tiendra le prochain "
    "aventurier. Ils vous regardent. Ils parient plus bas.",
    "Une marchande raconte que la lueur rouge, en haut de la Tour, clignote trois fois chaque "
    "nuit de pleine lune. Personne n'a osé demander à qui elle fait signe.",
    "Un vieux trappeur jure qu'il a vu des gobelins porter un sanglier en chantant. « Ils "
    "chantaient faux, mais avec beaucoup de cœur. »",
    "Pépin, à voix basse, à quelqu'un : « Le dé rouge, jamais le bleu. Le bleu est honnête. "
    "C'est pour ça que je ne l'utilise pas. »",
]
ECOUTE_CALME = [
    "Vous tendez l'oreille. Une goutte tombe, quelque part. Puis une autre. Captivant.",
    "Le silence est total. Même votre estomac se tait, par respect.",
    "Au loin, quelqu'un ronfle. Ou une porte grince. Ou un troll enrhumé. Rien de pressé.",
    "Vous n'entendez que votre propre cœur. Il bat un peu vite. Il a peut-être raison.",
]
FLAIR_DANGER = {
    "mort-vivant": "Une odeur de tombe ouverte et de vieux linceul vous chatouille les narines. "
                   "Ce qui attend plus loin est mort depuis longtemps, et ne s'en est pas remis.",
    "bête": "Une odeur de fauve, de poil mouillé et de viande pas très fraîche. Une bête rôde, "
            "et elle a mangé récemment. Quelqu'un.",
    "monstruosité": "Une odeur qui n'appartient à aucun animal connu : quelque chose entre le "
                    "soufre et le fromage oublié. Votre sang de dragon frémit.",
    "humanoïde": "Une odeur de sueur, de cuir et de feu de camp : des gens, armés, tout près. "
                 "Ils ne se sont pas lavés depuis un moment.",
    "fiélon": "Le soufre. Une odeur de soufre si forte que vos yeux pleurent. Ce qui vous "
              "attend ne vient pas de ce monde.",
}
FLAIR_DEFAUT = ("Une odeur âcre de créature vivante, toute proche. Votre sang de dragon s'échauffe "
                "et vous souffle : prépare-toi.")
ECOUTE_DANGER = {
    "mort-vivant": "Un cliquetis d'os, régulier, comme quelqu'un qui pianote d'impatience. "
                   "Quelque chose de mort attend, et il n'est pas pressé.",
    "bête": "Une respiration lourde, un grattement de griffes. Ça renifle. Ça vous a peut-être "
            "déjà senti.",
    "humanoïde": "Des voix qui se disputent à propos de qui mangera quoi. Vous espérez ne pas "
                 "être au menu.",
    "monstruosité": "Un bruit mouillé, rythmé, impossible à décrire sans perdre l'appétit.",
    "vase": "Un glouglou lent, comme une soupe qui réfléchit.",
    "dragon": "Un souffle chaud, énorme, régulier. Le genre de bruit qui donne envie d'avoir "
              "choisi la carrière de boulanger.",
}
ECOUTE_DANGER_DEFAUT = "Un bruit de pas, puis plus rien. Quelque chose vous attend un peu "\
                       "plus loin, et vous savez désormais où."
ETUDE_TYPE = {  # compétence pour étudier un ennemi, selon son type
    "mort-vivant": "Religion", "fiélon": "Religion", "céleste": "Religion",
    "bête": "Nature", "monstruosité": "Nature", "vase": "Nature", "plante": "Nature",
    "aberration": "Arcanes", "élémentaire": "Arcanes", "fée": "Arcanes",
    "créature artificielle": "Arcanes", "dragon": "Histoire", "géant": "Histoire",
    "humanoïde": "Intuition",
}
FAIBLESSE = {
    "mort-vivant": "Les morts-vivants frappent fort mais pensent lentement : visez les "
                   "articulations.",
    "bête": "Une bête protège toujours son flanc gauche. Ou son flanc droit. Vous visez le "
            "milieu, par sécurité.",
    "humanoïde": "Leur chef parle beaucoup ; les autres regardent le chef. Profitez-en.",
    "monstruosité": "Sous la carapace, une zone molle, juste là. Vous la gardez à l'œil.",
    "vase": "Le cœur de la chose est plus dense, au centre : c'est là qu'il faut frapper.",
    "dragon": "Les vieilles histoires sont formelles : sous la mâchoire, les écailles sont "
              "plus fines.",
    "créature artificielle": "Les jointures grincent : la mécanique a ses faiblesses.",
    "aberration": "Ses yeux suivent tout ce qui bouge. Une feinte, et vous aurez une "
                  "ouverture.",
}
FUMBLE = [
    "Vous fouillez avec un tel enthousiasme que vous vous cognez la tête contre une poutre. "
    "La poutre gagne.",
    "Vous glissez la main dans un trou sombre. Quelque chose vous pince. Vous retirez la "
    "main, et votre fierté avec.",
    "Vous trébuchez sur votre propre sac. Un public invisible ricane quelque part.",
    "Une dalle bascule et vous pique le mollet avec une pointe rouillée. Pensez au tétanos "
    "plus tard.",
]


# ----------------------------------------------------------------------------- outils
def _comp(P, nom):
    return P["bonus_comp"].get(nom, P["mods"]["SAG"])


def _xp(adv, base):
    """L'expérience d'exploration suit celle de l'aventure (base pour le niveau 1)."""
    return int(round(base * max(1.0, adv.get("xp", 150) / 150.0)))


def _gagner_xp(st, adv, base):
    """Expérience d'exploration, plafonnée au tiers de celle de l'aventure."""
    plafond = max(15, adv.get("xp", 150) // 3)
    v = max(0, min(_xp(adv, base), plafond - st.get("xp_explo", 0)))
    st["xp_explo"] = st.get("xp_explo", 0) + v
    st["xp"] = st.get("xp", 0) + v
    return v


def _xp_txt(v, avant=""):
    """« +10 XP » (ou rien si le plafond est atteint)."""
    return [m("v") + avant + ("+%d XP" % v)] if v else ([m("v") + avant.rstrip(" ·")]
                                                        if avant else [])


def _gain_or(p, st, adv, a, b):
    k = 1.0 + 0.6 * max(0, adv["niveau"] - 1)
    v = int(random.randint(a, b) * k)
    p["po"] = p.get("po", 0) + v
    st["or"] = st.get("or", 0) + v
    return v


def _gain_objet(p, st, nom):
    H.ajouter_objet(p, nom)
    st.setdefault("objets", []).append(nom)
    JO.noter(st, "objet", "Trouvé : " + nom)


def _stat(st, cle, n=1):
    s = st.setdefault("stats", {})
    s[cle] = s.get(cle, 0) + n


def _blesser(p, de):
    v = H.des(de)
    p["vie"] = max(1, p["vie"] - v)  # on ne meurt pas de sa propre maladresse
    return v


def _jet(p, comp, dd, avantage=0):
    """Jet animé de compétence (ou de caractéristique si comp est une caractéristique)."""
    import aventures as AV
    P = H.fiche(p)
    if comp in R.NOMS_CARAC:
        bonus = P["mods"][comp]
        titre = "Test de " + R.NOMS_CARAC[comp]
    else:
        bonus = _comp(P, comp)
        titre = comp
    chanceux = p.get("espece") == "Halfelin"
    ok = AV.jet(titre, bonus, dd, avantage, chanceux)
    AV.compter_de(p)
    return ok


RESULTATS = {"liste": None}  # « tout faire d'un coup » : les bilans attendent la fin


RECENTS = []  # les derniers textes lus, pour ne pas les répéter coup sur coup


def _varier(liste):
    """Un texte au hasard, en évitant ceux qu'on vient de lire."""
    neufs = [x for x in liste if x not in RECENTS]
    x = random.choice(neufs or liste)
    RECENTS.append(x)
    del RECENTS[:-12]
    return x


def _resultat(titre, texte, gains=()):
    if RESULTATS["liste"] is not None:
        RESULTATS["liste"].append((titre, texte, list(gains)))
        return
    corps = m("t") + texte
    if gains:
        corps += "\n\n" + "\n".join(gains)
    ui.annonce(titre, corps)


def monstres_proches(adv, st, sc):
    """Monstres du combat de cette scène, ou de la suivante si un seul pas les sépare."""
    import bestiaire as B
    trouves = []

    def ajouter(scene):
        for c, v in scene["effets"]:
            if c == "combat" and scene["id"] not in st.get("vaincus", []):
                for nom, nb in v["liste"]:
                    base = adv["monstres"].get(nom) or B.chercher(nom) or {}
                    trouves.append((nom, base.get("type", "monstruosité")))
    ajouter(sc)
    if not trouves:
        for ch in sc["choix"]:
            for cible in ch["cibles"]:
                s2 = adv["scenes"].get(cible)
                if s2:
                    ajouter(s2)
    return trouves


def combat_ici(sc, st):
    return any(c == "combat" for c, v in sc["effets"]) and sc["id"] not in st.get("vaincus", [])


# ----------------------------------------------------------------------------- actions
class Action(object):
    def __init__(self, cle, label, tag, desc, faire, secret=False, unique=True):
        self.cle, self.label, self.tag, self.desc, self.faire = cle, label, tag, desc, faire
        self.secret, self.unique = secret, unique


def actions(n, p, adv, st, sc, lieu):
    """Toutes les actions d'exploration possibles ici, maintenant."""
    P = H.fiche(p)
    g = genre(adv, lieu)
    faites = st.setdefault("explo", [])
    ici = lambda cle: "%s|%s" % (cle, lieu)
    out = []
    danger = monstres_proches(adv, st, sc)
    combat = combat_ici(sc, st)

    def ajoute(cle, label, tag, desc, faire, secret=False, par_aventure=False):
        k = cle if par_aventure else ici(cle)
        if k in faites:
            return
        out.append(Action(k, label, tag, desc, faire, secret))

    eclaire = st.get("lumiere") and g in SOMBRES
    if not combat:
        ajoute("fouiller", "Fouiller les lieux", "Investigation %s%s" % (R.signe(
            _comp(P, "Investigation")), ", av." if eclaire else ""),
            "Tout retourner, soulever chaque pierre. Or, objets, curiosités… ou rien du tout, "
            "et un peu de honte." + (" Votre lumière fouille les recoins avec vous : "
                                     "avantage." if eclaire else ""),
            lambda: fouiller(n, p, adv, st, lieu, g, 1 if eclaire else 0))
        if g in SOMBRES and not st.get("lumiere") and any(H.possede(p, x) for x in LUMIERES):
            out.append(Action("allumer", "Allumer une lumière", "torche, lanterne",
                              "Pour la suite de l'aventure, vos fouilles dans les lieux sombres "
                              "se feront avec avantage.", lambda: _allumer_ici(p, st),
                              unique=False))
        rng = _hasard(adv["id"], lieu, st.get("debut", ""), "objets")
        tirage = rng.random()
        if H.possede(p, "Pied-de-biche") and g in ("crypte", "grotte", "maison") and \
                tirage < 0.5:
            ajoute("levier", "Forcer une dalle descellée", "Athlétisme %s, av." % R.signe(
                _comp(P, "Athlétisme")), "Une dalle bouge sous le pied. Avec un pied-de-biche, "
                "on peut toujours voir ce qu'il y a dessous.",
                lambda: levier(n, p, adv, st, lieu))
        if H.possede(p, "Outils de voleur") and g in ("crypte", "maison", "taverne") and \
                0.25 < tirage < 0.65:
            ajoute("serrure", "Crocheter un coffret verrouillé", "Escamotage %s" % R.signe(
                _comp(P, "Escamotage")), "Un petit coffret, une serrure, et " + (
                "vos outils de voleur qui frétillent d'impatience." if any(
                    R.nom_objet(o)[0] == "Outils de voleur" for o in p["sac"]) else
                "votre crochet de fortune, qui cassera après usage."),
                lambda: serrure(n, p, adv, st, lieu))
        comp = EXAMEN_COMP.get(g, "Investigation")
        ajoute("examiner", "Examiner les lieux", "%s %s" % (comp, R.signe(_comp(P, comp))),
               "Lire les inscriptions, comprendre ce qui s'est passé ici. Le savoir rapporte de "
               "l'expérience, et parfois bien plus.", lambda: examiner(n, p, adv, st, lieu, g,
                                                                    comp))
    if combat:
        nb = len(preparations(n, p, adv, st, sc, lieu, danger))
        if nb:
            out.append(Action("preparer", "Se préparer au combat…", "%d possibilité%s" % (
                nb, "s" if nb > 1 else ""),
                "Embuscade, points faibles, arme enflammée, courage : plus vous vous "
                "préparez, plus le combat sera court.",
                lambda: preparer(n, p, adv, st, sc, lieu, danger), unique=False))
    if p.get("espece") == "Elfe":
        ajoute("ecouter", "Tendre l'oreille", "Perception %s, av." % R.signe(_comp(P, "Perception")),
               "Vos oreilles pointues entendent ce qui échappe aux autres.",
               lambda: ecouter(n, p, adv, st, sc, danger, 1))
    else:
        ajoute("ecouter", "Tendre l'oreille", "Perception %s" % R.signe(_comp(P, "Perception")),
               "Écouter ce qui vous attend. Être prévenu, c'est frapper le premier.",
               lambda: ecouter(n, p, adv, st, sc, danger, 0))
    for a in secretes(n, p, adv, st, sc, lieu, g, danger):
        qui = p.get("espece") if a[0] in ESPECE_SECRETS or (
            a[0] == "casser" and p["classe"] not in ("Barbare", "Guerrier")) else p["classe"]
        desc = m("A") + "Secret · " + (qui or "") + "\n" + m("t") + a[3]
        ajoute(a[0], a[1], a[2], desc, a[4], secret=True,
               par_aventure=a[5] if len(a) > 5 else False)
    if not combat and genre(adv, lieu) != "taverne":
        for nom, (durable, risque, repos, bonus, desc) in CAMPS.items():
            if H.possede(p, nom) and nom not in st.get("camps", []):
                out.append(Action("camper", CAMP_LABEL[nom], "repos long" if repos == "long"
                                  else "repos", desc, lambda nom=nom: camper(n, p, adv, st, nom),
                                  unique=False))
    if H.possede(p, "Ration de voyage") and p["vie"] < p["pvmax"] and not st.get("a_mange"):
        out.append(Action("manger", "Manger un morceau", "1d4 PV",
                          "Une ration de voyage, assis sur une pierre. Ce n'est pas un festin, "
                          "mais c'est un repas. Un seul entre deux repos (pause, lit ou "
                          "campement).", lambda: manger(n, p), unique=False))
    return out


CAMP_LABEL = {"Bivouac de fortune": "Bivouaquer pour la nuit",
              "Tente de voyage": "Planter votre tente",
              "Grand campement": "Dresser le grand campement"}
REVEILS_CAMP = [
    "Au milieu de la nuit, quelque chose renifle votre visage. Vous ouvrez les yeux : un rat "
    "géant vous regarde, aussi surpris que vous. Il s'enfuit. Vous ne vous rendormez pas.",
    "Un hibou décide que votre tente est le meilleur perchoir de la région, et le fait savoir "
    "toute la nuit.",
    "Vous rêvez qu'une araignée marche sur votre bras. Vous vous réveillez : ce n'était pas "
    "un rêve. Le reste de la nuit se passe assis, les yeux grands ouverts.",
    "Un bruit de pas, tout près. Vous bondissez, l'arme à la main : c'est votre propre "
    "estomac. Mais le sommeil, lui, est parti.",
]


def apres_repos(st):
    """Après un repos (pause, lit, campement), on peut de nouveau manger une ration."""
    st["a_mange"] = False


def camper(n, p, adv, st, nom):
    """Monter le camp : un repos, plus ou moins bon (et plus ou moins tranquille) selon le
    matériel."""
    durable, risque, repos, bonus, desc = CAMPS[nom]
    if durable:
        st.setdefault("camps", []).append(nom)
    else:
        H.retirer_objet(p, nom)
    reveille = random.random() < risque
    avant = p["vie"]
    if repos == "long" and not reveille:
        H.repos_long(p)
        texte = "Tente dressée, matelas gonflé, réchaud qui ronronne et clochettes tendues " \
                "autour du camp. Vous dormez comme un roi. Enfin, comme un roi qui dort par " \
                "terre dans un donjon."
    else:
        H.repos_court(p)
        if bonus and not reveille:
            p["vie"] = min(p["pvmax"], p["vie"] + H.des(bonus) + H.niveau_de(p))
        texte = {"Bivouac de fortune": "Une couverture rêche, un feu de trois brindilles, une "
                                       "pierre en guise d'oreiller. Ce n'est pas le Refuge, "
                                       "mais vous fermez les yeux quand même.",
                 "Tente de voyage": "La toile claque doucement, le sol est presque plat. "
                                    "Vous dormez quelques heures, roulé dans votre cape."}.get(
            nom, "Vous vous reposez comme vous pouvez.")
        if reveille:
            texte += "\n\n" + random.choice(REVEILS_CAMP)
    apres_repos(st)
    SU.compter(p, "camps")
    gains = [m("v") + "+%d PV" % (p["vie"] - avant) if p["vie"] > avant else
             m("d") + "Aucun PV de plus : vous étiez en pleine forme."]
    if reveille:
        gains.append(m("r") + "Réveillé en sursaut : " + (
            "un repos court seulement." if repos == "long" else "un repos écourté."))
    elif repos == "long":
        gains.append(m("v") + "Aptitudes et sorts retrouvés.")
    gains.append(m("d") + "Vous pouvez de nouveau manger une ration.")
    _resultat("CAMPEMENT", texte, gains)


def _allumer_ici(p, st):
    texte = allumer(p, st)
    _resultat("LUMIÈRE", texte or "Vous n'avez rien pour vous éclairer.")


def levier(n, p, adv, st, lieu):
    if _jet(p, "Athlétisme", 12, 1):
        SU.compter(p, "leviers")
        _trouvaille(n, p, adv, st, "crypte", CACHETTE, "LEVIER")
    else:
        v = _blesser(p, "1d2")
        _resultat("LEVIER", "La dalle résiste. Le pied-de-biche ripe, rebondit, et retombe "
                  "pile sur votre orteil. La dalle, elle, n'a pas bougé.", [m("r") + "-%d PV" % v])


COFFRET = [(40, "or", (5, 14)), (30, "curio", ("Bague en cuivre", "Médaillon terni",
                                                "Boucle d'oreille en argent", "Pièce ancienne",
                                                "Gemme brute")),
           (15, "objet", ("Fiole d'huile", "Eau bénite")), (15, "potion", None)]


def serrure(n, p, adv, st, lieu):
    H.servir(p, "Outils de voleur")  # un crochet de fortune casse après usage
    if _jet(p, "Escamotage", 13):
        SU.compter(p, "serrures")
        _trouvaille(n, p, adv, st, genre(adv, lieu), COFFRET, "SERRURE")
    elif _de() == 1 or random.random() < 0.4:
        v = _blesser(p, "1d4")
        _resultat("SERRURE", "Clic… puis aïe : une aiguille jaillit de la serrure et vous pique "
                  "le doigt. Le coffret, lui, reste fermé, et vous avez un doigt tout bleu.",
                  [m("r") + "-%d PV (poison)" % v])
    else:
        _resultat("SERRURE", "Le crochet tourne, tourne… et casse net dans la serrure. Le "
                  "coffret garde ses secrets, et vous un bout de métal en moins.")


def menu(n, p, adv, st, sc, lieu):
    """Le menu « Explorer les lieux » ; revient à la scène quand le joueur a fini."""
    defaut = 0
    while True:
        liste = actions(n, p, adv, st, sc, lieu)
        if not liste:
            ui.annonce("EXPLORER", m("t") + "Vous avez fait le tour de cet endroit. Plus "
                       "rien ne vous échappe ici… en théorie.")
            return
        lot = a_faire_d_un_coup(n, p, adv, st, sc, lieu, liste)
        opts = []
        if len(lot) >= 2:
            opts.append(Option("» Tout faire d'un coup", "%d actions" % len(lot), apercu=(
                "TOUT D'UN COUP", m("t") + "Toutes les actions ci-dessous" + (
                    ", préparatifs au combat compris," if combat_ici(sc, st) else "") +
                " en une fois : tous les dés roulent ensemble, puis vous lisez le bilan." +
                "\n\n" + m("d") + "Ni repas ni campement : ça reste vos choix.")))
        opts += [Option(("✦ " if a.secret else "") + a.label, a.tag,
                        apercu=(a.label.upper(), m("t") + a.desc)) for a in liste]
        opts.append(Option("Revenir à la scène", apercu=("RETOUR", m("t") + "Assez traîné. "
                                                          "L'aventure attend.")))
        i = ui.choisir("EXPLORER · " + lieu.upper(), opts, defaut=min(defaut, len(opts) - 1),
                       droite="PV %d/%d" % (p["vie"], p["pvmax"]),
                       intro=m("d") + "Chaque action ne se fait qu'une fois par lieu.")
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        if len(lot) >= 2:
            if i == 0:
                tout_faire(n, p, adv, st, sc, lieu, explorer=True)
                defaut = 0
                continue
            i -= 1
        a = liste[i]
        if a.unique:
            st["explo"].append(a.cle)
        a.faire()
        H.sauver(n, p)
        SU.annoncer(p)


# ----------------------------------------------------------------------------- tout d'un coup
HORS_LOT = ("preparer", "manger", "camper")  # sous-menu à part ; repas et camp : de vrais choix


def a_faire_d_un_coup(n, p, adv, st, sc, lieu, liste=None):
    """Ce que « Tout faire d'un coup » ferait ici : actions d'exploration (et préparatifs au
    combat s'il y a un combat), sans le repas ni le campement."""
    liste = liste if liste is not None else actions(n, p, adv, st, sc, lieu)
    lot = [a.label for a in liste if a.cle.split("|")[0] not in HORS_LOT]
    if combat_ici(sc, st):
        lot += [lab for cle, lab, tag, desc, f in preparations(
            n, p, adv, st, sc, lieu, monstres_proches(adv, st, sc))]
    return lot


def tout_faire(n, p, adv, st, sc, lieu, explorer=True):
    """Toutes les actions d'un coup : chaque dé est lancé, tous roulent ensemble à l'écran,
    puis le bilan se lit d'une traite."""
    import aventures as AV
    AV.LANCERS["liste"], RESULTATS["liste"] = [], []
    try:
        if explorer:
            liste = actions(n, p, adv, st, sc, lieu)
            lumiere = next((a for a in liste if a.cle == "allumer"), None)
            if lumiere:  # d'abord la lumière : les fouilles dans le noir en profitent
                AV.LANCERS["action"] = lumiere.label
                lumiere.faire()
                liste = actions(n, p, adv, st, sc, lieu)
            for a in liste:
                if a.cle.split("|")[0] in HORS_LOT or a.cle == "allumer":
                    continue
                if a.unique:
                    st.setdefault("explo", []).append(a.cle)
                AV.LANCERS["action"] = a.label
                a.faire()
        if combat_ici(sc, st):
            danger = monstres_proches(adv, st, sc)
            for cle, lab, tag, desc, f in preparations(n, p, adv, st, sc, lieu, danger):
                st.setdefault("prep_faites", []).append(cle)
                AV.LANCERS["action"] = lab
                f()
                _stat(st, "preparations")
                SU.compter(p, "preparations")
            if len(st.get("prep_faites", [])) >= 3:
                SU.debloquer(p, "prepare")
    finally:
        lancers, bilans = AV.LANCERS["liste"], RESULTATS["liste"]
        AV.LANCERS["liste"], RESULTATS["liste"], AV.LANCERS["action"] = None, None, ""
    H.sauver(n, p)
    if lancers:
        rouler(lancers, lieu)
    if bilans:
        bilan(bilans, st)
    SU.annoncer(p)


def rouler(lancers, lieu):
    """Tous les d20 roulent ensemble, puis s'arrêtent un à un, de gauche à droite."""
    W = ui.largeur_utile()
    par_ligne = max(1, min(7, (W - 2) // 7))
    reussis = sum(1 for x in lancers if x["reussi"])

    def ecran(valeurs, arretes, flash=False):
        haut = ui.entete("LANCER GROUPÉ · %d DÉS" % len(lancers),
                         droite="%d réussi%s" % (reussis, "s" if reussis > 1 else "")
                         if arretes >= len(lancers) else lieu.upper()[:18])
        corps = [""]
        for debut in range(0, len(lancers), par_ligne):
            groupe = list(range(debut, min(len(lancers), debut + par_ligne)))
            marge = " " * max(0, (W - 7 * len(groupe)) // 2)
            lignes = [marge, marge, marge, marge]
            for k in groupe:
                x = lancers[k]
                role = "b"
                if k < arretes:
                    role = "H" if flash and x["garde"] in (1, 20) else ("v" if x["reussi"] else "r")
                lignes[0] += m("f") + "╭────╮ "
                lignes[1] += m("f") + "│" + m(role) + ("%2d" % valeurs[k]).center(4) + m("f") + "│ "
                lignes[2] += m("f") + "╰────╯ "
                lignes[3] += m("d") + ("%d" % (k + 1)).center(6) + " "
            corps += lignes + [""]
        if arretes >= len(lancers):
            place = ui.taille()[1] - len(haut) - len(corps) - 3
            large = max(8, W - 27)
            for k, x in enumerate(lancers):
                if k >= place and len(lancers) > place:
                    corps.append(m("d") + "   … le détail suit dans le bilan.")
                    break
                total = x["de"] + x["bonus"]
                verdict = ("✦ critique" if x["garde"] == 20 else "✗ fiasco" if x["garde"] == 1
                           else "✓ réussi" if x["reussi"] else "✗ raté")
                calcul = "%d%s%d=%d/%d" % (x["de"], "+" if x["bonus"] >= 0 else "-",
                                           abs(x["bonus"]), total, x["objectif"])
                nom = (x["action"] or x["titre"]) + (" (av.)" if x["avantage"] > 0 else "")
                corps.append(m("d") + "%2d " % (k + 1) + m("t") + ui.couper(nom, large).ljust(
                    large) + " " + m("d") + calcul.rjust(11) + " " +
                    m("v" if x["reussi"] else "r") + verdict)
        return ui._composer(haut, corps, ui.pied(("Entrée", "voir le bilan"))
                            if arretes >= len(lancers) else "")

    finals = [x["garde"] for x in lancers]
    if ui.OPTIONS.get("effets"):
        ui.transition(ecran([random.randint(1, 20) for x in lancers], 0))
        etapes = 8 + 2 * len(lancers)
        for i in range(etapes):
            arretes = max(0, (i - 6) // 2 + 1) if i >= 6 else 0
            valeurs = [finals[k] if k < arretes else random.randint(1, 20)
                       for k in range(len(lancers))]
            ui.peindre(ecran(valeurs, min(arretes, len(lancers) - 1)))
            ui.pause(0.03 + min(i, 10) * 0.008)
        ui._eclair(ecran(finals, len(lancers), flash=True))
        ui.peindre(ecran(finals, len(lancers)))
    else:
        ui.transition(ecran(finals, len(lancers)))
    ui.vider()
    while ui.touche() not in ui.VALIDER + ui.DROITE + ui.RETOUR + ui.GAUCHE:
        pass


def bilan(bilans, st):
    """Le bilan de toutes les actions, à lire d'une traite."""
    blocs = []
    for titre, texte, gains in bilans:
        bloc = m("A") + "✦ " + titre + "\n" + m("t") + texte
        if gains:
            bloc += "\n" + "\n".join(gains)
        blocs.append(bloc)
    prep = resume_prep(st.get("prep", {}))
    if prep:
        blocs.append(m("A") + "✦ AU PROCHAIN COMBAT\n" + m("v") + prep)
    ui.lire("BILAN · %d ACTION%s" % (len(bilans), "S" if len(bilans) > 1 else ""),
            "\n\n".join(blocs))


# ----------------------------------------------------------------------------- fouiller
FOUILLE = {
    "crypte": [(22, "or", (2, 10)), (18, "curio", ("Dent en or", "Pièce ancienne",
                                                    "Bague en cuivre", "Médaillon terni",
                                                    "Bougie noire", "Crâne de rat sculpté",
                                                    "Lettre d'amour jamais envoyée")),
               (9, "objet", ("Fiole d'huile", "Eau bénite")), (5, "potion", None),
               (14, "indice", None), (32, "rien", None)],
    "grotte": [(20, "or", (1, 8)), (16, "curio", ("Gemme brute", "Pépite d'or",
                                                   "Champignon séché étrange", "Dent en or",
                                                   "Carte au trésor douteuse",
                                                   "Livre de recettes gobelines")),
               (9, "objet", ("Fiole d'huile", "Ration de voyage", "Pierre à aiguiser")),
               (5, "potion", None), (14, "indice", None), (36, "rien", None)],
    "eau": [(18, "or", (2, 8)), (18, "curio", ("Perle irisée", "Bague en cuivre",
                                                "Boucle d'oreille en argent")),
            (6, "potion", None), (12, "indice", None), (46, "rien", None)],
    "maison": [(25, "or", (1, 6)), (18, "curio", ("Dé pipé", "Petit miroir de poche",
                                                   "Chope cabossée", "Médaillon terni",
                                                   "Lettre d'amour jamais envoyée")),
               (14, "objet", ("Ration de voyage", "Fiole d'huile", "Pierre à aiguiser")),
               (4, "potion", None), (12, "indice", None), (27, "rien", None)],
    "village": [(20, "or", (1, 4)), (10, "curio", ("Chope cabossée", "Dé pipé",
                                                    "Figurine de grenouille")),
                (12, "objet", ("Ration de voyage",)), (10, "indice", None), (48, "rien", None)],
    "taverne": [(30, "or", (1, 3)), (12, "curio", ("Dé pipé", "Chope cabossée")),
                (10, "indice", None), (48, "rien", None)],
    "exterieur": [(18, "or", (1, 5)), (12, "curio", ("Figurine de grenouille", "Pépite d'or",
                                                      "Carte au trésor douteuse")),
                  (10, "objet", ("Ration de voyage",)), (12, "indice", None),
                  (48, "rien", None)],
    "route": [(20, "or", (1, 4)), (10, "curio", ("Chope cabossée",)), (70, "rien", None)],
}
CACHETTE = [(35, "or", (6, 16)), (30, "curio", ("Gemme brute", "Médaillon terni",
                                                 "Pièce ancienne", "Perle irisée")),
            (20, "objet", ("Fiole d'huile", "Eau bénite", "Pierre à aiguiser")),
            (15, "potion", None)]


def _tirer(table, rng=random):
    total = sum(t[0] for t in table)
    x = rng.uniform(0, total)
    for poids, quoi, detail in table:
        x -= poids
        if x <= 0:
            return quoi, detail
    return table[-1][1], table[-1][2]


def _trouvaille(n, p, adv, st, g, table, titre, critique=False):
    quoi, detail = _tirer(table)
    gains = []
    cache = st.get("caches", {}).pop(st.get("lieu_courant", ""), None)
    if cache:  # ce que la Perception passive avait manqué
        _gain_objet(p, st, cache)
        _stat(st, "trouvailles")
        gains.append(m("A") + "Objet : " + cache + m("d") + " (vous aviez failli le manquer)")
    if critique and quoi in ("rien", "indice"):
        quoi, detail = _tirer(CACHETTE)
    phrases = TROUVE.get(g) or TROUVE[""]
    if quoi == "or":
        v = _gain_or(p, st, adv, *detail)
        texte = _varier(phrases).format(x="une pièce d'or, seule et fière" if v == 1
                                              else "une petite bourse de %d pièces d'or" % v)
        gains.append(m("A") + "+%d po" % v)
    elif quoi in ("curio", "objet"):
        nom = random.choice(detail)
        _gain_objet(p, st, nom)
        texte = _varier(phrases).format(x=nom[0].lower() + nom[1:])
        gains.append(m("A") + "Objet : " + nom)
        if nom in CURIOS:
            gains.append(m("d") + CURIOS[nom][1])
    elif quoi == "potion":
        _gain_objet(p, st, "Potion de soins")
        texte = _varier(phrases).format(x="une potion de soins, intacte. Un miracle "
                                              "dans un endroit pareil")
        gains.append(m("A") + "Objet : Potion de soins")
    elif quoi == "indice":
        texte = _varier(INDICES.get(g, INDICES["crypte"]))
        v = _gagner_xp(st, adv, 10)
        _stat(st, "indices")
        if JO.indice(st, texte):
            SU.compter(p, "indices")
        if v:
            gains.append(m("v") + "+%d XP (indice)" % v)
    else:
        texte = _varier(RIEN.get(g, RIEN["crypte"]))
    if quoi != "rien":
        _stat(st, "trouvailles")
        SU.compter(p, "trouvailles")
    elif cache:
        texte = "En fouillant mieux, vous tombez sur une chose que vous aviez failli manquer."
    _resultat(titre, texte, gains)


def _de():
    import aventures as AV
    return AV.DERNIER["de"]


def fouiller(n, p, adv, st, lieu, g, avantage=0, table=None, titre="FOUILLE"):
    _stat(st, "fouilles")
    SU.compter(p, "fouilles")
    dd = 11 + min(4, adv["niveau"] // 3)
    ok = _jet(p, "Investigation", dd, avantage)
    if ok and (_de() == 20 or random.random() < 0.12):
        _trouvaille(n, p, adv, st, g, table or FOUILLE.get(g, FOUILLE["crypte"]), titre,
                    critique=True)
    elif ok:
        _trouvaille(n, p, adv, st, g, table or FOUILLE.get(g, FOUILLE["crypte"]), titre)
    else:
        if _de() == 1 or random.random() < 0.2:
            v = _blesser(p, "1d4")
            _resultat(titre, _varier(FUMBLE), [m("r") + "-%d PV" % v])
        else:
            _resultat(titre, _varier(RIEN.get(g, RIEN["crypte"])))


def examiner(n, p, adv, st, lieu, g, comp):
    dd = 11 + min(4, adv["niveau"] // 3)
    if _jet(p, comp, dd):
        v = _gagner_xp(st, adv, 10)
        _stat(st, "indices")
        texte = _varier(INDICES.get(g, INDICES["crypte"]))
        if JO.indice(st, texte):
            SU.compter(p, "indices")
        _resultat("EXAMEN", texte, _xp_txt(v))
    else:
        _resultat("EXAMEN", _varier(EXAMEN_RATE))


def ecouter(n, p, adv, st, sc, danger, avantage=0, titre="À L'ÉCOUTE"):
    dd = 12 if danger else 8
    if _jet(p, "Perception", dd, avantage):
        if danger:
            t = danger[0][1]
            prep = st.setdefault("prep", {})
            prep["init"] = max(prep.get("init", 0), 4)
            v = _gagner_xp(st, adv, 5)
            table = FLAIR_DANGER if titre == "FLAIR" else ECOUTE_DANGER
            _resultat(titre, table.get(t, FLAIR_DEFAUT if titre == "FLAIR" else
                                       ECOUTE_DANGER_DEFAUT),
                      _xp_txt(v, "Prochain combat : +4 à l'initiative · "))
        elif genre(adv, st.get("lieu_courant", "")) in ("taverne", "village"):
            v = _gagner_xp(st, adv, 5)
            _resultat(titre, _varier(ECOUTE_TAVERNE), _xp_txt(v))
        else:
            _resultat(titre, _varier(ECOUTE_CALME))
    else:
        _resultat(titre, "Vous tendez l'oreille. Vous entendez… surtout votre propre "
                         "respiration, qui n'a jamais été aussi bruyante.")


def manger(n, p):
    st = p.get("aventure") or {}
    st["a_mange"] = True
    H.retirer_objet(p, "Ration de voyage")
    SU.compter(p, "repas")
    v = H.des("1d4")
    p["vie"] = min(p["pvmax"], p["vie"] + v)
    _resultat("CASSE-CROÛTE", random.choice([
        "Vous mâchez le pain dur avec détermination. Il résiste. Vous gagnez.",
        "Le fromage a un goût de cave, de vieux pied et de victoire.",
        "Vous partagez une miette avec une souris qui passait. Elle ne vous remercie pas.",
    ]), [m("v") + "+%d PV" % v])


# ----------------------------------------------------------------------------- préparation
def preparations(n, p, adv, st, sc, lieu, danger):
    P = H.fiche(p)
    prep = st.setdefault("prep", {})
    faites = st.setdefault("prep_faites", [])
    types = set(t for _, t in danger)
    out = []

    def ajoute(cle, label, tag, desc, faire):
        if cle not in faites:
            out.append((cle, label, tag, desc, faire))

    if p.get("espece") in ("Halfelin", "Gnome"):
        ajoute("embuscade", "Vous faire tout petit", "Discrétion %s, av." % R.signe(_comp(P, "Discrétion")),
               "Petite taille, grande surprise : vous attaquerez avant qu'ils ne vous voient.",
               lambda: embuscade(p, st, 1))
    else:
        ajoute("embuscade", "Tendre une embuscade", "Discrétion %s" % R.signe(
            _comp(P, "Discrétion")),
            "Réussir : les ennemis, surpris, perdent leur premier tour. Rater : ils vous "
            "repèrent, et ils sont vexés.", lambda: embuscade(p, st, 0))
    if danger:
        t = danger[0][1]
        comp = ETUDE_TYPE.get(t, "Investigation")
        ajoute("etudier", "Étudier l'ennemi", "%s %s" % (comp, R.signe(_comp(P, comp))),
               "Repérer un point faible : +2 pour toucher pendant tout le combat.",
               lambda: etudier(p, st, comp, t))
    ajoute("courage", "Prendre une grande inspiration", "sauv. SAG %s" % R.signe(
        P["bonus_sauv"]["SAG"]),
        "Rassembler votre courage : des points de vie temporaires pour le combat.",
        lambda: courage(p, st))
    if H.possede(p, "Fiole d'huile"):
        ajoute("huile", "Enflammer votre arme à l'huile", "fiole d'huile",
               "Vos trois premiers coups infligent 1d4 dégâts de feu de plus.",
               lambda: huile(p, st))
    if H.possede(p, "Eau bénite") and "mort-vivant" in types:
        ajoute("benite", "Arroser votre arme d'eau bénite", "eau bénite",
               "Votre premier coup inflige 2d6 dégâts radiants de plus.", lambda: benite(p, st))
    if H.possede(p, "Pierre à aiguiser"):
        ajoute("aiguiser", "Aiguiser votre arme", "pierre à aiguiser",
               "+1 aux dégâts de chaque coup pendant ce combat.", lambda: aiguiser(p, st))
    if p["classe"] in ("Clerc", "Paladin"):
        ajoute("benir", "Bénir vos armes", "Religion %s" % R.signe(_comp(P, "Religion")),
               "Une prière : vos trois premiers coups infligent 1d4 dégâts radiants de plus.",
               lambda: benir(p, st))
    if p["classe"] == "Barde":
        ajoute("chant", "Entonner un chant de bravoure", "Représentation %s" % R.signe(
            _comp(P, "Représentation")),
            "Le courage, ça se chante : 1d8 + niveau PV temporaires.", lambda: chant(p, st))
    if p["classe"] == "Barbare":
        ajoute("grogner", "Grogner pour vous mettre en condition", "Intimidation %s" % R.signe(
            _comp(P, "Intimidation")),
            "Un grognement venu du fond des âges : +1 pour toucher, et une certaine "
            "satisfaction.", lambda: grogner(p, st))
    if p["classe"] == "Rôdeur":
        ajoute("traque", "Observer leurs habitudes", "Survie %s" % R.signe(_comp(P, "Survie")),
               "Le pisteur connaît sa proie : +5 à l'initiative.", lambda: traque(p, st))
    return out


def preparer(n, p, adv, st, sc, lieu, danger):
    defaut = 0
    while True:
        liste = preparations(n, p, adv, st, sc, lieu, danger)
        prep = st.get("prep", {})
        deja = resume_prep(prep)
        if not liste:
            ui.annonce("PRÉPARATION", m("t") + "Vous êtes aussi prêt qu'on peut l'être.\n\n" +
                       (m("v") + deja if deja else ""))
            return
        opts = []
        if len(liste) >= 2:
            opts.append(Option("» Toutes les préparations d'un coup", "%d" % len(liste),
                               apercu=("TOUT D'UN COUP", m("t") + "Toutes les préparations ci-"
                                       "dessous en une fois : tous les dés roulent ensemble, "
                                       "puis vous lisez le bilan.")))
        opts += [Option(lab, tag, apercu=(lab.upper(), m("t") + desc))
                 for cle, lab, tag, desc, f in liste]
        opts.append(Option("C'est bon, j'y vais", apercu=("RETOUR", m("t") + "Assez de "
                                                           "préparatifs.")))
        i = ui.choisir("SE PRÉPARER", opts, defaut=min(defaut, len(opts) - 1),
                       intro=(m("v") + deja) if deja else m("d") + "Chaque préparation ne se "
                       "fait qu'une fois.")
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        if len(liste) >= 2:
            if i == 0:
                tout_faire(n, p, adv, st, sc, lieu, explorer=False)
                defaut = 0
                continue
            i -= 1
        cle, lab, tag, desc, f = liste[i]
        st.setdefault("prep_faites", []).append(cle)
        f()
        _stat(st, "preparations")
        SU.compter(p, "preparations")
        if len(st["prep_faites"]) >= 3:
            SU.debloquer(p, "prepare")
        H.sauver(n, p)
        SU.annoncer(p)


def resume_prep(prep):
    morceaux = []
    if prep.get("surprise"):
        morceaux.append("surprise")
    if prep.get("init"):
        morceaux.append("initiative +%d" % prep["init"])
    if prep.get("toucher"):
        morceaux.append("toucher +%d" % prep["toucher"])
    if prep.get("pvt"):
        morceaux.append("%d PV temporaires" % prep["pvt"])
    for de, t, nb in prep.get("frappes", []):
        morceaux.append("%d coups +%s %s" % (nb, de, t))
    if prep.get("aiguise"):
        morceaux.append("dégâts +%d" % prep["aiguise"])
    texte = ("Préparé : " + ", ".join(morceaux)) if morceaux else ""
    if prep.get("repere"):
        texte += ("\n" if texte else "") + m("r") + "Repéré : +3 à l'initiative ennemie"
    return texte


def embuscade(p, st, avantage):
    prep = st.setdefault("prep", {})
    if _jet(p, "Discrétion", 12, avantage):
        prep["surprise"] = True
        SU.compter(p, "embuscades")
        _resultat("EMBUSCADE", "Vous vous fondez dans l'ombre, immobile, respirant à peine. "
                  "Ils ne vous ont pas vu. Ils ne vous verront qu'une fois qu'il sera trop tard.",
                  [m("v") + "Les ennemis perdront leur premier tour."])
    else:
        prep["repere"] = True
        _resultat("EMBUSCADE", random.choice([
            "Vous vous cachez derrière une colonne. Votre fourreau, lui, reste bien visible. "
            "Quelqu'un, en face, ricane.",
            "Accroupi dans l'ombre, vous éternuez. Une fois. Puis trois. L'effet de surprise "
            "est à revoir.",
            "Votre cachette était parfaite, jusqu'à ce que vous marchiez sur un os qui craque "
            "comme un aveu.",
        ]), [m("r") + "Ils vous ont repéré : +3 à leur initiative."])


def etudier(p, st, comp, t):
    prep = st.setdefault("prep", {})
    if _jet(p, comp, 12):
        prep["toucher"] = prep.get("toucher", 0) + 2
        _resultat("POINT FAIBLE", FAIBLESSE.get(t, "Vous repérez une faille dans leur garde. "
                                                   "Vous la gardez précieusement en tête."),
                  [m("v") + "+2 pour toucher pendant ce combat."])
    else:
        _resultat("POINT FAIBLE", "Vous observez l'ennemi avec attention. Il vous observe en "
                  "retour. C'est gênant pour tout le monde.")


def courage(p, st):
    import aventures as AV
    prep = st.setdefault("prep", {})
    niv = H.niveau_de(p)
    if AV.faire_test(p, ("sauv", "SAG", 10)):
        v = H.des("1d6") + niv
        prep["pvt"] = max(prep.get("pvt", 0), v)
        _resultat("COURAGE", "Vous inspirez profondément. Vous avez déjà survécu à pire. "
                  "Probablement. Sûrement. Allez.", [m("v") + "+%d PV temporaires." % v])
    else:
        _resultat("COURAGE", "Vous inspirez profondément… et avalez une toile d'araignée. "
                  "Le courage attendra.")


def huile(p, st):
    H.retirer_objet(p, "Fiole d'huile")
    st.setdefault("prep", {}).setdefault("frappes", []).append(("1d4", "feu", 3))
    _resultat("ARME ENFLAMMÉE", "Vous versez l'huile sur votre arme et l'enflammez d'un coup "
              "de briquet. Ça sent le roussi et la victoire.",
              [m("v") + "3 coups : +1d4 dégâts de feu."])


def benite(p, st):
    H.retirer_objet(p, "Eau bénite")
    st.setdefault("prep", {}).setdefault("frappes", []).append(("2d6", "radiants", 1))
    _resultat("EAU BÉNITE", "L'eau grésille au contact de l'air, comme si elle savait déjà ce "
              "qui l'attend.", [m("v") + "Premier coup : +2d6 dégâts radiants."])


def aiguiser(p, st):
    outil = H.servir(p, "Pierre à aiguiser")
    st.setdefault("prep", {})["aiguise"] = 1
    gains = [m("v") + "+1 aux dégâts de chaque coup."]
    if outil == "Pierre à aiguiser friable":
        gains.append(m("d") + "La pierre friable s'effrite : elle a fait son temps.")
    _resultat("AIGUISAGE", "Schling, schling. Le bruit le plus rassurant du monde, après "
              "« le dîner est servi ».", gains)


def benir(p, st):
    if _jet(p, "Religion", 10):
        st.setdefault("prep", {}).setdefault("frappes", []).append(("1d4", "radiants", 3))
        _resultat("BÉNÉDICTION", "Une lueur dorée court le long de votre arme. Votre dieu "
                  "est avec vous, ou du moins il regarde.",
                  [m("v") + "3 coups : +1d4 dégâts radiants."])
    else:
        _resultat("BÉNÉDICTION", "Vous priez. Votre dieu est manifestement occupé ailleurs. "
                  "Laissez un message après le bip.")


def chant(p, st):
    if _jet(p, "Représentation", 11):
        v = H.des("1d8") + H.niveau_de(p)
        st.setdefault("prep", {})["pvt"] = max(st["prep"].get("pvt", 0), v)
        _resultat("CHANT DE BRAVOURE", "Vous entonnez la Ballade du Héros Qui Ne Tombe Jamais. "
                  "Vous en connaissez trois couplets, c'est suffisant.",
                  [m("v") + "+%d PV temporaires." % v])
    else:
        _resultat("CHANT DE BRAVOURE", "Votre voix déraille sur la note aiguë. Quelque part "
                  "dans le noir, un monstre se bouche les oreilles. C'est déjà ça.")


def grogner(p, st):
    if _jet(p, "Intimidation", 11):
        st.setdefault("prep", {})["toucher"] = st["prep"].get("toucher", 0) + 1
        _resultat("GROGNEMENT", "Un grognement monte de vos tripes, ancien, sauvage. Même les "
                  "rats du coin décident de déménager.", [m("v") + "+1 pour toucher."])
    else:
        _resultat("GROGNEMENT", "Vous grognez. Ça ressemble surtout à un estomac qui a faim. "
                  "C'est peut-être le cas.")


def traque(p, st):
    if _jet(p, "Survie", 11):
        prep = st.setdefault("prep", {})
        prep["init"] = max(prep.get("init", 0), 5)
        _resultat("TRAQUE", "Vous lisez leurs traces comme un livre : par où ils passent, où "
                  "ils regardent, où ils ne regardent pas.", [m("v") + "+5 à l'initiative."])
    else:
        _resultat("TRAQUE", "Les traces partent dans tous les sens. Soit ils sont nombreux, "
                  "soit ils sont ivres.")


# ----------------------------------------------------------------------------- secrets
ESPECE_SECRETS = ("pierre", "bricoler", "flairer", "flamme", "recoins")

def secretes(n, p, adv, st, sc, lieu, g, danger):
    """Actions réservées à certaines classes ou espèces : (cle, label, tag, desc, faire)."""
    P = H.fiche(p)
    cl, esp = p["classe"], p.get("espece")
    out = []
    combat = combat_ici(sc, st)
    if not combat and cl == "Roublard":
        out.append(("cachettes", "Cachettes de roublard", "Investigation %s, av." % R.signe(
            _comp(P, "Investigation")),
                    "Les gens cachent toujours leurs trésors aux mêmes endroits. Vous le "
                    "savez : vous les y cherchiez déjà enfant.",
                    lambda: fouiller(n, p, adv, st, lieu, g, 1, CACHETTE, "CACHETTE")))
    if cl in ("Rôdeur", "Druide"):
        out.append(("traces", "Lire les traces", "Survie %s" % R.signe(
            _comp(P, "Survie")), "Le sol raconte qui est passé ici, et quand.",
            lambda: traces(p, adv, st, danger)))
    if cl in ("Clerc", "Paladin"):
        out.append(("mal", "Sentir le mal", "Religion %s" % R.signe(
            _comp(P, "Religion")), "Votre foi frissonne en présence des morts qui marchent et "
            "des créatures des enfers.", lambda: sentir_mal(p, st, danger)))
    if cl in ("Magicien", "Ensorceleur", "Occultiste") and not combat:
        out.append(("magie", "Détecter la magie", "Arcanes %s" % R.signe(
            _comp(P, "Arcanes")), "Un murmure, un geste : la magie résiduelle se met à luire.",
            lambda: detecter_magie(p, adv, st)))
    if cl == "Barde" and not combat:
        out.append(("chanson", "Pousser la chansonnette", "Représentation %s" %
                    R.signe(_comp(P, "Représentation")),
                    "L'écho d'une belle voix révèle parfois des cavités cachées. Et parfois, "
                    "il réveille des choses.", lambda: chansonnette(p, adv, st)))
    if (cl in ("Barbare", "Guerrier") or esp in ("Goliath", "Orc")) and not combat and \
            g in ("crypte", "grotte", "maison"):
        out.append(("casser", "Tout défoncer", "Athlétisme %s" % R.signe(_comp(P, "Athlétisme")),
                    "Ce mur sonne creux. Ce coffre est fermé. Vous avez des muscles. Le reste "
                    "n'est qu'un détail.", lambda: defoncer(p, adv, st)))
    if cl == "Moine":
        out.append(("mediter", "Méditer", "Intuition %s" % R.signe(_comp(P, "Intuition")),
                    "Le souffle, l'esprit, le corps : quelques minutes pour se réparer. Une fois "
                    "par aventure.", lambda: mediter(p, st), True))
    if esp == "Nain" and g in ("crypte", "grotte") and not combat:
        out.append(("pierre", "Ausculter la pierre", "Histoire %s, av." % R.signe(_comp(P, "Histoire")),
                    "Pour un nain, la pierre parle. Elle dit souvent où sont les trésors.",
                    lambda: ausculter(p, adv, st)))
    if esp == "Gnome" and not combat:
        out.append(("bricoler", "Bricoler un outil", "Investigation %s" %
                    R.signe(_comp(P, "Investigation")),
                    "Un bout de ficelle, deux clous, un caillou : il y a là de quoi faire un "
                    "objet utile.", lambda: bricoler(p, st)))
    if esp == "Drakéide":
        out.append(("flairer", "Flairer l'air", "Survie %s" % R.signe(
            _comp(P, "Survie")), "Votre sang de dragon sent les autres créatures à distance.",
            lambda: ecouter(n, p, adv, st, sc, danger, 0, "FLAIR")))
    if esp == "Tieffelin" and not combat:
        out.append(("flamme", "Flamme infernale",
                    "Investigation %s, av." % R.signe(_comp(P, "Investigation")), "Une petite flamme au bout du doigt, et les "
                    "recoins sombres n'ont plus de secrets.",
                    lambda: fouiller(n, p, adv, st, lieu, g, 1, titre="À LA FLAMME")))
    if esp == "Halfelin" and not combat and g in ("maison", "village", "taverne", "crypte"):
        out.append(("recoins", "Fouiller les recoins", "Escamotage %s" % R.signe(
            _comp(P, "Escamotage")), "Les grands cherchent en haut. Vous cherchez en dessous.",
            lambda: recoins(p, adv, st)))
    return out


def traces(p, adv, st, danger):
    if _jet(p, "Survie", 11):
        v = _gagner_xp(st, adv, 5)
        if danger:
            prep = st.setdefault("prep", {})
            prep["init"] = max(prep.get("init", 0), 4)
            nom = danger[0][0]
            _resultat("TRACES", "Les traces ne mentent pas : %s, et pas loin. Vous savez par où "
                      "il arrivera." % nom.lower(),
                      _xp_txt(v, "Prochain combat : +4 à l'initiative · "))
        else:
            _resultat("TRACES", random.choice([
                "Des traces de… pantoufles ? Quelqu'un se promène ici en pantoufles. Vous "
                "décidez de ne pas creuser la question.",
                "Un renard, trois rats et un gobelin qui boitait de la jambe gauche. Rien qui "
                "vous attende, rien qui vous inquiète.",
            ]), _xp_txt(v))
    else:
        _resultat("TRACES", "Les traces se mélangent. Vous suivez avec conviction une piste "
                  "qui s'avère être la vôtre.")


def sentir_mal(p, st, danger):
    morts = [nom for nom, t in danger if t in ("mort-vivant", "fiélon")]
    if _jet(p, "Religion", 11):
        if morts:
            st.setdefault("prep", {}).setdefault("frappes", []).append(("1d6", "radiants", 2))
            _resultat("SENS DU MAL", "Un froid vous traverse : %s rôde tout près. Votre foi "
                      "brûle plus fort, prête à frapper." % morts[0].lower(),
                      [m("v") + "2 coups : +1d6 dégâts radiants."])
        else:
            _resultat("SENS DU MAL", "Rien de maléfique alentour. Juste une odeur de moisi, "
                      "qui est un péché, mais un petit.")
    else:
        _resultat("SENS DU MAL", "Vous fermez les yeux et cherchez la présence du mal. Vous "
                  "trouvez surtout une crampe au mollet.")


def detecter_magie(p, adv, st):
    if _jet(p, "Arcanes", 12):
        if random.random() < 0.45:
            nom = random.choice(["Pierre d'éclat", "Potion de soins", "Pierre d'éclat"])
            _gain_objet(p, st, nom)
            _stat(st, "trouvailles")
            _resultat("MAGIE", "Une lueur bleutée pulse sous la poussière : %s, imprégnée "
                      "d'une magie ancienne." % nom.lower(), [m("A") + "Objet : " + nom])
        else:
            v = _gagner_xp(st, adv, 10)
            _resultat("MAGIE", random.choice([
                "Des traces de magie partout : quelqu'un a lancé ici un sort de nettoyage. "
                "Raté, visiblement.",
                "Une aura de nécromancie flotte, faible et vieille. Les morts d'ici ont déjà "
                "été dérangés, et ils n'ont pas aimé.",
            ]), _xp_txt(v))
    else:
        _resultat("MAGIE", "Vous détectez de la magie. Celle de vos propres bottes, que vous "
                  "aviez oubliée. Passionnant.")


def chansonnette(p, adv, st):
    if _jet(p, "Représentation", 11):
        v = _gain_or(p, st, adv, 3, 10)
        _stat(st, "trouvailles")
        _resultat("CHANSONNETTE", "Votre voix monte, claire, et l'écho répond d'un endroit "
                  "inattendu : une niche creuse derrière le mur. Dedans, une bourse oubliée.",
                  [m("A") + "+%d po" % v])
    else:
        _resultat("CHANSONNETTE", "Vous chantez. L'écho vous renvoie la fausse note, deux "
                  "fois, pour être sûr que vous l'ayez bien entendue.")


def defoncer(p, adv, st):
    if _jet(p, "Athlétisme", 13):
        _trouvaille(None, p, adv, st, "crypte", CACHETTE, "TOUT DÉFONCER")
    else:
        v = _blesser(p, "1d4")
        _resultat("TOUT DÉFONCER", "Vous frappez le mur de toutes vos forces. Le mur est plein. "
                  "Votre épaule, elle, ne l'est plus tout à fait.", [m("r") + "-%d PV" % v])


def mediter(p, st):
    if _jet(p, "Intuition", 10):
        v = H.des("1d6") + H.niveau_de(p)
        p["vie"] = min(p["pvmax"], p["vie"] + v)
        _resultat("MÉDITATION", "Vous vous asseyez, fermez les yeux, et le monde se tait. "
                  "Quand vous les rouvrez, la douleur est partie.", [m("v") + "+%d PV" % v])
    else:
        _resultat("MÉDITATION", "Vous essayez de faire le vide. Une goutte vous tombe sur le "
                  "nez toutes les trois secondes. Le vide refuse de se faire.")


def ausculter(p, adv, st):
    if _jet(p, "Histoire", 11, 1):
        nom = random.choice(["Pépite d'or", "Gemme brute", "Pièce ancienne"])
        _gain_objet(p, st, nom)
        _stat(st, "trouvailles")
        _resultat("LA PIERRE PARLE", "Vous tapotez la paroi. Ici, le son change : une pierre "
                  "rapportée, un creux derrière. Votre barbe frémit de plaisir.",
                  [m("A") + "Objet : " + nom])
    else:
        _resultat("LA PIERRE PARLE", "Vous collez l'oreille contre la pierre. Elle dit qu'elle "
                  "est une pierre. Vous le saviez.")


def bricoler(p, st):
    if _jet(p, "Investigation", 11):
        nom = random.choice(["Fiole d'huile", "Pierre à aiguiser"])
        _gain_objet(p, st, nom)
        _resultat("BRICOLAGE", "Avec trois bouts de ferraille et beaucoup d'optimisme, vous "
                  "fabriquez quelque chose. Contre toute attente, ça marche.",
                  [m("A") + "Objet : " + nom])
    else:
        _resultat("BRICOLAGE", "Votre invention fait « pfuit », puis « clong », puis plus "
                  "rien. Une œuvre d'art, à sa manière.")


def recoins(p, adv, st):
    if _jet(p, "Escamotage", 11):
        nom = random.choice(["Dé pipé", "Boucle d'oreille en argent", "Bague en cuivre",
                             "Pièce ancienne"])
        _gain_objet(p, st, nom)
        _stat(st, "trouvailles")
        _resultat("RECOINS", "Sous le meuble, derrière la plinthe, au fond de la fissure : "
                  "là où personne ne regarde jamais.", [m("A") + "Objet : " + nom])
    else:
        _resultat("RECOINS", "Vous rampez sous un meuble et restez coincé. Vous en ressortez "
                  "avec un mouton de poussière plus gros que votre tête.")


# ----------------------------------------------------------------------------- d'un coup d'œil
OU = ["sous une pierre descellée", "dans une fissure du mur", "entre deux os",
      "derrière une toile d'araignée", "au fond d'une flaque", "sous des feuilles mortes",
      "dans une niche à moitié éboulée"]


def coup_d_oeil(n, p, adv, st, lieu):
    """Trouvaille remarquée sans chercher, si la Perception passive suffit.
    Renvoie (ligne de texte, nom de l'objet) ou (None, None)."""
    vus = st.setdefault("passifs", [])
    if lieu in vus:
        return st.get("visible", {}).get(lieu, (None, None))
    vus.append(lieu)
    rng = _hasard(adv["id"], lieu, st.get("debut", ""))
    if rng.random() > 0.32:
        return None, None
    g = genre(adv, lieu)
    quoi, detail = _tirer([t for t in FOUILLE.get(g, FOUILLE["crypte"])
                           if t[1] in ("curio", "objet")] or CACHETTE, rng)
    nom = rng.choice(detail)
    dd = 10 + rng.randint(0, 5)
    P = H.fiche(p)
    passif = 10 + _comp(P, "Perception")
    if st.get("lumiere") == "lanterne" and g in SOMBRES:
        passif += 2  # la lanterne à capote éclaire loin
    if passif >= dd:
        SU.compter(p, "passives")
        ligne = (m("A") + "✦ Perception passive (%d) : " % passif + m("t") +
                 "votre œil accroche quelque chose %s : %s." % (rng.choice(OU), nom.lower()))
        st.setdefault("visible", {})[lieu] = (ligne, nom)
        return ligne, nom
    st.setdefault("caches", {})[lieu] = nom  # une fouille réussie le trouvera
    return None, None


def ramasser(n, p, st, lieu, nom):
    _gain_objet(p, st, nom)
    _stat(st, "trouvailles")
    st.setdefault("visible", {}).pop(lieu, None)
    st.setdefault("ramasses", []).append(lieu)
    desc = CURIOS.get(nom, (0, H.DESCRIPTIONS.get(nom, "")))[1]
    _resultat("TROUVAILLE", "Vous ramassez %s. Personne ne l'avait remarqué avant vous." %
              nom.lower(), [m("A") + "Objet : " + nom] + ([m("d") + desc] if desc else []))


# ----------------------------------------------------------------------------- imprévus
# (scène d'entrée dans aventures/_evenements.txt, genres de lieux ou "*", poids, niveau mini)
TABLE = [
    ("ev_rat", ("crypte", "grotte", "maison", "eau"), 3, 1),
    ("ev_crane", ("crypte",), 3, 1),
    ("ev_coffre", ("crypte", "grotte", "maison"), 2, 1),
    ("ev_fontaine", ("crypte", "grotte", "eau"), 2, 1),
    ("ev_coince", ("crypte", "grotte"), 2, 1),
    ("ev_champignon", ("grotte", "eau"), 3, 1),
    ("ev_porte", ("crypte", "maison"), 2, 1),
    ("ev_ronfleur", ("crypte", "grotte", "maison"), 2, 1),
    ("ev_statue", ("crypte",), 2, 1),
    ("ev_piece", "*", 2, 1),
    ("ev_chauves", ("grotte",), 2, 1),
    ("ev_colporteur", ("grotte", "route", "village", "exterieur"), 2, 1),
    ("ev_brigands", ("route", "exterieur"), 3, 1),
    ("ev_barde", ("route", "village", "taverne", "exterieur"), 2, 1),
    ("ev_mendiant", ("route", "village", "exterieur"), 2, 1),
    ("ev_chat", ("village", "maison", "crypte", "exterieur", "route"), 2, 1),
]


TITRES = {"ev_rat": "un rat voleur", "ev_crane": "un crâne bavard", "ev_coffre": "un coffre "
          "louche", "ev_fontaine": "une fontaine bleutée", "ev_coince": "Gontran le Magnifique",
          "ev_champignon": "un champignon insistant", "ev_porte": "une porte qui parle",
          "ev_ronfleur": "un garde qui ronfle", "ev_statue": "une statue qui bouge",
          "ev_piece": "une pièce d'or appâtante", "ev_chauves": "une nuée de chauves-souris",
          "ev_colporteur": "Grizzle le colporteur", "ev_brigands": "deux brigands maladroits",
          "ev_barde": "un barde en quête de héros", "ev_mendiant": "un mendiant étrange",
          "ev_chat": "un chat noir"}


def evenements():
    if "adv" not in _EVS:
        import aventures as AV
        _EVS["adv"] = AV.lire_aventure(os.path.join(AV.DOSSIER, "_evenements.txt"))
    return _EVS["adv"]


_EVS = {}


def tirer_evenement(p, st, g):
    vus = p.get("evts_vus", {})
    deja = st.get("evts", [])
    niv = H.niveau_de(p)
    cands = [(ident, poids / (1.0 + vus.get(ident, 0))) for ident, genres, poids, mini in TABLE
             if ident not in deja and niv >= mini and (genres == "*" or g in genres)]
    if not cands:
        return None
    x = random.uniform(0, sum(w for _, w in cands))
    for ident, w in cands:
        x -= w
        if x <= 0:
            return ident
    return cands[-1][0]


def peut_etre(n, p, adv, st, sc, lieu, image, chance=0.16):
    """En changeant de lieu, un imprévu survient parfois (3 au plus par aventure)."""
    if combat_ici(sc, st) or any(c == "fin" for c, v in sc["effets"]):
        return None
    if len(st.get("evts", [])) >= 3:
        return None
    st["calme"] = st.get("calme", 0) + 1
    if st["calme"] < 2 or random.random() > chance:
        return None
    st["calme"] = 0
    return evenement(n, p, adv, st, lieu, image)


def evenement(n, p, adv, st, lieu, image, ident=None):
    """Joue un imprévu ; renvoie None (rien), 'ok' ou 'defaite'."""
    import aventures as AV
    import combat as CB
    try:
        evs = evenements()
    except Exception:
        return None
    if ident is None:
        ident = tirer_evenement(p, st, genre(adv, lieu))
    if not ident or ident not in evs["scenes"]:
        return None
    st.setdefault("evts", []).append(ident)
    vus = p.setdefault("evts_vus", {})
    vus[ident] = vus.get(ident, 0) + 1
    JO.noter(st, "imprevu", "Imprévu : " + TITRES.get(ident, "une rencontre"))
    SU.compter(p, "imprevus")
    perso = dict(adv.get("monstres", {}))
    perso.update(evs["monstres"])
    cur, premier = ident, True
    for _ in range(40):
        if cur == "retour" or cur not in evs["scenes"]:
            return "ok"
        sc = evs["scenes"][cur]
        saut = next((v[1] for c, v in sc["effets"] if c == "si" and
                     AV.condition(p, st, v[0])), None)
        if saut and saut != cur:
            cur = saut
            continue
        extra = AV.appliquer(n, p, evs, st, sc)
        H.sauver(n, p)
        texte = sc["texte"]
        if premier:
            texte = m("A") + "✦ IMPRÉVU" + "\n\n" + m("t") + texte
            premier = False
        if extra:
            texte += "\n\n" + "\n".join(extra)
        if p["vie"] <= 0:
            return "defaite"
        ici = sc["lieu"] or lieu
        combat = next((v for c, v in sc["effets"] if c == "combat"), None)
        options, suites = [], []
        if combat:
            noms = ", ".join("%s%s" % (nom, " ×%d" % nb if nb > 1 else "")
                             for nom, nb in combat["liste"])
            options.append(("Combattre !", ui.couper(noms, 24)))
            suites.append(("combat", combat))
        for c in sc["choix"]:
            if AV.condition(p, st, c["cond"]):
                options.append((c["texte"], AV.bonus_test(p, c["test"]) if c["test"] else ""))
                suites.append(("choix", c))
        if not options:
            options.append(("Continuer", ""))
            suites.append(("fin", None))
        i = AV.scene_choisir(n, p, ici, texte, options, 0, image)
        quoi, val = suites[i]
        SU.annoncer(p)
        if quoi == "fin":
            return "ok"
        if quoi == "combat":
            prep = st.pop("prep", None)
            st.pop("prep_faites", None)
            issue = CB.combattre(n, p, val["liste"], ici, bool(val["fuite"]), perso, vue=image,
                                 prep=prep)
            H.sauver(n, p)
            if issue == "victoire":
                AV.victoire(p, st, val["liste"])
                cur = val["victoire"]
            elif issue == "fuite":
                cur = val["fuite"] or "retour"
            else:
                return "defaite"
            continue
        if val["test"]:
            H.sauver(n, p)
            cur = val["cibles"][0] if AV.faire_test(p, val["test"]) else val["cibles"][1]
        else:
            cur = val["cibles"][0]
    return "ok"


# ----------------------------------------------------------------------------- bilan
def bonus_curiosite(st, adv):
    """Prendre son temps paie : 5 XP (au niveau 1) par action d'exploration de cette
    tentative, jusqu'au quart de l'expérience de l'aventure (toutes tentatives comprises)."""
    nouvelles = len(st.get("explo", [])) - st.get("explo_depart", 0)
    reste = adv.get("xp", 150) // 4 - st.get("curiosite", 0)
    return max(0, min(reste, _xp(adv, 5) * max(0, nouvelles)))


def carnet(st):
    s = st.get("stats", {})
    morceaux = []
    for cle, un, plusieurs in (("fouilles", "fouille", "fouilles"),
                               ("trouvailles", "trouvaille", "trouvailles"),
                               ("indices", "indice", "indices"),
                               ("preparations", "préparatif", "préparatifs")):
        if s.get(cle):
            morceaux.append("%d %s" % (s[cle], un if s[cle] == 1 else plusieurs))
    if st.get("evts"):
        k = len(st["evts"])
        morceaux.append("%d imprévu%s" % (k, "s" if k > 1 else ""))
    return ("Carnet : " + ", ".join(morceaux)) if morceaux else ""
