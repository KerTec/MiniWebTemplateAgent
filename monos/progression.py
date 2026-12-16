"""Progression des héros du niveau 1 au niveau 20.

Tables et noms : SRD 5.2.1 français de Wizards of the Coast LLC, licence CC BY 4.0
(https://www.dndbeyond.com/srd). Descriptions résumées librement.
"""

SEUILS = [0, 300, 900, 2700, 6500, 14000, 23000, 34000, 48000, 64000, 85000, 100000, 120000,
          140000, 165000, 195000, 225000, 265000, 305000, 355000]
NIVEAU_MAX = 20


def niveau_pour(xp):
    n = 1
    for i, s in enumerate(SEUILS):
        if xp >= s:
            n = i + 1
    return n


def seuil(niveau):
    """XP nécessaire pour atteindre ce niveau."""
    return SEUILS[max(1, min(NIVEAU_MAX, niveau)) - 1]


def maitrise(niveau):
    return 2 + (max(1, niveau) - 1) // 4


def ecart(niveau):
    """XP entre ce niveau et le suivant (0 au niveau 20)."""
    if niveau >= NIVEAU_MAX:
        return 0
    return SEUILS[niveau] - SEUILS[niveau - 1]


# ------------------------------------------------------------------ emplacements de sorts

def _t(*lignes):
    return [[int(c) for c in l.split("/")] if l else [] for l in lignes]


PLEIN = _t("2", "3", "4/2", "4/3", "4/3/2", "4/3/3", "4/3/3/1", "4/3/3/2", "4/3/3/3/1",
           "4/3/3/3/2", "4/3/3/3/2/1", "4/3/3/3/2/1", "4/3/3/3/2/1/1", "4/3/3/3/2/1/1",
           "4/3/3/3/2/1/1/1", "4/3/3/3/2/1/1/1", "4/3/3/3/2/1/1/1/1", "4/3/3/3/3/1/1/1/1",
           "4/3/3/3/3/2/1/1/1", "4/3/3/3/3/2/2/1/1")
DEMI = _t("2", "2", "3", "3", "4/2", "4/2", "4/3", "4/3", "4/3/2", "4/3/2", "4/3/3", "4/3/3",
          "4/3/3/1", "4/3/3/1", "4/3/3/2", "4/3/3/2", "4/3/3/3/1", "4/3/3/3/1", "4/3/3/3/2",
          "4/3/3/3/2")
PACTE_NB = [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4]
PACTE_NIV = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5]
LANCEURS = {"Barde": "plein", "Clerc": "plein", "Druide": "plein", "Ensorceleur": "plein",
            "Magicien": "plein", "Paladin": "demi", "Rôdeur": "demi", "Occultiste": "pacte"}


def emplacements(classe, niveau):
    """Nombre d'emplacements par niveau de sort : [niv1, niv2, ...]."""
    genre = LANCEURS.get(classe)
    if genre == "plein":
        return list(PLEIN[niveau - 1])
    if genre == "demi":
        return list(DEMI[niveau - 1])
    if genre == "pacte":
        out = [0] * PACTE_NIV[niveau - 1]
        out[-1] = PACTE_NB[niveau - 1]
        return out
    return []


def niveau_sort_max(classe, niveau):
    e = emplacements(classe, niveau)
    return len(e)


TOURS = {  # sorts mineurs connus
    "Barde": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4], "Clerc": [3, 3, 3, 4, 4, 4, 4, 4, 4, 5],
    "Druide": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4], "Ensorceleur": [4, 4, 4, 5, 5, 5, 5, 5, 5, 6],
    "Magicien": [3, 3, 3, 4, 4, 4, 4, 4, 4, 5], "Occultiste": [2, 2, 2, 3, 3, 3, 3, 3, 3, 4],
}
_PREP_PLEIN = [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22]
PREPARES = {
    "Barde": _PREP_PLEIN, "Clerc": _PREP_PLEIN, "Druide": _PREP_PLEIN,
    "Ensorceleur": [2, 4, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 17, 18, 18, 19, 20, 21, 22],
    "Magicien": [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 18, 19, 21, 22, 23, 24, 25],
    "Occultiste": [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15],
    "Paladin": [2, 3, 4, 5, 6, 6, 7, 7, 9, 9, 10, 10, 11, 11, 12, 12, 14, 14, 15, 15],
    "Rôdeur": [2, 3, 4, 5, 6, 6, 7, 7, 9, 9, 10, 10, 11, 11, 12, 12, 14, 14, 15, 15],
}


def nb_tours(classe, niveau):
    t = TOURS.get(classe)
    return t[min(niveau, 10) - 1] if t else 0


def nb_prepares(classe, niveau):
    p = PREPARES.get(classe)
    return p[niveau - 1] if p else 0


# ------------------------------------------------------------------ ressources de classe

RAGES = [2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6]


def degats_rage(n):
    return 2 if n < 9 else (3 if n < 16 else 4)


def de_bardique(n):
    return 6 if n < 5 else (8 if n < 10 else (10 if n < 15 else 12))


def conduits(classe, n):
    if classe == "Clerc":
        return 0 if n < 2 else (2 if n < 6 else (3 if n < 18 else 4))
    if classe == "Paladin":
        return 0 if n < 3 else (2 if n < 11 else 3)
    return 0


def formes_sauvages(n):
    return 0 if n < 2 else (2 if n < 6 else (3 if n < 17 else 4))


def seconds_souffles(n):
    return 2 if n < 4 else (3 if n < 10 else 4)


def fougues(n):
    return 0 if n < 2 else (1 if n < 17 else 2)


def inflexibles(n):
    return 0 if n < 9 else (1 if n < 13 else (2 if n < 17 else 3))


def attaques_par_action(classe, n):
    if classe == "Guerrier":
        return 1 if n < 5 else (2 if n < 11 else (3 if n < 20 else 4))
    if classe in ("Barbare", "Moine", "Paladin", "Rôdeur") and n >= 5:
        return 2
    return 1


def sournoise(n):
    return (n + 1) // 2


def arts_martiaux(n):
    return 6 if n < 5 else (8 if n < 11 else (10 if n < 17 else 12))


def ennemi_jure(n):
    return [2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6][n - 1]


def nb_manifestations(n):
    return [1, 3, 3, 3, 5, 5, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9, 9, 10, 10, 10][n - 1]


def multiplicateur_tour(n):
    """Les sorts mineurs gagnent des dés aux niveaux 5, 11 et 17."""
    return 1 if n < 5 else (2 if n < 11 else (3 if n < 17 else 4))


ASI = {c: [4, 8, 12, 16] for c in ("Barbare", "Barde", "Clerc", "Druide", "Ensorceleur",
                                   "Magicien", "Moine", "Occultiste", "Paladin", "Rôdeur")}
ASI["Guerrier"] = [4, 6, 8, 12, 14, 16]
ASI["Roublard"] = [4, 8, 10, 12, 16]

# ------------------------------------------------------------------ aptitudes par niveau
# (nom, description courte) ; « ASI » et « SC » sont traités à part.

APTITUDES = {
    "Barbare": {
        2: [("Sens du danger", "Avantage aux sauvegardes de Dextérité."),
            ("Témérité", "Attaquez avec l'avantage en Force ; on vous attaque aussi avec "
                         "l'avantage jusqu'à votre prochain tour.")],
        3: [("Savoir primal", "Une compétence de Barbare en plus.")],
        5: [("Attaque supplémentaire", "Deux attaques par action Attaque."),
            ("Déplacement rapide", "+3 m de vitesse sans armure lourde.")],
        7: [("Instinct sauvage", "Avantage aux jets d'Initiative."),
            ("Bond agressif", "En entrant en Rage, vous bondissez vers l'ennemi.")],
        9: [("Coup brutal", "Avec Témérité, +1d10 dégâts sur votre première attaque réussie.")],
        11: [("Rage implacable", "En Rage, tombé à 0 PV : sauvegarde de Constitution pour "
                                 "rester debout.")],
        13: [("Coup brutal amélioré", "Coup brutal gagne de nouveaux effets.")],
        15: [("Rage persistante", "Votre Rage ne s'éteint plus avant la fin du combat.")],
        17: [("Coup brutal amélioré", "Coup brutal inflige 2d10.")],
        18: [("Puissance indomptable", "Vos tests de Force valent au moins votre valeur de "
                                       "Force.")],
        20: [("Champion primitif", "+4 en Force et en Constitution (maximum 25).")],
    },
    "Barde": {
        2: [("Expertise", "Maîtrise doublée dans deux compétences."),
            ("Touche-à-tout", "La moitié de votre bonus de maîtrise aux tests non maîtrisés.")],
        5: [("Source d'inspiration", "L'Inspiration bardique revient après un repos court.")],
        7: [("Contre-charme", "Vous aidez à résister au charme et à la peur.")],
        9: [("Expertise", "Maîtrise doublée dans deux autres compétences.")],
        10: [("Secrets magiques", "Vos sorts peuvent venir des listes de Clerc, Druide et "
                                  "Magicien.")],
        18: [("Inspiration supérieure", "Vous commencez chaque combat inspiré.")],
        20: [("Verbe de la création", "Mot de pouvoir guérisseur et mot de pouvoir mortel "
                                      "toujours préparés.")],
    },
    "Clerc": {
        2: [("Conduit divin", "Renvoi des morts-vivants ou Étincelle divine, quelques fois "
                              "par repos.")],
        5: [("Calcination de Mort-vivant", "Votre Renvoi brûle aussi les morts-vivants.")],
        7: [("Impacts bénis", "+1d8 radiants sur vos coups d'arme et + Sagesse aux dégâts "
                              "des sorts mineurs.")],
        10: [("Intervention divine", "Une fois par repos long, un sort de Clerc de niveau 5 "
                                     "au plus, sans emplacement.")],
        14: [("Impacts bénis améliorés", "Impacts bénis passe à 2d8.")],
        20: [("Intervention divine suprême", "Votre Intervention peut lancer souhait.")],
    },
    "Druide": {
        2: [("Forme sauvage", "Prenez une forme animale : PV temporaires égaux à votre "
                              "niveau."),
            ("Compagnon sauvage", "Appel de familier grâce à la Forme sauvage.")],
        5: [("Regain sauvage", "Échangez emplacements et Formes sauvages.")],
        7: [("Fureur élémentaire", "+1d8 aux coups d'arme et + Sagesse aux dégâts des sorts "
                                   "mineurs.")],
        15: [("Fureur élémentaire améliorée", "Fureur élémentaire passe à 2d8.")],
        18: [("Incantation animale", "Vous lancez des sorts sous Forme sauvage.")],
        20: [("Archidruide", "Formes sauvages presque illimitées.")],
    },
    "Ensorceleur": {
        2: [("Réserve arcanique", "Des points de sorcellerie à changer en emplacements."),
            ("Métamagie", "Deux façons de modeler vos sorts.")],
        5: [("Restauration ensorcelée", "Un repos court rend des points de sorcellerie.")],
        7: [("Sorcellerie incarnée", "Sorcellerie innée renforcée.")],
        10: [("Métamagie", "Deux options de Métamagie en plus.")],
        17: [("Métamagie", "Deux options de Métamagie en plus.")],
        20: [("Apothéose arcanique", "Votre Sorcellerie innée vous rend presque inépuisable.")],
    },
    "Guerrier": {
        2: [("Fougue", "Une action supplémentaire pendant votre tour, une fois par repos."),
            ("Sens tactique", "Ajoutez 1d10 à un test raté, en dépensant un Second souffle.")],
        5: [("Attaque supplémentaire", "Deux attaques par action Attaque."),
            ("Décalage tactique", "Votre Second souffle vous laisse vous repositionner.")],
        9: [("Botte tactique", "Changez de botte au moment de frapper."),
            ("Inflexible", "Relancez une sauvegarde ratée, une fois par repos long.")],
        11: [("Double attaque supplémentaire", "Trois attaques par action Attaque.")],
        13: [("Attaques avisées", "Après un raté, avantage contre la même cible."),
             ("Inflexible", "Deux relances par repos long.")],
        17: [("Fougue", "Deux utilisations par repos."),
             ("Inflexible", "Trois relances par repos long.")],
        20: [("Triple attaque supplémentaire", "Quatre attaques par action Attaque.")],
    },
    "Magicien": {
        2: [("Érudition", "Expertise dans une compétence d'érudit.")],
        5: [("Mémorisation de sort", "Changez un sort préparé pendant un repos court.")],
        18: [("Maîtrise des sorts", "Un sort de niveau 1 et un de niveau 2 à volonté.")],
        20: [("Sorts de prédilection", "Deux sorts de niveau 3 lancés sans emplacement.")],
    },
    "Moine": {
        2: [("Credo du Moine", "Des points de crédo pour Déluge de coups, Défense patiente "
                               "et Pas du vent."),
            ("Déplacement sans armure", "Votre vitesse augmente sans armure."),
            ("Métabolisme surnaturel", "Au début d'un combat, regagnez vos points et des PV, "
                                       "une fois par repos long.")],
        3: [("Déviation d'assaut", "Réduisez les dégâts d'une attaque, une fois par round.")],
        4: [("Chute ralentie", "Les chutes vous blessent beaucoup moins.")],
        5: [("Attaque supplémentaire", "Deux attaques par action Attaque."),
            ("Frappe étourdissante", "Un point de crédo : la cible doit réussir une "
                                     "sauvegarde de Constitution ou être étourdie.")],
        6: [("Frappes renforcées", "Vos coups à mains nues infligent des dégâts de force.")],
        7: [("Esquive totale", "Aucun dégât sur une sauvegarde de Dextérité réussie, moitié "
                               "sinon.")],
        9: [("Mouvement acrobatique", "Vous courez sur les murs et l'eau.")],
        10: [("Autosubsistance", "Plus besoin de manger ni de boire."),
             ("Credo accru", "Déluge de coups donne trois frappes.")],
        13: [("Parade énergétique", "Déviation d'assaut contre tous les dégâts.")],
        14: [("Survivant discipliné", "Maîtrise de toutes les sauvegardes.")],
        15: [("Credo parachevé", "Vous commencez chaque combat avec des points de crédo.")],
        18: [("Défense supérieure", "Résistance à presque tous les dégâts pendant un temps.")],
        20: [("Esprit et corps", "+4 en Dextérité et en Sagesse (maximum 25).")],
    },
    "Occultiste": {
        2: [("Rouerie magique", "Récupérez la moitié de vos emplacements de pacte, une fois "
                                "par repos long.")],
        9: [("Communication avec le protecteur", "Contactez votre protecteur.")],
        11: [("Arcanum mystique", "Un sort du 6e niveau, une fois par repos long.")],
        13: [("Arcanum mystique", "Un sort du 7e niveau, une fois par repos long.")],
        15: [("Arcanum mystique", "Un sort du 8e niveau, une fois par repos long.")],
        17: [("Arcanum mystique", "Un sort du 9e niveau, une fois par repos long.")],
        20: [("Maître de l'occulte", "Rouerie magique rend tous vos emplacements.")],
    },
    "Paladin": {
        2: [("Châtiment de paladin", "Châtiment divin toujours préparé, une fois gratuit par "
                                     "repos long."),
            ("Style de combat", "Un style de combat au choix.")],
        3: [("Conduit divin", "Sens divin et pouvoir de votre serment.")],
        5: [("Attaque supplémentaire", "Deux attaques par action Attaque."),
            ("Fidèle destrier", "Appel de destrier toujours préparé.")],
        6: [("Aura de protection", "+ votre Charisme à toutes vos sauvegardes.")],
        9: [("Abjuration d'ennemis", "Votre Conduit divin effraie vos ennemis.")],
        10: [("Aura de courage", "Immunité à l'état Effrayé.")],
        11: [("Frappes radiantes", "+1d8 radiants sur chaque coup au corps à corps.")],
        14: [("Toucher réparateur", "L'Imposition des mains guérit aussi des états.")],
        18: [("Aura étendue", "Vos auras portent plus loin.")],
    },
    "Rôdeur": {
        2: [("Fin explorateur", "Expertise dans une compétence et deux langues."),
            ("Style de combat", "Un style de combat au choix.")],
        5: [("Attaque supplémentaire", "Deux attaques par action Attaque.")],
        6: [("Arpenteur", "Vitesses d'escalade et de nage.")],
        9: [("Expertise", "Maîtrise doublée dans deux compétences.")],
        10: [("Infatigable", "Gagnez des PV temporaires et chassez la fatigue.")],
        13: [("Chasseur implacable", "Les dégâts ne rompent plus votre Marque du chasseur.")],
        14: [("Voile de la nature", "Devenez invisible un instant.")],
        17: [("Chasseur précis", "Avantage contre la cible de votre Marque.")],
        18: [("Sens sauvages", "Vision aveugle sur 9 m.")],
        20: [("Tueur implacable", "Votre Marque du chasseur inflige 1d10.")],
    },
    "Roublard": {
        2: [("Ruse", "Foncer, vous désengager ou vous cacher par une action bonus.")],
        3: [("Visée appliquée", "Avantage à votre prochaine attaque si vous ne bougez pas.")],
        5: [("Frappe malicieuse", "Échangez des dés d'attaque sournoise contre des effets."),
            ("Esquive instinctive", "Divisez par deux les dégâts d'une attaque, une fois par "
                                    "round.")],
        6: [("Expertise", "Maîtrise doublée dans deux autres compétences.")],
        7: [("Esquive totale", "Aucun dégât sur une sauvegarde de Dextérité réussie, moitié "
                               "sinon."),
            ("Savoir-faire", "Un d20 inférieur à 10 compte comme 10 sur vos compétences.")],
        11: [("Frappe malicieuse améliorée", "Deux effets de Frappe malicieuse à la fois.")],
        14: [("Coups vicieux", "De nouveaux effets de Frappe malicieuse.")],
        15: [("Esprit fuyant", "Maîtrise des sauvegardes de Sagesse et de Charisme.")],
        18: [("Insaisissable", "Personne n'a l'avantage pour vous attaquer.")],
        20: [("Coup de chance", "Transformez un échec en 20, une fois par repos.")],
    },
}

SOUS_CLASSES = {  # nom, résumé, {niveau: [(aptitude, description)]}, sorts toujours préparés
    "Barbare": ("Voie du Berserker", "La Rage à l'état pur.", {
        3: [("Frénésie", "En Rage avec Témérité, votre premier coup du tour inflige des d6 en "
                         "plus.")],
        6: [("Rage aveugle", "Immunité aux états Charmé et Effrayé en Rage.")],
        10: [("Représailles", "Frappez en retour qui vous blesse au corps à corps.")],
        14: [("Présence intimidante", "Effrayez vos ennemis d'un cri.")]}, {}),
    "Barde": ("Collège du Savoir", "Des bardes qui collectionnent les secrets.", {
        3: [("Maîtrises supplémentaires", "Trois compétences au choix."),
            ("Mots cinglants", "Votre dé d'inspiration réduit les coups ennemis.")],
        6: [("Découvertes magiques", "Deux sorts de n'importe quelle liste.")],
        14: [("Compétence hors pair", "Ajoutez votre dé d'inspiration à un test raté.")]}, {}),
    "Clerc": ("Domaine de la Vie", "Les gardiens de la vie et de la guérison.", {
        3: [("Disciple de la Vie", "Vos sorts de soins rendent 2 + niveau du sort PV de plus."),
            ("Sorts du Domaine de la Vie", "Des sorts de soins toujours préparés."),
            ("Survivance", "Un Conduit divin soigne 5 PV par niveau.")],
        6: [("Guérisseur béni", "Soigner autrui vous soigne aussi.")],
        17: [("Guérison suprême", "Vos soins utilisent le maximum des dés.")]},
        {3: ["aide", "bénédiction", "soins", "restauration partielle"],
         5: ["mot de guérison de groupe", "retour à la vie"],
         7: ["aura de vie", "protection contre la mort"],
         9: ["restauration suprême", "soins de groupe"]}),
    "Druide": ("Cercle de la Terre", "Des druides liés à une terre.", {
        3: [("Sorts du Cercle de la Terre", "Des sorts liés à votre terre, toujours préparés."),
            ("Aval de la terre", "Une Forme sauvage : 2d6 nécrotiques aux ennemis et 2d6 PV "
                                 "pour vous.")],
        6: [("Ressourcement", "Un repos court rend des emplacements.")],
        10: [("Protégé de dame Nature", "Immunité au poison.")],
        14: [("Sanctuaire de dame Nature", "Un sanctuaire végétal vous protège.")]},
        {3: ["flou", "mains brûlantes", "rayon ardent"], 5: ["boule de feu"],
         7: ["flétrissement"], 9: ["mur de pierre"]}),
    "Ensorceleur": ("Sorcellerie draconique", "Un sang de dragon dans les veines.", {
        3: [("Résistance draconique", "+1 PV par niveau ; sans armure, CA = 10 + Dextérité + "
                                      "Charisme."),
            ("Sorts draconiques", "Des sorts de dragon toujours préparés.")],
        6: [("Affinité élémentaire", "+ Charisme aux dégâts de feu de vos sorts et résistance "
                                     "au feu.")],
        14: [("Ailes draconiques", "Des ailes pour voler.")],
        18: [("Compagnon draconique", "Convocation de dragon sans emplacement.")]},
        {3: ["modification d'apparence", "orbe chromatique", "injonction",
             "souffle du dragon"], 5: ["terreur", "vol"], 7: ["œil du mage", "charme-monstre"],
         9: ["mythes et légendes", "convocation de dragon"]}),
    "Guerrier": ("Champion", "La perfection martiale.", {
        3: [("Critique amélioré", "Coup critique sur 19 ou 20."),
            ("Athlète accompli", "Avantage à l'Initiative et en Athlétisme.")],
        7: [("Style de combat supplémentaire", "Un deuxième style de combat.")],
        10: [("Héros du champ d'honneur", "Une relance de dé par tour en combat.")],
        15: [("Critique supérieur", "Coup critique sur 18 à 20.")],
        18: [("Survivant", "Blessé, vous regagnez 5 + Constitution PV à chaque tour.")]}, {}),
    "Magicien": ("Évocateur", "Le maître des énergies destructrices.", {
        3: [("Évocateur érudit", "Deux sorts d'évocation gratuits dans votre grimoire."),
            ("Sort mineur appuyé", "Vos sorts mineurs ratés infligent la moitié des dégâts.")],
        6: [("Façonneur de sorts", "Vos alliés échappent à vos évocations.")],
        10: [("Évocation améliorée", "+ Intelligence aux dégâts de vos évocations.")],
        14: [("Surcharge magique", "Dégâts maximaux pour un sort, une fois par repos.")]}, {}),
    "Moine": ("Credo de la Paume", "Le maître du combat à mains nues.", {
        3: [("Technique de la Paume", "Vos Déluges de coups renversent ou repoussent.")],
        6: [("Plénitude physique", "Soignez-vous d'un dé d'arts martiaux + Sagesse.")],
        11: [("Foulée preste", "Vous vous déplacez en frappant.")],
        17: [("Paume vibratoire", "Une vibration mortelle : 10d12 dégâts de force.")]}, {}),
    "Occultiste": ("Protecteur Fiélon", "Un pacte avec un être des Enfers.", {
        3: [("Bénédiction du ténébreux", "Abattre un ennemi vous donne des PV temporaires."),
            ("Sorts du Fiélon", "Des sorts de feu toujours préparés.")],
        6: [("Chance du ténébreux", "Ajoutez 1d10 à un test raté.")],
        10: [("Résistance fiélonne", "Résistance à un type de dégâts.")],
        14: [("Traversée des enfers", "Une fois par repos long, 8d10 psychiques sur un coup.")]},
        {3: ["injonction", "mains brûlantes", "rayon ardent", "suggestion"],
         5: ["boule de feu", "nuage nauséabond"], 7: ["bouclier de feu", "mur de feu"],
         9: ["fléau d'insectes", "quête"]}),
    "Paladin": ("Serment de Dévotion", "Les chevaliers de la justice et de l'honneur.", {
        3: [("Arme sacrée", "Un Conduit divin : + Charisme à vos jets d'attaque pour le "
                            "combat."),
            ("Sorts du Serment", "Des sorts sacrés toujours préparés.")],
        7: [("Aura de dévotion", "Immunité à l'état Charmé.")],
        15: [("Châtiment de protection", "Vos châtiments vous couvrent.")],
        20: [("Nimbe sacré", "Une aura radiante brûle vos ennemis.")]},
        {3: ["bouclier de la foi", "protection contre le mal et le bien"],
         5: ["aide", "zone de vérité"], 9: ["dissipation de la magie", "lueur d'espoir"],
         13: ["gardien de la foi", "liberté de mouvement"],
         17: ["colonne de flamme", "communion"]}),
    "Rôdeur": ("Chasseur", "Le traqueur de monstres.", {
        3: [("Savoir du Chasseur", "Vous devinez résistances et immunités."),
            ("Proie du chasseur", "+1d8 une fois par tour contre une cible déjà blessée.")],
        7: [("Tactiques défensives", "Vous évitez les attaques groupées.")],
        11: [("Proie du chasseur supérieure", "Votre Marque frappe aussi un second ennemi.")],
        15: [("Défense de chasseur supérieure", "Résistance aux dégâts d'un coup.")]}, {}),
    "Roublard": ("Voleur", "Cambrioleur, acrobate et chasseur de trésors.", {
        3: [("Mains lestes", "Escamotage et objets en action bonus."),
            ("Monte-en-l'air", "Grimpez vite et sautez loin.")],
        9: [("Furtivité suprême", "La discrétion devient un art.")],
        13: [("Utilisation d'objets magiques", "Les objets magiques vous obéissent.")],
        17: [("Réflexes de voleur", "Deux tours au premier round d'un combat.")]}, {}),
}

FAVEURS = [  # nom, caractéristiques possibles, description
    ("Faveur de prouesse martiale", None, "Une fois par tour, un raté devient une réussite."),
    ("Faveur d'attaque irrésistible", ["FOR", "DEX"], "Vos coups ignorent les résistances."),
    ("Faveur du destin", None, "Ajoutez ou retirez 2d4 à un test proche."),
    ("Faveur de mémoire magique", ["INT", "SAG", "CHA"], "Parfois, un sort ne dépense pas "
                                                        "d'emplacement."),
    ("Faveur de l'esprit nocturne", None, "Invisible dans la pénombre, et résistant."),
    ("Faveur de Vision lucide", None, "Vision lucide sur 18 m."),
    ("Faveur de déplacement dimensionnel", None, "Téléportation de 9 m après une attaque."),
]

MANIFESTATIONS_TOUTES = [  # nom, niveau minimum, condition, description
    ("Armure d'ombres", 1, None, "Armure du mage sur vous, sans emplacement."),
    ("Esprit occulte", 1, None, "Avantage pour maintenir votre Concentration."),
    ("Pacte de la chaîne", 1, None, "Un familier fidèle."),
    ("Pacte de la lame", 1, None, "Une arme de pacte qui frappe avec le Charisme."),
    ("Pacte du grimoire", 1, None, "Un grimoire de tours et de rituels."),
    ("Décharge déchirante", 2, "tour", "+ Charisme aux dégâts de décharge occulte."),
    ("Décharge répulsive", 2, "tour", "Décharge occulte repousse la cible."),
    ("Enseignement des Premiers-Nés", 2, None, "Un don d'origine."),
    ("Lance occulte", 2, "tour", "Décharge occulte porte bien plus loin."),
    ("Mille visages", 2, None, "Déguisement à volonté."),
    ("Saut d'outre-monde", 2, None, "Saut à volonté."),
    ("Vigueur fiélonne", 2, None, "Simulacre de vie à volonté, au maximum."),
    ("Vision du diable", 2, None, "Vous voyez dans les ténèbres, même magiques."),
    ("Visions embrumées", 2, None, "Image silencieuse à volonté."),
    ("Frappe occulte", 5, "Pacte de la lame", "Un emplacement : dégâts de force et cible à "
                                              "terre."),
    ("Lame assoiffée", 5, "Pacte de la lame", "Une attaque de plus avec l'arme de pacte."),
    ("Maître des formes", 5, None, "Modification d'apparence à volonté."),
    ("Maître des ombres", 5, None, "Invisibilité dans l'ombre."),
    ("Pas aérien", 5, None, "Lévitation à volonté."),
    ("Perception transférée", 5, None, "Voyez par les yeux d'un allié."),
    ("Présent des profondeurs", 5, None, "Vous nagez et respirez sous l'eau."),
    ("Murmures de la tombe", 7, None, "Communication avec les morts à volonté."),
    ("Buveuse de vie", 9, "Pacte de la lame", "+1d6 dégâts et des soins avec l'arme de pacte."),
    ("Présent des sauveurs", 9, "Pacte du grimoire", "Une fois, tomber à 1 PV au lieu de 0."),
    ("Royaumes lointains", 9, None, "Œil du mage à volonté."),
    ("Lame dévorante", 12, "Lame assoiffée", "Deux attaques de plus avec l'arme de pacte."),
    ("Vision sorcière", 15, None, "Vision lucide sur 9 m."),
]

# ------------------------------------------------------------------ listes de sorts complètes

def _l(texte):
    return [s.strip() for s in texte.split(",") if s.strip()]


LISTES_COMPLETES = {
    "Barde": {
        2: _l("agrandissement/rapetissement, aide, amélioration de caractéristique, apaisement "
              "des émotions, bouche magique, cécité/surdité, déblocage, détection de "
              "l'invisibilité, détection des pensées, discours captivant, fracassement, image "
              "miroir, immobilisation de personne, invisibilité, localisation d'animaux ou de "
              "plantes, localisation d'objet, messager animal, métal brûlant, restauration "
              "partielle, silence, suggestion, zone de vérité"),
        3: _l("antidétection, clairvoyance, communication à distance, communication avec les "
              "morts, communication avec les plantes, croissance végétale, dissipation de la "
              "magie, don des langues, glyphe de garde, image majeure, lenteur, malédiction, "
              "mot de guérison de groupe, motif hypnotique, nuage nauséabond, petite hutte, "
              "terreur"),
        4: _l("assassin imaginaire, charme-monstre, compulsion, confusion, invisibilité "
              "suprême, liberté de mouvement, localisation de créature, porte dimensionnelle, "
              "métamorphose, terrain hallucinatoire"),
        5: _l("animation des objets, apparence trompeuse, cercle de téléportation, domination "
              "de personne, double illusoire, entrave planaire, éveil, immobilisation de "
              "monstre, lien télépathique, modification de mémoire, mythes et légendes, quête, "
              "rappel à la vie, restauration suprême, scrutation, soins de groupe, songe"),
        6: _l("danse irrésistible, festin des héros, illusion programmée, mauvais œil, "
              "orientation, protections et sceaux, suggestion de groupe, vision suprême"),
        7: _l("cage de force, embruns prismatiques, épée arcanique, forme éthérée, image "
              "projetée, manoir somptueux, mirage, régénération, résurrection, symbole, "
              "téléportation"),
        8: _l("aliénation, aversion/attirance, bagou, domination de monstre, esprit "
              "impénétrable, mot de pouvoir étourdissant"),
        9: _l("métamorphose suprême, mot de pouvoir guérisseur, mot de pouvoir mortel, mur "
              "prismatique, prémonition"),
    },
    "Clerc": {
        2: _l("aide, amélioration de caractéristique, apaisement des émotions, arme "
              "spirituelle, augure, cécité/surdité, détection des pièges, doux repos, flamme "
              "éternelle, immobilisation de personne, lien de protection, localisation "
              "d'objet, prière de guérison, protection contre le poison, restauration "
              "partielle, silence, zone de vérité"),
        3: _l("animation des morts, cercle magique, clairvoyance, communication à distance, "
              "communication avec les morts, création de nourriture et d'eau, délivrance des "
              "malédictions, dissipation de la magie, don des langues, esprits gardiens, "
              "fusion dans la pierre, glyphe de garde, lueur d'espoir, lumière du jour, "
              "malédiction, marche sur l'onde, mot de guérison de groupe, protection contre "
              "l'énergie, retour à la vie"),
        4: _l("aura de vie, bannissement, contrôle de l'eau, divination, façonnage de la "
              "pierre, gardien de la foi, liberté de mouvement, localisation de créature, "
              "protection contre la mort"),
        5: _l("colonne de flamme, communion, contagion, dissipation du mal et du bien, entrave "
              "planaire, fléau d'insectes, mythes et légendes, quête, rappel à la vie, "
              "restauration suprême, sanctification, scrutation, soins de groupe"),
        6: _l("allié planaire, barrière de lames, contamination, création de mort-vivant, "
              "festin des héros, guérison, interdiction, mot de retour, orientation, rayon de "
              "soleil, vision suprême"),
        7: _l("changement de plan, forme éthérée, invocation de céleste, parole divine, "
              "régénération, résurrection, symbole, tempête de feu"),
        8: _l("aura sacrée, champ antimagie, contrôle du climat, éclat du soleil, tremblement "
              "de terre"),
        9: _l("guérison de groupe, mot de pouvoir guérisseur, portail, projection astrale, "
              "résurrection suprême"),
    },
    "Druide": {
        2: _l("agrandissement/rapetissement, aide, amélioration de caractéristique, augure, "
              "bourrasque, croissance d'épines, détection des pièges, peau d'écorce, flamme "
              "éternelle, immobilisation de personne, lame de feu, localisation d'animaux ou "
              "de plantes, localisation d'objet, messager animal, métal brûlant, passage sans "
              "trace, protection contre le poison, rayon de lune, restauration partielle, "
              "sphère de feu, vision dans le noir"),
        3: _l("appel de la foudre, communication avec les plantes, croissance végétale, "
              "dissipation de la magie, fusion dans la pierre, invocation d'animaux, lumière "
              "du jour, marche sur l'onde, mur de vent, protection contre l'énergie, "
              "respiration aquatique, retour à la vie, tempête de neige"),
        4: _l("bouclier de feu, charme-monstre, confusion, contrôle de l'eau, divination, "
              "domination de bête, façonnage de la pierre, flétrissement, insecte géant, "
              "invocation d'élémentaires mineurs, invocation d'êtres sylvestres, liberté de "
              "mouvement, localisation de créature, métamorphose, mur de feu, peau de pierre, "
              "tempête de grêle, terrain hallucinatoire"),
        5: _l("communion avec la nature, cône de froid, contagion, coquille antivie, entrave "
              "planaire, éveil, fléau d'insectes, invocation d'élémentaire, mur de pierre, "
              "passage par les arbres, quête, réincarnation, restauration suprême, "
              "scrutation, soins de groupe"),
        6: _l("festin des héros, glissement de terrain, guérison, invocation de fée, mur "
              "d'épines, orientation, pétrification, rayon de soleil, vent divin, voie "
              "végétale"),
        7: _l("changement de plan, inversion de la gravité, mirage, régénération, symbole, "
              "tempête de feu"),
        8: _l("aliénation, aversion/attirance, contrôle du climat, éclat du soleil, "
              "métamorphose animale, nuage incendiaire, tremblement de terre, tsunami"),
        9: _l("changement de forme, prémonition, résurrection suprême, tempête vengeresse"),
    },
    "Ensorceleur": {
        2: _l("agrandissement/rapetissement, amélioration de caractéristique, arme magique, "
              "bourrasque, cécité/surdité, déblocage, détection de l'invisibilité, détection "
              "des pensées, flou, foulée brumeuse, fracassement, image miroir, immobilisation "
              "de personne, invisibilité, lame de feu, lévitation, modification d'apparence, "
              "pattes d'araignée, rayon ardent, souffle du dragon, sphère de feu, suggestion, "
              "ténèbres, toile d'araignée, vision dans le noir"),
        3: _l("boule de feu, caresse du vampire, clignotement, clairvoyance, contresort, "
              "dissipation de la magie, don des langues, éclair, forme gazeuse, hâte, image "
              "majeure, lenteur, lumière du jour, marche sur l'onde, motif hypnotique, nuage "
              "nauséabond, protection contre l'énergie, respiration aquatique, tempête de "
              "neige, terreur, vol"),
        4: _l("bannissement, bouclier de feu, charme-monstre, confusion, domination de bête, "
              "flétrissement, invisibilité suprême, métamorphose, mur de feu, peau de pierre, "
              "porte dimensionnelle, sphère de vitriol, tempête de grêle"),
        5: _l("animation des objets, apparence trompeuse, brume mortelle, cercle de "
              "téléportation, cône de froid, création, domination de personne, fléau "
              "d'insectes, immobilisation de monstre, main arcanique, mur de pierre, "
              "télékinésie"),
        6: _l("cercle de mort, chaîne d'éclairs, désintégration, glissement de terrain, globe "
              "d'invulnérabilité, mauvais œil, pétrification, rayon de soleil, sphère glacée, "
              "suggestion de groupe, vision suprême"),
        7: _l("boule de feu à retardement, changement de plan, doigt de mort, embruns "
              "prismatiques, forme éthérée, inversion de la gravité, téléportation, tempête "
              "de feu"),
        8: _l("demi-plan, domination de monstre, éclat du soleil, mot de pouvoir étourdissant, "
              "nuage incendiaire, tremblement de terre"),
        9: _l("arrêt du temps, mot de pouvoir mortel, nuée de météores, portail, souhait"),
    },
    "Magicien": {
        2: _l("agrandissement/rapetissement, amélioration de caractéristique, arme magique, "
              "augure, aura magique de l'arcaniste, bouche magique, bourrasque, "
              "cécité/surdité, corde enchantée, déblocage, détection de l'invisibilité, "
              "détection des pensées, doux repos, épine mentale, flamme éternelle, flèche "
              "acide, flou, foulée brumeuse, fracassement, image miroir, immobilisation de "
              "personne, invisibilité, lévitation, localisation d'objet, modification "
              "d'apparence, pattes d'araignée, rayon affaiblissant, rayon ardent, souffle du "
              "dragon, sphère de feu, suggestion, ténèbres, toile d'araignée, verrou magique, "
              "vision dans le noir"),
        3: _l("animation des morts, antidétection, boule de feu, caresse du vampire, cercle "
              "magique, clairvoyance, clignotement, communication à distance, communication "
              "avec les morts, contresort, délivrance des malédictions, dissipation de la "
              "magie, don des langues, éclair, forme gazeuse, glyphe de garde, hâte, image "
              "majeure, lenteur, malédiction, monture fantôme, motif hypnotique, nuage "
              "nauséabond, petite hutte, protection contre l'énergie, respiration aquatique, "
              "tempête de neige, terreur, vol"),
        4: _l("assassin imaginaire, bannissement, bouclier de feu, charme-monstre, chien de "
              "garde, coffre secret, confusion, contrôle de l'eau, divination, fabrication, "
              "façonnage de la pierre, flétrissement, invisibilité suprême, invocation "
              "d'élémentaires mineurs, localisation de créature, métamorphose, mur de feu, "
              "œil du mage, peau de pierre, porte dimensionnelle, sanctuaire privé, sphère de "
              "vitriol, sphère résiliente, tempête de grêle, tentacules noirs, terrain "
              "hallucinatoire"),
        5: _l("animation des objets, apparence trompeuse, brume mortelle, cercle de "
              "téléportation, cône de froid, contact avec les plans, convocation de dragon, "
              "création, domination de personne, double illusoire, entrave planaire, "
              "immobilisation de monstre, invocation d'élémentaire, lien télépathique, main "
              "arcanique, modification de mémoire, mur de force, mur de pierre, mythes et "
              "légendes, passe-muraille, quête, scrutation, songe, télékinésie"),
        6: _l("cercle de mort, chaîne d'éclairs, convocations instantanées, création de "
              "mort-vivant, danse irrésistible, désintégration, glissement de terrain, globe "
              "d'invulnérabilité, illusion programmée, mauvais œil, mur de glace, "
              "pétrification, possession, préméditation, protections et sceaux, rayon de "
              "soleil, sphère glacée, suggestion de groupe, vision suprême"),
        7: _l("boule de feu à retardement, cage de force, changement de plan, dissimulation "
              "suprême, doigt de mort, embruns prismatiques, épée arcanique, forme éthérée, "
              "image projetée, inversion de la gravité, manoir somptueux, mirage, simulacre, "
              "symbole, téléportation"),
        8: _l("aliénation, aversion/attirance, champ antimagie, clone, contrôle du climat, "
              "dédale, demi-plan, domination de monstre, éclat du soleil, esprit impénétrable, "
              "mot de pouvoir étourdissant, nuage incendiaire"),
        9: _l("arrêt du temps, changement de forme, emprisonnement, ennemi subconscient, "
              "métamorphose suprême, mot de pouvoir mortel, mur prismatique, nuée de "
              "météores, portail, prémonition, projection astrale, souhait"),
    },
    "Occultiste": {
        2: _l("discours captivant, épine mentale, foulée brumeuse, image miroir, "
              "immobilisation de personne, invisibilité, pattes d'araignée, rayon "
              "affaiblissant, suggestion, ténèbres"),
        3: _l("caresse du vampire, cercle magique, contresort, délivrance des malédictions, "
              "dissipation de la magie, don des langues, forme gazeuse, image majeure, motif "
              "hypnotique, terreur, vol"),
        4: _l("bannissement, charme-monstre, flétrissement, porte dimensionnelle, terrain "
              "hallucinatoire"),
        5: _l("cercle de téléportation, contact avec les plans, double illusoire, entrave "
              "planaire, immobilisation de monstre, scrutation, songe"),
        6: _l("cercle de mort, création de mort-vivant, mauvais œil, vision suprême"),
        7: _l("cage de force, changement de plan, doigt de mort, forme éthérée"),
        8: _l("aliénation, bagou, demi-plan, domination de monstre, mot de pouvoir "
              "étourdissant"),
        9: _l("emprisonnement, ennemi subconscient, métamorphose suprême, mot de pouvoir "
              "mortel, portail, prémonition, projection astrale"),
    },
    "Paladin": {
        2: _l("aide, appel de destrier, arme magique, châtiment de révélation, doux repos, "
              "lien de protection, localisation d'objet, prière de guérison, protection "
              "contre le poison, restauration partielle, zone de vérité"),
        3: _l("cercle magique, création de nourriture et d'eau, délivrance des malédictions, "
              "dissipation de la magie, lumière du jour, retour à la vie"),
        4: _l("aura de vie, bannissement, localisation de créature, protection contre la mort"),
        5: _l("dissipation du mal et du bien, quête, rappel à la vie, restauration suprême"),
    },
    "Rôdeur": {
        2: _l("aide, arme magique, bourrasque, croissance d'épines, amélioration de "
              "caractéristique, détection des pièges, localisation d'animaux ou de plantes, "
              "localisation d'objet, messager animal, passage sans trace, peau d'écorce, "
              "protection contre le poison, restauration partielle, silence, vision dans le "
              "noir"),
        3: _l("antidétection, communication avec les plantes, croissance végétale, "
              "dissipation de la magie, fusion dans la pierre, invocation d'animaux, lumière "
              "du jour, marche sur l'onde, mur de vent, protection contre l'énergie, "
              "respiration aquatique, retour à la vie"),
        4: _l("domination de bête, invocation d'êtres sylvestres, liberté de mouvement, "
              "localisation de créature, peau de pierre"),
        5: _l("communion avec la nature, passage par les arbres, restauration suprême"),
    },
}

# ------------------------------------------------------------------ effets des sorts en combat
# m : att (jet d'attaque), sauv (jet de sauvegarde), auto (touche toujours), soin, pvt (PV
# temporaires), etat (état sur sauvegarde ratée), buff (effet sur soi), chat (châtiment sur
# un coup réussi), zone (dégâts à chaque round), fuite (quitter le combat).
# d : dés ; t : type ; c : caractéristique de sauvegarde ; h : moitié si réussite ;
# p : dés en plus par niveau d'emplacement supérieur ; r : nombre de rayons ou projectiles ;
# e : état ; ty : types de créatures visés ; b : effet sur soi ; reac : réaction.

def E(**k):
    return k


EFFETS = {
    # sorts mineurs
    "trait de feu": E(m="att", d="1d10", t="feu"),
    "rayon de givre": E(m="att", d="1d8", t="froid"),
    "poigne électrique": E(m="att", d="1d8", t="foudre"),
    "contact glacial": E(m="att", d="1d10", t="nécrotiques"),
    "aspersion acide": E(m="sauv", c="DEX", d="1d6", t="acide"),
    "bouffée de poison": E(m="att", d="1d12", t="poison"),
    "éruption ensorcelée": E(m="att", d="1d8", t="force"),
    "décharge occulte": E(m="att", d="1d10", t="force", r="faisceaux"),
    "flamme sacrée": E(m="sauv", c="DEX", d="1d8", t="radiants"),
    "moquerie cruelle": E(m="sauv", c="SAG", d="1d6", t="psychiques"),
    "flammes": E(m="att", d="1d8", t="feu"),
    "poussière d'étoile": E(m="att", d="1d8", t="radiants"),
    # niveau 1
    "projectile magique": E(m="auto", d="1d4+1", t="force", r=3),
    "mains brûlantes": E(m="sauv", c="DEX", d="3d6", t="feu", h=1, p="1d6"),
    "vague tonnante": E(m="sauv", c="CON", d="2d8", t="tonnerre", h=1, p="1d8"),
    "orbe chromatique": E(m="att", d="3d8", t="feu", p="1d8"),
    "rayon empoisonné": E(m="att", d="2d8", t="poison", p="1d8"),
    "couteau de glace": E(m="att", d="1d10+2d6", t="froid", p="1d6"),
    "rayon traçant": E(m="att", d="4d6", t="radiants", p="1d6"),
    "blessure": E(m="sauv", c="CON", d="2d10", t="nécrotiques", h=1, p="1d10"),
    "murmures dissonants": E(m="sauv", c="SAG", d="3d6", t="psychiques", h=1, p="1d6"),
    "soins": E(m="soin", d="2d8", p="2d8"),
    "mot de guérison": E(m="soin", d="2d4", p="2d4"),
    "simulacre de vie": E(m="pvt", d="2d4+4", p="5"),
    "châtiment divin": E(m="chat", d="2d8", t="radiants", p="1d8"),
    "châtiment de fournaise": E(m="chat", d="1d6", t="feu", p="1d6"),
    "marque du chasseur": E(m="buff", b={"plus": "1d6", "plus_t": "force"}),
    "maléfice": E(m="buff", b={"plus": "1d6", "plus_t": "nécrotiques"}),
    "faveur divine": E(m="buff", b={"plus": "1d4", "plus_t": "radiants"}),
    "bénédiction": E(m="buff", b={"att": "1d4", "sauv": "1d4"}),
    "bouclier de la foi": E(m="buff", b={"ca": 2}),
    "armure du mage": E(m="buff", b={"ca_base": 13}),
    "héroïsme": E(m="buff", b={"pvt_tour": "mod"}),
    "bouclier": E(m="buff", b={"ca_round": 5}, reac=1),
    "représailles infernales": E(m="sauv", c="DEX", d="2d10", t="feu", h=1, p="1d10"),
    "sommeil": E(m="etat", c="SAG", e="endormi"),
    "enchevêtrement": E(m="etat", c="FOR", e="entravé"),
    "couleurs dansantes": E(m="etat", c="CON", e="aveuglé"),
    "graisse": E(m="etat", c="DEX", e="à terre"),
    "imprécation": E(m="etat", c="CHA", e="maudit"),
    "injonction": E(m="etat", c="SAG", e="neutralisé"),
    "fou rire": E(m="etat", c="SAG", e="neutralisé"),
    "lueurs féeriques": E(m="etat", c="DEX", e="illuminé"),
    "repli expéditif": E(m="fuite"),
    # niveau 2
    "rayon ardent": E(m="att", d="2d6", t="feu", r=3),
    "fracassement": E(m="sauv", c="CON", d="3d8", t="tonnerre", h=1, p="1d8"),
    "flèche acide": E(m="att", d="6d4", t="acide", p="2d4"),
    "épine mentale": E(m="sauv", c="SAG", d="3d8", t="psychiques", h=1, p="1d8"),
    "arme spirituelle": E(m="zone", d="1d8", t="force", att=1, p="1d8"),
    "souffle du dragon": E(m="sauv", c="DEX", d="3d6", t="feu", h=1, p="1d6"),
    "sphère de feu": E(m="zone", c="DEX", d="2d6", t="feu", h=1, p="1d6"),
    "rayon de lune": E(m="zone", c="CON", d="2d10", t="radiants", h=1, p="1d10"),
    "lame de feu": E(m="zone", d="3d6", t="feu", att=1, p="1d6"),
    "métal brûlant": E(m="zone", d="2d8", t="feu", p="1d8"),
    "immobilisation de personne": E(m="etat", c="SAG", e="paralysé", ty=["humanoïde"]),
    "cécité/surdité": E(m="etat", c="CON", e="aveuglé"),
    "toile d'araignée": E(m="etat", c="DEX", e="entravé"),
    "rayon affaiblissant": E(m="etat", c="CON", e="affaibli"),
    "flou": E(m="buff", b={"flou": 1}),
    "image miroir": E(m="buff", b={"images": 3}),
    "peau d'écorce": E(m="buff", b={"ca_min": 17}),
    "arme magique": E(m="buff", b={"arme": 1}),
    "aide": E(m="soin", d="5", p="5"),
    "prière de guérison": E(m="soin", d="2d8", p="1d8"),
    "foulée brumeuse": E(m="fuite"),
    "invisibilité": E(m="fuite"),
    # niveau 3
    "boule de feu": E(m="sauv", c="DEX", d="8d6", t="feu", h=1, p="1d6"),
    "éclair": E(m="sauv", c="DEX", d="8d6", t="foudre", h=1, p="1d6"),
    "esprits gardiens": E(m="zone", c="SAG", d="3d8", t="radiants", h=1, p="1d8"),
    "caresse du vampire": E(m="att", d="3d6", t="nécrotiques", p="1d6", vol=1),
    "appel de la foudre": E(m="zone", c="DEX", d="3d10", t="foudre", h=1, p="1d10"),
    "hâte": E(m="buff", b={"ca": 2, "attaques": 1}),
    "lenteur": E(m="etat", c="SAG", e="ralenti"),
    "terreur": E(m="etat", c="SAG", e="effrayé"),
    "motif hypnotique": E(m="etat", c="SAG", e="neutralisé"),
    "nuage nauséabond": E(m="etat", c="CON", e="neutralisé"),
    "mot de guérison de groupe": E(m="soin", d="2d4", p="1d4"),
    "clignotement": E(m="buff", b={"flou": 1}),
    "vol": E(m="fuite"),
    "forme gazeuse": E(m="fuite"),
    # niveau 4
    "tempête de grêle": E(m="sauv", c="DEX", d="2d10+4d6", t="froid", h=1, p="1d10"),
    "flétrissement": E(m="sauv", c="CON", d="8d8", t="nécrotiques", h=1, p="1d8"),
    "mur de feu": E(m="sauv", c="DEX", d="5d8", t="feu", h=1, p="1d8"),
    "sphère de vitriol": E(m="sauv", c="DEX", d="10d4", t="acide", h=1, p="2d4"),
    "tentacules noirs": E(m="zone", c="FOR", d="3d6", t="contondants", h=0),
    "assassin imaginaire": E(m="zone", c="SAG", d="4d10", t="psychiques", h=1, p="1d10"),
    "bannissement": E(m="etat", c="CHA", e="banni"),
    "métamorphose": E(m="etat", c="SAG", e="banni"),
    "confusion": E(m="etat", c="SAG", e="neutralisé"),
    "peau de pierre": E(m="buff", b={"resist": ["contondants", "perforants", "tranchants"]}),
    "invisibilité suprême": E(m="buff", b={"avantage": 1, "flou": 1}),
    "bouclier de feu": E(m="buff", b={"riposte": "2d8"}),
    "porte dimensionnelle": E(m="fuite"),
    # niveau 5
    "cône de froid": E(m="sauv", c="CON", d="8d8", t="froid", h=1, p="1d8"),
    "colonne de flamme": E(m="sauv", c="DEX", d="10d6", t="radiants", h=1, p="1d6"),
    "fléau d'insectes": E(m="zone", c="CON", d="4d10", t="perforants", h=1, p="1d10"),
    "brume mortelle": E(m="zone", c="CON", d="5d8", t="poison", h=1, p="1d8"),
    "main arcanique": E(m="zone", d="5d8", t="force", att=1, p="2d8"),
    "immobilisation de monstre": E(m="etat", c="SAG", e="paralysé"),
    "domination de personne": E(m="etat", c="SAG", e="banni", ty=["humanoïde"]),
    "soins de groupe": E(m="soin", d="5d8", p="1d8"),
    # niveau 6
    "désintégration": E(m="sauv", c="DEX", d="10d6+40", t="force", h=0, p="3d6"),
    "chaîne d'éclairs": E(m="sauv", c="DEX", d="10d8", t="foudre", h=1),
    "cercle de mort": E(m="sauv", c="CON", d="8d8", t="nécrotiques", h=1, p="2d8"),
    "rayon de soleil": E(m="sauv", c="CON", d="6d8", t="radiants", h=1),
    "barrière de lames": E(m="zone", c="DEX", d="6d10", t="tranchants", h=1),
    "contamination": E(m="sauv", c="CON", d="14d6", t="nécrotiques", h=1),
    "sphère glacée": E(m="sauv", c="CON", d="10d6", t="froid", h=1, p="1d6"),
    "mauvais œil": E(m="etat", c="SAG", e="endormi"),
    "guérison": E(m="soin", d="70", p="10"),
    # niveau 7
    "doigt de mort": E(m="sauv", c="CON", d="7d8+30", t="nécrotiques", h=1),
    "tempête de feu": E(m="sauv", c="DEX", d="7d10", t="feu", h=1),
    "boule de feu à retardement": E(m="sauv", c="DEX", d="12d6", t="feu", h=1, p="1d6"),
    "embruns prismatiques": E(m="sauv", c="DEX", d="12d6", t="feu", h=1),
    "épée arcanique": E(m="zone", d="4d12", t="force", att=1),
    "parole divine": E(m="etat", c="CHA", e="banni"),
    "régénération": E(m="soin", d="4d8+15"),
    # niveau 8
    "éclat du soleil": E(m="sauv", c="CON", d="12d6", t="radiants", h=1),
    "nuage incendiaire": E(m="zone", c="DEX", d="10d8", t="feu", h=1),
    "mot de pouvoir étourdissant": E(m="etat", e="étourdi", pv_max=150),
    "domination de monstre": E(m="etat", c="SAG", e="banni"),
    "dédale": E(m="etat", e="banni", pv_max=999),
    # niveau 9
    "nuée de météores": E(m="sauv", c="DEX", d="40d6", t="feu", h=1),
    "mot de pouvoir mortel": E(m="etat", e="mort", pv_max=100),
    "tempête vengeresse": E(m="zone", c="CON", d="10d6", t="foudre", h=1),
    "guérison de groupe": E(m="soin", d="700"),
    "mot de pouvoir guérisseur": E(m="soin", d="700"),
    "prémonition": E(m="buff", b={"avantage": 1, "flou": 1}),
    "arrêt du temps": E(m="buff", b={"attaques": 2}),
    "souhait": E(m="soin", d="700"),
}

EVOCATIONS = {"trait de feu", "rayon de givre", "poigne électrique", "projectile magique",
              "mains brûlantes", "vague tonnante", "orbe chromatique", "rayon ardent",
              "fracassement", "boule de feu", "éclair", "tempête de grêle", "mur de feu",
              "sphère de vitriol", "cône de froid", "main arcanique", "chaîne d'éclairs",
              "sphère glacée", "boule de feu à retardement", "épée arcanique", "éclat du soleil",
              "nuée de météores", "flèche acide", "lumière"}
SOINS = {"soins", "mot de guérison", "prière de guérison", "mot de guérison de groupe",
         "soins de groupe", "guérison", "régénération", "guérison de groupe",
         "mot de pouvoir guérisseur", "aide"}

UTILES = {  # description courte des sorts sans effet de combat (niveaux 2 et plus)
    "agrandissement/rapetissement": "Agrandit ou rapetisse une créature ou un objet.",
    "amélioration de caractéristique": "Avantage aux tests d'une caractéristique.",
    "apaisement des émotions": "Calme les esprits échauffés.",
    "bouche magique": "Un message déclenché plus tard.",
    "déblocage": "Ouvre une serrure ou une porte bloquée.",
    "détection de l'invisibilité": "Révèle l'invisible.",
    "détection des pensées": "Lit les pensées de surface.",
    "discours captivant": "Captive une foule.",
    "localisation d'animaux ou de plantes": "Trouve une espèce proche.",
    "localisation d'objet": "Sent la direction d'un objet connu.",
    "messager animal": "Un animal porte votre message.",
    "restauration partielle": "Soigne une maladie ou un état.",
    "silence": "Une zone de silence absolu.",
    "suggestion": "Une suggestion magique raisonnable.",
    "zone de vérité": "Personne ne peut y mentir.",
    "augure": "Présage d'une action : bien ou mal ?",
    "détection des pièges": "Sent les pièges proches.",
    "doux repos": "Préserve un corps.",
    "flamme éternelle": "Une flamme qui ne s'éteint jamais.",
    "lien de protection": "Partage les blessures d'un allié.",
    "protection contre le poison": "Résiste au poison.",
    "bourrasque": "Un vent violent repousse tout.",
    "croissance d'épines": "Le sol se hérisse d'épines.",
    "passage sans trace": "Discrétion surnaturelle.",
    "vision dans le noir": "Voir dans le noir.",
    "lévitation": "Fait flotter une créature.",
    "modification d'apparence": "Change votre apparence.",
    "pattes d'araignée": "Marcher sur les murs.",
    "ténèbres": "Des ténèbres magiques.",
    "aura magique de l'arcaniste": "Masque l'aura d'un objet.",
    "corde enchantée": "Une cachette extradimensionnelle.",
    "verrou magique": "Verrouille une porte par magie.",
    "appel de destrier": "Un destrier fidèle.",
    "châtiment de révélation": "Votre coup révèle l'invisible.",
    "antidétection": "Protège de la divination.",
    "clairvoyance": "Voir ou entendre au loin.",
    "communication à distance": "Un message par-delà les lieues.",
    "communication avec les morts": "Interroger un cadavre.",
    "communication avec les plantes": "Parler aux plantes.",
    "croissance végétale": "Fait pousser la végétation.",
    "dissipation de la magie": "Met fin à un sort.",
    "don des langues": "Comprendre toutes les langues.",
    "glyphe de garde": "Un piège magique gravé.",
    "image majeure": "Une illusion avec sons et odeurs.",
    "malédiction": "Maudit une créature.",
    "petite hutte": "Un dôme protecteur pour la nuit.",
    "animation des morts": "Relève un squelette ou un zombi.",
    "cercle magique": "Un cercle contre une sorte de créatures.",
    "contresort": "Interrompt un sort ennemi.",
    "monture fantôme": "Un cheval magique.",
    "protection contre l'énergie": "Résistance à un type de dégâts.",
    "respiration aquatique": "Respirer sous l'eau.",
    "tempête de neige": "Grésil et verglas.",
    "création de nourriture et d'eau": "Nourrit un groupe.",
    "délivrance des malédictions": "Lève une malédiction.",
    "fusion dans la pierre": "Se fondre dans la roche.",
    "lueur d'espoir": "Avantage aux sauvegardes de Sagesse.",
    "lumière du jour": "Une lumière éclatante.",
    "marche sur l'onde": "Marcher sur l'eau.",
    "retour à la vie": "Ramène un mort récent.",
    "invocation d'animaux": "Des esprits animaux combattent.",
    "mur de vent": "Un mur de vent.",
}


def description_sort(nom):
    """Résumé d'un sort : description d'effet calculée ou texte court."""
    e = EFFETS.get(nom)
    if not e:
        return UTILES.get(nom, "Sort utilitaire (hors combat).")
    m = e["m"]
    if m == "att":
        r = e.get("r")
        txt = "Attaque de sort : %s %s" % (e["d"], e["t"])
        if r == "faisceaux":
            txt += ", un faisceau de plus aux niveaux 5, 11 et 17"
        elif r:
            txt = "%d attaques de sort : %s %s chacune" % (r, e["d"], e["t"])
        return txt + "."
    if m == "sauv":
        return "Sauvegarde de %s : %s %s%s." % (NOMS_COURTS[e["c"]], e["d"], e["t"],
                                                ", moitié si réussie" if e.get("h") else "")
    if m == "auto":
        return "%d projectiles qui touchent toujours : %s %s chacun." % (e["r"], e["d"], e["t"])
    if m == "soin":
        return "Rend %s PV + votre modificateur." % e["d"]
    if m == "pvt":
        return "%s PV temporaires." % e["d"]
    if m == "chat":
        return "Sur un coup réussi : +%s %s." % (e["d"], e["t"])
    if m == "zone":
        if e.get("att"):
            return "Attaque chaque round : %s %s." % (e["d"], e["t"])
        if e.get("c"):
            return "Chaque round, sauvegarde de %s : %s %s." % (NOMS_COURTS[e["c"]], e["d"],
                                                                e["t"])
        return "Chaque round : %s %s." % (e["d"], e["t"])
    if m == "etat":
        if e.get("pv_max"):
            return "Une cible de %d PV ou moins : %s." % (e["pv_max"], e["e"])
        return "Sauvegarde de %s ou la cible est %s." % (NOMS_COURTS[e["c"]], e["e"])
    if m == "fuite":
        return "Vous permet de vous échapper d'un combat."
    if m == "buff":
        return UTILES.get(nom, "Vous renforce pour le combat.")
    return "Sort."


NOMS_COURTS = {"FOR": "Force", "DEX": "Dextérité", "CON": "Constitution",
               "INT": "Intelligence", "SAG": "Sagesse", "CHA": "Charisme"}
