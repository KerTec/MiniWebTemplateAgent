"""Creation de personnage niveau 1 (regles 5e).

This work includes material from the System Reference Document 5.2.1 ("SRD 5.2.1")
by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1
is licensed under the Creative Commons Attribution 4.0 International License, available
at https://creativecommons.org/licenses/by/4.0/legalcode.
Les noms francais sont une traduction libre.
"""
import random
import shutil

from descriptions import DESC

CAR = ["FOR", "DEX", "CON", "INT", "SAG", "CHA"]
COMPETENCES = {
    "Acrobaties": "DEX", "Arcanes": "INT", "Athletisme": "FOR", "Discretion": "DEX",
    "Dressage": "SAG", "Escamotage": "DEX", "Histoire": "INT", "Intimidation": "CHA",
    "Investigation": "INT", "Medecine": "SAG", "Nature": "INT", "Perception": "SAG",
    "Perspicacite": "SAG", "Persuasion": "CHA", "Religion": "INT", "Representation": "CHA",
    "Survie": "SAG", "Tromperie": "CHA",
}
INSTRUMENTS = ["Luth", "Flute", "Lyre", "Tambour", "Viole", "Cor"]
JEUX = ["Des", "Cartes", "Echecs draconiques", "Jeu des trois dragons"]
OUTILS = ["Outils de forgeron", "Outils de charpentier", "Materiel de calligraphie",
          "Outils de cuisinier", "Outils de tanneur", "Outils de tisserand"]


def cl(de, sorts, tableau, nb, comps, traits, **equipement):
    return dict(de=de, sorts=sorts, tableau=dict(zip(CAR, tableau)), nb=nb,
                comps=comps.split(), traits=traits, equip=equipement)


CLASSES = {
    "Barbare": cl(12, None, [15, 13, 14, 10, 12, 8], 2,
        "Dressage Athletisme Intimidation Nature Perception Survie",
        "Rage, Defense sans armure, Bottes d'armes",
        A=("Hache a deux mains, 4 Hachettes, Sac d'explorateur", 15), B=("", 75)),
    "Barde": cl(8, "CHA", [8, 14, 12, 13, 10, 15], 3, " ".join(COMPETENCES),
        "Inspiration bardique, Incantation",
        A=("Armure de cuir, 2 Dagues, {instrument}, Sac d'artiste", 19), B=("", 90)),
    "Clerc": cl(8, "SAG", [14, 8, 13, 10, 15, 12], 2,
        "Histoire Perspicacite Medecine Persuasion Religion", "Incantation, Ordre divin",
        A=("Chemise de mailles, Bouclier, Masse d'armes, Symbole sacre, Sac de pretre", 7),
        B=("", 110)),
    "Druide": cl(8, "SAG", [8, 12, 14, 13, 15, 10], 2,
        "Dressage Arcanes Perspicacite Medecine Nature Perception Religion Survie",
        "Incantation, Druidique, Ordre primitif",
        A=("Armure de cuir, Bouclier, Serpe, Focaliseur (baton), Sac d'explorateur, "
           "Materiel d'herboriste", 9), B=("", 50)),
    "Guerrier": cl(10, None, [15, 14, 13, 8, 10, 12], 2,
        "Acrobaties Dressage Athletisme Histoire Perspicacite Intimidation Persuasion "
        "Perception Survie", "Style de combat, Second souffle, Bottes d'armes",
        A=("Cotte de mailles, Epee a deux mains, Fleau, 8 Javelines, Sac d'exploration", 4),
        B=("Cuir cloute, Cimeterre, Epee courte, Arc long, 20 Fleches, Carquois, "
           "Sac d'exploration", 11), C=("", 155)),
    "Moine": cl(8, None, [12, 15, 13, 10, 14, 8], 2,
        "Acrobaties Athletisme Histoire Perspicacite Religion Discretion",
        "Arts martiaux, Defense sans armure",
        A=("Lance, 5 Dagues, {outil}, Sac d'explorateur", 11), B=("", 50)),
    "Paladin": cl(10, "CHA", [15, 10, 13, 8, 12, 14], 2,
        "Athletisme Perspicacite Intimidation Medecine Persuasion Religion",
        "Imposition des mains, Incantation, Bottes d'armes",
        A=("Cotte de mailles, Bouclier, Epee longue, 6 Javelines, Symbole sacre, "
           "Sac de pretre", 9), B=("", 150)),
    "Rodeur": cl(10, "SAG", [12, 15, 13, 8, 14, 10], 3,
        "Dressage Athletisme Perspicacite Investigation Nature Perception Discretion Survie",
        "Incantation, Ennemi jure, Bottes d'armes",
        A=("Cuir cloute, Cimeterre, Epee courte, Arc long, 20 Fleches, Carquois, "
           "Focaliseur (gui), Sac d'explorateur", 7), B=("", 150)),
    "Roublard": cl(8, None, [12, 15, 13, 14, 10, 8], 4,
        "Acrobaties Athletisme Tromperie Perspicacite Intimidation Investigation Perception "
        "Persuasion Escamotage Discretion",
        "Expertise, Attaque sournoise, Argot des voleurs, Bottes d'armes",
        A=("Armure de cuir, 2 Dagues, Epee courte, Arc court, 20 Fleches, Carquois, "
           "Outils de voleur, Sac de cambrioleur", 8), B=("", 100)),
    "Ensorceleur": cl(6, "CHA", [10, 13, 14, 8, 12, 15], 2,
        "Arcanes Tromperie Perspicacite Intimidation Persuasion Religion",
        "Incantation, Sorcellerie innee",
        A=("Lance, 2 Dagues, Focaliseur (cristal), Sac d'exploration", 28), B=("", 50)),
    "Occultiste": cl(8, "CHA", [8, 14, 13, 12, 10, 15], 2,
        "Arcanes Tromperie Histoire Intimidation Investigation Nature Religion",
        "Manifestations occultes, Magie de pacte",
        A=("Armure de cuir, Serpe, 2 Dagues, Focaliseur (orbe), Livre occulte, "
           "Sac d'erudit", 15), B=("", 100)),
    "Magicien": cl(6, "INT", [8, 12, 13, 15, 14, 10], 2,
        "Arcanes Histoire Perspicacite Investigation Medecine Nature Religion",
        "Incantation, Adepte des rituels, Recuperation arcanique",
        A=("2 Dagues, Focaliseur (baton), Robe, Grimoire, Sac d'erudit", 5), B=("", 55)),
}
HISTORIQUES = {
    "Acolyte": (["INT", "SAG", "CHA"], "Initie a la magie (clerc)", ["Perspicacite", "Religion"],
        "Materiel de calligraphie, Livre de prieres, Symbole sacre, 10 Parchemins, Robe", 8),
    "Criminel": (["DEX", "CON", "INT"], "Vigilant", ["Escamotage", "Discretion"],
        "2 Dagues, Outils de voleur, Pied-de-biche, 2 Bourses, Habits de voyage", 16),
    "Sage": (["CON", "INT", "SAG"], "Initie a la magie (magicien)", ["Arcanes", "Histoire"],
        "Baton, Materiel de calligraphie, Livre d'histoire, 8 Parchemins, Robe", 8),
    "Soldat": (["FOR", "DEX", "CON"], "Agresseur sauvage", ["Athletisme", "Intimidation"],
        "Lance, Arc court, 20 Fleches, {jeu}, Trousse de soins, Carquois, Habits de voyage", 14),
}
# espece : (vitesse en metres, traits, titre du sous-choix, sous-choix)
ESPECES = {
    "Drakeide": (9, "Souffle, Resistance, Vision dans le noir", "Ascendance draconique",
        ["Airain", "Argent", "Blanc", "Bleu", "Bronze", "Cuivre", "Noir", "Or", "Rouge", "Vert"]),
    "Nain": (9, "Robustesse (+1 PV), Resistance naine, Connaissance de la pierre, "
             "Vision dans le noir", None, []),
    "Elfe": (9, "Ascendance feerique, Sens aiguises, Transe, Vision dans le noir", "Lignage",
        ["Drow", "Haut elfe", "Elfe sylvestre"]),
    "Gnome": (9, "Ruse gnome, Vision dans le noir", "Lignage", ["Des forets", "Des roches"]),
    "Goliath": (10.5, "Heritage des geants, Forte carrure", "Heritage",
        ["Nuages", "Feu", "Givre", "Collines", "Pierre", "Tempetes"]),
    "Halfelin": (9, "Chance (relance les 1), Brave, Agilite, Discretion naturelle", None, []),
    "Humain": (9, "Ingenieux, Competent, Polyvalent", None, []),
    "Orc": (9, "Poussee d'adrenaline, Acharnement, Vision dans le noir", None, []),
    "Tieffelin": (9, "Presence d'outre-monde, Vision dans le noir", "Heritage fielon",
        ["Abyssal", "Chtonien", "Infernal"]),
}


def mod(score):
    return (score - 10) // 2


def classe_armure(classe, car, sac, style):
    dex, bouclier = mod(car["DEX"]), 2 if "Bouclier" in sac else 0
    if "Cotte de mailles" in sac:
        armure = 16
    elif "Chemise de mailles" in sac:
        armure = 13 + min(dex, 2)
    elif "Cuir cloute" in sac:
        armure = 12 + dex
    elif "Armure de cuir" in sac:
        armure = 11 + dex
    elif classe == "Barbare":
        return 10 + dex + mod(car["CON"]) + bouclier
    elif classe == "Moine":
        return 10 + dex + mod(car["SAG"])
    else:
        return 10 + dex + bouclier
    return armure + bouclier + (1 if style == "Defense" else 0)


def valider(ui, texte):
    """Affiche une description (par pages si besoin) puis demande Oui ou Non."""
    lignes = ui.mise_en_page(texte).split("\n")
    taille = max(8, shutil.get_terminal_size().lines - 8)
    while len(lignes) > taille:
        if ui.choisir("\n".join(lignes[:taille]), ["Suite", "Non, retour"]) == 1:
            return False
        lignes = lignes[taille:]
    return ui.choisir("\n".join(lignes) + "\n\nValider ce choix ?", ["Oui", "Non"]) == 0


def creer(nom, ui):
    """ui fournit choisir(texte, choix) et mise_en_page(texte). Renvoie la fiche."""
    def pick(titre, options):
        while True:
            choix = options[ui.choisir(titre, options, anime=False)]
            if choix not in DESC or valider(ui, "%s\n\n%s" % (choix.upper(), DESC[choix])):
                return choix

    noms = list(CLASSES)
    classe = pick("1/6  Choisissez votre classe.", noms)
    c = CLASSES[classe]
    historique = pick("2/6  Choisissez votre historique.", list(HISTORIQUES))
    bonus_possibles, don, comp_hist, objets_hist, or_hist = HISTORIQUES[historique]
    espece = pick("3/6  Choisissez votre espece.", list(ESPECES))
    vitesse, traits_espece, titre_sous, sous = ESPECES[espece]
    details = []
    if sous:
        choix = pick(titre_sous + " :", sous)
        details.append("%s : %s" % (titre_sous, choix))
        if choix == "Elfe sylvestre":
            vitesse = 10.5

    methodes = ["Repartition conseillee", "Repartir moi-meme", "Lancer les des (4d6)"]
    methode = methodes.index(pick("4/6  Caracteristiques", methodes))
    if methode == 0:
        car = dict(c["tableau"])
    else:
        if methode == 1:
            valeurs = [15, 14, 13, 12, 10, 8]
        else:
            valeurs = sorted((sum(sorted(random.randint(1, 6) for _ in range(4))[1:])
                              for _ in range(6)), reverse=True)
        car, libres = {}, list(CAR)
        for v in valeurs:
            k = pick("Ou placer le %d ?\nFOR force, DEX adresse,\nCON endurance, INT savoir,\nSAG instinct, CHA presence" % v, libres)
            car[k] = v
            libres.remove(k)
    a, b, d = bonus_possibles
    repartitions = [{x: 2, y: 1} for x in bonus_possibles for y in bonus_possibles if x != y]
    repartitions.append({a: 1, b: 1, d: 1})
    textes = [", ".join("%s +%d" % (k, v) for k, v in r.items()) for r in repartitions]
    while True:
        i = ui.choisir("Bonus de l'historique %s :" % historique, textes, anime=False)
        if valider(ui, "Ajouter " + textes[i] + " a vos caracteristiques."):
            break
    for k, v in repartitions[i].items():
        car[k] += v

    competences = list(comp_hist)

    def apprendre(liste, combien, titre):
        for i in range(combien):
            reste = [x for x in liste if x not in competences]
            if not reste:
                return
            competences.append(pick("%s (%d/%d)" % (titre, i + 1, combien), reste))

    apprendre(c["comps"], c["nb"], "5/6  Competence de classe")
    if espece == "Elfe":
        apprendre(["Perspicacite", "Perception", "Survie"], 1, "Sens aiguises")
    if espece == "Humain":
        apprendre(list(COMPETENCES), 1, "Competence humaine")
        details.append("Don humain : " + pick("Don d'origine supplementaire :", [
            "Vigilant", "Agresseur sauvage", "Doue", "Initie a la magie (druide)"]))
    style = None
    if classe == "Guerrier":
        style = pick("Style de combat :", [
            "Archerie", "Defense", "Armes a deux mains", "Deux armes"])
        details.append("Style : " + style)
    if classe == "Clerc":
        details.append("Ordre divin : " + pick("Ordre divin :", ["Protecteur", "Thaumaturge"]))
    if classe == "Druide":
        details.append("Ordre primitif : " + pick("Ordre primitif :", ["Mage", "Gardien"]))

    def materiel(texte):
        if "{instrument}" in texte:
            texte = texte.replace("{instrument}", pick("Votre instrument :", INSTRUMENTS))
        if "{jeu}" in texte:
            texte = texte.replace("{jeu}", pick("Votre jeu :", JEUX))
        if "{outil}" in texte:
            texte = texte.replace("{outil}", pick("Votre outil ou instrument :",
                                                  OUTILS + INSTRUMENTS))
        return [x for x in texte.split(", ") if x]

    lots = list(c["equip"].items())
    textes = ["%s : %s%d po" % (k, t.split(",")[0] + "... + " if t else "", po)
              for k, (t, po) in lots]
    while True:
        i = ui.choisir("6/6  Equipement de classe", textes, anime=False)
        t, or_lot = lots[i][1]
        if valider(ui, "LOT %s\n\n%s%d po" % (lots[i][0], t + ", " if t else "", or_lot)):
            break
    texte_classe, po = lots[i][1]
    sac = materiel(texte_classe)
    while True:
        lot = ui.choisir("Equipement d'historique", ["Lot A (objets)", "Lot B (50 po)"],
                         anime=False)
        texte = "%s, %d po" % (objets_hist, or_hist) if lot == 0 else "50 pieces d'or"
        if valider(ui, "LOT %s\n\n%s" % ("AB"[lot], texte)):
            break
    if lot == 0:
        sac += materiel(objets_hist)
        po += or_hist
    else:
        po += 50

    pv = c["de"] + mod(car["CON"]) + (1 if espece == "Nain" else 0)
    incantation = mod(car[c["sorts"] or "INT"])
    base = {
        "force": mod(car["FOR"]) + (2 if "Athletisme" in competences else 0),
        "ruse": mod(car["DEX"]) + (2 if {"Discretion", "Escamotage"} & set(competences) else 0),
        "magie": incantation + (2 if c["sorts"] or "Arcanes" in competences else 0),
    }
    return {"nom": nom, "classe": classe, "espece": espece, "historique": historique,
            "car": car, "competences": competences, "don": don, "vitesse": vitesse,
            "traits": [c["traits"], traits_espece] + details, "base": base,
            "pvmax": pv, "vie": pv, "ca": classe_armure(classe, car, sac, style),
            "po": po, "sac": sac + ["Potion"], "recus": [], "scene": "debut"}


def fiche(p):
    """Texte de la fiche de personnage."""
    lignes = ["%s, %s %s (%s)" % (p["nom"], p["classe"], p["espece"], p["historique"]),
              "PV %d  CA %d  Vitesse %s m  Maitrise +2" % (p["pvmax"], p["ca"], p["vitesse"])]
    lignes.append("  ".join("%s %d (%+d)" % (k, p["car"][k], mod(p["car"][k])) for k in CAR[:3]))
    lignes.append("  ".join("%s %d (%+d)" % (k, p["car"][k], mod(p["car"][k])) for k in CAR[3:]))
    lignes.append("Competences : " + ", ".join(p["competences"]))
    lignes.append("Don : " + p["don"])
    lignes.append("Traits : " + ", ".join(p["traits"]))
    return "\n".join(lignes)
