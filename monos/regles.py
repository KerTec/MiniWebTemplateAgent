"""Règles du personnage de niveau 1, d'après le SRD 5.2.1 en français.

This work includes material from the System Reference Document 5.2.1 ("SRD 5.2.1")
by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1
is licensed under the Creative Commons Attribution 4.0 International License, available
at https://creativecommons.org/licenses/by/4.0/legalcode.

Les termes suivent le SRD 5.2.1 français ; les descriptions sont des résumés libres.
"""
import random
import unicodedata

MAITRISE = 2  # bonus de maîtrise au niveau 1
FACTEUR_PV = 2.0  # mode solo : multiplicateur des points de vie du héros
CARAC = ["FOR", "DEX", "CON", "INT", "SAG", "CHA"]
NOMS_CARAC = {"FOR": "Force", "DEX": "Dextérité", "CON": "Constitution",
              "INT": "Intelligence", "SAG": "Sagesse", "CHA": "Charisme"}
DESC_CARAC = {
    "FOR": "Puissance physique : Athlétisme, attaques au corps à corps, charges lourdes.",
    "DEX": "Agilité et réflexes : Acrobaties, Discrétion, Escamotage, armes à distance, CA et "
           "Initiative.",
    "CON": "Endurance : points de vie et maintien de la concentration.",
    "INT": "Raisonnement et mémoire : Arcanes, Histoire, Investigation, Nature, Religion.",
    "SAG": "Perception et intuition : Dressage, Intuition, Médecine, Perception, Survie.",
    "CHA": "Présence et volonté : Intimidation, Persuasion, Représentation, Tromperie.",
}
COUTS = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}  # achat de points (27)

COMPETENCES = [
    ("Acrobaties", "DEX", "Garder l'équilibre, plonger, faire des cabrioles."),
    ("Arcanes", "INT", "Connaître les sorts, les objets magiques et les plans."),
    ("Athlétisme", "FOR", "Grimper, sauter, nager, lutter."),
    ("Discrétion", "DEX", "Se cacher et se déplacer sans bruit."),
    ("Dressage", "SAG", "Calmer, monter ou guider un animal."),
    ("Escamotage", "DEX", "Faire les poches, cacher un objet, tour de passe-passe."),
    ("Histoire", "INT", "Se souvenir des royaumes, des guerres et des légendes."),
    ("Intimidation", "CHA", "Impressionner ou menacer."),
    ("Intuition", "SAG", "Deviner les intentions et repérer un mensonge."),
    ("Investigation", "INT", "Chercher des indices et en tirer des déductions."),
    ("Médecine", "SAG", "Stabiliser un blessé, reconnaître une maladie."),
    ("Nature", "INT", "Connaître le terrain, les plantes et les bêtes."),
    ("Perception", "SAG", "Voir, entendre et repérer ce qui se cache."),
    ("Persuasion", "CHA", "Convaincre avec tact et bonne foi."),
    ("Religion", "INT", "Connaître les dieux, les rites et les cultes."),
    ("Représentation", "CHA", "Captiver un public : musique, danse, comédie."),
    ("Survie", "SAG", "Pister, s'orienter, trouver de quoi manger."),
    ("Tromperie", "CHA", "Mentir et bluffer de façon convaincante."),
]
CARAC_COMP = {n: c for n, c, _ in COMPETENCES}
DESC_COMP = {n: d for n, _, d in COMPETENCES}

OUTILS_ARTISAN = [
    "Matériel d'alchimiste", "Matériel de brasseur", "Matériel de calligraphe",
    "Matériel de peintre", "Outils de bricoleur", "Outils de cartographe",
    "Outils de charpentier", "Outils de cordonnier", "Outils de forgeron", "Outils de joaillier",
    "Outils de maçon", "Outils de menuisier", "Outils de potier", "Outils de souffleur de verre",
    "Outils de tanneur", "Outils de tisserand", "Ustensiles de cuisinier"]
INSTRUMENTS = ["Chalemie", "Cor", "Cornemuse", "Flûte", "Flûte de pan", "Luth", "Lyre",
               "Tambour", "Tympanon", "Viole"]
JEUX = ["Cartes à jouer", "Dés", "Échecs draconiques", "Jeu des dragons"]
AUTRES_OUTILS = ["Accessoires de déguisement", "Instruments de navigateur",
                 "Matériel d'empoisonneur", "Matériel d'herboriste", "Matériel de contrefaçon",
                 "Outils de voleur"]
TOUS_OUTILS = OUTILS_ARTISAN + AUTRES_OUTILS + INSTRUMENTS + JEUX

LANGUES = [  # langues standard (le Commun est toujours connu)
    ("Draconique", "langue des dragons et des drakéides"),
    ("Elfique", "langue des elfes"),
    ("Gigant", "langue des géants et des goliaths"),
    ("Gnome", "langue des gnomes"),
    ("Gobelin", "langue des gobelinoïdes"),
    ("Halfelin", "langue des halfelins"),
    ("Langue multiverselle des signes", "langue des signes comprise un peu partout"),
    ("Nain", "langue des nains"),
    ("Orc", "langue des orcs"),
]
LANGUES_RARES = [
    ("Abyssal", "langue des démons"), ("Céleste", "langue des célestes"),
    ("Commun des profondeurs", "langue des peuples souterrains"),
    ("Infernal", "langue des diables"), ("Primordial", "langue des élémentaires"),
    ("Profond", "langue des aberrations"), ("Sylvestre", "langue des fées"),
]

ALIGNEMENTS = [  # nom, ligne (bien→mal), colonne (loyal→chaotique), description
    ("Loyal Bon", 0, 0, "Fait ce qu'on attend d'une personne de bien, dans le respect des règles."),
    ("Neutre Bon", 0, 1, "Fait de son mieux pour aider les autres, selon les besoins."),
    ("Chaotique Bon", 0, 2, "Suit sa conscience, sans se soucier des attentes d'autrui."),
    ("Loyal Neutre", 1, 0, "Agit selon la loi, la tradition ou un code personnel."),
    ("Neutre", 1, 1, "Évite les extrêmes et agit selon ce qui semble le plus sensé."),
    ("Chaotique Neutre", 1, 2, "Suit ses envies et tient avant tout à sa liberté."),
    ("Loyal Mauvais", 2, 0, "Prend ce qu'il veut, méthodiquement, dans un cadre de règles."),
    ("Neutre Mauvais", 2, 1, "Fait tout ce qu'il peut tant qu'il n'en subit pas les conséquences."),
    ("Chaotique Mauvais", 2, 2, "Agit avec une violence arbitraire, au gré de sa cupidité."),
]

# ------------------------------------------------------------------ armes et armures

BOTTES = {
    "Coup double": "L'attaque supplémentaire d'une arme Légère se fait pendant l'action "
                   "Attaque (une fois par tour).",
    "Enchaînement": "Après un coup au corps à corps, attaquez une deuxième créature à "
                    "1,50 m de la première (une fois par tour).",
    "Écorchure": "Si l'attaque rate, la cible subit quand même des dégâts égaux à votre "
                 "modificateur.",
    "Ouverture": "Après avoir blessé une cible, vous avez l'avantage à votre prochaine "
                 "attaque contre elle.",
    "Poussée": "La cible touchée est repoussée de 3 m (taille G ou moins).",
    "Ralentissement": "La cible blessée perd 3 m de vitesse jusqu'à votre prochain tour.",
    "Renversement": "La cible touchée fait un JS de Constitution ou tombe À terre.",
    "Sape": "La cible touchée a le désavantage à sa prochaine attaque.",
}


def _arme(cat, genre, des, type_, props, botte):
    return {"cat": cat, "genre": genre, "des": des, "type": type_, "props": props, "botte": botte}


ARMES = {  # catégorie, corps à corps ou distance, dés, type, propriétés, botte
    "Bâton de combat": _arme("courante", "cac", "1d6", "contondants", ["Polyvalente (1d8)"], "Renversement"),
    "Dague": _arme("courante", "cac", "1d4", "perforants", ["Finesse", "Légère", "Lancer (6/18)"], "Coup double"),
    "Gourdin": _arme("courante", "cac", "1d4", "contondants", ["Légère"], "Ralentissement"),
    "Hachette": _arme("courante", "cac", "1d6", "tranchants", ["Légère", "Lancer (6/18)"], "Ouverture"),
    "Javeline": _arme("courante", "cac", "1d6", "perforants", ["Lancer (9/36)"], "Ralentissement"),
    "Lance": _arme("courante", "cac", "1d6", "perforants", ["Lancer (6/18)", "Polyvalente (1d8)"], "Sape"),
    "Marteau léger": _arme("courante", "cac", "1d4", "contondants", ["Légère", "Lancer (6/18)"], "Coup double"),
    "Masse d'armes": _arme("courante", "cac", "1d6", "contondants", [], "Sape"),
    "Massue": _arme("courante", "cac", "1d8", "contondants", ["Deux mains"], "Poussée"),
    "Serpe": _arme("courante", "cac", "1d4", "tranchants", ["Légère"], "Coup double"),
    "Arbalète légère": _arme("courante", "dist", "1d8", "perforants", ["Chargement", "Deux mains", "Munitions (24/96)"], "Ralentissement"),
    "Arc court": _arme("courante", "dist", "1d6", "perforants", ["Deux mains", "Munitions (24/96)"], "Ouverture"),
    "Fléchette": _arme("courante", "dist", "1d4", "perforants", ["Finesse", "Lancer (6/18)"], "Ouverture"),
    "Fronde": _arme("courante", "dist", "1d4", "contondants", ["Munitions (9/36)"], "Ralentissement"),
    "Cimeterre": _arme("guerre", "cac", "1d6", "tranchants", ["Finesse", "Légère"], "Coup double"),
    "Coutille": _arme("guerre", "cac", "1d10", "tranchants", ["Allonge", "Deux mains", "Lourde"], "Écorchure"),
    "Épée à deux mains": _arme("guerre", "cac", "2d6", "tranchants", ["Deux mains", "Lourde"], "Écorchure"),
    "Épée courte": _arme("guerre", "cac", "1d6", "perforants", ["Finesse", "Légère"], "Ouverture"),
    "Épée longue": _arme("guerre", "cac", "1d8", "tranchants", ["Polyvalente (1d10)"], "Sape"),
    "Fléau d'armes": _arme("guerre", "cac", "1d8", "contondants", [], "Sape"),
    "Fouet": _arme("guerre", "cac", "1d4", "tranchants", ["Allonge", "Finesse"], "Ralentissement"),
    "Hache à deux mains": _arme("guerre", "cac", "1d12", "tranchants", ["Deux mains", "Lourde"], "Enchaînement"),
    "Hache d'armes": _arme("guerre", "cac", "1d8", "tranchants", ["Polyvalente (1d10)"], "Renversement"),
    "Hallebarde": _arme("guerre", "cac", "1d10", "tranchants", ["Allonge", "Deux mains", "Lourde"], "Enchaînement"),
    "Lance d'arçon": _arme("guerre", "cac", "1d10", "perforants", ["Allonge", "Deux mains (sauf à cheval)", "Lourde"], "Renversement"),
    "Maillet d'armes": _arme("guerre", "cac", "2d6", "contondants", ["Deux mains", "Lourde"], "Renversement"),
    "Marteau de guerre": _arme("guerre", "cac", "1d8", "contondants", ["Polyvalente (1d10)"], "Poussée"),
    "Morgenstern": _arme("guerre", "cac", "1d8", "perforants", [], "Sape"),
    "Pic de guerre": _arme("guerre", "cac", "1d8", "perforants", ["Polyvalente (1d10)"], "Sape"),
    "Pique": _arme("guerre", "cac", "1d10", "perforants", ["Allonge", "Deux mains", "Lourde"], "Poussée"),
    "Rapière": _arme("guerre", "cac", "1d8", "perforants", ["Finesse"], "Ouverture"),
    "Trident": _arme("guerre", "cac", "1d8", "perforants", ["Lancer (6/18)", "Polyvalente (1d10)"], "Renversement"),
    "Arbalète de poing": _arme("guerre", "dist", "1d6", "perforants", ["Chargement", "Légère", "Munitions (9/36)"], "Ouverture"),
    "Arbalète lourde": _arme("guerre", "dist", "1d10", "perforants", ["Chargement", "Deux mains", "Lourde", "Munitions (30/120)"], "Poussée"),
    "Arc long": _arme("guerre", "dist", "1d8", "perforants", ["Deux mains", "Lourde", "Munitions (45/180)"], "Ralentissement"),
    "Mousquet": _arme("guerre", "dist", "1d12", "perforants", ["Chargement", "Deux mains", "Munitions (12/36)"], "Ralentissement"),
    "Pistolet": _arme("guerre", "dist", "1d10", "perforants", ["Chargement", "Munitions (9/27)"], "Ouverture"),
    "Sarbacane": _arme("guerre", "dist", "1", "perforant", ["Chargement", "Munitions (7,50/30)"], "Ouverture"),
}
ARMURES = {  # CA de base, catégorie, plafond de Dextérité, Force requise
    "Armure de cuir": (11, "légère", 99, 0),
    "Armure de cuir clouté": (12, "légère", 99, 0),
    "Chemise de mailles": (13, "intermédiaire", 2, 0),
    "Cotte de mailles": (16, "lourde", 0, 13),
}
CATEGORIES_ARMURES = {"légère": "légères", "intermédiaire": "intermédiaires", "lourde": "lourdes"}

# ------------------------------------------------------------------ sorts


def _s(niv, desc, *tags):
    return {"niv": niv, "desc": desc, "tags": list(tags)}


SORTS = {
    # tours de magie
    "aspersion acide": _s(0, "Une bulle d'acide éclate à 18 m : 1d6 dégâts d'acide dans une "
                             "sphère de 1,50 m (JS de Dextérité)."),
    "assistance": _s(0, "Une créature touchée ajoute 1d4 à ses tests d'une compétence choisie.",
                     "concentration"),
    "bouffée de poison": _s(0, "Attaque de sort à 9 m : 1d12 dégâts de poison."),
    "contact glacial": _s(0, "Attaque de sort au toucher : 1d10 dégâts nécrotiques ; la cible ne "
                             "peut pas récupérer de PV jusqu'à votre prochain tour."),
    "coup au but": _s(0, "Une attaque avec votre arme qui utilise votre caractéristique "
                         "d'incantation, avec des dégâts radiants au choix."),
    "crosse des druides": _s(0, "Votre bâton ou gourdin inflige 1d8 et utilise votre "
                                "caractéristique d'incantation pendant 1 minute.", "action bonus"),
    "décharge occulte": _s(0, "Un rayon crépitant à 36 m : 1d10 dégâts de force."),
    "druidisme": _s(0, "Petits prodiges de la nature : prédire le temps, faire éclore une "
                       "fleur, allumer une flamme."),
    "élémentalisme": _s(0, "Petits effets des éléments : souffle d'air, braises, gouttes d'eau "
                           "ou poussière modelée."),
    "éruption ensorcelée": _s(0, "Attaque de sort à 36 m : 1d8 dégâts d'un type au choix ; chaque "
                                 "8 obtenu ajoute un dé."),
    "flamme sacrée": _s(0, "Une flamme radieuse frappe à 18 m : 1d8 dégâts radiants "
                           "(JS de Dextérité), sans tenir compte de l'abri."),
    "flammes": _s(0, "Une flamme éclaire dans votre main ; lancée à 18 m, elle inflige 1d8 "
                     "dégâts de feu."),
    "illusion mineure": _s(0, "Crée un son ou une image immobile illusoire."),
    "lumière": _s(0, "Un objet touché émet une vive lumière sur 6 m pendant 1 heure."),
    "lumières dansantes": _s(0, "Jusqu'à quatre lumières flottantes que vous déplacez.",
                             "concentration"),
    "main du mage": _s(0, "Une main spectrale manipule de petits objets jusqu'à 9 m."),
    "message": _s(0, "Vous chuchotez un message à une créature à 36 m, qui peut vous répondre."),
    "moquerie cruelle": _s(0, "Une insulte magique : 1d6 dégâts psychiques (JS de Sagesse) et "
                              "désavantage à sa prochaine attaque."),
    "poigne électrique": _s(0, "Attaque de sort au toucher : 1d8 dégâts de foudre ; la cible ne "
                               "peut pas prendre de réaction."),
    "poussière d'étoile": _s(0, "Attaque de sort à 18 m : 1d8 dégâts radiants ; la cible ne peut "
                                "plus être invisible."),
    "prestidigitation": _s(0, "Petits tours magiques : nettoyer, réchauffer, faire jaillir des "
                              "étincelles."),
    "rayon de givre": _s(0, "Attaque de sort à 18 m : 1d8 dégâts de froid et la cible perd 3 m "
                            "de vitesse."),
    "réparation": _s(0, "Répare une cassure ou une déchirure d'un objet."),
    "résistance": _s(0, "La créature touchée réduit de 1d4 les dégâts d'un type choisi.",
                     "concentration"),
    "stabilisation": _s(0, "Une créature à 0 PV devient stable."),
    "thaumaturgie": _s(0, "Prodiges mineurs : voix tonitruante, flammes qui vacillent, "
                          "tremblements."),
    "trait de feu": _s(0, "Attaque de sort à 36 m : 1d10 dégâts de feu."),
    # niveau 1
    "alarme": _s(1, "Une alarme mentale ou sonore vous prévient si quelqu'un entre dans la "
                    "zone (8 heures).", "rituel"),
    "amitié avec les animaux": _s(1, "Une bête devient votre amie pendant 24 heures "
                                     "(JS de Sagesse)."),
    "appel de familier": _s(1, "Un esprit familier (chat, chouette, crapaud...) vous sert "
                               "d'éclaireur.", "rituel"),
    "armure du mage": _s(1, "Sans armure, votre CA de base devient 13 + Dextérité pendant "
                            "8 heures."),
    "baies nourricières": _s(1, "Dix baies magiques : chacune rend 1 PV et nourrit pour la "
                                "journée."),
    "bénédiction": _s(1, "Jusqu'à trois créatures ajoutent 1d4 à leurs attaques et JS.",
                      "concentration"),
    "blessure": _s(1, "Au toucher : 2d10 dégâts nécrotiques (moitié si JS de Constitution "
                      "réussi)."),
    "bouclier": _s(1, "+5 à la CA jusqu'à votre prochain tour.", "réaction"),
    "bouclier de la foi": _s(1, "+2 à la CA d'une créature pendant 10 minutes.", "action bonus",
                             "concentration"),
    "charme-personne": _s(1, "Un humanoïde vous considère comme un ami pendant 1 heure "
                             "(JS de Sagesse)."),
    "châtiment de fournaise": _s(1, "Juste après un coup : +1d6 dégâts de feu, et la cible "
                                    "brûle tant qu'elle n'éteint pas les flammes.", "action bonus"),
    "châtiment divin": _s(1, "Juste après un coup : +2d8 dégâts radiants (plus contre les "
                             "fiélons et les morts-vivants).", "action bonus"),
    "communication avec les animaux": _s(1, "Vous parlez avec les bêtes pendant 10 minutes.",
                                         "rituel"),
    "compréhension des langues": _s(1, "Vous comprenez toute langue parlée ou écrite pendant "
                                       "1 heure.", "rituel"),
    "couleurs dansantes": _s(1, "Un cône de 4,50 m de couleurs : les créatures qui ratent un JS de "
                                "Constitution sont aveuglées."),
    "couteau de glace": _s(1, "Un éclat de glace : 1d10 dégâts perforants, puis 2d6 dégâts de "
                              "froid autour de la cible (JS de Dextérité)."),
    "création ou destruction d'eau": _s(1, "Crée ou fait disparaître de l'eau (environ "
                                           "40 litres)."),
    "déguisement": _s(1, "Vous changez d'apparence pendant 1 heure."),
    "détection de la magie": _s(1, "Vous percevez la magie à 9 m.", "rituel", "concentration"),
    "détection du mal et du bien": _s(1, "Vous percevez aberrations, célestes, élémentaires, "
                                         "fées, fiélons et morts-vivants à 9 m.", "concentration"),
    "détection du poison et des maladies": _s(1, "Vous percevez poisons et maladies à 9 m.",
                                              "rituel", "concentration"),
    "disque flottant": _s(1, "Un disque de force porte votre chargement et vous suit "
                             "(1 heure).", "rituel"),
    "enchevêtrement": _s(1, "Des plantes entravent les créatures dans un carré de 6 m "
                            "(JS de Force).", "concentration"),
    "faveur divine": _s(1, "Vos attaques avec une arme infligent +1d4 dégâts radiants pendant "
                           "1 minute.", "action bonus"),
    "feuille morte": _s(1, "Jusqu'à cinq créatures qui tombent descendent doucement.",
                        "réaction"),
    "fou rire": _s(1, "La cible est prise d'un fou rire : À terre et neutralisée "
                      "(JS de Sagesse).", "concentration"),
    "frappe piégeuse": _s(1, "Juste après un coup : des ronces entravent la cible "
                             "(JS de Force).", "action bonus", "concentration"),
    "graisse": _s(1, "Un carré de 3 m devient glissant : JS de Dextérité ou À terre."),
    "grande foulée": _s(1, "La vitesse d'une créature augmente de 3 m pendant 1 heure."),
    "héroïsme": _s(1, "Une créature ne peut pas être effrayée et gagne des PV temporaires à "
                      "chaque tour.", "concentration"),
    "identification": _s(1, "Vous découvrez les propriétés d'un objet magique.", "rituel"),
    "image silencieuse": _s(1, "Une image illusoire mobile, sans son, pendant 10 minutes.",
                            "concentration"),
    "imprécation": _s(1, "Jusqu'à trois créatures retirent 1d4 à leurs attaques et JS "
                         "(JS de Charisme).", "concentration"),
    "injonction": _s(1, "Un ordre d'un mot qu'une créature doit suivre (JS de Sagesse)."),
    "lueurs féeriques": _s(1, "Des lueurs révèlent les créatures, même invisibles : "
                              "avantage aux attaques contre elles.", "concentration"),
    "mains brûlantes": _s(1, "Un cône de flammes de 4,50 m : 3d6 dégâts de feu "
                             "(moitié si JS de Dextérité réussi)."),
    "maléfice": _s(1, "Vos coups infligent +1d6 dégâts nécrotiques à la cible maudite, qui a "
                      "le désavantage avec une caractéristique.", "action bonus", "concentration"),
    "marque du chasseur": _s(1, "Vos coups infligent +1d6 dégâts de force à la cible marquée, "
                                "que vous pistez plus facilement.", "action bonus",
                             "concentration"),
    "mot de guérison": _s(1, "Une créature à 18 m récupère 2d4 PV + votre modificateur.",
                          "action bonus"),
    "murmures dissonants": _s(1, "3d6 dégâts psychiques (JS de Sagesse) ; la cible doit "
                                 "s'éloigner de vous."),
    "nappe de brouillard": _s(1, "Une sphère de brouillard de 6 m de rayon masque la vue.",
                              "concentration"),
    "orbe chromatique": _s(1, "Attaque de sort : 3d8 dégâts d'un type au choix ; l'orbe peut "
                              "rebondir sur une autre cible."),
    "projectile magique": _s(1, "Trois fléchettes de force qui touchent toujours : 1d4 + 1 "
                                "chacune."),
    "protection contre le mal et le bien": _s(1, "Protège une créature contre aberrations, "
                                                 "célestes, élémentaires, fées, fiélons et "
                                                 "morts-vivants.", "concentration"),
    "purification de la nourriture et de l'eau": _s(1, "Rend sains la nourriture et l'eau "
                                                       "dans une petite zone.", "rituel"),
    "rayon empoisonné": _s(1, "Attaque de sort à 18 m : 2d8 dégâts de poison et la cible est "
                              "empoisonnée."),
    "rayon traçant": _s(1, "Attaque de sort à 36 m : 4d6 dégâts radiants et avantage à la "
                           "prochaine attaque contre la cible."),
    "repli expéditif": _s(1, "Vous pouvez Foncer par une action bonus pendant 10 minutes.",
                          "action bonus", "concentration"),
    "sanctuaire": _s(1, "Les ennemis doivent réussir un JS de Sagesse pour attaquer la "
                        "créature protégée.", "action bonus"),
    "saut": _s(1, "Une créature fait des bonds prodigieux pendant 1 minute."),
    "serviteur invisible": _s(1, "Une force invisible accomplit des tâches simples pendant "
                                 "1 heure.", "rituel"),
    "simulacre de vie": _s(1, "Vous gagnez 2d4 + 4 PV temporaires."),
    "soins": _s(1, "Une créature touchée récupère 2d8 PV + votre modificateur."),
    "sommeil": _s(1, "Les créatures proches d'un point visé qui ratent un JS de Sagesse "
                     "s'endorment.", "concentration"),
    "texte illusoire": _s(1, "Un message que seules les personnes de votre choix peuvent "
                             "lire.", "rituel"),
    "vague tonnante": _s(1, "Un cube de 4,50 m : 2d8 dégâts de tonnerre et les créatures sont "
                            "repoussées de 3 m (JS de Constitution)."),
}

LISTES = {
    "Barde": (["coup au but", "illusion mineure", "lumière", "lumières dansantes", "main du mage",
               "message", "moquerie cruelle", "poussière d'étoile", "prestidigitation",
               "réparation"],
              ["amitié avec les animaux", "charme-personne", "communication avec les animaux",
               "compréhension des langues", "couleurs dansantes", "déguisement",
               "détection de la magie", "feuille morte", "fou rire", "grande foulée",
               "héroïsme", "identification", "image silencieuse", "imprécation", "injonction",
               "lueurs féeriques", "mot de guérison", "murmures dissonants",
               "serviteur invisible", "soins", "sommeil", "texte illusoire",
               "vague tonnante"]),
    "Clerc": (["assistance", "flamme sacrée", "lumière", "réparation", "résistance",
               "stabilisation", "thaumaturgie"],
              ["bénédiction", "blessure", "bouclier de la foi", "création ou destruction d'eau",
               "détection de la magie", "détection du mal et du bien",
               "détection du poison et des maladies", "imprécation", "injonction",
               "mot de guérison", "protection contre le mal et le bien",
               "purification de la nourriture et de l'eau", "rayon traçant", "sanctuaire",
               "soins"]),
    "Druide": (["assistance", "bouffée de poison", "crosse des druides", "druidisme",
                "élémentalisme", "flammes", "message", "poussière d'étoile", "réparation",
                "résistance", "stabilisation"],
               ["amitié avec les animaux", "baies nourricières", "charme-personne",
                "communication avec les animaux", "couteau de glace",
                "création ou destruction d'eau", "détection de la magie",
                "détection du poison et des maladies", "enchevêtrement", "grande foulée",
                "lueurs féeriques", "mot de guérison", "nappe de brouillard",
                "protection contre le mal et le bien",
                "purification de la nourriture et de l'eau", "saut", "soins",
                "vague tonnante"]),
    "Ensorceleur": (["aspersion acide", "bouffée de poison", "contact glacial", "coup au but",
                     "élémentalisme", "éruption ensorcelée", "illusion mineure", "lumière",
                     "lumières dansantes", "main du mage", "message", "poigne électrique",
                     "prestidigitation", "rayon de givre", "réparation", "trait de feu"],
                    ["armure du mage", "bouclier", "charme-personne",
                     "compréhension des langues", "couleurs dansantes", "couteau de glace",
                     "déguisement", "détection de la magie", "feuille morte", "graisse",
                     "image silencieuse", "mains brûlantes", "nappe de brouillard",
                     "orbe chromatique", "projectile magique", "rayon empoisonné",
                     "repli expéditif", "saut", "simulacre de vie", "sommeil",
                     "vague tonnante"]),
    "Magicien": (["aspersion acide", "bouffée de poison", "contact glacial", "coup au but",
                  "élémentalisme", "illusion mineure", "lumière", "lumières dansantes",
                  "main du mage", "message", "poigne électrique", "prestidigitation",
                  "rayon de givre", "réparation", "trait de feu"],
                 ["alarme", "appel de familier", "armure du mage", "bouclier", "charme-personne",
                  "compréhension des langues", "couleurs dansantes", "couteau de glace",
                  "déguisement", "détection de la magie", "disque flottant", "feuille morte",
                  "fou rire", "graisse", "grande foulée", "identification",
                  "image silencieuse", "mains brûlantes", "nappe de brouillard",
                  "orbe chromatique", "projectile magique",
                  "protection contre le mal et le bien", "rayon empoisonné",
                  "repli expéditif", "saut", "serviteur invisible", "simulacre de vie",
                  "sommeil", "texte illusoire", "vague tonnante"]),
    "Occultiste": (["bouffée de poison", "contact glacial", "coup au but", "décharge occulte",
                    "illusion mineure", "main du mage", "prestidigitation"],
                   ["charme-personne", "communication avec les animaux",
                    "compréhension des langues", "détection de la magie", "fou rire",
                    "imprécation", "maléfice", "protection contre le mal et le bien",
                    "repli expéditif", "représailles infernales", "serviteur invisible",
                    "texte illusoire"]),
    "Paladin": ([], ["bénédiction", "bouclier de la foi", "châtiment de fournaise",
                     "châtiment divin", "détection de la magie", "détection du mal et du bien",
                     "détection du poison et des maladies", "faveur divine", "héroïsme",
                     "injonction", "protection contre le mal et le bien",
                     "purification de la nourriture et de l'eau", "soins"]),
    "Rôdeur": ([], ["alarme", "amitié avec les animaux", "baies nourricières",
                    "communication avec les animaux", "détection de la magie",
                    "détection du poison et des maladies", "enchevêtrement",
                    "frappe piégeuse", "grande foulée", "marque du chasseur",
                    "nappe de brouillard", "saut", "soins"]),
}
SORTS["représailles infernales"] = _s(1, "Quand on vous blesse : 2d10 dégâts de feu à "
                                         "l'agresseur (moitié si JS de Dextérité réussi).",
                                      "réaction")
def cle_tri(texte):
    return unicodedata.normalize("NFD", texte).encode("ascii", "ignore").decode().lower()


TOUS_TOURS = sorted(set(t for tours, _ in LISTES.values() for t in tours), key=cle_tri)
RITUELS_1 = sorted((n for n, s in SORTS.items() if s["niv"] == 1 and "rituel" in s["tags"]),
                   key=cle_tri)

# ------------------------------------------------------------------ dons et aptitudes

DONS = {
    "Vigilant": "Ajoutez votre bonus de maîtrise à l'Initiative ; juste après le jet, vous "
                "pouvez échanger votre Initiative avec un allié consentant.",
    "Initié à la magie": "Deux tours de magie et un sort de niveau 1 d'une liste (Clerc, "
                         "Druide ou Magicien). Le sort se lance une fois gratuitement par repos "
                         "long.",
    "Sauvagerie martiale": "Une fois par tour, quand vous touchez avec une arme, lancez deux "
                           "fois les dés de dégâts et gardez le meilleur résultat.",
    "Doué": "Maîtrise de trois compétences ou outils de votre choix.",
}
STYLES = {
    "Archerie": "+2 aux jets d'attaque avec les armes à distance.",
    "Armes à deux mains": "Avec une arme de corps à corps tenue à deux mains, les 1 et 2 aux "
                          "dés de dégâts comptent comme des 3.",
    "Combat à deux armes": "Ajoutez votre modificateur aux dégâts de l'attaque supplémentaire "
                           "d'une arme Légère.",
    "Défense": "+1 à la CA quand vous portez une armure.",
}
MANIFESTATIONS = {
    "Armure d'ombres": "Vous lancez armure du mage sur vous-même, sans emplacement de sort.",
    "Esprit occulte": "Avantage aux JS de Constitution pour maintenir votre concentration.",
    "Pacte de la chaîne": "Vous apprenez appel de familier et le lancez sans emplacement ; votre "
                          "familier peut prendre des formes spéciales (pseudodragon, sphinx...).",
    "Pacte de la lame": "Par une action bonus, vous invoquez une arme de pacte qui utilise votre "
                        "Charisme pour l'attaque et les dégâts.",
    "Pacte du grimoire": "Un Codex des ombres contient trois tours de magie et deux rituels de "
                         "niveau 1, pris dans n'importe quelle liste.",
}
ORDRES = {
    "Clerc": ("Ordre divin", {
        "Protecteur": "Formé au combat : maîtrise des armes de guerre et des armures lourdes.",
        "Thaumaturge": "Un tour de magie de Clerc en plus, et un bonus égal à votre Sagesse "
                       "(min. +1) en Arcanes et en Religion."}),
    "Druide": ("Ordre primitif", {
        "Mage": "Un tour de magie de Druide en plus, et un bonus égal à votre Sagesse "
                "(min. +1) en Arcanes et en Nature.",
        "Gardien": "Formé au combat : maîtrise des armes de guerre et des armures "
                   "intermédiaires."}),
}


def _classe(resume, aime, difficulte, de, principale, sauvegardes, armures, armes, nb, comps,
            tableau, aptitudes, lots, sorts=None, tours=0, prepares=0, emplacements=0,
            bottes=0, outils=None):
    return dict(resume=resume, aime=aime, difficulte=difficulte, de=de, principale=principale,
                sauvegardes=sauvegardes, armures=armures, armes=armes, nb=nb, comps=comps,
                tableau=dict(zip(CARAC, tableau)), aptitudes=aptitudes, lots=lots, sorts=sorts,
                tours=tours, prepares=prepares, emplacements=emplacements, bottes=bottes,
                outils=outils or [])


TOUTES_COMPS = [n for n, _, _ in COMPETENCES]
CLASSES = {
    "Barbare": _classe(
        "Un combattant sauvage que la Rage rend presque inarrêtable.", "le combat", 2, 12,
        ["FOR"], ["FOR", "CON"], ["légère", "intermédiaire", "bouclier"], "courantes et de guerre",
        2, ["Athlétisme", "Dressage", "Intimidation", "Nature", "Perception", "Survie"],
        [15, 13, 14, 10, 12, 8],
        [("Rage", "2 fois par repos long, par une action bonus : +2 aux dégâts avec la Force, "
                  "résistance aux dégâts contondants, perforants et tranchants.", "+2 aux dégâts, résiste aux coups"),
         ("Défense sans armure", "Sans armure, votre CA vaut 10 + Dextérité + Constitution "
                                 "(bouclier permis).", "CA = 10 + DEX + CON"),
         ("Bottes d'arme", "Les bottes de deux armes de corps à corps au choix.", "2 armes de corps à corps")],
        {"A": (["Hache à deux mains", "Hachette ×4", "Paquetage d'explorateur"], 15),
         "B": ([], 75)}, bottes=2),
    "Barde": _classe(
        "Un artiste dont la musique et les mots tissent la magie.", "la scène", 3, 8, ["CHA"],
        ["DEX", "CHA"], ["légère"], "courantes", 3, TOUTES_COMPS, [8, 14, 12, 13, 10, 15],
        [("Inspiration bardique", "Par une action bonus, un allié reçoit un d6 à ajouter à un "
                                  "test (Charisme fois par repos long).", "un d6 de bonus pour un allié"),
         ("Sorts", "2 tours de magie et 4 sorts préparés ; Charisme.", "2 tours de magie, 4 sorts")],
        {"A": (["Armure de cuir", "Dague ×2", "{instrument}", "Paquetage d'artiste"], 19),
         "B": ([], 90)}, sorts="CHA", tours=2, prepares=4, emplacements=2,
        outils=["3 instruments de musique"]),
    "Clerc": _classe(
        "Le bras d'une divinité : soigneur, protecteur et parfois guerrier.", "les dieux", 2, 8,
        ["SAG"], ["SAG", "CHA"], ["légère", "intermédiaire", "bouclier"], "courantes", 2,
        ["Histoire", "Intuition", "Médecine", "Persuasion", "Religion"], [14, 8, 13, 10, 15, 12],
        [("Sorts", "3 tours de magie et 4 sorts préparés ; Sagesse.", "3 tours de magie, 4 sorts"),
         ("Ordre divin", "Protecteur (armes et armures) ou Thaumaturge (magie et savoir).", "Protecteur ou Thaumaturge")],
        {"A": (["Chemise de mailles", "Bouclier", "Masse d'armes", "Symbole sacré",
                "Paquetage d'ecclésiastique"], 7), "B": ([], 110)},
        sorts="SAG", tours=3, prepares=4, emplacements=2),
    "Druide": _classe(
        "Un gardien des forces de la nature, qui en tire sa magie.", "la nature", 3, 8, ["SAG"],
        ["INT", "SAG"], ["légère", "bouclier"], "courantes", 2,
        ["Arcanes", "Dressage", "Intuition", "Médecine", "Nature", "Perception", "Religion",
         "Survie"], [8, 12, 14, 13, 15, 10],
        [("Sorts", "2 tours de magie et 4 sorts préparés ; Sagesse.", "2 tours de magie, 4 sorts"),
         ("Druidique", "La langue secrète des druides ; communication avec les animaux est "
                       "toujours préparé.", "langue secrète, parle aux bêtes"),
         ("Ordre primitif", "Mage (magie et savoir) ou Gardien (armes et armures).", "Mage ou Gardien")],
        {"A": (["Armure de cuir", "Bouclier", "Serpe", "Focaliseur druidique (bâton de combat)",
                "Paquetage d'explorateur", "Matériel d'herboriste"], 9), "B": ([], 50)},
        sorts="SAG", tours=2, prepares=4, emplacements=2, outils=["Matériel d'herboriste"]),
    "Ensorceleur": _classe(
        "La magie coule dans ses veines depuis la naissance.", "le pouvoir", 3, 6, ["CHA"],
        ["CON", "CHA"], [], "courantes", 2,
        ["Arcanes", "Intimidation", "Intuition", "Persuasion", "Religion", "Tromperie"],
        [10, 13, 14, 8, 12, 15],
        [("Sorts", "4 tours de magie et 2 sorts préparés ; Charisme.", "4 tours de magie, 2 sorts"),
         ("Sorcellerie innée", "2 fois par repos long, par une action bonus pendant 1 minute : "
                               "DD des sorts +1 et avantage aux attaques de sort.", "sorts renforcés pendant 1 minute")],
        {"A": (["Lance", "Dague ×2", "Focaliseur arcanique (cristal)",
                "Paquetage d'exploration souterraine"], 28), "B": ([], 50)},
        sorts="CHA", tours=4, prepares=2, emplacements=2),
    "Guerrier": _classe(
        "Un maître des armes et des armures, solide et polyvalent.", "les armes", 1, 10,
        ["FOR", "DEX"], ["FOR", "CON"], ["légère", "intermédiaire", "lourde", "bouclier"],
        "courantes et de guerre", 2,
        ["Acrobaties", "Athlétisme", "Dressage", "Histoire", "Intimidation", "Intuition",
         "Perception", "Persuasion", "Survie"], [15, 14, 13, 8, 10, 12],
        [("Style de combat", "Un don de style de combat au choix.", "un style au choix"),
         ("Second souffle", "2 fois par repos long, par une action bonus : récupérez 1d10 + 1 PV.", "récupère 1d10 + 1 PV"),
         ("Bottes d'arme", "Les bottes de trois armes courantes ou de guerre au choix.", "3 armes au choix")],
        {"A": (["Cotte de mailles", "Épée à deux mains", "Fléau d'armes", "Javeline ×8",
                "Paquetage d'exploration souterraine"], 4),
         "B": (["Armure de cuir clouté", "Cimeterre", "Épée courte", "Arc long", "Flèche ×20",
                "Carquois", "Paquetage d'exploration souterraine"], 11),
         "C": ([], 155)}, bottes=3),
    "Magicien": _classe(
        "Un érudit qui a percé les secrets de la magie dans son grimoire.", "les grimoires", 2, 6,
        ["INT"], ["INT", "SAG"], [], "courantes", 2,
        ["Arcanes", "Histoire", "Intuition", "Investigation", "Médecine", "Nature", "Religion"],
        [8, 12, 13, 15, 14, 10],
        [("Sorts", "3 tours de magie ; grimoire de 6 sorts, dont 4 préparés ; Intelligence.", "3 tours, grimoire de 6 sorts"),
         ("Savoir rituel", "Vous lancez les rituels de votre grimoire sans les préparer.", "rituels sans préparation"),
         ("Restauration magique", "Une fois par jour, un repos court vous rend un emplacement "
                                  "de sort.", "récupère un emplacement")],
        {"A": (["Dague ×2", "Focaliseur arcanique (bâton de combat)", "Robe", "Grimoire",
                "Paquetage d'érudit"], 5), "B": ([], 55)},
        sorts="INT", tours=3, prepares=4, emplacements=2),
    "Moine": _classe(
        "Un expert du combat à mains nues qui canalise son énergie intérieure.",
        "le combat à mains nues", 3, 8, ["DEX", "SAG"], ["FOR", "DEX"], [],
        "courantes et de guerre Légères", 2,
        ["Acrobaties", "Athlétisme", "Discrétion", "Histoire", "Intuition", "Religion"],
        [12, 15, 13, 10, 14, 8],
        [("Arts martiaux", "Frappes à mains nues de 1d6 avec la Dextérité, et une frappe en "
                           "plus par une action bonus.", "mains nues 1d6, frappe bonus"),
         ("Défense sans armure", "Sans armure ni bouclier, votre CA vaut 10 + Dextérité + "
                                 "Sagesse.", "CA = 10 + DEX + SAG")],
        {"A": (["Lance", "Dague ×5", "{outil_moine}", "Paquetage d'explorateur"], 11),
         "B": ([], 50)}, outils=["1 outil d'artisan ou instrument"]),
    "Occultiste": _classe(
        "Un chercheur de savoirs interdits, lié par un pacte à une entité.", "les secrets "
        "occultes", 3, 8, ["CHA"], ["SAG", "CHA"], ["légère"], "courantes", 2,
        ["Arcanes", "Histoire", "Intimidation", "Investigation", "Nature", "Religion",
         "Tromperie"], [8, 14, 13, 12, 10, 15],
        [("Manifestations occultes", "Un pouvoir occulte au choix (pacte, armure d'ombres...).", "un pouvoir occulte au choix"),
         ("Magie de pacte", "2 tours de magie, 2 sorts préparés et 1 emplacement qui revient "
                            "après un repos court ; Charisme.", "2 tours, 2 sorts, 1 emplacement")],
        {"A": (["Armure de cuir", "Serpe", "Dague ×2", "Focaliseur arcanique (orbe)",
                "Livre (savoir occulte)", "Paquetage d'érudit"], 15), "B": ([], 100)},
        sorts="CHA", tours=2, prepares=2, emplacements=1),
    "Paladin": _classe(
        "Un chevalier sacré, lié par un serment, qui protège et châtie.", "la défense", 2, 10,
        ["FOR", "CHA"], ["SAG", "CHA"], ["légère", "intermédiaire", "lourde", "bouclier"],
        "courantes et de guerre", 2,
        ["Athlétisme", "Intimidation", "Intuition", "Médecine", "Persuasion", "Religion"],
        [15, 10, 13, 8, 12, 14],
        [("Imposition des mains", "Une réserve de 5 PV à rendre au toucher, par une action "
                                  "bonus.", "soigne 5 PV au toucher"),
         ("Sorts", "2 sorts préparés ; Charisme.", "2 sorts préparés"),
         ("Bottes d'arme", "Les bottes de deux armes maîtrisées.", "2 armes au choix")],
        {"A": (["Cotte de mailles", "Bouclier", "Épée longue", "Javeline ×6", "Symbole sacré",
                "Paquetage d'ecclésiastique"], 9), "B": ([], 150)},
        sorts="CHA", prepares=2, emplacements=2, bottes=2),
    "Rôdeur": _classe(
        "Un chasseur et éclaireur des terres sauvages.", "la survie", 2, 10, ["DEX", "SAG"],
        ["FOR", "DEX"], ["légère", "intermédiaire", "bouclier"], "courantes et de guerre", 3,
        ["Athlétisme", "Discrétion", "Dressage", "Intuition", "Investigation", "Nature",
         "Perception", "Survie"], [12, 15, 13, 8, 14, 10],
        [("Sorts", "2 sorts préparés ; Sagesse.", "2 sorts préparés"),
         ("Ennemi juré", "Marque du chasseur toujours préparé, lancé 2 fois sans emplacement.", "marque du chasseur gratuite"),
         ("Bottes d'arme", "Les bottes de deux armes maîtrisées.", "2 armes au choix")],
        {"A": (["Armure de cuir clouté", "Cimeterre", "Épée courte", "Arc long", "Flèche ×20",
                "Carquois", "Focaliseur druidique (branche de gui)", "Paquetage d'explorateur"],
               7), "B": ([], 150)},
        sorts="SAG", prepares=2, emplacements=2, bottes=2),
    "Roublard": _classe(
        "Un spécialiste de la ruse, de la discrétion et des coups précis.", "la discrétion", 1,
        8, ["DEX"], ["DEX", "INT"], ["légère"], "courantes et de guerre Finesse ou Légères", 4,
        ["Acrobaties", "Athlétisme", "Discrétion", "Escamotage", "Intimidation", "Intuition",
         "Investigation", "Perception", "Persuasion", "Tromperie"], [12, 15, 13, 14, 10, 8],
        [("Expertise", "Bonus de maîtrise doublé dans deux compétences maîtrisées.", "maîtrise doublée deux fois"),
         ("Attaque sournoise", "+1d6 dégâts une fois par tour avec l'avantage ou un allié "
                               "proche de la cible (arme de finesse ou à distance).", "+1d6 dégâts une fois par tour"),
         ("Argot des voleurs", "Le langage secret des voleurs, et une langue en plus.", "langue secrète et 1 langue"),
         ("Bottes d'arme", "Les bottes de deux armes maîtrisées.", "2 armes au choix")],
        {"A": (["Armure de cuir", "Dague ×2", "Épée courte", "Arc court", "Flèche ×20",
                "Carquois", "Outils de voleur", "Paquetage de cambrioleur"], 8),
         "B": ([], 100)}, bottes=2, outils=["Outils de voleur"]),
}

HISTORIQUES = {
    "Acolyte": dict(resume="Vous avez grandi au service d'un temple, entre prières et rites.",
                    carac=["INT", "SAG", "CHA"], don="Initié à la magie", liste_don="Clerc",
                    comps=["Intuition", "Religion"], outil="Matériel de calligraphe",
                    lot=(["Matériel de calligraphe", "Livre (prières)", "Symbole sacré",
                          "Parchemin ×10", "Robe"], 8)),
    "Criminel": dict(resume="Vous avez survécu en marge de la loi, à force de larcins et de "
                            "discrétion.",
                     carac=["DEX", "CON", "INT"], don="Vigilant", liste_don=None,
                     comps=["Discrétion", "Escamotage"], outil="Outils de voleur",
                     lot=(["Dague ×2", "Outils de voleur", "Pied-de-biche", "Bourse ×2",
                           "Tenue de voyage"], 16)),
    "Sage": dict(resume="Vous avez passé des années à étudier livres et parchemins.",
                 carac=["CON", "INT", "SAG"], don="Initié à la magie", liste_don="Magicien",
                 comps=["Arcanes", "Histoire"], outil="Matériel de calligraphe",
                 lot=(["Bâton de combat", "Matériel de calligraphe", "Livre (histoire)",
                       "Parchemin ×8", "Robe"], 8)),
    "Soldat": dict(resume="Vous avez appris la guerre très jeune et connaissez la discipline "
                          "des armées.",
                   carac=["FOR", "DEX", "CON"], don="Sauvagerie martiale", liste_don=None,
                   comps=["Athlétisme", "Intimidation"], outil="{jeu}",
                   lot=(["Lance", "Arc court", "Flèche ×20", "{jeu}", "Trousse de soins",
                         "Carquois", "Tenue de voyage"], 14)),
}


def _espece(resume, taille, vitesse, vision, traits, titre_sous=None, sous=None, carac_sorts=False):
    return dict(resume=resume, taille=taille, vitesse=vitesse, vision=vision, traits=traits,
                titre_sous=titre_sous, sous=sous or {}, carac_sorts=carac_sorts)


ESPECES = {
    "Drakéide": _espece(
        "Né du sang des dragons, il en porte les écailles et le souffle.", "M", 9, 18,
        [("Ascendance draconique", "Un dragon ancestral qui fixe le type de votre souffle et "
                                   "de votre résistance."),
         ("Souffle", "Cône de 4,50 m ou ligne de 9 m : 1d10 dégâts (JS de Dextérité), "
                     "2 fois par repos long."),
         ("Résistance aux dégâts", "Résistance au type de votre ascendance."),
         ("Vision dans le noir", "18 m."),
         ("Vol draconique", "Au niveau 5, des ailes spectrales pour voler un moment.")],
        "Ascendance draconique", {
            "Airain": ("feu", "Dragon d'airain : souffle et résistance de feu."),
            "Argent": ("froid", "Dragon d'argent : souffle et résistance de froid."),
            "Blanc": ("froid", "Dragon blanc : souffle et résistance de froid."),
            "Bleu": ("foudre", "Dragon bleu : souffle et résistance de foudre."),
            "Bronze": ("foudre", "Dragon de bronze : souffle et résistance de foudre."),
            "Cuivre": ("acide", "Dragon de cuivre : souffle et résistance d'acide."),
            "Noir": ("acide", "Dragon noir : souffle et résistance d'acide."),
            "Or": ("feu", "Dragon d'or : souffle et résistance de feu."),
            "Rouge": ("feu", "Dragon rouge : souffle et résistance de feu."),
            "Vert": ("poison", "Dragon vert : souffle et résistance de poison.")}),
    "Elfe": _espece(
        "Gracieux et longévif, lié au monde des fées.", "M", 9, 18,
        [("Ascendance féerique", "Avantage contre l'état Charmé."),
         ("Lignage elfique", "Drow, Haut-elfe ou Elfe sylvestre, avec des sorts innés."),
         ("Sens aiguisés", "Maîtrise d'Intuition, de Perception ou de Survie."),
         ("Transe", "4 heures de méditation remplacent le sommeil."),
         ("Vision dans le noir", "18 m.")],
        "Lignage elfique", {
            "Drow": ("lumières dansantes", "Vision dans le noir portée à 36 m et lumières "
                                           "dansantes ; plus tard lueurs féeriques et "
                                           "ténèbres."),
            "Haut-elfe": ("prestidigitation", "Prestidigitation, que vous pouvez changer après "
                                              "un repos long ; plus tard détection de la magie "
                                              "et foulée brumeuse."),
            "Elfe sylvestre": ("druidisme", "Vitesse 10,50 m et druidisme ; plus tard grande "
                                            "foulée et passage sans trace.")},
        carac_sorts=True),
    "Gnome": _espece(
        "Petit, curieux et inventif, à l'esprit difficile à duper.", "P", 9, 18,
        [("Ruse gnome", "Avantage aux JS d'Intelligence, de Sagesse et de Charisme."),
         ("Lignage gnome", "Gnome des forêts ou des roches."),
         ("Vision dans le noir", "18 m.")],
        "Lignage gnome", {
            "Gnome des forêts": ("illusion mineure", "Illusion mineure ; vous parlez aux "
                                                     "animaux plusieurs fois par repos long."),
            "Gnome des roches": ("prestidigitation, réparation", "Prestidigitation et "
                                                                 "réparation ; vous fabriquez "
                                                                 "de petits mécanismes.")},
        carac_sorts=True),
    "Goliath": _espece(
        "Lointain descendant des géants, grand et puissant.", "M", 10.5, 0,
        [("Ascendance gigante", "Un pouvoir hérité des géants, 2 fois par repos long."),
         ("Forte carrure", "Avantage pour échapper à une prise ; vous portez plus lourd."),
         ("Forme de géant", "Au niveau 5, vous grandissez pour un moment.")],
        "Ascendance gigante", {
            "Brûlure ignée": ("feu", "Quand vous touchez : +1d10 dégâts de feu."),
            "Endurance de la pierre": ("défense", "Par une réaction, réduisez des dégâts de "
                                                 "1d12 + Constitution."),
            "Froid mordant": ("froid", "Quand vous touchez : +1d6 dégâts de froid et la cible "
                                       "perd 3 m de vitesse."),
            "Renversement des coteaux": ("À terre", "Quand vous touchez une créature de taille "
                                                    "G ou moins : elle tombe À terre."),
            "Saut des nuées": ("téléportation", "Par une action bonus, téléportation de 9 m."),
            "Tonnerre des cieux": ("tonnerre", "Quand on vous blesse : 1d8 dégâts de tonnerre à "
                                               "l'attaquant (réaction).")}),
    "Halfelin": _espece(
        "Petit, courageux et étonnamment chanceux.", "P", 9, 0,
        [("Chance", "Quand vous faites 1 au d20, relancez le dé."),
         ("Brave", "Avantage contre l'état Effrayé."),
         ("Agilité halfeline", "Vous traversez l'espace des créatures plus grandes."),
         ("Discrétion naturelle", "Vous pouvez vous cacher derrière une créature plus grande.")]),
    "Humain": _espece(
        "Ambitieux et adaptable, présent dans tous les royaumes.", "M ou P", 9, 0,
        [("Ingénieux", "Inspiration héroïque après chaque repos long."),
         ("Compétent", "Maîtrise d'une compétence au choix."),
         ("Polyvalent", "Un don d'origine au choix.")]),
    "Nain": _espece(
        "Robuste et endurant, forgé par la pierre des montagnes.", "M", 9, 36,
        [("Ténacité naine", "+1 PV par niveau."),
         ("Résistance naine", "Résistance au poison, avantage contre l'état Empoisonné."),
         ("Connaissance de la pierre", "Par une action bonus, vous percevez les vibrations à "
                                       "18 m."),
         ("Vision dans le noir", "36 m.")]),
    "Orc": _espece(
        "Puissant et tenace, porté par une énergie farouche.", "M", 9, 36,
        [("Acharnement", "Une fois par repos long, vous tombez à 1 PV au lieu de 0."),
         ("Poussée d'adrénaline", "Foncer par une action bonus et gagner des PV temporaires."),
         ("Vision dans le noir", "36 m.")]),
    "Tieffelin": _espece(
        "Porteur d'un héritage des plans inférieurs.", "M ou P", 9, 18,
        [("Héritage fiélon", "Une résistance et un tour de magie, puis des sorts aux niveaux 3 "
                             "et 5."),
         ("Présence d'outre-monde", "Vous connaissez thaumaturgie."),
         ("Vision dans le noir", "18 m.")],
        "Héritage fiélon", {
            "Abyssal": ("bouffée de poison", "Résistance au poison et bouffée de poison ; plus "
                                             "tard rayon empoisonné et immobilisation de "
                                             "personne."),
            "Chtonien": ("contact glacial", "Résistance aux dégâts nécrotiques et contact "
                                            "glacial ; plus tard simulacre de vie et rayon "
                                            "affaiblissant."),
            "Infernal": ("trait de feu", "Résistance au feu et trait de feu ; plus tard "
                                         "représailles infernales et ténèbres.")},
        carac_sorts=True),
}
RESISTANCES_TIEFFELIN = {"Abyssal": "poison", "Chtonien": "nécrotiques", "Infernal": "feu"}

NOMS = {
    "Drakéide": ["Varkesh", "Sorrah", "Thandrix", "Ilvane", "Korrun", "Medyra"],
    "Elfe": ["Aelith", "Sylvaren", "Nimael", "Thaloriel", "Faelys", "Elarion"],
    "Gnome": ["Pimbrel", "Nissolde", "Fizzik", "Orlitte", "Bramwick", "Tilly"],
    "Goliath": ["Kavanu", "Thaloka", "Maunak", "Gaviri", "Orruk", "Neshala"],
    "Halfelin": ["Pipine", "Mérold", "Bertille", "Cobbin", "Lilou", "Rosco"],
    "Humain": ["Aldric", "Maëlle", "Ronan", "Isaure", "Gauvain", "Ysolde"],
    "Nain": ["Dorgun", "Hildra", "Brannok", "Vistrid", "Kelda", "Rurik"],
    "Orc": ["Grasha", "Dorvek", "Ushka", "Throm", "Yazra", "Bolgur"],
    "Tieffelin": ["Ashvael", "Morrigène", "Zéphire", "Ombrelys", "Kael", "Vesper"],
}

# ------------------------------------------------------------------ calculs


def valides(E):
    """Copie des choix sans ceux qui ne s'appliquent plus (classe ou espèce changée)."""
    V = dict(E)
    classe, espece = V.get("classe"), V.get("espece")
    if classe not in CLASSES or espece not in ESPECES or V.get("historique") not in HISTORIQUES:
        return V
    C, S, H = CLASSES[classe], ESPECES[espece], HISTORIQUES[V["historique"]]

    def retirer(*cles):
        for c in cles:
            V.pop(c, None)
    if classe not in ORDRES or V.get("ordre") not in ORDRES[classe][1]:
        retirer("ordre")
    if classe != "Guerrier" or V.get("style") not in STYLES:
        retirer("style")
    if classe != "Occultiste" or V.get("manifestation") not in MANIFESTATIONS:
        retirer("manifestation")
    if V.get("manifestation") != "Pacte du grimoire":
        retirer("codex_tours", "codex_rituels")
    if classe != "Barde":
        retirer("instruments", "instrument")
    if classe != "Moine":
        retirer("outil_moine")
    if H["outil"] != "{jeu}":
        retirer("jeu")
    if classe != "Roublard":
        retirer("langue_roublard", "expertise")
    if not C["bottes"]:
        retirer("bottes")
    if not C["sorts"]:
        retirer("tours", "sorts")
    if classe != "Magicien":
        retirer("grimoire")
    if espece != "Elfe":
        retirer("comps_elfe")
    if espece != "Humain":
        retirer("comps_humain", "don_humain")
    if V.get("don_humain") != "Doué":
        retirer("doue")
    if V.get("heritage") not in S["sous"]:
        retirer("heritage")
    if S["taille"] != "M ou P":
        retirer("taille")
    if not S["carac_sorts"]:
        retirer("carac_espece")
    if V.get("lot_classe") not in C["lots"]:
        V["lot_classe"] = "A"
    actives = [cle for cle, _ in initiations(V)]
    for prefixe in ("initie_h", "initie_e"):
        if prefixe not in actives:
            retirer(prefixe + "_carac", prefixe + "_tours", prefixe + "_sort")
    return V


def mod(score):
    return (score - 10) // 2


def signe(n):
    return "%+d" % n


def combinaisons(historique):
    """Les 7 façons de répartir le bonus de l'historique : (+2, +1) ou (+1, +1, +1)."""
    a = HISTORIQUES[historique]["carac"]
    combis = [{x: 2, y: 1} for x in a for y in a if x != y]
    combis.append({x: 1 for x in a})
    return combis


def texte_bonus(combi):
    return " · ".join("%s +%d" % (k, v) for k, v in sorted(combi.items(), key=lambda kv: -kv[1]))


def combinaison_conseillee(classe, historique, valeurs):
    """+2 sur la meilleure caractéristique de l'historique, +1 sur la suivante."""
    a = sorted(HISTORIQUES[historique]["carac"], key=lambda k: -valeurs[k])
    for i, c in enumerate(combinaisons(historique)):
        if c == {a[0]: 2, a[1]: 1}:
            return i
    return 0


def lancer_4d6():
    des = [random.randint(1, 6) for _ in range(4)]
    return des, sum(des) - min(des)


def priorite(classe):
    """Ordre des caractéristiques, de la plus utile à la moins utile, pour la classe."""
    tableau = CLASSES[classe]["tableau"]
    return sorted(CARAC, key=lambda k: -tableau[k])


def cout_points(valeurs):
    return sum(COUTS.get(v, 99) for v in valeurs.values())


def nom_objet(objet):
    """« Dague ×2 » → (« Dague », 2)."""
    if " ×" in objet:
        nom, n = objet.rsplit(" ×", 1)
        if n.isdigit():
            return nom, int(n)
    return objet, 1


def bonus_magique(objet):
    """« Épée longue +1 » → (« Épée longue », 1)."""
    nom = nom_objet(objet)[0]
    if len(nom) > 3 and nom[-3:-1] == " +" and nom[-1].isdigit():
        return nom[:-3], int(nom[-1])
    return nom, 0


ALIAS_ARMES = {  # armes nommées des aventures : arme de base
    "Épée de Gilliard": "Épée à deux mains", "Dague d'argent": "Dague",
    "Marteau d'argent": "Marteau léger",
}


def arme_de(objet):
    nom = bonus_magique(nom_objet(objet)[0])[0]
    if "(bâton de combat)" in nom:
        return "Bâton de combat"
    nom = ALIAS_ARMES.get(nom, nom)
    return nom if nom in ARMES else None


def etiquette_arme(objet):
    """Le nom d'une arme dans la liste des attaques (« Épée longue +1 », « Dague d'argent »)."""
    base = nom_objet(objet)[0]
    nom, magie = bonus_magique(base)
    if nom in ALIAS_ARMES:
        return base
    arme = arme_de(base)
    return (arme or nom) + (" +%d" % magie if magie else "")


def remplacer(objets, E):
    out = []
    for o in objets:
        if o == "{instrument}":
            o = E.get("instrument") or "Luth"
        elif o == "{outil_moine}":
            o = (E.get("outil_moine") or ["Outils de menuisier"])[0]
        elif o == "{jeu}":
            o = (E.get("jeu") or ["Dés"])[0]
        out.append(o)
    return out


def inventaire(E):
    """Objets regroupés et pièces d'or selon les lots choisis."""
    E = valides(E)
    C, H = CLASSES[E["classe"]], HISTORIQUES[E["historique"]]
    objets, po = C["lots"].get(E.get("lot_classe", "A"), C["lots"]["A"])
    objets = list(objets)
    if E.get("lot_historique", "A") == "A":
        objets += H["lot"][0]
        po += H["lot"][1]
    else:
        po += 50
    compte, ordre = {}, []
    for o in remplacer(objets, E):
        nom, n = nom_objet(o)
        if nom not in compte:
            ordre.append(nom)
            compte[nom] = 0
        compte[nom] += n
    return [n if compte[n] == 1 else "%s ×%d" % (n, compte[n]) for n in ordre], po


def maitrise_arme(E, nom):
    E = valides(E)
    a = ARMES[nom]
    classe = E["classe"]
    if a["cat"] == "courante":
        return True
    if E.get("ordre") in ("Protecteur", "Gardien"):
        return True
    if classe in ("Barbare", "Guerrier", "Paladin", "Rôdeur"):
        return True
    if classe == "Moine":
        return "Légère" in a["props"]
    if classe == "Roublard":
        return "Légère" in a["props"] or "Finesse" in a["props"]
    return False


def armes_bottes(E):
    """Armes dont la classe peut apprendre la botte."""
    E = valides(E)
    classe = E["classe"]
    noms = []
    for nom, a in ARMES.items():
        if classe == "Barbare" and a["genre"] != "cac":
            continue
        if classe in ("Paladin", "Rôdeur", "Roublard") and not maitrise_arme(E, nom):
            continue
        noms.append(nom)
    return noms


def armures_maitrisees(E):
    E = valides(E)
    m = set(CLASSES[E["classe"]]["armures"])
    if E.get("ordre") == "Protecteur":
        m.add("lourde")
    if E.get("ordre") == "Gardien":
        m.add("intermédiaire")
    return m


PROTECTIONS = {"Anneau de protection": 1, "Cape de protection": 1}


def classe_armure(E, car, sac, dons, styles=None, draconique=False):
    dex, con, sag, cha = mod(car["DEX"]), mod(car["CON"]), mod(car["SAG"]), mod(car["CHA"])
    styles = styles if styles is not None else ([E["style"]] if E.get("style") else [])
    noms = [bonus_magique(o) for o in sac]
    boucliers = [b for n, b in noms if n == "Bouclier"]
    bouclier = bool(boucliers) and "bouclier" in armures_maitrisees(E)
    b_bouclier = (2 + max(boucliers)) if bouclier else 0
    armures = [(ARMURES[n], b) for n, b in noms if n in ARMURES]
    options = []
    for (base, cat, plafond, _), b in armures:
        if cat in armures_maitrisees(E):
            ca = base + b + min(dex, plafond) + b_bouclier
            options.append((ca + (1 if "Défense" in styles else 0), "armure"))
    if not options:  # sans armure portée
        options.append((10 + dex + b_bouclier, "sans armure"))
        if E["classe"] == "Barbare":
            options.append((10 + dex + con + b_bouclier, "Défense sans armure"))
        if E["classe"] == "Moine" and not bouclier:
            options.append((10 + dex + sag, "Défense sans armure"))
        if draconique:
            options.append((10 + dex + cha + b_bouclier, "Résistance draconique"))
    ca, source = max(options)
    ca += sum(PROTECTIONS.get(n, 0) for n, _ in noms)
    return ca, source


def comps_maitrisees(E):
    E = valides(E)
    H = HISTORIQUES[E["historique"]]
    comps = list(H["comps"])
    for cle in ("comps_classe", "comps_elfe", "comps_humain", "doue"):
        for c in E.get(cle, []):
            if c in CARAC_COMP and c not in comps:
                comps.append(c)
    return comps


def outils_maitrises(E):
    E = valides(E)
    H = HISTORIQUES[E["historique"]]
    outils = []
    if H["outil"] == "{jeu}":
        outils += E.get("jeu", [])
    else:
        outils.append(H["outil"])
    if E["classe"] == "Druide":
        outils.append("Matériel d'herboriste")
    if E["classe"] == "Roublard":
        outils.append("Outils de voleur")
    outils += E.get("instruments", []) + E.get("outil_moine", [])
    outils += [c for c in E.get("doue", []) if c not in CARAC_COMP]
    vus = []
    for o in outils:
        if o not in vus:
            vus.append(o)
    return vus


def dons(E):
    E = valides(E)
    H = HISTORIQUES[E["historique"]]
    liste = [H["don"] + (" (%s)" % H["liste_don"] if H["liste_don"] else "")]
    if E["espece"] == "Humain" and E.get("don_humain"):
        liste.append(E["don_humain"])
    if E["classe"] == "Guerrier" and E.get("style"):
        liste.append(E["style"])
    return liste


def initiations(E):
    """Les dons Initié à la magie : [(clé, liste de sorts)]."""
    out = []
    H = HISTORIQUES[E["historique"]]
    if H["don"] == "Initié à la magie":
        out.append(("initie_h", H["liste_don"]))
    don = E.get("don_humain") or ""
    if E["espece"] == "Humain" and don.startswith("Initié à la magie ("):
        out.append(("initie_e", don[len("Initié à la magie ("):-1]))
    return out


def sorts_espece(E):
    E = valides(E)
    S = ESPECES[E["espece"]]
    tours = []
    if E["espece"] == "Tieffelin":
        tours.append("thaumaturgie")
    sous = S["sous"].get(E.get("heritage") or "")
    if sous and E["espece"] in ("Elfe", "Gnome", "Tieffelin"):
        tours += [t.strip() for t in sous[0].split(",")]
    return tours


def sorts_connus(E, sauf=None):
    """Sorts déjà acquis ailleurs, avec leur provenance : {nom: raison}."""
    E = valides(E)
    connus = {}
    for t in sorts_espece(E):
        connus[t] = "espèce"
    if E["classe"] == "Rôdeur":
        connus["marque du chasseur"] = "toujours préparé"
    if E["classe"] == "Druide":
        connus["communication avec les animaux"] = "toujours préparé"
    sources = [("tours", "classe"), ("sorts", "classe"), ("grimoire", "grimoire"),
               ("codex_tours", "codex"), ("codex_rituels", "codex")]
    for cle, _ in initiations(E):
        sources += [(cle + "_tours", "don"), (cle + "_sort", "don")]
    famille = {sauf}
    if sauf in ("sorts", "grimoire"):  # les sorts préparés du magicien viennent du grimoire
        famille = {"sorts", "grimoire"}
    for cle, raison in sources:
        if cle not in famille:
            for s in E.get(cle, []):
                connus.setdefault(s, raison)
    return connus


def nb_tours(E):
    E = valides(E)
    C = CLASSES[E["classe"]]
    n = C["tours"]
    if E.get("ordre") in ("Thaumaturge", "Mage"):
        n += 1
    return n


def vitesse(E, car, sac):
    v = ESPECES[E["espece"]]["vitesse"]
    if E["espece"] == "Elfe" and E.get("heritage") == "Elfe sylvestre":
        v = 10.5
    for o in sac:
        a = ARMURES.get(nom_objet(o)[0])
        if a and a[3] and car["FOR"] < a[3]:
            v -= 3
    return v


def metres(v):
    return ("%g" % v).replace(".", ",") + " m"


def caracs_finales(E):
    combi = combinaisons(E["historique"])[E.get("bonus", 0)]
    return {k: E["valeurs"][k] + combi.get(k, 0) for k in CARAC}


def attaques(E, car, sac, pm=MAITRISE, styles=None, pacte=False):
    out = []
    styles = styles if styles is not None else ([E["style"]] if E.get("style") else [])
    fr, dx, ch = mod(car["FOR"]), mod(car["DEX"]), mod(car["CHA"])
    vues = set()
    for o in sac:
        nom = arme_de(o)
        magie = bonus_magique(nom_objet(o)[0])[1]
        etiquette = etiquette_arme(o)
        if not nom or etiquette in vues:
            continue
        vues.add(etiquette)
        a = ARMES[nom]
        if a["genre"] == "dist":
            m = dx
        elif "Finesse" in a["props"] or (E["classe"] == "Moine" and (
                a["cat"] == "courante" or "Légère" in a["props"])):
            m = max(fr, dx)
        else:
            m = fr
        if pacte and a["genre"] == "cac":
            m = max(m, ch)
        m += magie
        toucher = m + (pm if (maitrise_arme(E, nom) or pacte) else 0)
        if "Archerie" in styles and a["genre"] == "dist":
            toucher += 2
        degats = a["des"] + ("" if a["des"] == "1" else ("%+d" % m if m else ""))
        poly = [p for p in a["props"] if p.startswith("Polyvalente")]
        if poly:
            degats += " (%s%s à 2 mains)" % (poly[0][13:-1], "%+d" % m if m else "")
        botte = a["botte"] if a["botte"] and nom in E.get("bottes", []) else None
        out.append((etiquette, toucher, degats, a["type"], botte))
    mains = max(fr, dx) if E["classe"] == "Moine" else fr
    des = "1d6%+d" % mains if E["classe"] == "Moine" else "%d" % max(1, 1 + fr)
    out.append(("Mains nues", mains + pm, des, "contondants", None))
    return out


def cumuler(prog):
    """Regroupe les choix faits aux montées de niveau."""
    acc = {"asi": {}, "pv": [], "comps": [], "expertise": [], "tours": [], "sorts": [],
           "manifestations": [], "styles": [], "dons": [], "arcanum": [], "grimoire": []}
    for p in prog or []:
        acc["pv"].append(int(p.get("pv", 0)))
        for k, v in (p.get("asi") or {}).items():
            acc["asi"][k] = acc["asi"].get(k, 0) + int(v)
        for cle in ("comps", "expertise", "tours", "sorts", "manifestations", "styles", "dons",
                    "arcanum", "grimoire"):
            acc[cle] += list(p.get(cle, []))
    return acc


def caracs_niveau(E, niveau, acc):
    car = caracs_finales(E)
    for k, v in acc["asi"].items():
        if k in car:
            car[k] += v
    if niveau >= 20 and E["classe"] == "Barbare":
        car["FOR"], car["CON"] = min(25, car["FOR"] + 4), min(25, car["CON"] + 4)
    if niveau >= 20 and E["classe"] == "Moine":
        car["DEX"], car["SAG"] = min(25, car["DEX"] + 4), min(25, car["SAG"] + 4)
    return car


def resistances(E, niveau):
    E = valides(E)
    out = []
    if E["espece"] == "Nain":
        out.append("poison")
    sous = ESPECES[E["espece"]]["sous"].get(E.get("heritage") or "")
    if E["espece"] == "Drakéide" and sous:
        out.append(sous[0])
    if E["espece"] == "Tieffelin" and E.get("heritage") in RESISTANCES_TIEFFELIN:
        out.append(RESISTANCES_TIEFFELIN[E["heritage"]].replace("nécrotiques", "nécrotiques"))
    if E["classe"] == "Ensorceleur" and niveau >= 6:
        out.append("feu")
    if E["classe"] == "Occultiste" and niveau >= 10:
        out.append("feu")
    if E["classe"] == "Druide" and niveau >= 10:
        out.append("poison")
    return [r for i, r in enumerate(out) if r not in out[:i]]


def calculer(E, niveau=1, prog=None, sac=None, po=None):
    """Toutes les valeurs de la fiche, au niveau donné, à partir des choix du héros."""
    import progression as PG
    E = valides(E)
    C = CLASSES[E["classe"]]
    S = ESPECES[E["espece"]]
    classe = E["classe"]
    niveau = max(1, min(20, int(niveau or 1)))
    acc = cumuler(prog)
    pm = PG.maitrise(niveau)
    car = caracs_niveau(E, niveau, acc)
    sac0, po0 = inventaire(E)
    sac = sac0 if sac is None else sac
    noms_sac = [nom_objet(o)[0] for o in sac]
    if "Gantelets de puissance d'ogre" in noms_sac:
        car["FOR"] = max(car["FOR"], 19)
    if "Amulette de santé" in noms_sac:
        car["CON"] = max(car["CON"], 19)
    mods = {k: mod(v) for k, v in car.items()}
    po = po0 if po is None else po
    liste_dons = dons(E) + [d for d in acc["dons"] if d not in dons(E)]
    sous_classe = PG.SOUS_CLASSES[classe][0] if niveau >= 3 else None
    styles = ([E["style"]] if E.get("style") else []) + acc["styles"]
    manifs = ([E["manifestation"]] if E.get("manifestation") else []) + acc["manifestations"]
    draconique = classe == "Ensorceleur" and niveau >= 3
    ca, source_ca = classe_armure(E, car, sac, liste_dons, styles, draconique)
    if classe == "Occultiste" and "Armure d'ombres" in manifs and source_ca == "sans armure":
        ca, source_ca = max(ca, 13 + mods["DEX"]), "Armure d'ombres"
    comps = comps_maitrisees(E) + [c for c in acc["comps"] if c not in comps_maitrisees(E)]
    expertise = [c for c in E.get("expertise", []) + acc["expertise"] if c in comps]
    bonus_comp = {}
    for nom, k, _ in COMPETENCES:
        b = mods[k]
        if nom in comps:
            b += pm * (2 if nom in expertise else 1)
        elif classe == "Barde" and niveau >= 2:
            b += pm // 2
        bonus_comp[nom] = b
    de_vie = C["de"]
    par_niveau = mods["CON"] + (1 if E["espece"] == "Nain" else 0)
    pv = de_vie + par_niveau
    for d in acc["pv"][:niveau - 1]:
        pv += max(1, d + par_niveau)
    if draconique:
        pv += niveau
    pv = max(niveau, int(round(pv * FACTEUR_PV)))
    sauvegardes = list(C["sauvegardes"])
    if classe == "Moine" and niveau >= 14:
        sauvegardes = list(CARAC)
    if classe == "Roublard" and niveau >= 15:
        sauvegardes += [k for k in ("SAG", "CHA") if k not in sauvegardes]
    aura = max(1, mods["CHA"]) if classe == "Paladin" and niveau >= 6 else 0
    bonus_sauv = {k: mods[k] + (pm if k in sauvegardes else 0) + aura for k in CARAC}
    init = mods["DEX"] + (pm if "Vigilant" in liste_dons else 0)
    langues = ["Commun"] + list(E.get("langues", []))
    if classe == "Roublard":
        langues += ["Argot des voleurs"] + list(E.get("langue_roublard", []))
    if classe == "Druide":
        langues.append("Druidique")
    magie = None
    if C["sorts"]:
        k = C["sorts"]
        toujours = []
        if classe == "Rôdeur":
            toujours.append("marque du chasseur")
        if classe == "Druide":
            toujours.append("communication avec les animaux")
        if classe == "Paladin" and niveau >= 2:
            toujours.append("châtiment divin")
        if classe == "Paladin" and niveau >= 5:
            toujours.append("appel de destrier")
        if classe == "Barde" and niveau >= 20:
            toujours += ["mot de pouvoir guérisseur", "mot de pouvoir mortel"]
        for n, liste in sorted(PG.SOUS_CLASSES[classe][3].items()):
            if niveau >= n:
                toujours += liste
        sorts = list(E.get("sorts", [])) + acc["sorts"]
        grimoire = list(E.get("grimoire", [])) + acc["grimoire"]
        if classe == "Magicien":
            sorts += [s for s in acc["grimoire"] if s not in sorts]
        magie = dict(carac=k, dd=8 + pm + mods[k], attaque=pm + mods[k],
                     emplacements=PG.emplacements(classe, niveau),
                     tours=list(E.get("tours", [])) + acc["tours"],
                     sorts=[s for i, s in enumerate(sorts) if s not in sorts[:i]],
                     toujours=[s for i, s in enumerate(toujours) if s not in toujours[:i]],
                     grimoire=[s for i, s in enumerate(grimoire) if s not in grimoire[:i]],
                     arcanum=list(acc["arcanum"]))
    autres = []  # (titre, carac, [sorts])
    if sorts_espece(E):
        autres.append(("Espèce", E.get("carac_espece") or "CHA", sorts_espece(E)))
    for cle, liste in initiations(E):
        autres.append(("Initié à la magie (%s)" % liste, E.get(cle + "_carac", "INT"),
                       E.get(cle + "_tours", []) + E.get(cle + "_sort", [])))
    if "Pacte du grimoire" in manifs:
        autres.append(("Codex des ombres", "CHA",
                       E.get("codex_tours", []) + E.get("codex_rituels", [])))
    traits = list(S["traits"])
    if E.get("heritage"):
        traits.append((E["heritage"], S["sous"][E["heritage"]][1]))
    aptitudes = [a[:2] for a in C["aptitudes"]]
    if E.get("ordre"):
        aptitudes.append((E["ordre"], ORDRES[classe][1][E["ordre"]]))
    for mf in manifs:
        desc = MANIFESTATIONS.get(mf) or dict((n, d) for n, _, _, d in
                                              PG.MANIFESTATIONS_TOUTES).get(mf, "")
        aptitudes.append((mf, desc))
    for n in range(2, niveau + 1):
        for nom, desc in PG.APTITUDES.get(classe, {}).get(n, []):
            aptitudes.append((nom, desc))
        if n >= 3:
            for nom, desc in PG.SOUS_CLASSES[classe][2].get(n, []):
                aptitudes.append((nom, desc))
    for st in styles[1:] if classe == "Guerrier" else styles:
        aptitudes.append(("Style : " + st, STYLES.get(st, "")))
    if C["sorts"]:
        base_magie = mods[C["sorts"]] + pm
    else:
        base_magie = mods["INT"] + (pm if "Arcanes" in comps else 0)
    combat = dict(
        attaques=PG.attaques_par_action(classe, niveau), rage=PG.RAGES[niveau - 1]
        if classe == "Barbare" else 0, degats_rage=PG.degats_rage(niveau),
        sournoise=PG.sournoise(niveau) if classe == "Roublard" else 0,
        arts=PG.arts_martiaux(niveau) if classe == "Moine" else 0,
        credo=niveau if classe == "Moine" and niveau >= 2 else 0,
        souffle=PG.seconds_souffles(niveau) if classe == "Guerrier" else 0,
        fougue=PG.fougues(niveau) if classe == "Guerrier" else 0,
        inflexible=PG.inflexibles(niveau) if classe == "Guerrier" else 0,
        critique=(18 if niveau >= 15 else 19) if classe == "Guerrier" and niveau >= 3 else 20,
        imposition=5 * niveau if classe == "Paladin" else 0,
        conduits=PG.conduits(classe, niveau), formes=PG.formes_sauvages(niveau)
        if classe == "Druide" else 0, ennemi=PG.ennemi_jure(niveau) if classe == "Rôdeur"
        else 0, tour_mult=PG.multiplicateur_tour(niveau), sorcellerie=2
        if classe == "Ensorceleur" else 0, init_avantage=(classe == "Barbare" and niveau >= 7)
        or (classe == "Guerrier" and niveau >= 3))
    return dict(
        niveau=niveau, maitrise=pm, sous_classe=sous_classe, styles=styles,
        manifestations=manifs, car=car, mods=mods, sac=sac, po=po, dons=liste_dons, ca=ca,
        source_ca=source_ca, comps=comps, expertise=expertise, bonus_comp=bonus_comp, pv=pv,
        init=init, vitesse=vitesse(E, car, sac), taille=E.get("taille") or S["taille"],
        vision=36 if E.get("heritage") == "Drow" else S["vision"],
        perception=10 + bonus_comp["Perception"], sauvegardes=sauvegardes,
        bonus_sauv=bonus_sauv, langues=langues, outils=outils_maitrises(E), magie=magie,
        autres_sorts=autres, traits=traits, aptitudes=aptitudes,
        attaques=attaques(E, car, sac, pm, styles, "Pacte de la lame" in manifs),
        resist=resistances(E, niveau), combat=combat, de_vie=de_vie,
        jeu={"force": mods["FOR"] + (pm if "Athlétisme" in comps else 0),
             "ruse": mods["DEX"] + (pm if "Discrétion" in comps or "Escamotage" in comps
                                    else 0),
             "magie": base_magie})
