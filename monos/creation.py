"""Assistant de création de personnage : niveau 1, règles du SRD 5.2.1.

This work includes material from the System Reference Document 5.2.1 ("SRD 5.2.1")
by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1
is licensed under the Creative Commons Attribution 4.0 International License, available
at https://creativecommons.org/licenses/by/4.0/legalcode.

Chaque choix montre sa description en direct : pas de « Valider ? Oui / Non ».
"""
import random
import time

import regles as R
import ui
from ui import Champ, Groupe, Option, m

SUIVANT, RETOUR, FINI, ABANDON = "suivant", "retour", "fini", "abandon"
TITRE = "CRÉATION"


def kv(cle, valeur, role="t"):
    return m("d") + cle + " " + m(role) + valeur


def puce(nom, desc=""):
    return m("a") + "▸ " + m("b") + nom + ((m("d") + " — " + desc) if desc else "")


def intro(texte):
    return m("d") + texte


def et_liste(noms):
    noms = list(noms)
    if not noms:
        return "aucune"
    return ", ".join(noms[:-1]) + (" et " if len(noms) > 1 else "") + noms[-1]


def armures_txt(cats):
    noms = [R.CATEGORIES_ARMURES[c] for c in ("légère", "intermédiaire", "lourde") if c in cats]
    if "bouclier" in cats:
        noms.append("boucliers")
    return et_liste(noms)


def caracs(E):
    """Valeurs finales actuelles (ou celles conseillées si pas encore choisies)."""
    if E.get("valeurs") and E.get("bonus") is not None and E.get("bonus_hist") == E.get(
            "historique"):
        return R.caracs_finales(E)
    return dict(R.CLASSES[E["classe"]]["tableau"])


# ------------------------------------------------------------------ aperçus

def apercu_classe(nom):
    C = R.CLASSES[nom]
    lien = " ou " if nom == "Guerrier" else " et "
    niveau = m("a") + "●" * C["difficulte"] + m("f") + "●" * (3 - C["difficulte"])
    lignes = [m("t") + C["resume"], "",
              m("b") + "d%d" % C["de"] + m("d") + " · " + m("t")
              + lien.join(R.NOMS_CARAC[k] for k in C["principale"]) + m("d") + " · aime "
              + m("t") + C["aime"],
              kv("Complexité", niveau),
              kv("Sauvegardes", et_liste(R.NOMS_CARAC[k] for k in C["sauvegardes"])),
              kv("Armures", armures_txt(C["armures"])),
              kv("Armes", C["armes"]), ""]
    lignes += [puce(n, c) for n, _, c in C["aptitudes"]]
    return (nom.upper(), "\n".join(lignes))


def apercu_historique(nom):
    H = R.HISTORIQUES[nom]
    don = H["don"] + (" (%s)" % H["liste_don"] if H["liste_don"] else "")
    outil = "une boîte de jeux au choix" if H["outil"] == "{jeu}" else H["outil"]
    objets = ", ".join("Boîte de jeux" if o == "{jeu}" else o for o in H["lot"][0])
    lignes = [m("t") + H["resume"], "",
              kv("Bonus", et_liste(R.NOMS_CARAC[k] for k in H["carac"])),
              kv("Compétences", et_liste(H["comps"])),
              kv("Outil", outil), "",
              puce(don, R.DONS[H["don"]]), "",
              kv("Équipement", "%s, %d po — ou bien 50 po" % (objets, H["lot"][1]))]
    return (nom.upper(), "\n".join(lignes))


def apercu_espece(nom):
    S = R.ESPECES[nom]
    taille = {"M": "Moyenne", "P": "Petite", "M ou P": "Moyenne ou Petite"}[S["taille"]]
    lignes = [m("t") + S["resume"], "",
              kv("Taille", taille) + "    " + kv("Vitesse", R.metres(S["vitesse"])), ""]
    lignes += [puce(n, d) for n, d in S["traits"]]
    return (nom.upper(), "\n".join(lignes))


def apercu_sort(nom):
    s = R.SORTS[nom]
    niveau = "Tour de magie" if s["niv"] == 0 else "Sort de niveau 1"
    tags = " · ".join([niveau] + s["tags"])
    return (nom.upper(), m("t") + s["desc"] + "\n\n" + m("a") + tags)


def tag_sort(nom):
    t = R.SORTS[nom]["tags"]
    court = {"rituel": "rituel", "concentration": "conc.", "réaction": "réaction",
             "action bonus": "bonus"}
    return " ".join(court[x] for x in t if x in court)


def option_sort(nom):
    return Option(nom[0].upper() + nom[1:], tag_sort(nom), apercu=lambda n=nom: apercu_sort(n),
                  cle=nom)


def option_comp(nom, E):
    k = R.CARAC_COMP[nom]
    bonus = R.mod(caracs(E)[k]) + R.MAITRISE
    texte = (m("t") + R.DESC_COMP[nom] + "\n\n" + kv("Caractéristique", R.NOMS_CARAC[k])
             + "\n" + kv("Bonus si maîtrisée", R.signe(bonus), "A"))
    return Option(nom, k, apercu=(nom.upper(), texte))


def option_outil(nom):
    if nom in R.INSTRUMENTS:
        desc = "Instrument de musique : jouer, accompagner un chant, captiver un public."
    elif nom in R.JEUX:
        desc = "Boîte de jeux : jouer, parier et lire le jeu des autres."
    elif nom in R.OUTILS_ARTISAN:
        desc = "Outil d'artisan : fabriquer, réparer et estimer les objets de ce métier."
    else:
        desc = "Outil spécialisé, utile dans des situations particulières."
    return Option(nom, "outil", apercu=(nom.upper(), m("t") + desc))


def option_arme(nom):
    a = R.ARMES[nom]
    props = ", ".join(a["props"]) or "aucune"
    texte = (kv("Dégâts", "%s %s" % (a["des"], a["type"]), "b") + "\n"
             + kv("Type", "arme %s, %s" % ("courante" if a["cat"] == "courante" else "de guerre",
                                           "corps à corps" if a["genre"] == "cac" else "distance"))
             + "\n" + kv("Propriétés", props) + "\n\n"
             + puce("Botte : " + a["botte"], R.BOTTES[a["botte"]]))
    return Option(nom, a["botte"], apercu=(nom.upper(), texte))


# ------------------------------------------------------------------ groupes de choix

def groupes_competences(E):
    """Les groupes les plus restreints d'abord, pour ne pas se priver d'un choix."""
    C, H = R.CLASSES[E["classe"]], R.HISTORIQUES[E["historique"]]
    deja = {c: "historique" for c in H["comps"]}
    groupes = []
    if E["espece"] == "Elfe":
        groupes.append(("comps_elfe", Groupe("Sens aiguisés (elfe)", 1, [option_comp(c, E) for c in (
            "Intuition", "Perception", "Survie")], deja, E.get("comps_elfe"))))
    groupes.append(("comps_classe", Groupe("Compétences de classe", C["nb"],
                                           [option_comp(c, E) for c in C["comps"]], deja,
                                           E.get("comps_classe"))))
    if E["espece"] == "Humain":
        groupes.append(("comps_humain", Groupe("Compétent (humain)", 1, [
            option_comp(c, E) for c, _, _ in R.COMPETENCES], deja, E.get("comps_humain"))))
        if E.get("don_humain") == "Doué":
            deja2 = dict(deja)
            for o in [H["outil"]] + R.CLASSES[E["classe"]]["outils"]:
                deja2[o] = "déjà maîtrisé"
            opts = [option_comp(c, E) for c, _, _ in R.COMPETENCES] + [
                option_outil(o) for o in R.TOUS_OUTILS]
            groupes.append(("doue", Groupe("Doué", 3, opts, deja2, E.get("doue"))))
    return groupes


def groupes_outils(E):
    C, H = R.CLASSES[E["classe"]], R.HISTORIQUES[E["historique"]]
    deja = {}
    for o in [H["outil"]] + C["outils"] + [x for x in E.get("doue", []) if x not in R.CARAC_COMP]:
        deja[o] = "déjà maîtrisé"
    groupes = []
    if E["classe"] == "Barde":
        groupes.append(("instruments", Groupe("Instruments (Barde)", 3, [
            option_outil(o) for o in R.INSTRUMENTS], deja, E.get("instruments"))))
    if E["classe"] == "Moine":
        groupes.append(("outil_moine", Groupe("Outil ou instrument (Moine)", 1, [
            option_outil(o) for o in R.OUTILS_ARTISAN + R.INSTRUMENTS], deja,
            E.get("outil_moine"))))
    if H["outil"] == "{jeu}":
        groupes.append(("jeu", Groupe("Boîte de jeux (Soldat)", 1, [
            option_outil(o) for o in R.JEUX], deja, E.get("jeu"))))
    langue = lambda n, d: Option(n, "", apercu=(n.upper(), m("t") + d[0].upper() + d[1:] + "."))
    groupes.append(("langues", Groupe("Langues", 2, [langue(n, d) for n, d in R.LANGUES], {},
                                      E.get("langues"))))
    if E["classe"] == "Roublard":
        groupes.append(("langue_roublard", Groupe("Langue en plus (Roublard)", 1, [
            langue(n, d) for n, d in R.LANGUES + R.LANGUES_RARES], {},
            E.get("langue_roublard"))))
    return groupes


def groupes_expertise(E):
    comps = R.comps_maitrisees(E)
    return [("expertise", Groupe("Expertise", 2, [option_comp(c, E) for c in comps], {},
                                 E.get("expertise")))]


def bottes_defaut(E):
    eligibles = R.armes_bottes(E)
    sac = R.inventaire(E)[0] if E.get("lot_classe") else []
    out = []
    for o in sac:
        a = R.arme_de(o)
        if a and a in eligibles and a not in out:
            out.append(a)
    return out


def groupes_bottes(E):
    n = R.CLASSES[E["classe"]]["bottes"]
    choisis = E.get("bottes") if E.get("bottes") is not None else bottes_defaut(E)
    return [("bottes", Groupe("Bottes d'arme", n, [option_arme(a) for a in R.armes_bottes(E)],
                              {}, choisis))]


def groupes_sorts(E):
    C = R.CLASSES[E["classe"]]
    tours, niv1 = R.LISTES[E["classe"]]
    groupes = []
    if R.nb_tours(E):
        groupes.append(("tours", Groupe("Tours de magie", R.nb_tours(E),
                                        [option_sort(s) for s in tours],
                                        R.sorts_connus(E, "tours"), E.get("tours"))))
    if E["classe"] == "Magicien":
        groupes.append(("grimoire", Groupe("Grimoire", 6, [option_sort(s) for s in niv1],
                                           R.sorts_connus(E, "grimoire"), E.get("grimoire"))))
    else:
        groupes.append(("sorts", Groupe("Sorts préparés", C["prepares"],
                                        [option_sort(s) for s in niv1],
                                        R.sorts_connus(E, "sorts"), E.get("sorts"))))
    return groupes


def groupes_prepares(E):
    grimoire = E.get("grimoire", [])
    return [("sorts", Groupe("Sorts préparés", 4, [option_sort(s) for s in grimoire], {},
                             E.get("sorts")))]


def groupes_codex(E):
    return [("codex_tours", Groupe("Tours de magie (toutes listes)", 3,
                                   [option_sort(s) for s in R.TOUS_TOURS],
                                   R.sorts_connus(E, "codex_tours"), E.get("codex_tours"))),
            ("codex_rituels", Groupe("Rituels de niveau 1", 2,
                                     [option_sort(s) for s in R.RITUELS_1],
                                     R.sorts_connus(E, "codex_rituels"),
                                     E.get("codex_rituels")))]


def carac_magie_defaut(E):
    k = R.CLASSES[E["classe"]]["sorts"]
    if k in ("INT", "SAG", "CHA"):
        return k
    v = caracs(E)
    return max(("INT", "SAG", "CHA"), key=lambda c: v[c])


def groupes_initie(E):
    groupes = []
    for cle, liste in R.initiations(E):
        carac = [Option(R.NOMS_CARAC[k], k, apercu=(R.NOMS_CARAC[k].upper(), m("t") + (
            "Caractéristique utilisée pour lancer ces sorts. Votre modificateur : %s."
            % R.signe(R.mod(caracs(E)[k])))), cle=k) for k in ("INT", "SAG", "CHA")]
        choix = E.get(cle + "_carac") or carac_magie_defaut(E)
        tours, niv1 = R.LISTES[liste]
        groupes += [
            (cle + "_carac", Groupe("Incantation (%s)" % liste, 1, carac, {}, [choix])),
            (cle + "_tours", Groupe("Tours de magie (%s)" % liste, 2,
                                    [option_sort(s) for s in tours],
                                    R.sorts_connus(E, cle + "_tours"), E.get(cle + "_tours"))),
            (cle + "_sort", Groupe("Sort de niveau 1 (%s)" % liste, 1,
                                   [option_sort(s) for s in niv1],
                                   R.sorts_connus(E, cle + "_sort"), E.get(cle + "_sort")))]
    return groupes


def _valeur(E, cle, g):
    if cle.endswith("_carac"):
        return E.get(cle) == (g.choisis[0] if g.choisis else None)
    return list(E.get(cle) or []) == g.choisis


def complet_groupes(fabrique):
    """Complet si chaque groupe est rempli et que rien d'obsolète ne traîne dans les choix."""
    def test(E):
        paires = fabrique(E)
        return ui.complet([g for _, g in paires]) and all(_valeur(E, c, g) for c, g in paires)
    return test


def normaliser(E):
    """Remet chaque liste de choix au propre (classe ou espèce changée en cours de route)."""
    fabriques = [groupes_competences, groupes_outils]
    if E["classe"] == "Roublard":
        fabriques.append(groupes_expertise)
    if R.CLASSES[E["classe"]]["bottes"]:
        fabriques.append(groupes_bottes)
    if R.CLASSES[E["classe"]]["sorts"]:
        fabriques.append(groupes_sorts)
    if E["classe"] == "Magicien":
        fabriques.append(groupes_prepares)
    if E.get("manifestation") == "Pacte du grimoire" and E["classe"] == "Occultiste":
        fabriques.append(groupes_codex)
    if R.initiations(E):
        fabriques.append(groupes_initie)
    for fabrique in fabriques:
        for cle, g in fabrique(E):
            if cle.endswith("_carac"):
                if g.choisis:
                    E[cle] = g.choisis[0]
            else:
                E[cle] = list(g.choisis)
    return E


def etape_groupes(fabrique, titre, texte):
    def lancer(E, et):
        paires = fabrique(E)
        ok = ui.cocher(TITRE + " · " + titre.upper(), [g for _, g in paires], etape=et,
                       intro=intro(texte(E) if callable(texte) else texte))
        for cle, g in paires:
            if cle.endswith("_carac"):
                if g.choisis:
                    E[cle] = g.choisis[0]
            else:
                E[cle] = list(g.choisis)
        return SUIVANT if ok else RETOUR
    return lancer


# ------------------------------------------------------------------ étapes simples

def etape_liste(titre, cle, noms, fabrique_option, texte):
    def lancer(E, et):
        liste = noms(E) if callable(noms) else noms
        opts = [fabrique_option(n, E) for n in liste]
        defaut = liste.index(E[cle]) if E.get(cle) in liste else 0
        t = titre(E) if callable(titre) else titre
        i = ui.choisir(TITRE + " · " + t.upper(), opts, etape=et, defaut=defaut,
                       intro=intro(texte(E) if callable(texte) else texte))
        if i is None:
            return RETOUR
        E[cle] = liste[i]
        return SUIVANT
    return lancer


def opt_classe(n, E):
    C = R.CLASSES[n]
    return Option(n, "d%d · %s" % (C["de"], "/".join(C["principale"])),
                  apercu=apercu_classe(n))


def opt_historique(n, E):
    return Option(n, " ".join(R.HISTORIQUES[n]["carac"]), apercu=apercu_historique(n))


def opt_espece(n, E):
    S = R.ESPECES[n]
    return Option(n, "%s · %s" % (S["taille"], R.metres(S["vitesse"])), apercu=apercu_espece(n))


def opt_heritage(n, E):
    S = R.ESPECES[E["espece"]]
    return Option(n, S["sous"][n][0], apercu=(n.upper(), m("t") + S["sous"][n][1]))


def dons_humain(E):
    H = R.HISTORIQUES[E["historique"]]
    noms = ["Doué"] + ["Initié à la magie (%s)" % l for l in ("Clerc", "Druide", "Magicien")
                       if l != H["liste_don"]] + ["Sauvagerie martiale", "Vigilant"]
    return [n for n in noms if n != H["don"] or n == "Doué"]


def opt_don(n, E):
    base = n.split(" (")[0]
    texte = m("t") + R.DONS[base]
    if base == "Doué":
        texte += "\n\n" + m("d") + "Vous les choisirez avec vos compétences."
    elif base == "Initié à la magie":
        texte += "\n\n" + m("d") + "Vous choisirez les sorts un peu plus loin."
    return Option(n, "don d'origine", apercu=(n.upper(), texte))


def opt_aptitude(n, E):
    if E["classe"] == "Guerrier":
        desc = R.STYLES[n]
    elif E["classe"] == "Occultiste":
        desc = R.MANIFESTATIONS[n]
    else:
        desc = R.ORDRES[E["classe"]][1][n]
    return Option(n, "", apercu=(n.upper(), m("t") + desc))


def noms_aptitude(E):
    if E["classe"] == "Guerrier":
        return list(R.STYLES)
    if E["classe"] == "Occultiste":
        return list(R.MANIFESTATIONS)
    return list(R.ORDRES[E["classe"]][1])


def cle_aptitude(E):
    return {"Guerrier": "style", "Occultiste": "manifestation"}.get(E.get("classe"), "ordre")


def titre_aptitude(E):
    if E["classe"] == "Guerrier":
        return "Style de combat"
    if E["classe"] == "Occultiste":
        return "Manifestation"
    return R.ORDRES[E["classe"]][0]


def etape_aptitude(E, et):
    cle = cle_aptitude(E)
    lancer = etape_liste(titre_aptitude, cle, noms_aptitude, opt_aptitude,
                         lambda E: "Une aptitude de niveau 1 propre à votre classe.")
    return lancer(E, et)


def grille_alignement(choisi):
    lignes = [m("d") + "            Loyal    Neutre   Chaotique"]
    for ligne, nom_l in enumerate(("Bon", "Neutre", "Mauvais")):
        cases = ""
        for col in range(3):
            if (ligne, col) == choisi:
                cases += m("A") + "   ●     "
            else:
                cases += m("f") + "   ·     "
        lignes.append(m("d") + "  %-9s" % nom_l + cases)
    return lignes


def opt_alignement(n, E):
    nom, l, c, desc = next(a for a in R.ALIGNEMENTS if a[0] == n)
    texte = "\n".join(grille_alignement((l, c))) + "\n\n" + m("t") + desc
    return Option(n, "", apercu=(n.upper(), texte))


# ------------------------------------------------------------------ étapes particulières

def etape_details(E, et):
    S = R.ESPECES[E["espece"]]
    champs = []
    taille = None
    if S["taille"] == "M ou P":
        taille = Champ("Taille", [("M", "Moyenne"), ("P", "Petite")], 0, apercu=lambda c: (
            "TAILLE", m("t") + ("Moyenne : environ 1,20 m à 2,10 m." if c == "M" else
                                "Petite : environ 0,60 m à 1,20 m.")))
        taille.regler(E.get("taille") or "M")
        champs.append(taille)
    carac = None
    if S["carac_sorts"]:
        sorts = R.sorts_espece(E)
        carac = Champ("Incantation", [(k, R.NOMS_CARAC[k]) for k in ("INT", "SAG", "CHA")], 0,
                      apercu=lambda c: ("INCANTATION", m("t") + "Caractéristique utilisée pour "
                                        "les sorts de votre espèce : %s.\n\n%s" % (
                                            et_liste(sorts), kv("Votre modificateur",
                                                                R.signe(R.mod(caracs(E)[c])),
                                                                "A"))))
        carac.regler(E.get("carac_espece") or carac_magie_defaut(E))
        champs.append(carac)
    ok = ui.formulaire(TITRE + " · DÉTAILS", champs, etape=et,
                       intro=intro("Derniers détails de votre espèce : les valeurs proposées "
                                   "conviennent très bien."))
    if taille:
        E["taille"] = taille.cle
    if carac:
        E["carac_espece"] = carac.cle
    E["details_espece"] = E["espece"]
    return SUIVANT if ok else RETOUR


def etape_equipement(E, et):
    C, H = R.CLASSES[E["classe"]], R.HISTORIQUES[E["historique"]]
    lots = sorted(C["lots"])

    def ap_classe(cle):
        objets, po = C["lots"][cle]
        lignes = [m("a") + "▸ " + m("t") + o for o in R.remplacer(objets, E)]
        lignes.append(m("A") + "%d pièces d'or" % po)
        return ("LOT %s DE CLASSE" % cle, "\n".join(lignes))

    def ap_hist(cle):
        if cle == "B":
            return ("LOT B", m("A") + "50 pièces d'or")
        lignes = [m("a") + "▸ " + m("t") + o for o in R.remplacer(H["lot"][0], E)]
        lignes.append(m("A") + "%d pièces d'or" % H["lot"][1])
        return ("LOT A D'HISTORIQUE", "\n".join(lignes))

    champ_c = Champ("Lot de classe", [(k, "Lot %s" % k if C["lots"][k][0] else "%d po" % C[
        "lots"][k][1]) for k in lots], 0, apercu=ap_classe)
    champ_c.regler(E.get("lot_classe") or "A")
    champ_h = Champ("Lot d'historique", [("A", "Lot A"), ("B", "50 po")], 0, apercu=ap_hist)
    champ_h.regler(E.get("lot_historique") or "A")
    champs = [champ_c, champ_h]
    champ_i = None
    if E["classe"] == "Barde":
        connus = E.get("instruments") or []
        ordre = connus + [i for i in R.INSTRUMENTS if i not in connus]
        champ_i = Champ("Instrument", [(i, i) for i in ordre], 0, apercu=lambda c: (
            c.upper(), m("t") + "L'instrument du lot A de classe."))
        champ_i.regler(E.get("instrument") or ordre[0])
        champs.append(champ_i)

    def appliquer(_=None):
        E["lot_classe"], E["lot_historique"] = champ_c.cle, champ_h.cle
        if champ_i:
            E["instrument"] = champ_i.cle

    def bilan():
        appliquer()
        P = R.calculer(E)
        lignes = [m("a") + "▸ " + m("t") + o for o in P["sac"]]
        lignes.append(m("A") + "%d pièces d'or" % P["po"] + m("d") + "   ·   CA %d" % P["ca"])
        return ("VOTRE ÉQUIPEMENT", "\n".join(lignes))

    appliquer()
    ok = ui.formulaire(TITRE + " · ÉQUIPEMENT", champs, etape=et, au_changement=appliquer,
                       apercu_bouton=bilan,
                       intro=intro("Les lots de départ ; l'or seul vous laisse tout acheter "
                                   "plus tard."))
    appliquer()
    E["equipement_classe"] = E["classe"]
    return SUIVANT if ok else RETOUR


METHODES = [("standard", "Valeurs standard"), ("points", "Achat de points"),
            ("des", "Lancer 4d6")]


def preparer_caracs(E):
    C = R.CLASSES[E["classe"]]
    if not E.get("valeurs") or (E.get("methode", "standard") == "standard" and not E.get(
            "perso") and E.get("valeurs_classe") != E["classe"]):
        E["valeurs"] = dict(C["tableau"])
        E.update(methode="standard", perso=False, valeurs_classe=E["classe"])
    if E.get("bonus_hist") != E["historique"] or E.get("bonus") is None:
        E["bonus"] = R.combinaison_conseillee(E["classe"], E["historique"], E["valeurs"])
        E["bonus_hist"] = E["historique"]


def ranger(classe, valeurs):
    """Place des valeurs (de la plus haute à la plus basse) selon la classe."""
    return dict(zip(R.priorite(classe), sorted(valeurs, reverse=True)))


def etape_carac(E, et):
    preparer_caracs(E)
    C = R.CLASSES[E["classe"]]
    H = R.HISTORIQUES[E["historique"]]
    combis = R.combinaisons(E["historique"])
    rangs = ["methode", "bonus"] + list(R.CARAC) + ["relancer", "continuer"]
    pos = [len(rangs) - 1]
    etat = {"premier": True, "message": None, "faux": None}

    def visibles():
        return [r for r in rangs if r != "relancer" or E["methode"] == "des"]

    def jauge(total, role):
        n = max(0, min(17, total - 3))
        return m(role) + "━" * n + m("f") + "─" * (17 - n)

    def rangee_carac(k, choisi):
        W = ui.largeur_utile()
        r, rd = ("S", "z") if choisi else ("t", "d")
        base = E["valeurs"][k] if not etat["faux"] else etat["faux"][k]
        bonus = combis[E["bonus"]].get(k, 0)
        total = base + bonus
        etoile = m("S" if choisi else "a") + "★" if k in C["principale"] else " "
        fl = (m(r) + "◀", m(r) + "▶") if choisi else (" ", " ")
        s = (m(r) + (" ▶ " if choisi else "   ") + etoile + m(r) + " " + k + "   " + fl[0]
             + m(r) + "%2d" % base + fl[1] + "  " + m(rd) + "%-2s" % ("+%d" % bonus if bonus
                                                                     else "")
             + m(r) + "    %2d    " % total + m("S" if choisi else "a")
             + "%-3s" % R.signe(R.mod(total)) + " ")
        s += jauge(total, "S" if choisi else "a")
        return s + m(r) + " " * max(0, W - ui.largeur(s))

    def rangee_champ(label, valeur, choisi):
        W = ui.largeur_utile()
        r = "S" if choisi else "t"
        fl = m("S" if choisi else "f")
        droite = fl + "◀ " + m("S" if choisi else "a") + valeur + " " + fl + "▶ "
        gauche = m(r) + (" ▶ " if choisi else "   ") + label
        return gauche + m(r) + " " * max(1, W - ui.largeur(gauche) - ui.largeur(droite)) + droite

    def apercu(rang):
        if rang == "methode":
            textes = {
                "standard": "Les valeurs 15, 14, 13, 12, 10 et 8, déjà placées au mieux pour "
                            "votre classe. Sur une caractéristique, ◀ ▶ échange les valeurs.",
                "points": "27 points à dépenser ; chaque valeur va de 8 à 15 (13 coûte 5, 14 "
                          "coûte 7, 15 coûte 9). Sur une caractéristique, ◀ ▶ retire ou "
                          "ajoute un point.",
                "des": "Six jets de 4d6 dont on garde les trois meilleurs dés, rangés pour "
                       "votre classe. ◀ ▶ échange les valeurs."}
            return ("MÉTHODE", m("t") + textes[E["methode"]])
        if rang == "bonus":
            return ("BONUS D'HISTORIQUE", m("t") + "Votre historique (%s) augmente %s : +2 et "
                    "+1, ou +1 aux trois." % (E["historique"], et_liste(H["carac"])))
        if rang == "relancer":
            return ("RELANCER", m("t") + "Relance les six jets de 4d6 et range les résultats.")
        if rang == "continuer":
            v = R.caracs_finales(E)
            texte = "   ".join(m("d") + k + " " + m("b") + "%d" % v[k] + m("a") + " %s" % R.signe(
                R.mod(v[k])) for k in R.CARAC[:3])
            texte += "\n" + "   ".join(m("d") + k + " " + m("b") + "%d" % v[k] + m("a") + " %s"
                                       % R.signe(R.mod(v[k])) for k in R.CARAC[3:])
            if E["methode"] == "points":
                reste = 27 - R.cout_points(E["valeurs"])
                texte += "\n\n" + m("a" if reste == 0 else "r") + "Points restants : %d" % reste
            return ("RÉSULTAT", texte)
        texte = m("t") + R.DESC_CARAC[rang]
        if rang in C["principale"]:
            texte += "\n" + m("a") + "★ " + m("b") + "Caractéristique principale du %s." % E[
                "classe"].lower()
        if E["methode"] == "des" and E.get("tirage"):
            des = dict(E["tirage"]).get(E["valeurs"][rang])
            if des:
                garde = sorted(des, reverse=True)
                texte += "\n\n" + m("d") + "Dés : " + m("b") + " ".join(str(x) for x in garde[:3]) \
                    + m("x") + "  (" + str(garde[3]) + ")"
        return (R.NOMS_CARAC[rang].upper(), texte)

    def ecran(flash=False):
        W = ui.largeur_utile()
        haut = ui.entete(TITRE + " · CARACTÉRISTIQUES", et)
        haut += ui.envelopper(intro("Vos six caractéristiques. Les valeurs proposées suivent les "
                                    "conseils pour votre classe."), W) + [""]
        corps = []
        rang = visibles()[pos[0]] if pos[0] < len(visibles()) else "continuer"
        corps.append(rangee_champ("Méthode", dict(METHODES)[E["methode"]], rang == "methode"))
        corps.append(rangee_champ("Bonus " + E["historique"], R.texte_bonus(combis[E["bonus"]]),
                                  rang == "bonus"))
        corps.append(m("d") + "            base bonus total mod")
        for k in R.CARAC:
            corps.append(rangee_carac(k, rang == k))
        if E["methode"] == "points":
            reste = 27 - R.cout_points(E["valeurs"])
            corps.append(m("d") + "           Points restants : " + m("A" if reste == 0 else "r")
                         + "%d" % reste)
        elif E["methode"] == "des":
            corps.append(ui._rangee("Relancer les dés", "", rang == "relancer", flash))
        else:
            corps.append("")
        if rang == "continuer":
            corps.append(ui._rangee("Continuer", "", True, flash))
        else:
            corps.append(m("A") + "   Continuer ▶")
        a = apercu(rang)
        rows = ui.taille()[1]
        hb = rows - len(haut) - len(corps) - 2
        if hb >= 3:
            corps += [""] + ui.boite(a[0], a[1], min(hb, len(ui.envelopper(a[1], W - 4)) + 2))
        aide = etat["message"] or ui.pied(("↑↓", "ligne"), ("◀▶", "modifier"),
                                          ("Entrée", "valider"), ("Échap", "retour"))
        return ui._composer(haut, corps, aide)

    def lancer_des():
        tirages = [R.lancer_4d6() for _ in range(6)]
        if ui.OPTIONS.get("effets"):
            for i in range(9):
                etat["faux"] = {k: random.randint(3, 18) for k in R.CARAC}
                ui.peindre(ecran())
                time.sleep(0.05)
            etat["faux"] = None
        valeurs = sorted((t for _, t in tirages), reverse=True)
        E["valeurs"] = ranger(E["classe"], valeurs)
        E["tirage"] = [(t, des) for des, t in tirages]
        ui.vider()

    def echanger(k, sens):
        v = E["valeurs"][k]
        autres = sorted(set(x for c, x in E["valeurs"].items() if c != k))
        cible = [x for x in autres if (x > v if sens > 0 else x < v)]
        if not cible:
            return
        valeur = cible[0] if sens > 0 else cible[-1]
        autre = next(c for c in R.CARAC if c != k and E["valeurs"][c] == valeur)
        E["valeurs"][k], E["valeurs"][autre] = valeur, v
        E["perso"] = True

    while True:
        lignes = ecran()
        if etat["premier"]:
            ui.transition(lignes)
            etat["premier"] = False
        else:
            ui.peindre(lignes)
        etat["message"] = None
        k = ui.touche()
        liste = visibles()
        pos[0] = min(pos[0], len(liste) - 1)
        rang = liste[pos[0]]
        if k in ui.HAUT:
            pos[0] = (pos[0] - 1) % len(liste)
        elif k in ui.BAS:
            pos[0] = (pos[0] + 1) % len(liste)
        elif k in ui.RETOUR:
            return RETOUR
        elif k in ui.GAUCHE or k in ui.DROITE or (k == "espace" and rang in ("methode", "bonus")):
            sens = -1 if k in ui.GAUCHE else 1
            if rang == "methode":
                cles = [c for c, _ in METHODES]
                E["methode"] = cles[(cles.index(E["methode"]) + sens) % len(cles)]
                E["valeurs"] = dict(C["tableau"])
                E["perso"] = E["methode"] != "standard"
                E["valeurs_classe"] = E["classe"]
                if E["methode"] == "des":
                    lancer_des()
            elif rang == "bonus":
                E["bonus"] = (E["bonus"] + sens) % len(combis)
            elif rang in R.CARAC:
                if E["methode"] == "points":
                    v = E["valeurs"][rang] + sens
                    essai = dict(E["valeurs"])
                    essai[rang] = v
                    if 8 <= v <= 15 and R.cout_points(essai) <= 27:
                        E["valeurs"][rang] = v
                    elif v > 15:
                        etat["message"] = m("d") + "15 est le maximum à l'achat."
                    elif v >= 8:
                        etat["message"] = m("r") + "Plus assez de points."
                else:
                    echanger(rang, sens)
            elif rang == "relancer" and sens > 0:
                lancer_des()
            elif rang == "continuer" and sens > 0:
                ui._eclair(ecran(True))
                return SUIVANT
        elif k == "entree":
            if rang == "relancer":
                lancer_des()
            else:
                pos[0] = len(visibles()) - 1
                ui._eclair(ecran(True))
                return SUIVANT


def etape_nom(E, et):
    def apercu(nom):
        V = R.valides(E)
        sous = (" (%s)" % V["heritage"]) if V.get("heritage") else ""
        return ("VOTRE HÉROS", m("b") + nom + "\n" + m("t") + "%s %s%s · %s" % (
            E["classe"], E["espece"], sous, E["historique"]) + "\n" + m("d") + E.get(
            "alignement", ""))
    nom = ui.saisir(TITRE + " · NOM", "Comment s'appelle votre héros ?", E.get("nom", ""),
                    R.NOMS.get(E["espece"], ["Aldric"]), etape=et, apercu=apercu)
    if nom is None:
        return RETOUR
    E["nom"] = "".join(c for c in nom if c.isprintable() and c != ui.M).strip()[:22] or "Aldric"
    return SUIVANT


# ------------------------------------------------------------------ fiche

def texte_fiche(E, vie=None, sac=None, po=None, niveau=1, prog=None, xp=None,
                sac_affiche=None, P=None):
    """Fiche complète, en texte balisé pour ui.lire (P : fiche déjà calculée)."""
    import progression as PG
    E = R.valides(E)
    P = P or R.calculer(E, niveau, prog, sac, po)
    C = R.CLASSES[E["classe"]]
    W = ui.largeur_utile() - 2
    sac, po = P["sac"], P["po"]
    if sac_affiche is not None:
        sac = sac_affiche
    vie = P["pv"] if vie is None else vie
    L = []

    def titre(t):
        L.extend(["", m("A") + t, m("f") + "─" * W])

    sous = (" (%s)" % E["heritage"]) if E.get("heritage") else ""
    L.append(m("b") + E.get("nom", "?").upper() + m("d") + "  ·  %s niveau %d" % (
        E["classe"], P["niveau"]))
    L.append(m("t") + "%s%s · %s · %s · Taille %s" % (
        E["espece"], sous, E["historique"], E.get("alignement", "Neutre"), P["taille"]))
    if P["sous_classe"]:
        L.append(kv("Sous-classe", P["sous_classe"]))
    if xp is not None:
        suite = PG.seuil(P["niveau"] + 1) if P["niveau"] < 20 else None
        L.append(kv("Expérience", "%d XP" % xp + (" (niveau suivant : %d)" % suite
                                                   if suite else " (niveau maximum)")))
    titre("COMBAT")
    L.append(kv("Points de vie", "%d / %d" % (vie, P["pv"]), "b") + "     "
             + kv("CA", "%d" % P["ca"], "b") + m("d") + " (%s)" % P["source_ca"])
    L.append(kv("Initiative", R.signe(P["init"])) + "     " + kv("Vitesse", R.metres(P[
        "vitesse"])) + "     " + kv("Maîtrise", "+%d" % P["maitrise"]))
    L.append(kv("Dés de vie", "%dd%d" % (P["niveau"], C["de"])) + "     " + kv(
        "Perception passive", "%d" % P["perception"]) + (("     " + kv(
            "Vision", "%d m" % P["vision"])) if P["vision"] else ""))
    if P["resist"]:
        L.append(kv("Résistances", ", ".join(P["resist"])))
    titre("CARACTÉRISTIQUES")
    L.append(m("d") + "            valeur  mod   sauvegarde")
    for k in R.CARAC:
        maitre = k in P["sauvegardes"]
        js = P["bonus_sauv"][k]
        L.append(m("t") + "  %-12s" % R.NOMS_CARAC[k] + m("b") + "%3d" % P["car"][k]
                 + m("a") + "   %-4s" % R.signe(P["mods"][k]) + "  "
                 + (m("a") + "● " if maitre else m("f") + "○ ") + m("t") + R.signe(js))
    titre("COMPÉTENCES")
    for nom, k, _ in R.COMPETENCES:
        if nom in P["expertise"]:
            marque = m("A") + "◆ "
        elif nom in P["comps"]:
            marque = m("a") + "● "
        else:
            marque = m("f") + "○ "
        role = "b" if nom in P["comps"] else "d"
        L.append("  " + marque + m(role) + "%-16s" % nom + m("d") + "%-4s" % k + m(role)
                 + R.signe(P["bonus_comp"][nom]))
    L.append(m("d") + "  ● maîtrisée   ◆ expertise")
    titre("ATTAQUES")
    if P["combat"]["attaques"] > 1:
        L.append(m("d") + "  %d attaques par action Attaque." % P["combat"]["attaques"])
    for nom, toucher, degats, type_, botte in P["attaques"]:
        L.append(m("b") + "  " + nom + m("a") + "  " + R.signe(toucher) + m("d") + " pour toucher")
        L.append(m("t") + "    " + degats + " " + type_ + ((m("d") + " · botte " + m("a") + botte)
                                                         if botte else ""))
    if P["magie"] or P["autres_sorts"]:
        titre("SORTS")
        mg = P["magie"]
        if mg:
            empl = " · ".join("%d×niv %d" % (n, i + 1) for i, n in enumerate(mg["emplacements"])
                              if n)
            L.append(kv(R.NOMS_CARAC[mg["carac"]], "DD %d · attaque %s" % (
                mg["dd"], R.signe(mg["attaque"])), "b"))
            if empl:
                L.append(kv("Emplacements", empl))
            if mg["tours"]:
                L.append(kv("Tours de magie", ", ".join(mg["tours"])))
            if mg["grimoire"]:
                L.append(kv("Grimoire", ", ".join(mg["grimoire"])))
            if mg["sorts"]:
                L.append(kv("Sorts préparés", ", ".join(mg["sorts"])))
            if mg["toujours"]:
                L.append(kv("Toujours préparés", ", ".join(mg["toujours"])))
            if mg["arcanum"]:
                L.append(kv("Arcanum mystique", ", ".join(mg["arcanum"])))
        for titre_s, k, sorts in P["autres_sorts"]:
            if sorts:
                L.append(kv("%s (%s)" % (titre_s, k), ", ".join(sorts)))
    titre("APTITUDES DE CLASSE")
    L += [puce(n, d) for n, d in P["aptitudes"]]
    titre("TRAITS D'ESPÈCE")
    L += [puce(n, d) for n, d in P["traits"]]
    titre("DONS")
    faveurs = dict((n, d) for n, _, d in PG.FAVEURS)
    for d in P["dons"]:
        base = d.split(" (")[0]
        L.append(puce(d, R.DONS.get(base) or R.STYLES.get(base) or faveurs.get(base, "")))
    if E.get("bottes"):
        titre("BOTTES D'ARME")
        for a in E["bottes"]:
            L.append(puce(a + " : " + R.ARMES[a]["botte"], R.BOTTES[R.ARMES[a]["botte"]]))
    titre("MAÎTRISES")
    L.append(kv("Armures", armures_txt(R.armures_maitrisees(E))))
    L.append(kv("Armes", C["armes"] + (" et de guerre" if E.get("ordre") in (
        "Protecteur", "Gardien") else "")))
    L.append(kv("Outils", et_liste(P["outils"])))
    L.append(kv("Langues", et_liste(P["langues"])))
    titre("ÉQUIPEMENT")
    L += [m("a") + "▸ " + m("t") + o for o in sac]
    L.append(m("A") + "%d pièces d'or" % po)
    L += ["", m("d") + "Règles : SRD 5.2.1, Wizards of the Coast LLC, licence CC BY 4.0."]
    return "\n".join(L)


def carte(E, compacte=False):
    """Le résumé du héros affiché au récapitulatif."""
    E = R.valides(E)
    P = R.calculer(E)
    sous = (" (%s)" % E["heritage"]) if E.get("heritage") else ""
    lignes = [m("d") + "%s %s%s · %s · %s" % (E["classe"], E["espece"], sous, E["historique"],
                                            E.get("alignement", "")), ""]
    lignes.append(kv("PV", "%d" % P["pv"], "b") + "   " + kv("CA", "%d" % P["ca"], "b") + "   "
                  + kv("Init", R.signe(P["init"]), "b") + "   "
                  + kv("Vitesse", R.metres(P["vitesse"]), "b"))
    lignes.append("")
    for groupe in (R.CARAC[:3], R.CARAC[3:]):
        lignes.append("   ".join(m("d") + k + " " + m("b") + "%2d" % P["car"][k] + " " + m("a")
                                 + "%-3s" % R.signe(P["mods"][k]) for k in groupe))
    if not compacte:
        lignes += ["", kv("Compétences", ", ".join(P["comps"]))]
        armes = [a[0] for a in P["attaques"] if a[0] != "Mains nues"]
        if armes:
            lignes.append(kv("Armes", ", ".join(armes)))
    return ui.boite(E.get("nom", "?").upper(), "\n".join(lignes))


# ------------------------------------------------------------------ assistant


def toujours(E):
    return True


ETAPES = [
    # nom, titre, active, complète, lancer
    ("classe", "Classe", toujours, lambda E: E.get("classe") in R.CLASSES,
     etape_liste("Classe", "classe", list(R.CLASSES), opt_classe,
                 "Votre classe définit vos talents, votre façon de combattre et votre magie.")),
    ("historique", "Historique", toujours, lambda E: E.get("historique") in R.HISTORIQUES,
     etape_liste("Historique", "historique", list(R.HISTORIQUES), opt_historique,
                 "Votre passé : il donne un bonus de caractéristiques, un don, deux "
                 "compétences et de l'équipement.")),
    ("espece", "Espèce", toujours, lambda E: E.get("espece") in R.ESPECES,
     etape_liste("Espèce", "espece", list(R.ESPECES), opt_espece,
                 "Votre peuple d'origine et ses traits.")),
    ("heritage", "Héritage", lambda E: bool(R.ESPECES[E["espece"]]["sous"]),
     lambda E: E.get("heritage") in R.ESPECES[E["espece"]]["sous"],
     etape_liste(lambda E: R.ESPECES[E["espece"]]["titre_sous"], "heritage",
                 lambda E: list(R.ESPECES[E["espece"]]["sous"]), opt_heritage,
                 lambda E: "Ce que votre lignée vous a transmis.")),
    ("details", "Détails", lambda E: R.ESPECES[E["espece"]]["taille"] == "M ou P"
     or R.ESPECES[E["espece"]]["carac_sorts"], lambda E: E.get("details_espece") == E["espece"],
     etape_details),
    ("don", "Don d'origine", lambda E: E["espece"] == "Humain",
     lambda E: E.get("don_humain") in dons_humain(E),
     etape_liste("Don d'origine", "don_humain", dons_humain, opt_don,
                 "Polyvalent : en tant qu'humain, vous choisissez un don d'origine en plus.")),
    ("carac", "Caractéristiques", toujours,
     lambda E: bool(E.get("valeurs")) and E.get("bonus_hist") == E["historique"] and (
         E.get("methode") != "standard" or E.get("perso") or E.get("valeurs_classe") == E[
             "classe"]), etape_carac),
    ("competences", "Compétences", toujours, complet_groupes(groupes_competences),
     etape_groupes(groupes_competences, "Compétences",
                   "Celles de votre historique sont déjà acquises. Entrée coche ou décoche.")),
    ("outils", "Outils et langues", toujours, complet_groupes(groupes_outils),
     etape_groupes(groupes_outils, "Outils et langues",
                   "Vous parlez déjà le Commun.")),
    ("aptitude", "Aptitude", lambda E: E["classe"] in ("Guerrier", "Clerc", "Druide",
                                                         "Occultiste"),
     lambda E: E.get(cle_aptitude(E)) in noms_aptitude(E), etape_aptitude),
    ("equipement", "Équipement", toujours, lambda E: E.get("equipement_classe") == E["classe"],
     etape_equipement),
    ("expertise", "Expertise", lambda E: E["classe"] == "Roublard",
     complet_groupes(groupes_expertise),
     etape_groupes(groupes_expertise, "Expertise",
                   "Votre bonus de maîtrise est doublé dans deux de vos compétences.")),
    ("bottes", "Bottes d'arme", lambda E: R.CLASSES[E["classe"]]["bottes"] > 0,
     lambda E: E.get("bottes") is not None and complet_groupes(groupes_bottes)(E),
     etape_groupes(groupes_bottes, "Bottes d'arme",
                   lambda E: "Vous savez tirer le meilleur de %d armes : leur botte s'ajoute à "
                             "vos attaques." % R.CLASSES[E["classe"]]["bottes"])),
    ("sorts", "Sorts", lambda E: bool(R.CLASSES[E["classe"]]["sorts"]),
     complet_groupes(groupes_sorts),
     etape_groupes(groupes_sorts, "Sorts",
                   lambda E: "Magie de %s, avec %s. Entrée coche ou décoche." % (
                       E["classe"].lower(), R.NOMS_CARAC[R.CLASSES[E["classe"]]["sorts"]]))),
    ("prepares", "Sorts préparés", lambda E: E["classe"] == "Magicien",
     complet_groupes(groupes_prepares),
     etape_groupes(groupes_prepares, "Sorts préparés",
                   "Quatre sorts de votre grimoire, prêts à être lancés.")),
    ("codex", "Codex des ombres", lambda E: E.get("manifestation") == "Pacte du grimoire"
     and E["classe"] == "Occultiste", complet_groupes(groupes_codex),
     etape_groupes(groupes_codex, "Codex des ombres",
                   "Trois tours de magie et deux rituels, de n'importe quelle liste.")),
    ("initie", "Initié à la magie", lambda E: bool(R.initiations(E)),
     complet_groupes(groupes_initie),
     etape_groupes(groupes_initie, "Initié à la magie",
                   "Les sorts de votre don. Le sort de niveau 1 se lance une fois gratuitement "
                   "par repos long.")),
    ("alignement", "Alignement", toujours, lambda E: bool(E.get("alignement")),
     etape_liste("Alignement", "alignement", [a[0] for a in R.ALIGNEMENTS], opt_alignement,
                 "Les grandes lignes de la morale de votre héros.")),
    ("nom", "Nom", toujours, lambda E: bool(E.get("nom")), etape_nom),
    ("recap", "Récapitulatif", toujours, lambda E: False, None),
]


def resume_etape(nom, E):
    """Valeur actuelle d'une étape, pour la liste « Modifier »."""
    E = R.valides(E)
    if nom in ("classe", "historique", "espece", "heritage", "alignement", "nom"):
        return E.get({"espece": "espece"}.get(nom, nom), "")
    if nom == "details":
        return R.NOMS_CARAC.get(E.get("carac_espece"), "") or E.get("taille", "")
    if nom == "don":
        return E.get("don_humain", "")
    if nom == "aptitude":
        return E.get(cle_aptitude(E), "")
    if nom == "carac":
        v = R.caracs_finales(E)
        return " ".join("%d" % v[k] for k in R.CARAC)
    if nom == "equipement":
        return "lots %s et %s" % (E.get("lot_classe", "A"), E.get("lot_historique", "A"))
    if nom == "competences":
        return "%d maîtrisées" % len(R.comps_maitrisees(E))
    if nom == "outils":
        n = 1 + len(E.get("langues", []))
        return "%d langue%s" % (n, "s" if n > 1 else "")
    if nom == "expertise":
        return ", ".join(E.get("expertise", []))
    if nom == "bottes":
        return "%d armes" % len(E.get("bottes") or [])
    if nom == "sorts":
        if E["classe"] == "Magicien":
            return "%d tours, %d au grimoire" % (len(E.get("tours", [])), len(E.get("grimoire", [])))
        return "%d tours, %d sorts" % (len(E.get("tours", [])), len(E.get("sorts", [])))
    if nom == "prepares":
        return "%d préparés" % len(E.get("sorts", []))
    if nom == "codex":
        return "%d sorts" % (len(E.get("codex_tours", [])) + len(E.get("codex_rituels", [])))
    if nom == "initie":
        return ", ".join("%s (%s)" % (liste, E.get(cle + "_carac", "")) for cle, liste in
                         R.initiations(E))
    return ""


def recapitulatif(E, et, info):
    rows = ui.taille()[1]
    lignes_carte = carte(E, compacte=rows < 27)
    petit = rows < 24  # petit écran : la carte passe avant les aperçus
    avertissement = ""
    if info.get("remplace"):
        avertissement = "\n" + m("r") + "Remplacera la partie de %s." % info["remplace"]
    opts = [
        Option("Commencer l'aventure", "emplacement %d" % info["emplacement"], apercu=(
            "C'EST PARTI", m("t") + "Votre héros est enregistré et l'aventure commence."
            + avertissement)),
        Option("Fiche complète", "", apercu=("FICHE", m("t") + "Toutes les valeurs : "
                                             "compétences, attaques, sorts, aptitudes...")),
        Option("Modifier un choix", "", apercu=("MODIFIER", m("t") + "Revenez à une étape : vos "
                                                "autres choix sont conservés.")),
        Option("Abandonner", "", apercu=("ABANDONNER", m("t") + "Retour au menu principal ; ce "
                                         "héros ne sera pas enregistré.")),
    ]
    if petit:
        for o in opts:
            o.apercu = None
    defaut = 0
    while True:
        i = ui.choisir(TITRE + " · RÉCAPITULATIF", opts, etape=et, defaut=defaut,
                       intro="\n".join(lignes_carte))
        if i is None:
            return RETOUR
        defaut = i
        if i == 0:
            return FINI
        if i == 1:
            ui.lire("FICHE · " + E.get("nom", "").upper(), texte_fiche(E))
        elif i == 2:
            actives = [e for e in ETAPES if e[2](E) and e[0] != "recap"]
            choix = [Option(e[1], ui.couper(resume_etape(e[0], E), 24)) for e in actives]
            j = ui.choisir(TITRE + " · MODIFIER", choix, etape=et,
                           intro=intro("Choisissez l'étape à revoir."))
            if j is not None:
                return ("aller", actives[j][0])
        else:
            return ABANDON


def etapes_actives(E):
    if not all(E.get(c) for c in ("classe", "historique", "espece")):
        return ETAPES[:3]
    return [e for e in ETAPES if e[2](E)]


def creer(info):
    """Lance l'assistant. info = {"emplacement": n, "remplace": nom ou None}.
    Renvoie les choix (dict) ou None si le joueur revient au menu."""
    E = {}
    courant, retouche = "classe", False
    while True:
        actives = etapes_actives(E)
        noms = [e[0] for e in actives]
        if courant not in noms:
            courant = noms[-1]
        k = noms.index(courant)
        nom, _, _, _, lancer = actives[k]
        if len(actives) > 3:
            total = len(actives)
        else:  # estimation tant que l'espèce n'est pas choisie
            provisoire = dict(E, espece="Elfe")
            provisoire.setdefault("classe", "Guerrier")
            provisoire.setdefault("historique", "Acolyte")
            total = len(etapes_actives(provisoire))
        et = (k + 1, max(total, k + 1))
        if nom == "recap":
            r = recapitulatif(E, et, info)
        else:
            r = lancer(E, et)
        if r == RETOUR:
            if k == 0:
                return None
            courant = noms[k - 1]
            continue
        if r == FINI:
            return E
        if r == ABANDON:
            return None
        if isinstance(r, tuple):
            courant, retouche = r[1], True
            continue
        actives = etapes_actives(E)
        noms = [e[0] for e in actives]
        k = noms.index(nom) if nom in noms else 0
        suite = actives[k + 1:]
        if retouche:
            prochaine = next((e for e in suite if not e[3](E)), None)
            courant = prochaine[0] if prochaine else "recap"
            retouche = courant != "recap"
        else:
            courant = suite[0][0] if suite else "recap"


def finaliser(E):
    """La partie enregistrée : choix bruts + valeurs utiles au jeu."""
    E = R.valides(normaliser(dict(E)))
    P = R.calculer(E)
    return {"version": 2, "nom": E["nom"], "classe": E["classe"], "espece": E["espece"],
            "historique": E["historique"], "alignement": E.get("alignement"),
            "pvmax": P["pv"], "vie": P["pv"], "ca": P["ca"], "po": P["po"],
            "sac": list(P["sac"]), "car": P["car"], "competences": P["comps"],
            "base": P["jeu"], "choix": E, "scene": "debut", "recus": []}
