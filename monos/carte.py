"""Carte des aventures : choix de l'aventure, verrous par niveau, choix du héros."""
import copy

import aventures as AV
import equipement as EQ
import exploration as EX
import heros as H
import regles as R
import journal as JO
import progression as PG
import succes as SU
import taverne as TV
import ui
from ui import Option, m

TAG_LARGEUR = 12


def niveau_max(sauvees):
    return max([H.niveau_de(p) for p in sauvees.values() if p and H.moderne(p)] or [0])


def qui_peut(sauvees, niveau):
    """Héros modernes assez forts pour une aventure : [(n, p)]."""
    return [(k, p) for k, p in sorted(sauvees.items())
            if p and H.moderne(p) and H.niveau_de(p) >= niveau]


def apercu_aventure(adv, p, sauvees):
    me = adv["meta"]
    lignes = [m("d") + "%s · %s" % (me.get("auteur", "?"), me.get("licence", "?"))]
    if me.get("original"):
        lignes.append(m("d") + "Titre original : " + me["original"])
    statut = []
    rec = p.get("faites", {}).get(adv["id"])
    if rec and rec.get("fois"):
        statut.append("terminée %d fois" % rec["fois"])
    lignes.append(m("a") + "Niveau %d · %d XP" % (adv["niveau"], adv["xp"]) + (
        m("v") + " · " + ", ".join(statut) if statut else ""))
    if H.niveau_de(p) < adv["niveau"]:
        autres = qui_peut(sauvees, adv["niveau"])
        if autres:
            lignes.append(m("A") + "Jouable avec " + ", ".join(
                "%s (niv %d)" % (q["nom"], H.niveau_de(q)) for _, q in autres))
        else:
            lignes.append(m("r") + "Verrouillée : un de vos héros doit atteindre le niveau %d."
                          % adv["niveau"])
    lignes += ["", m("t") + me.get("resume", "")]
    return (adv["titre"].upper(), "\n".join(lignes))


def ecran(titre, droite, haut_extra, rangs, pos, debut, message, flash=False):
    W = ui.largeur_utile()
    cols, rows = ui.taille()
    haut = [ui.bandeau(titre, droite)] + haut_extra
    item = rangs[pos]
    besoin = 0
    if item.get("apercu"):
        besoin = min(9, len(ui.envelopper(item["apercu"][1], W - 4)))
    dispo = rows - len(haut) - 1
    hb = besoin + 2 if besoin and dispo - (besoin + 3) >= 6 else 0
    hl = min(len(rangs), dispo - (hb + 1 if hb else 0))
    d = ui._debut(len(rangs), hl, pos, debut)
    barres = ui._barre_defilement(len(rangs), hl, d)
    corps = []
    for i in range(d, d + hl):
        r = rangs[i]
        if r["genre"] == "section":
            t = " " + r["label"] + " "
            corps.append(m("f") + "──" + m("a") + t + m("f") + "─" * max(0, W - 4 - ui.largeur(
                t)) + " " + barres[i - d])
        else:
            corps.append(ui._rangee(r["label"], r.get("tag", ""), i == pos, flash,
                                    r.get("inactif"), marque=r.get("marque"), fin=barres[i - d]))
    if hb:
        corps += [""] + ui.boite(item["apercu"][0], item["apercu"][1], hb)
    aide = message or ui.pied(("↑↓", "parcourir"), ("→", "choisir"), ("i", "sac"))
    return ui._composer(haut, corps, aide), d


def liste(titre, droite, haut_extra, rangs, defaut, n, p):
    """Renvoie l'index choisi, ou None (retour)."""
    choix = [i for i, r in enumerate(rangs) if r["genre"] != "section"]
    pos = defaut if defaut in choix else choix[0]
    debut, premier, message = 0, True, None
    while True:
        lignes, debut = ecran(titre, droite, haut_extra, rangs, pos, debut, message)
        if premier:
            ui.transition(lignes)
            premier = False
        else:
            ui.peindre(lignes)
        message = None
        k = ui.touche()
        if k in ui.HAUT or k in ui.BAS:
            sens = -1 if k in ui.HAUT else 1
            j = choix.index(pos)
            pos = choix[(j + sens) % len(choix)]
        elif k in ("i", "I"):
            H.inventaire(n, p, contexte="refuge")
            return ("rafraichir", pos)  # or, PV et rangs ont pu changer
        elif k in ("j", "J"):
            JO.ouvrir(n, p)
            premier = True
        elif k in ui.VALIDER or k in ui.DROITE:
            r = rangs[pos]
            if r.get("refus"):
                message = m("r") + r["refus"]
                continue
            ui._eclair(ecran(titre, droite, haut_extra, rangs, pos, debut, None, True)[0])
            return pos
        elif k in ui.GAUCHE or k in ui.RETOUR:
            return None


def construire(n, p, sauvees, histoire_test):
    rangs, actions = [], []
    maxi = niveau_max(sauvees)
    niv = H.niveau_de(p)
    if p.get("aventure"):
        adv = AV.par_id(p["aventure"]["id"])
        if adv:
            rangs.append(dict(genre="item", label="Reprendre : " + adv["titre"],
                              tag="en cours", marque=("▶", "A"),
                              apercu=("REPRENDRE", m("t") + "Vous en étiez à : " + m("b") + (
                                  adv["scenes"].get(p["aventure"]["scene"], {}).get("lieu")
                                  or adv["lieu"]) + "\n\n" + m("d") + "Finissez ou abandonnez "
                                  "cette aventure avant d'en commencer une autre.")))
            actions.append(("reprendre", adv))
            rangs.append(dict(genre="item", label="Abandonner l'aventure en cours", tag="",
                              marque=("✕", "r"), apercu=("ABANDONNER", m(
                                  "t") + "Vous rentrez au refuge. L'expérience déjà gagnée "
                                         "dans l'aventure est conservée.")))
            actions.append(("abandonner", adv))
        else:
            p["aventure"] = None
    if H.moderne(p) and PG.niveau_pour(p.get("xp", 0)) > niv:
        rangs.append(dict(genre="item", label="Monter au niveau %d !" % (niv + 1), tag="",
                          marque=("✦", "A"), apercu=("MONTÉE DE NIVEAU", m(
                              "t") + "Votre expérience vous permet de progresser.")))
        actions.append(("monter", None))
    en_cours = bool(p.get("aventure"))
    prevues = AV.a_venir()
    jouables = AV.catalogue()
    niveaux = sorted(set([a["niveau"] for a in jouables] + [x[0] for x in prevues]))
    for nv in niveaux:
        rangs.append(dict(genre="section", label="NIVEAU %d" % nv))
        actions.append(None)
        for adv in [a for a in jouables if a["niveau"] == nv]:
            fait = p.get("faites", {}).get(adv["id"], {}).get("fois")
            debloque = maxi >= nv
            if not H.moderne(p):
                marque, tag, refus = ("·", "x"), "", "Ce héros vient d'une ancienne " \
                                                    "version : il ne joue que l'histoire test."
            elif not debloque:
                marque, tag, refus = ("✕", "x"), "niv %d requis" % nv, \
                    "Verrouillée : atteignez le niveau %d avec un de vos héros." % nv
            elif en_cours:
                marque, tag, refus = ("✓", "v") if fait else ("○", "a"), "%d XP" % adv["xp"], \
                    "Terminez ou abandonnez d'abord l'aventure en cours."
            else:
                marque = ("✓", "v") if fait else ("○", "a")
                tag, refus = "%d XP" % adv["xp"], None
                if niv < nv:
                    tag = "autre héros"
            rangs.append(dict(genre="item", label=adv["titre"], tag=tag, marque=marque,
                              inactif=not debloque, refus=refus,
                              apercu=apercu_aventure(adv, p, sauvees)))
            actions.append(("jouer", adv))
        for nv2, titre, auteur, licence, resume in prevues:
            if nv2 != nv:
                continue
            rangs.append(dict(genre="item", label=titre, tag="à venir", marque=("…", "f"),
                              inactif=True, refus="Cette aventure est en cours d'adaptation.",
                              apercu=(titre.upper(), m("d") + "%s · %s" % (auteur, licence)
                                      + "\n" + m("a") + "Niveau %d · en cours d'adaptation"
                                      % nv2 + "\n\n" + m("t") + resume)))
            actions.append(None)
    rangs.append(dict(genre="section", label="REFUGE"))
    actions.append(None)
    if H.moderne(p) and not p.get("prologue") and not en_cours and AV.prologue():
        rangs.append(dict(genre="item", label="Votre arrivée au Refuge", tag="prologue",
                          marque=("✦", "A"), apercu=("PROLOGUE", m(
                              "t") + "Pourquoi votre héros est venu jusqu'à la Tour de Cendre, "
                                     "et comment il a trouvé sa place au Refuge. Une soirée "
                                     "pleine de rencontres, de choix et d'expérience.")))
        actions.append(("prologue", None))
    rangs.append(dict(genre="item", label="Taverne du Refuge", tag="rumeurs, dés",
                      marque=("▸", "a"), apercu=("TAVERNE", m(
                          "t") + "Rumeurs qui préparent vos prochaines aventures, bavardages "
                                 "avec Brunehilde et parties de dés avec Pépin.")))
    actions.append(("taverne", None))
    rangs.append(dict(genre="item", label="Échoppe du refuge", tag="%d po" % p.get("po", 0),
                      marque=("▸", "a"), apercu=("ÉCHOPPE", m("t") + "Potions, armes et "
                                                 "armures contre votre or ; rachat de vos "
                                                 "trésors d'aventure.")))
    actions.append(("echoppe", None))
    rangs.append(dict(genre="item", label="Fiche et sac", tag="i", marque=("▸", "a"),
                      apercu=("FICHE ET SAC", m("t") + "Votre équipement et votre fiche "
                                                       "complète.")))
    actions.append(("sac", None))
    rangs.append(dict(genre="item", label="Journal", tag="j", marque=("▸", "a"),
                      apercu=("JOURNAL", m("t") + "Personnages croisés, chronique de vos "
                                                  "aventures et carnet de route.")))
    actions.append(("journal", None))
    nb = len(p.get("succes", {}))
    rangs.append(dict(genre="item", label="Succès et titres", tag="%d / %d" % (
        nb, len(SU.SUCCES)), marque=("▸", "a"), apercu=("SUCCÈS ET TITRES", m(
            "t") + "Vos exploits, petits et grands. Certains donnent un titre, que vous "
                   "pouvez porter sur votre fiche et sur la carte.")))
    actions.append(("succes", None))
    if histoire_test:
        rangs.append(dict(genre="item", label="Histoire test", tag="", marque=("▸", "a"),
                          apercu=("HISTOIRE TEST", m("t") + "La petite histoire d'essai du "
                                                            "début, inchangée.")))
        actions.append(("test", None))
    rangs.append(dict(genre="item", label="Menu principal", tag="", marque=("◂", "a"),
                      apercu=("MENU PRINCIPAL", m("t") + "Votre héros est sauvegardé.")))
    actions.append(("menu", None))
    return rangs, actions


MARCHANDISES = [("Potion de soins", 50), ("Potion de soins supérieurs", 150),
                ("Potion de soins majeurs", 450), ("Potion de soins suprêmes", 1350)]
PRIX_ARMES = {"Bâton de combat": 1, "Dague": 2, "Gourdin": 1, "Hachette": 5, "Javeline": 1,
              "Lance": 1, "Marteau léger": 2, "Masse d'armes": 5, "Massue": 1, "Serpe": 1,
              "Arbalète légère": 25, "Arc court": 25, "Fronde": 1, "Cimeterre": 25,
              "Coutille": 20, "Épée à deux mains": 50, "Épée courte": 10, "Épée longue": 15,
              "Fléau d'armes": 10, "Hache à deux mains": 30, "Hache d'armes": 10,
              "Hallebarde": 20, "Maillet d'armes": 10, "Marteau de guerre": 15,
              "Morgenstern": 15, "Pic de guerre": 5, "Pique": 5, "Rapière": 25, "Trident": 5,
              "Arbalète lourde": 50, "Arc long": 50}
PRIX_ARMURES = {"Armure de cuir": 10, "Armure de cuir clouté": 45, "Chemise de mailles": 50,
                "Cotte de mailles": 75, "Bouclier": 10}
# Un outil durable coûte plus cher que sa version à usage unique.
MATERIEL = [("Ration de voyage", 1), ("Torche", 1), ("Lampe", 8), ("Lanterne", 12),
            ("Pierre à aiguiser friable", 1), ("Pierre à aiguiser", 10), ("Bandages", 2),
            ("Trousse de soins", 15), ("Crochet de fortune", 3), ("Outils de voleur", 25),
            ("Fiole d'huile", 1), ("Eau bénite", 25), ("Corde", 2), ("Pied-de-biche", 3)]
CAMPEMENT = [("Bivouac de fortune", 3), ("Tente de voyage", 15), ("Grand campement", 60)]
UNIQUE = ("Ration de voyage", "Torche", "Pierre à aiguiser friable", "Bandages",
          "Crochet de fortune", "Fiole d'huile", "Eau bénite", "Bivouac de fortune")
DURABLE = ("Lampe", "Lanterne", "Pierre à aiguiser", "Trousse de soins", "Outils de voleur",
           "Corde", "Pied-de-biche", "Tente de voyage", "Grand campement")
MUNITIONS = {"Arc court": "Flèche ×20", "Arc long": "Flèche ×20",
             "Arbalète légère": "Carreau ×20", "Arbalète lourde": "Carreau ×20",
             "Fronde": "Bille de fronde ×20"}


def acheter(n, p, nom, prix):
    if p.get("po", 0) < prix:
        ui.annonce("ÉCHOPPE", m("r") + "Il vous manque %d pièces d'or." % (prix - p.get(
            "po", 0)), droite="%d po" % p.get("po", 0))
        return False
    p["po"] -= prix
    avant = H.fiche(p)["ca"]
    H.ajouter_objet(p, nom)
    if nom in MUNITIONS and not any(R.nom_objet(o)[0] == R.nom_objet(MUNITIONS[nom])[0]
                                    for o in p["sac"]):
        H.ajouter_objet(p, MUNITIONS[nom])
    msg = None
    if EQ.genre(nom) in ("armure", "bouclier") and not EQ.porte(p, nom) and \
            EQ.maitrise_armure(p, nom):
        eq = EQ.equipement(p)
        ca = EQ._ca(p, nom if EQ.genre(nom) == "armure" else eq["armure"],
                    nom if EQ.genre(nom) == "bouclier" else eq["bouclier"])
        if ca > avant:
            msg = EQ.equiper(p, nom)
    elif EQ.porte(p, nom) and EQ.genre(nom) in ("armure", "bouclier"):
        msg = "Vous l'enfilez aussitôt. CA %d → %d." % (avant, H.fiche(p)["ca"])
    H.rafraichir(p)
    H.sauver(n, p)
    if msg:
        ui.annonce("ÉCHOPPE", m("v") + msg, droite="%d po" % p.get("po", 0))
    return True


def prix_vente(objet):
    """Prix de rachat d'un objet du sac : tout se revend (voir equipement.prix_vente)."""
    return EQ.prix_vente(objet)


def _ancien_prix_vente(objet):
    base = R.nom_objet(objet)[0]
    if base in H.VALEURS:  # gemmes, bijoux, curiosités : à leur valeur
        return H.VALEURS[base]
    for nom, prix in MARCHANDISES:
        if nom == base:
            return prix // 2
    nom, bonus = R.bonus_magique(base)
    if bonus and (nom in PRIX_ARMES or nom in PRIX_ARMURES):
        return {1: 250, 2: 1000}.get(bonus, 4000)
    return (PRIX_ARMES.get(base) or PRIX_ARMURES.get(base) or 0) // 2


def vendre(n, p):
    defaut, dernier = 0, None
    while True:
        P = H.fiche(p)
        objets = list(p["sac"])
        if not objets:
            ui.annonce("VENDRE", m("t") + "Votre sac est vide. Le marchand vous regarde comme "
                       "on regarde un client qui ne sert à rien.", droite="%d po" % p.get("po", 0))
            return

        def apercu(o, P=P):
            titre, texte = EQ.apercu(p, o)
            base = R.nom_objet(o)[0]
            if EQ.porte(p, base) and EQ.genre(base) in ("armure", "bouclier", "bijou"):
                essai = dict(p, sac=list(p["sac"]), equipe=copy.deepcopy(p.get("equipe")))
                H.retirer_objet(essai, base)
                Q = H.fiche(essai)
                if Q["ca"] != P["ca"]:
                    texte += "\n" + m("r") + "Vous le portez : votre CA passerait de %d à %d." % (
                        P["ca"], Q["ca"])
            return titre, texte
        opts = []
        for o in objets:
            base = R.nom_objet(o)[0]
            opts.append(Option(o, "+%d po" % prix_vente(o) + (" ·" if EQ.porte(p, base) else ""),
                               apercu=lambda o=o: apercu(o)))
        opts.append(Option("Retour"))
        intro = dernier or (m("d") + "Tout se revend : trésors à leur valeur, le reste à "
                                     "moitié prix. « · » : objet que vous portez.")
        i = ui.choisir("VENDRE", opts, defaut=min(defaut, len(opts) - 1),
                       droite="%d po · CA %d" % (p.get("po", 0), P["ca"]), intro=intro)
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        msg = EQ.vendre(p, objets[i], False)
        dernier = m("v") + msg.split("\n\n")[0] + "\n" + msg.split("\n\n")[-1]
        H.rafraichir(p)
        H.sauver(n, p)


def rayon(n, p, titre, articles):
    defaut = 0
    while True:
        opts = []
        P = H.fiche(p)
        for nom, prix in articles:
            deja = sum(R.nom_objet(o)[1] for o in p["sac"] if R.nom_objet(o)[0] == nom)
            if nom in R.ARMES:
                a = R.ARMES[nom]
                maitrise = R.maitrise_arme(R.valides(p["choix"]), nom)
                texte = m("t") + "%s %s · %s" % (a["des"], a["type"], ", ".join(a["props"])
                                                 or "aucune propriété")
                texte += "\n" + (m("v") + "Vous la maîtrisez." if maitrise else m(
                    "r") + "Vous ne la maîtrisez pas.")
            elif nom in R.ARMURES or nom == "Bouclier":
                texte = H.apercu_objet(nom)[1]
                cats = R.armures_maitrisees(R.valides(p["choix"]))
                cat = "bouclier" if nom == "Bouclier" else R.ARMURES[nom][1]
                texte += "\n" + (m("v") + "Vous la maîtrisez." if cat in cats else m(
                    "r") + "Vous ne la maîtrisez pas : inutile pour vous.")
            elif nom in EX.CONSOMMABLES:
                texte = m("t") + EX.CONSOMMABLES[nom]
            elif nom in H.DESCRIPTIONS:
                texte = m("t") + H.DESCRIPTIONS[nom]
            else:
                texte = m("t") + "Rend %s PV." % H.soin_objet(nom)
            if deja:
                texte += "\n" + m("d") + "Vous en avez %d." % deja
            nature = " · durable" if nom in DURABLE else " · 1 fois" if nom in UNIQUE else ""
            opts.append(Option(nom, "%d po%s" % (prix, nature), apercu=(nom.upper(), texte)))
        opts.append(Option("Retour"))
        i = ui.choisir(titre, opts, defaut=defaut, droite="%d po · CA %d" % (
            p.get("po", 0), P["ca"]))
        if i is None or i == len(opts) - 1:
            return
        defaut = i
        acheter(n, p, *articles[i])


def echoppe(n, p):
    while True:
        opts = [Option("Potions de soins", apercu=("POTIONS", m("t") + "Pour ne pas finir "
                                                   "au fond d'un donjon.")),
                Option("Matériel d'aventurier", apercu=("MATÉRIEL", m("t") + "Lumière, "
                                                        "affûtage, soins, crochets, huile, eau "
                                                        "bénite, corde, rations. Un objet "
                                                        "durable coûte plus cher que sa version "
                                                        "à usage unique.")),
                Option("Campement", "3 à 60 po", apercu=("CAMPEMENT", m("t") + "De quoi se "
                                                         "reposer en pleine aventure, hors "
                                                         "combat : du bivouac de fortune au "
                                                         "grand campement. Après un repos, on "
                                                         "peut remanger une ration.")),
                Option("Armes", apercu=("ARMES", m("t") + "Toutes les armes courantes et de "
                                        "guerre du SRD.")),
                Option("Armures et boucliers", apercu=("ARMURES", m("t") + "Votre CA se met "
                                                       "à jour dès l'achat.")),
                Option("Vendre", "%d objets" % len(p["sac"]),
                       apercu=("VENDRE", m("t") + "Gemmes, bijoux et curiosités rapportés "
                               "d'aventure, à leur valeur. Armes, armures et potions à "
                               "moitié prix.")),
                Option("Quitter l'échoppe")]
        i = ui.choisir("ÉCHOPPE DU REFUGE", opts, droite="%d po" % p.get("po", 0),
                       intro=m("d") + "« Des remèdes pour la route ? Une lame neuve ? »")
        if i is None or i == 6:
            return
        if i == 5:
            vendre(n, p)
        elif i == 0:
            rayon(n, p, "POTIONS", MARCHANDISES)
        elif i == 1:
            rayon(n, p, "MATÉRIEL", MATERIEL)
        elif i == 2:
            rayon(n, p, "CAMPEMENT", CAMPEMENT)
        elif i == 3:
            rayon(n, p, "ARMES", sorted(PRIX_ARMES.items(), key=lambda x: (x[1], x[0])))
        elif i == 4:
            rayon(n, p, "ARMURES", sorted(PRIX_ARMURES.items(), key=lambda x: x[1]))


def choisir_heros(adv, sauvees):
    candidats = qui_peut(sauvees, adv["niveau"])
    if len(candidats) == 1:
        return candidats[0]
    opts = [Option(q["nom"], "%s niv %d" % (q["classe"], H.niveau_de(q)), apercu=(
        q["nom"].upper(), m("t") + "PV %d / %d · %d XP" % (q["vie"], q["pvmax"],
                                                         q.get("xp", 0))))
            for _, q in candidats]
    i = ui.choisir("QUEL HÉROS ?", opts, intro=m("d") + "« %s » demande le niveau %d." % (
        adv["titre"], adv["niveau"]))
    return None if i is None else candidats[i]


def hub(n, p, histoire_test=None):
    """Boucle de la carte ; renvoie quand le joueur revient au menu principal."""
    import montee
    defaut = 0
    while True:
        sauvees = H.parties()
        sauvees[n] = p
        if H.moderne(p) and not p.get("aventure") and p["vie"] < p["pvmax"]:
            H.repos_long(p)
            H.sauver(n, p)
        SU.annoncer(p)
        H.sauver(n, p)
        rangs, actions = construire(n, p, sauvees, histoire_test)
        if defaut >= len(rangs) or rangs[defaut]["genre"] == "section":
            defaut = next((i for i, a in enumerate(actions) if a and a[0] in (
                "reprendre", "monter", "prologue")), None)
            if defaut is None:
                defaut = next((i for i, a in enumerate(actions) if a and a[0] == "jouer" and
                               not rangs[i].get("refus") and not p.get("faites", {}).get(
                                   a[1]["id"])), next(i for i, a in enumerate(actions) if a))
        niv = H.niveau_de(p)
        haut = [H.barre_xp(p)]
        if H.moderne(p):
            suite = PG.seuil(niv + 1) if niv < PG.NIVEAU_MAX else None
            haut.append(m("d") + "XP " + m("t") + "%d%s" % (p.get("xp", 0), " / %d" % suite
                                                         if suite else "") + m("d")
                        + " · PV " + m("t") + "%d/%d" % (p["vie"], p["pvmax"]) + m("d")
                        + " · " + m("t") + "%d po" % p.get("po", 0))
        if SU.titre(p):
            haut.append(m("A") + "« %s »" % SU.titre(p) + m("d") + " · %d succès" % len(
                p.get("succes", {})))
        haut.append("")
        i = liste("CARTE DES AVENTURES", ui.couper(H.titre_heros(p), 30), haut, rangs, defaut,
                  n, p)
        if i is None:
            return
        if isinstance(i, tuple):  # retour du sac : on redessine la carte à jour
            defaut = i[1]
            continue
        defaut = i
        genre, val = actions[i]
        if genre == "menu":
            return
        if genre == "sac":
            H.inventaire(n, p, contexte="refuge")
        elif genre == "echoppe":
            echoppe(n, p)
        elif genre == "taverne":
            TV.menu(n, p)
        elif genre == "journal":
            JO.ouvrir(n, p)
        elif genre == "succes":
            SU.ecran(n, p)
        elif genre == "prologue":
            p["aventure"] = AV.nouvel_etat(AV.prologue())
            H.sauver(n, p)
            if AV.jouer(n, p, AV.prologue()) == "menu":
                return
        elif genre == "test":
            histoire_test(n, p)
        elif genre == "monter":
            montee.monter(n, p)
        elif genre == "abandonner":
            AV.terminer(n, p, val, "fuite", m("t") + "Vous rebroussez chemin et rentrez au "
                                                     "refuge.", "Refuge")
        elif genre in ("reprendre", "jouer"):
            adv = val
            if genre == "jouer":
                if H.niveau_de(p) < adv["niveau"]:
                    choix = choisir_heros(adv, sauvees)
                    if not choix:
                        continue
                    n, p = choix
                    if p.get("aventure"):
                        ui.annonce("AVENTURE EN COURS", m("t") + "%s est déjà en route : "
                                   "terminez d'abord son aventure." % p["nom"])
                        continue
                p["aventure"] = AV.nouvel_etat(adv, p)
                H.sauver(n, p)
                TV.depart(n, p, adv)
            if AV.jouer(n, p, adv) == "menu":
                return
