# -*- coding: utf-8 -*-
"""Le Refuge : la taverne au pied de la Tour de Cendre, où le héros vit entre deux aventures.

On s'y réveille le matin, on lit le tableau des contrats, Ysolde explique les contrats et paie
les primes, Brunehilde sert à boire et tient l'échoppe, Pépin joue aux dés. En sortant, on part
en mission (avec un contrat) ou en balade aux alentours (sans contrat). Le soir, on rentre, on
touche sa prime, et on monte dormir.
"""
import random

import aventures as AV
import carte
import contrats as CT
import heros as H
import journal as JO
import progression as PG
import succes as SU
import taverne as TV
import ui
import vue as VU
from ui import m

# ----------------------------------------------------------------------------- textes
MATIN = [
    "Le matin entre par les fenêtres du Refuge. Brunehilde essuie les chopes de la veille avec "
    "un torchon d'une propreté discutable. Durgar dort dans sa soupe : on la lui change tous "
    "les matins.",
    "La salle sent le pain chaud et la bière d'hier. Deux marchands se disputent le dernier "
    "œuf. Le chat noir de Brunehilde dort sur le tableau des contrats, en plein sur les "
    "affiches les plus payées.",
    "Le Refuge s'éveille lentement. Mâchefer balaie les débris d'une bagarre dont personne ne "
    "se souvient. Près de la cheminée, Ysolde boit déjà sa tisane, l'œil de verre tourné vers "
    "le tableau.",
    "Un rayon de soleil traverse la salle et tombe pile sur le tableau des contrats, comme si "
    "les dieux voulaient vous dire quelque chose. Ou alors c'est juste le soleil.",
]
SOIR = [
    "La salle commune est pleine. Les chopes tintent, le feu crépite, Pépin bat les cartes en "
    "souriant à tout le monde. Ysolde, au coin du feu, regarde la Tour par la fenêtre.",
    "C'est l'heure où le Refuge chante faux. Un barde massacre une ballade, Durgar ronfle en "
    "rythme, et Brunehilde menace la salle entière avec sa louche, par principe.",
    "Le soir est tombé sur le Refuge. Dehors, la lueur rouge brille au sommet de la Tour. "
    "Dedans, on boit pour ne pas trop y penser.",
    "La salle est bondée : aventuriers balafrés, marchands fatigués, un mage qui essaie de "
    "rallumer sa pipe avec un sort et qui a déjà brûlé deux sourcils. Les siens.",
]
REVEILS = [
    "Un coq chante. Le Refuge n'a pas de coq. Vous décidez de ne pas chercher à comprendre.",
    "Vous vous réveillez avec la marque de l'oreiller sur la joue et une idée très claire : "
    "aujourd'hui, vous allez devenir une légende. Ou au moins prendre un bon petit déjeuner.",
    "Le chat noir de Brunehilde dort sur votre poitrine. Il vous regarde ouvrir les yeux, "
    "bâille, et se rendort. C'est son lit, maintenant.",
    "Quelqu'un ronfle dans la chambre d'à côté, avec la régularité d'un tambour de guerre. "
    "Le sommeil, lui, est parti pour de bon.",
    "Par la fenêtre, la Tour de Cendre se découpe dans l'aube. Elle n'a pas bougé. Vous "
    "vérifiez quand même.",
    "Vous avez rêvé d'un dragon qui vous demandait votre chemin. Vous ne lui avez pas répondu. "
    "C'était sans doute la bonne décision.",
]
FENETRE = [
    "La Tour de Cendre se dresse dans le ciel, noire et friable comme du charbon. Tout en haut, "
    "la lueur rouge clignote. Une fois. Deux fois. Vous refermez le volet.",
    "En bas, dans la cour, Mâchefer apprend à un jeune aventurier à tenir son épée par le bon "
    "bout. La leçon dure depuis une heure.",
    "Un corbeau se pose sur le rebord, vous fixe, et repart vers la Tour. Vous avez la très "
    "nette impression qu'on vous a compté.",
    "Au loin, la forêt, la rivière, la vieille chapelle sur sa butte. Tout un monde à "
    "explorer, et pas un seul panneau « attention, piège ».",
]
MACHEFER = [
    "« Fais attention à toi. Et si tu meurs, meurs loin : je viens de laver le perron. »",
    "« La dernière qui est partie avec ce regard-là est revenue avec un dragon. Enfin, avec "
    "une écaille. Enfin, avec une histoire. »",
    "« Rentre avant la nuit. Si tu es en retard, je ne t'ouvre pas. Bon, si. Mais je râle. »",
    "« Bonne chasse. Et rapporte de quoi payer ta note, Brunehilde commence à la compter à "
    "voix haute. »",
]
BIERES = [
    "Brunehilde fait glisser une chope sur le comptoir. Elle s'arrête pile devant vous, sans "
    "renverser une goutte. « Quarante ans de métier. »",
    "La bière du Refuge a un goût de miel, de noisette et de « ne demande pas ». Elle est "
    "excellente.",
    "Vous trinquez avec un inconnu, qui vous raconte sa vie pendant une heure. À la fin, vous "
    "savez tout de sa belle-mère. Absolument tout.",
    "Le chat noir boit dans votre chope pendant que vous tournez la tête. Brunehilde fait "
    "semblant de ne rien voir. Le chat aussi.",
]
ANECDOTES = [
    "« La première fois que je suis entrée dans un donjon, j'ai ouvert le premier coffre que "
    "j'ai vu. Il m'a mordue. Depuis, je frappe avant d'ouvrir. Les coffres, et les gens. »",
    "« Mon œil ? Un sorcier me l'a pris, il y a quarante ans. Je suis allée le rechercher. Il "
    "était dans un bocal, sur son étagère. J'ai pris un œil de verre à la place, je trouvais "
    "qu'il m'allait mieux. »",
    "« J'ai connu un nain qui voulait gravir la Tour à mains nues. Il est arrivé au troisième "
    "étage. Enfin, une partie de lui. »",
    "« Un jour, un dragon m'a proposé une énigme. J'ai répondu “un caillou”. C'était la "
    "bonne réponse. Je ne sais toujours pas quelle était la question. »",
    "« On m'appelait Ysolde-qui-revient. Pas parce que j'étais douée : parce que je rentrais "
    "toujours chercher ce que j'avais oublié. Le trésor, en général. »",
    "« Mâchefer est arrivé ici à quinze ans, avec une hache plus grande que lui. Il voulait "
    "être aventurier. Brunehilde lui a donné un balai. Il ne l'a jamais lâché. »",
    "« Les pièges, c'est comme les gens : les plus dangereux sont ceux qui ont l'air de "
    "rien. »",
    "« Le contrat le plus étrange que j'aie pris ? Retrouver la culotte d'un roi. Elle était "
    "dans un donjon, gardée par un ogre. Ne me demande pas comment elle était arrivée là. »",
]


# ----------------------------------------------------------------------------- état
def etat(p):
    """Le temps qui passe au Refuge : le jour, et le moment (matin ou soir)."""
    r = p.setdefault("refuge", {})
    r.setdefault("jour", 1)
    r.setdefault("moment", "matin")
    return r


def le_soir(p):
    return etat(p)["moment"] == "soir"


def image(lieu):
    return VU.decor("_prologue", lieu)


def scene(n, p, lieu, texte, options, defaut=0, taper=True):
    """Un lieu du Refuge : image, texte et choix (options : [(label, tag)])."""
    return AV.scene_choisir(n, p, lieu, texte, options, defaut, image(lieu), contexte="refuge",
                            carte=False, taper=taper)


def parler(n, p, lieu, paragraphes, options, defaut=0):
    """Un long discours, découpé en pages qui tiennent à l'écran (« Écouter la suite… ») ;
    la dernière page porte les vrais choix. Renvoie l'index du choix."""
    W = ui.largeur_utile()
    place = ui.taille()[1] - 7  # bandeau, barre, ligne du héros, vide ; pied ; marge

    def hauteur(paras, nb):
        return len(ui.envelopper(m("t") + "\n\n".join(paras), W)) + 1 + nb

    pages, cur = [], []
    for k, para in enumerate(paragraphes):
        dernier = k == len(paragraphes) - 1
        if cur and hauteur(cur + [para], len(options) if dernier else 1) > place:
            pages.append(cur)
            cur = []
        cur.append(para)
    pages.append(cur)
    for k, page in enumerate(pages):
        texte = "\n\n".join(page)
        if k < len(pages) - 1:
            scene(n, p, lieu, texte + "\n\n" + m("d") + "(%d / %d)" % (k + 1, len(pages)),
                  [("Écouter la suite…", "")], taper=k == 0)
        else:
            return scene(n, p, lieu, texte, options, defaut, taper=len(pages) == 1)


def contrat_en_cours(p):
    c = p.get("contrat")
    if c and AV.par_id(c.get("id")):
        return c
    p["contrat"] = None
    return None


def peut_progresser(p):
    return H.moderne(p) and PG.niveau_pour(p.get("xp", 0)) > H.niveau_de(p)


# ----------------------------------------------------------------------------- boucle
def hub(n, p, histoire_test=None):
    """La vie au Refuge ; renvoie quand le joueur revient au menu principal."""
    if not H.moderne(p):  # les héros des toutes premières versions gardent l'ancienne carte
        return carte.hub(n, p, histoire_test)
    while True:
        if p.get("aventure"):  # en mission ou en balade : on n'est pas à la taverne
            adv = AV.par_id(p["aventure"]["id"])
            if adv is None:
                p["aventure"] = None
            elif AV.jouer(n, p, adv) == "menu":
                return
            continue
        if not p.get("prologue") and not p.get("faites") and AV.prologue():
            p["aventure"] = AV.nouvel_etat(AV.prologue())  # un héros tout neuf arrive
            H.sauver(n, p)
            continue
        if p.get("retour"):
            retour(n, p)
        etat(p)
        SU.annoncer(p)
        H.sauver(n, p)
        suite = salle(n, p, histoire_test)
        if suite == "menu":
            return
        if isinstance(suite, tuple):  # un autre héros prend le contrat
            n, p = suite


# ----------------------------------------------------------------------------- retours
def retour(n, p):
    """Le héros rentre : la nuit tombe, Ysolde paie la prime (ou console)."""
    rt = p.pop("retour")
    r = etat(p)
    if rt.get("id") == "_prologue":
        r["jour"], r["moment"] = 1, "matin"
        reveil(n, p, "Votre premier matin au Refuge. " + random.choice(REVEILS))
        return
    if rt.get("ko"):
        r["jour"] += 1
        r["moment"] = "matin"
        intro = ("Vous vous réveillez dans votre chambre, sous une montagne de bandages. Sur la "
                 "table de nuit : un bol de soupe et un mot de Brunehilde. « Tu me dois trois "
                 "bandages et une fierté. »")
    else:
        r["moment"] = "soir"
        intro = ("Vous rentrez au Refuge à la nuit tombée. Mâchefer vous ouvre la porte, vous "
                 "renifle, et vous laisse entrer quand même.")
    if rt.get("id") == "_alentours":
        if not rt.get("ko"):
            scene(n, p, "Porte du Refuge", intro + "\n\n" + random.choice(BALADES_RETOUR),
                  [("Entrer dans la salle commune", "")])
        else:
            reveil(n, p, intro)
        return
    c = contrat_en_cours(p)
    adv = AV.par_id(rt.get("id"))
    if not adv:
        return
    if c and c["id"] == adv["id"]:
        ct = CT.contrat(adv)
        if rt.get("issue") == "victoire":
            p["contrat"] = None
            prime = c.get("prime", 0)
            p["po"] = p.get("po", 0) + prime
            SU.compter(p, "contrats")
            texte = intro + "\n\n" + "Ysolde vous fait signe depuis le coin du feu.\n\n" + \
                ct["merci"]
            if prime:
                texte += "\n\n" + m("A") + "Prime du contrat : +%d pièces d'or." % prime
            else:
                texte += "\n\n" + m("d") + "Contrat déjà rempli une fois : pas de prime, mais " \
                                           "toute sa considération."
        else:
            texte = intro + "\n\n" + "Ysolde vous attend au coin du feu. Elle vous regarde " \
                "des pieds à la tête, compte vos membres, et hoche la tête.\n\n" + ct["echec"] \
                + "\n\n" + m("d") + "Le contrat reste à votre nom : vous pourrez retenter " \
                                    "votre chance."
        parler(n, p, "Coin de la cheminée", texte.split("\n\n"),
               [("Retourner dans la salle", "")])
        return
    if rt.get("ko"):
        reveil(n, p, intro)
    else:
        scene(n, p, "Porte du Refuge", intro, [("Entrer dans la salle commune", "")])


BALADES_RETOUR = [
    "« Alors, cette balade ? » demande Mâchefer. Vous lui racontez. Il hoche la tête comme "
    "s'il avait déjà tout vu. Il a sans doute déjà tout vu.",
    "« Tu sens la forêt », constate Mâchefer. « Et un peu le loup. Va te laver avant que "
    "Brunehilde te sente aussi. »",
    "« Ah, te voilà. J'allais envoyer quelqu'un te chercher. » Il ment : il n'allait envoyer "
    "personne. Mais c'est gentil de le dire.",
]


def reveil(n, p, texte):
    scene(n, p, "Chambre du Refuge", texte + "\n\n" + m("d") + "Jour %d au Refuge." % etat(
        p)["jour"], [("Descendre dans la salle commune", "")])


# ----------------------------------------------------------------------------- la salle
def texte_salle(p):
    r = etat(p)
    hasard = random.Random("%s-%d-%s" % (p.get("nom"), r["jour"], r["moment"]))
    lignes = [hasard.choice(SOIR if le_soir(p) else MATIN)]
    c = contrat_en_cours(p)
    if c:
        adv = AV.par_id(c["id"])
        lignes.append(m("a") + "Votre contrat : " + m("t") + adv["titre"] + m("d") + (
            " · demain matin" if le_soir(p) else " · sortez du Refuge pour partir"))
    elif not le_soir(p):
        lignes.append(m("d") + "Aucun contrat en poche : le tableau en est couvert.")
    if peut_progresser(p):
        lignes.append(m("A") + "✦ Vous avez assez d'expérience pour progresser : une nuit "
                               "de sommeil fera l'affaire.")
    if p["vie"] < p["pvmax"]:
        lignes.append(m("d") + "Vos blessures vous lancent : %s vous remettra sur pied." % (
            "une nuit de sommeil" if le_soir(p) else "une sieste dans votre chambre"))
    return "\n\n".join(lignes[:1]) + ("\n\n" + "\n".join(lignes[1:]) if lignes[1:] else "")


def salle(n, p, histoire_test):
    defaut, premier = 0, True
    while True:
        soir = le_soir(p)
        c = contrat_en_cours(p)
        options = [
            ("Lire le tableau des contrats", "affiches", "tableau"),
            ("Voir Ysolde, au coin du feu", "contrats, primes", "ysolde"),
            ("S'accouder au comptoir", "Brunehilde, échoppe", "comptoir"),
            ("Rejoindre la table de Pépin", "dés", "pepin"),
            ("Monter dans votre chambre", "dormir" if soir else (
                "sieste" if peut_progresser(p) or p["vie"] < p["pvmax"] else "souvenirs"),
             "chambre"),
            ("Sortir du Refuge", "nuit noire" if soir else (
                "partir en mission" if c else "balade"), "porte"),
            ("Menu principal (partie sauvée)", "", "menu"),
        ]
        if defaut == 0 and (peut_progresser(p) or p["vie"] < p["pvmax"]):
            defaut = 4  # la chambre d'abord : on y dort, on y progresse
        i = scene(n, p, "Salle commune", texte_salle(p), [(l, t) for l, t, a in options],
                  defaut, taper=premier)
        premier = False
        defaut = i
        quoi = options[i][2]
        if quoi == "menu":
            H.sauver(n, p)
            return "menu"
        if quoi == "tableau":
            suite = tableau(n, p)
        elif quoi == "ysolde":
            suite = ysolde(n, p)
        elif quoi == "comptoir":
            suite = comptoir(n, p)
        elif quoi == "pepin":
            suite = pepin(n, p)
        elif quoi == "chambre":
            suite = chambre(n, p, histoire_test)
        else:
            suite = porte(n, p)
        H.sauver(n, p)
        SU.annoncer(p)
        if suite == "partir":
            return "partir"
        if isinstance(suite, tuple):
            return suite
        if suite == "reveil":
            premier, defaut = True, 0


# ----------------------------------------------------------------------------- le tableau
def rangs_tableau(p, sauvees):
    """Les affiches du tableau, par niveau : [(rang, aventure ou None)]."""
    rangs, advs = [], []
    maxi = carte.niveau_max(sauvees)
    niv = H.niveau_de(p)
    c = contrat_en_cours(p)
    prevues = AV.a_venir()
    jouables = AV.catalogue()
    for nv in sorted(set([a["niveau"] for a in jouables] + [x[0] for x in prevues])):
        rangs.append(dict(genre="section", label="NIVEAU %d" % nv))
        advs.append(None)
        for adv in [a for a in jouables if a["niveau"] == nv]:
            ct = CT.contrat(adv)
            fait = p.get("faites", {}).get(adv["id"], {}).get("fois")
            monde = p.get("mondes", {}).get(adv["id"])
            if c and c["id"] == adv["id"]:
                marque, tag = ("▶", "A"), "votre contrat"
            elif niv < nv and maxi < nv:
                marque, tag = ("✕", "x"), "niv %d requis" % nv
            elif niv < nv:
                marque, tag = ("○", "x"), "autre héros"
            elif fait:
                marque, tag = ("✓", "v"), "rempli"
            elif monde:
                marque, tag = ("◐", "a"), "commencé · %d po" % ct["prime"]
            else:
                marque, tag = ("○", "a"), "%d po" % ct["prime"]
            lignes = [m("t") + ct["affiche"],
                      m("d") + "Commanditaire : " + m("t") + ct["commanditaire"],
                      m("d") + "Prime : " + m("A") + ("%d po" % ct["prime"] if not fait
                                                      else "déjà touchée") +
                      m("d") + " · niveau %d · %d XP" % (nv, adv["xp"])]
            if niv < nv:
                lignes.append(m("r") + "Il faut être de niveau %d." % nv)
            if monde and not fait:
                morceaux, attendent = AV.resume_monde(adv, monde)
                if attendent:
                    morceaux.append("%d ennemi%s en vie" % (attendent, "s" if attendent > 1
                                                            else ""))
                if morceaux:
                    lignes.append(m("a") + "Commencé : " + ", ".join(morceaux) + ".")
            rangs.append(dict(genre="item", label=adv["titre"], tag=tag, marque=marque,
                              inactif=niv < nv and maxi < nv,
                              apercu=(adv["titre"].upper(), "\n".join(lignes))))
            advs.append(adv)
        for nv2, titre, auteur, licence, resume in prevues:
            if nv2 == nv:
                rangs.append(dict(genre="item", label=titre, tag="à venir", marque=("…", "f"),
                                  inactif=True, refus="Cette affiche est trop haut pour être "
                                                      "lue : il faudrait un tabouret. "
                                                      "(Aventure en cours d'adaptation.)",
                                  apercu=(titre.upper(), m("d") + "Une affiche punaisée tout "
                                          "en haut du tableau, à moitié illisible.\n\n" +
                                          m("t") + resume)))
                advs.append(None)
    return rangs, advs


def tableau(n, p):
    sauvees = H.parties()
    sauvees[n] = p
    defaut = None
    while True:
        rangs, advs = rangs_tableau(p, sauvees)
        if defaut is None:
            c = contrat_en_cours(p)
            defaut = next((i for i, a in enumerate(advs) if a and c and a["id"] == c["id"]),
                          None)
            if defaut is None:
                defaut = next((i for i, a in enumerate(advs) if a and H.niveau_de(p) >= a[
                    "niveau"] and not p.get("faites", {}).get(a["id"], {}).get("fois")),
                    next(i for i, a in enumerate(advs) if a))
        haut = [m("d") + "Choisissez une affiche : Ysolde vous l'expliquera.", ""]
        i = carte.liste("TABLEAU DES CONTRATS", ui.couper(H.titre_heros(p), 30), haut, rangs,
                        defaut, n, p)
        if i is None:
            return None
        if isinstance(i, tuple):
            defaut = i[1]
            continue
        defaut = i
        suite = briefing(n, p, advs[i], sauvees)
        if suite:
            return suite


# ----------------------------------------------------------------------------- Ysolde
def briefing(n, p, adv, sauvees):
    """Ysolde explique le contrat : le problème, l'histoire, le commanditaire, la paie."""
    ct = CT.contrat(adv)
    c = contrat_en_cours(p)
    prime = CT.prime(adv, p)
    paras = ["Vous décrochez l'affiche et l'apportez à Ysolde, au coin du feu."] + \
        list(ct["briefing"])
    if not prime:
        paras.append(CT.DEJA)
    elif p.get("mondes", {}).get(adv["id"]):
        paras.append(CT.REPRISE)
    texte = m("d") + "Commanditaire : " + m("t") + ct["commanditaire"] + "\n" + \
        m("d") + "Prime : " + (m("A") + "%d po" % prime if prime else m("t") + "aucune") + \
        m("d") + " · niveau %d · %d XP" % (adv["niveau"], adv["xp"])
    options = []
    if H.niveau_de(p) >= adv["niveau"]:
        deja = c and c["id"] == adv["id"]
        if not deja:
            options.append(("Accepter le contrat", "%d po" % prime if prime else "", "accepter"))
        if not le_soir(p):
            options.append(("Accepter et partir sur-le-champ" if not deja else
                            "Partir sur-le-champ", "en route", "partir"))
        else:
            texte += "\n" + m("d") + "Il fait nuit : vous partirez demain matin."
    else:
        autres = [(k, q) for k, q in carte.qui_peut(sauvees, adv["niveau"]) if k != n]
        texte += "\n\n" + m("r") + "« Pas pour toi, pas encore. Ce contrat demande le niveau " \
                                   "%d. »" % adv["niveau"]
        for k, q in autres[:3]:
            options.append(("Le confier à %s" % q["nom"], "%s niv %d" % (
                q["classe"], H.niveau_de(q)), ("confier", k)))
    options.append(("Reposer l'affiche", "", "non"))
    i = parler(n, p, "Coin de la cheminée", paras + [texte], [(l, t) for l, t, a in options])
    quoi = options[i][2]
    if quoi == "non":
        return None
    if isinstance(quoi, tuple):
        return confier(n, p, adv, quoi[1], sauvees)
    if c and c["id"] != adv["id"]:
        ancien = AV.par_id(c["id"])
        ui.annonce("CONTRAT", m("t") + "Vous rendez l'affiche « %s » à Ysolde. Elle la "
                   "repunaise au tableau sans un mot. Son œil de verre, lui, en dit long." %
                   (ancien["titre"] if ancien else "?"))
    accepter(p, adv, prime)
    if quoi == "partir":
        return partir(n, p, adv)
    ui.annonce("CONTRAT ACCEPTÉ", m("t") + "Ysolde range l'affiche dans sa poche et tapote "
               "le banc. « Prends le temps de te préparer. Quand tu voudras partir, sors du "
               "Refuge : la route commence à la porte. »" + "\n\n" + m("A") + adv["titre"] +
               m("d") + " · prime %d po" % prime)
    return None


def accepter(p, adv, prime):
    p["contrat"] = {"id": adv["id"], "prime": prime, "jour": etat(p)["jour"]}
    JO.pnj(p, "Ysolde", "Vieille elfe à l'œil de verre. Tient le tableau des contrats et paie "
                        "les primes.")


def confier(n, p, adv, k, sauvees):
    q = sauvees.get(k)
    if not q:
        return None
    H.completer(q)
    if q.get("aventure"):
        ui.annonce("CONTRAT", m("t") + "%s est déjà en route pour une autre aventure : qu'il "
                   "la termine d'abord." % q["nom"])
        return None
    if le_soir(q):
        etat(q)["moment"] = "matin"  # il descend de sa chambre, frais et dispos
    accepter(q, adv, CT.prime(adv, q))
    H.sauver(n, p)
    partir(k, q, adv)
    return (k, q)


def partir(n, p, adv):
    """On sort du Refuge pour un contrat : la route, puis l'aventure."""
    p["aventure"] = AV.nouvel_etat(adv, p)  # le monde se souvient du héros
    etat(p)["moment"] = "soir"  # on rentrera le soir (ou bien plus tard)
    H.sauver(n, p)
    TV.depart(n, p, adv)
    return "partir"


def ysolde(n, p):
    defaut = 0
    while True:
        c = contrat_en_cours(p)
        adv = AV.par_id(c["id"]) if c else None
        texte = "Ysolde est assise au coin du feu, une tisane fumante entre les mains. Son œil " \
                "de verre vous suit pendant que l'autre regarde les flammes."
        if adv:
            texte += "\n\n" + m("a") + "Votre contrat : " + m("t") + adv["titre"] + m("d") + \
                " · prime %d po" % c.get("prime", 0)
        options = []
        if adv:
            options.append(("Parler de votre contrat", "", "rappel"))
            options.append(("Rendre le contrat", "", "rendre"))
        else:
            options.append(("Choisir un contrat au tableau", "", "tableau"))
        options += [("Lui demander un conseil", "", "conseil"),
                    ("Écouter une de ses histoires", "", "histoire"),
                    ("Retourner dans la salle", "", "salle")]
        i = scene(n, p, "Coin de la cheminée", texte, [(l, t) for l, t, a in options],
                  min(defaut, len(options) - 1), taper=False)
        defaut = i
        quoi = options[i][2]
        if quoi == "salle":
            return None
        if quoi == "tableau":
            return tableau(n, p)
        if quoi == "rappel":
            ui.lire(adv["titre"].upper(), m("t") + "\n\n".join(CT.contrat(adv)["briefing"]))
        elif quoi == "rendre":
            p["contrat"] = None
            ui.annonce("CONTRAT RENDU", m("t") + "Ysolde reprend l'affiche et la repunaise au "
                       "tableau. « Pas de honte. Les héros morts, eux, ne rendent jamais "
                       "leurs affiches. »")
        elif quoi == "conseil":
            ui.annonce("YSOLDE", m("t") + conseil(p))
        else:
            k = p.get("anecdote", 0)
            p["anecdote"] = k + 1
            ui.annonce("YSOLDE", m("t") + ANECDOTES[k % len(ANECDOTES)])


def conseil(p):
    c = contrat_en_cours(p)
    if peut_progresser(p):
        return "« Tu as appris des choses, ça se voit. Va dormir : c'est la nuit qu'on " \
               "devient meilleur. Enfin, pour les héros. Les voleurs, c'est l'inverse. »"
    if p["vie"] < p["pvmax"]:
        return "« Tu saignes sur mon banc. Monte te coucher, et ne pars pas en morceaux : " \
               "les donjons n'aiment pas les restes. »"
    if not any(H.soin_objet(o) for o in p.get("sac", [])):
        return "« Pas une seule potion dans ton sac ? Brunehilde en vend au comptoir. Une " \
               "potion, c'est une vie de rechange. »"
    if c:
        return "« Fouille, écoute, prépare-toi avant de te battre. Et lis ce qu'on te dit "\
               "dans les tavernes : une rumeur à une pièce peut te sauver la peau. »"
    if p.get("po", 0) < 5:
        return "« Les poches vides ? Va faire un tour aux alentours. Les gens du coin ont "\
               "toujours un petit travail à donner, et les fossés sont pleins de surprises. »"
    return "« Prends un contrat à ta mesure. Les héros qui visent trop haut finissent sur le "\
           "tableau, eux aussi : sur l'affiche « disparus ». »"


# ----------------------------------------------------------------------------- comptoir
def comptoir(n, p):
    defaut = 0
    while True:
        rumeurs = [a for a in AV.catalogue() if a["niveau"] <= H.niveau_de(p) and
                   not p.get("faites", {}).get(a["id"], {}).get("fois") and
                   a["id"] not in p.get("rumeurs", [])]
        texte = "Brunehilde trône derrière son comptoir, sa louche Marguerite à portée de " \
                "main. Sur une étagère, entre deux jambons, l'échoppe du Refuge : potions, " \
                "armes, armures, matériel. Le chat noir dort sur la caisse."
        options = [("Faire des affaires (échoppe)", "%d po" % p.get("po", 0), "echoppe"),
                   ("Payer une tournée pour les rumeurs", "1 po" if rumeurs else "rien de neuf",
                    "rumeur"),
                   ("Bavarder avec Brunehilde", "gratuit", "bavarder"),
                   ("Commander une bière", "offerte", "biere"),
                   ("Retourner dans la salle", "", "salle")]
        i = scene(n, p, "Comptoir", texte, [(l, t) for l, t, a in options], defaut,
                  taper=False)
        defaut = i
        quoi = options[i][2]
        if quoi == "salle":
            return None
        if quoi == "echoppe":
            carte.echoppe(n, p)
        elif quoi == "rumeur":
            if not rumeurs:
                ui.annonce("RUMEURS", m("t") + "Vous offrez votre oreille, mais personne n'a "
                           "rien de neuf à raconter. Durgar marmonne quelque chose sur sa "
                           "soupe. Ce n'est pas une rumeur, c'est une plainte.")
            elif p.get("po", 0) < 1:
                ui.annonce("RUMEURS", m("r") + "Pas une pièce pour la tournée. Les langues "
                           "restent sèches, et la vôtre aussi.")
            else:
                TV.rumeur(n, p, rumeurs)
        elif quoi == "bavarder":
            TV.bavarder(n, p)
        else:
            ui.annonce("UNE BIÈRE", m("t") + random.choice(BIERES) + "\n\n" + m("d") +
                       "La maison offre la première chope de la journée.")
        H.sauver(n, p)
        SU.annoncer(p)


def pepin(n, p):
    defaut = 0
    while True:
        texte = "Pépin Bourrache bat les cartes avec des doigts beaucoup trop agiles pour un " \
                "« très mauvais joueur ». Devant lui, un marchand vient de perdre sa chemise. " \
                "Littéralement : il la retire."
        options = [("Jouer aux dés avec Pépin", "mise 1 à 10 po", "des"),
                   ("Regarder une partie", "", "regarder"),
                   ("Retourner dans la salle", "", "salle")]
        i = scene(n, p, "Table de jeu", texte, [(l, t) for l, t, a in options], defaut,
                  taper=False)
        defaut = i
        quoi = options[i][2]
        if quoi == "salle":
            return None
        if quoi == "des":
            if p.get("po", 0) < 1:
                ui.annonce("PÉPIN", m("t") + "« Pas d'or, pas de partie, l'ami. Reviens quand "
                           "tes poches feront du bruit. »")
            else:
                TV.des_pepin(n, p)
        else:
            ui.annonce("PÉPIN", m("t") + random.choice([
                "Pépin perd trois parties d'affilée, l'air désolé, puis gagne la quatrième "
                "avec une mise dix fois plus grosse. Le marchand ne comprend pas ce qui lui "
                "arrive. Vous, si.",
                "Vous regardez attentivement ses mains. Elles ne trichent pas. C'est son pied, "
                "sous la table, qui change les dés.",
                "Un nain accuse Pépin de tricher. Pépin éclate en sanglots. Le nain s'excuse, "
                "lui paie une bière, et perd encore deux parties."]))
        H.sauver(n, p)
        SU.annoncer(p)


# ----------------------------------------------------------------------------- chambre
def chambre(n, p, histoire_test):
    import montee
    defaut = 0
    while True:
        soir = le_soir(p)
        texte = ("Votre chambre sous les toits : un lit qui grince, une chandelle, un coffre "
                 "pour vos souvenirs. Par la fenêtre, la lueur rouge brille au sommet de la "
                 "Tour." if soir else
                 "Votre chambre sous les toits, baignée de soleil. Le lit grince rien qu'à le "
                 "regarder. Le coffre à souvenirs attend vos prochains trophées.")
        options = []
        if soir:
            options.append(("Dormir jusqu'au matin", "niveau %d !" % (H.niveau_de(p) + 1)
                            if peut_progresser(p) else "repos", "dormir"))
        elif peut_progresser(p) or p["vie"] < p["pvmax"]:
            options.append(("Faire une sieste", "niveau %d !" % (H.niveau_de(p) + 1)
                            if peut_progresser(p) else "repos", "sieste"))
        options += [("Regarder la Tour par la fenêtre", "", "fenetre"),
                    ("Ouvrir votre coffre à souvenirs", "succès, titres", "succes"),
                    ("Relire votre journal", "j", "journal")]
        if histoire_test:
            options.append(("Feuilleter le vieux livre de contes", "histoire test", "test"))
        options.append(("Redescendre dans la salle", "", "salle"))
        i = scene(n, p, "Chambre du Refuge", texte, [(l, t) for l, t, a in options], defaut,
                  taper=False)
        defaut = i
        quoi = options[i][2]
        if quoi == "salle":
            return None
        if quoi == "dormir":
            dormir(n, p, montee)
            return "reveil"
        if quoi == "sieste":
            dormir(n, p, montee, sieste=True)
            return "reveil"
        if quoi == "fenetre":
            ui.annonce("PAR LA FENÊTRE", m("t") + random.choice(FENETRE))
        elif quoi == "succes":
            SU.ecran(n, p)
        elif quoi == "journal":
            JO.ouvrir(n, p)
        elif quoi == "test":
            histoire_test(n, p)
        H.sauver(n, p)


def dormir(n, p, montee, sieste=False):
    """Une nuit de sommeil : on guérit, on progresse, et c'est le matin (une sieste fait
    progresser aussi, mais le matin reste le matin)."""
    r = etat(p)
    if peut_progresser(p):
        ui.annonce("LA NUIT", m("t") + "Vous rêvez de vos combats, de vos erreurs, de ce coffre "
                   "et de ses dents. Dans le rêve, vous faites mieux. Au réveil, quelque "
                   "chose a changé en vous.")
        while peut_progresser(p):
            avant = H.niveau_de(p)
            montee.monter(n, p)
            if H.niveau_de(p) == avant:
                break
    H.repos_long(p)
    if sieste:
        H.sauver(n, p)
        reveil(n, p, "Vous vous réveillez de votre sieste, la tête pleine d'idées neuves. Dehors, "
                     "la matinée n'est pas finie.")
        return
    r["jour"] += 1
    r["moment"] = "matin"
    H.sauver(n, p)
    reveil(n, p, random.choice(REVEILS))


# ----------------------------------------------------------------------------- la porte
def porte(n, p):
    c = contrat_en_cours(p)
    adv = AV.par_id(c["id"]) if c else None
    if le_soir(p):
        texte = "Mâchefer est adossé à la porte, les bras croisés. « On ne sort pas la nuit. " \
                "La Tour n'aime pas les promeneurs, et moi non plus. Va dormir : tu partiras " \
                "demain matin. »"
        i = scene(n, p, "Porte du Refuge", texte, [("Monter vous coucher", "dormir"),
                                                   ("Retourner dans la salle", "")])
        if i == 0:
            import montee
            dormir(n, p, montee)
            return "reveil"
        return None
    if adv:
        texte = "Mâchefer vous ouvre la porte. Dehors, la route attend, et au bout : %s.\n\n" \
                "%s" % (adv["titre"], random.choice(MACHEFER))
        options = [("Partir en mission", "contrat", "mission"),
                   ("Flâner d'abord aux alentours", "mode libre", "balade"),
                   ("Retourner dans la salle", "", "salle")]
    else:
        texte = "Mâchefer vous ouvre la porte. « Pas de contrat ? Alors va te dégourdir les " \
                "jambes. Il y a de quoi faire, autour : la forêt, la rivière, la vieille " \
                "chapelle, la ferme des Merle… Rentre avant la nuit. »"
        options = [("Partir flâner aux alentours", "mode libre", "balade"),
                   ("Prendre d'abord un contrat", "tableau", "tableau"),
                   ("Retourner dans la salle", "", "salle")]
    i = scene(n, p, "Porte du Refuge", texte, [(l, t) for l, t, a in options])
    quoi = options[i][2]
    if quoi == "salle":
        return None
    if quoi == "tableau":
        return tableau(n, p)
    if quoi == "mission":
        if H.niveau_de(p) < adv["niveau"]:
            ui.annonce("CONTRAT", m("r") + "Ce contrat demande le niveau %d." % adv["niveau"])
            return None
        return partir(n, p, adv)
    zone = AV.alentours()
    if not zone:
        ui.annonce("ALENTOURS", m("r") + "Les alentours sont introuvables (fichier manquant).")
        return None
    p["aventure"] = AV.nouvel_etat(zone)
    etat(p)["moment"] = "soir"
    H.sauver(n, p)
    return "partir"
