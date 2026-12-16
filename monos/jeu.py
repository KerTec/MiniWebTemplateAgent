#!/usr/bin/env python3
"""La Tour de Cendre : petit jeu de role textuel pour iSH."""
import json, os, random, shutil, sys, termios, textwrap, time, tty

import creation

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.expanduser("~/monos/jdr")
TITRE = "LA TOUR DE CENDRE"
FD = sys.stdin.fileno()
# teintes du plus sombre au plus vif (palette 256 couleurs, fond noir)
TEINTES = {
    "blanc": [234, 237, 240, 244, 248, 252, 255],
    "vert": [22, 22, 28, 34, 40, 46, 82],
    "bleu": [17, 18, 19, 25, 31, 39, 45],
    "ambre": [52, 58, 94, 130, 172, 214, 220],
    "rouge": [52, 52, 88, 124, 160, 196, 203],
}
# memes couleurs, du plus clair au plus fonce (fond blanc)
CLAIR = {
    "blanc": [254, 251, 248, 244, 240, 236, 232],
    "vert": [194, 157, 114, 71, 34, 28, 22],
    "bleu": [195, 153, 111, 69, 26, 19, 17],
    "ambre": [230, 223, 222, 179, 136, 130, 94],
    "rouge": [224, 217, 210, 167, 160, 124, 88],
}
VITESSES = {"lente": 2.0, "normale": 1.0, "rapide": 0.4}
ANCIENNES = {  # heros crees avant la creation complete
    "Guerrier": {"vie": 14, "force": 4, "ruse": 1, "magie": 0},
    "Mage": {"vie": 9, "force": 0, "ruse": 2, "magie": 4},
    "Voleur": {"vie": 11, "force": 1, "ruse": 4, "magie": 1},
}


# objet : (description, caracteristique amelioree, bonus) ; "soin" se consomme
OBJETS = {
    "Potion": ("rend 6 PV", "soin", 6),
    "Epee courte": ("+1 en force", "force", 1),
    "Baton de frene": ("+1 en magie", "magie", 1),
    "Dague fine": ("+1 en ruse", "ruse", 1),
    "Croc de loup": ("+1 en force", "force", 1),
    "Amulette usee": ("+1 en magie", "magie", 1),
}
DEPART = {"Guerrier": "Epee courte", "Mage": "Baton de frene", "Voleur": "Dague fine"}
PARTIE = None  # (emplacement, partie) pendant le jeu


def lire(chemin, defaut):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defaut


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(contenu, f, ensure_ascii=False)
    os.replace(chemin + ".tmp", chemin)


OPTIONS = {"couleur": "blanc", "vitesse": "normale", "effets": True, "fond": "noir"}
OPTIONS.update(lire(DONNEES + "/options.json", {}))


def pause(duree):
    if OPTIONS["effets"]:
        time.sleep(duree * VITESSES[OPTIONS["vitesse"]])


def teintes():
    return (TEINTES if OPTIONS["fond"] == "noir" else CLAIR)[OPTIONS["couleur"]]


def ecran(teinte):
    """Efface l'ecran, peint le fond et regle la couleur du texte."""
    fond = 231 if OPTIONS["fond"] == "blanc" else 16
    return "\033[0m\033[48;5;%dm\033[38;5;%dm\033[2J\033[3J\033[H" % (fond, teinte)


def largeur_ecran():
    return max(24, min(shutil.get_terminal_size().columns - 1, 40))


def cadre(*lignes):
    """Encadre des lignes ; None dessine une separation."""
    n = largeur_ecran() - 4
    corps = ["├%s┤" % ("─" * (n + 2)) if l is None else "│ %s │" % l[:n].ljust(n)
             for l in lignes]
    return "\n".join(["┌%s┐" % ("─" * (n + 2))] + corps + ["└%s┘" % ("─" * (n + 2))])


def completer(p):
    """Ajoute aux anciennes sauvegardes les champs de la fiche."""
    ancien = ANCIENNES.get(p["classe"], ANCIENNES["Guerrier"])
    p.setdefault("base", {k: ancien[k] for k in ("force", "ruse", "magie")})
    p.setdefault("pvmax", ancien["vie"])
    p.setdefault("sac", [DEPART.get(p["classe"], "Epee courte"), "Potion"])
    p.setdefault("recus", [])


def total(partie, stat):
    bonus = sum(OBJETS[o][2] for o in partie.get("sac", []) if o in OBJETS and OBJETS[o][1] == stat)
    return partie["base"][stat] + bonus


def inventaire():
    """Ecran du sac, ouvert avec la touche i ; on peut y boire une potion."""
    global PARTIE
    n, partie = PARTIE
    PARTIE = None  # pas de sac ouvert par-dessus le sac
    try:
        while True:
            sac = partie["sac"]
            maxi = partie["pvmax"]
            lignes = ["- %s%s" % (o, " (%s)" % OBJETS[o][0] if o in OBJETS else "") for o in sac]
            titre = cadre("INVENTAIRE", "PV %d/%d   %d po" % (
                partie["vie"], maxi, partie.get("po", 0)))
            peut_boire = "Potion" in sac and 0 < partie["vie"] < maxi
            choix = (["Boire une potion"] if peut_boire else []) + (
                ["Fiche du personnage"] if "car" in partie else []) + ["Refermer le sac"]
            action = choix[choisir("\n".join(lignes) or "(sac vide)", choix,
                                   anime=False, entete=titre)]
            if action == "Refermer le sac":
                return
            if action == "Fiche du personnage":
                message(creation.fiche(partie))
                continue
            sac.remove("Potion")
            partie["vie"] = min(maxi, partie["vie"] + OBJETS["Potion"][2])
            ecrire(emplacement(n), partie)
    finally:
        PARTIE = (n, partie)


def hud(partie, lieu):
    vie, maxi = partie["vie"], partie["pvmax"]
    pleins = (vie * 12 + maxi - 1) // maxi
    alerte = "  DANGER" if 0 < vie * 3 <= maxi else ""
    return cadre(
        lieu.upper(), None,
        "%s · %s" % (partie["nom"], partie["classe"]),
        "%s  CA %s" % (partie.get("espece", ""), partie.get("ca", "-")),
        "PV %s %d/%d%s" % ("█" * pleins + "░" * (12 - pleins), vie, maxi, alerte),
        "FOR %d  RUS %d  MAG %d" % tuple(total(partie, k) for k in ("force", "ruse", "magie")),
        "[i] Inventaire (%d)" % len(partie.get("sac", [])))


def mise_en_page(texte):
    largeur = max(20, min(shutil.get_terminal_size().columns - 1, 60))
    lignes = []
    for ligne in texte.split("\n"):
        lignes += textwrap.wrap(ligne, largeur) or [""]
    return "\n".join(lignes)


def dessiner(texte, teinte):
    sys.stdout.write(ecran(teinte) + texte + "\n")
    sys.stdout.flush()


def fondu(texte, entree=True):
    if not OPTIONS["effets"]:
        return
    rampe = teintes() if entree else teintes()[::-1]
    for teinte in rampe:
        dessiner(texte, teinte)
        pause(0.04)


def machine(texte, entete=""):
    """Ecrit le texte lettre par lettre sur un ecran vide."""
    if not OPTIONS["effets"]:
        dessiner(entete + texte, teintes()[-1])
        return
    sys.stdout.write(ecran(teintes()[-1]) + entete)  # le cadre apparait d'un coup
    for lettre in texte:
        sys.stdout.write(lettre)
        sys.stdout.flush()
        pause(0.012)
    sys.stdout.write("\n")


def touche():
    termios.tcflush(FD, termios.TCIFLUSH)  # ignore les touches tapees pendant une animation
    ancien = termios.tcgetattr(FD)
    try:
        tty.setcbreak(FD)
        recu = os.read(FD, 8).decode("utf-8", "ignore")
    finally:
        termios.tcsetattr(FD, termios.TCSADRAIN, ancien)
    if recu in ("", "\x04"):
        raise KeyboardInterrupt
    return recu


def choisir(texte, choix, anime=True, entete=""):
    """Affiche un ecran et renvoie le numero (depuis 0) du choix valide."""
    texte = mise_en_page(texte)
    position = 0
    def haut():
        e = entete() if callable(entete) else entete
        return e + "\n\n" if e else ""
    if anime:
        machine(texte, haut())
    while True:
        visibles = max(5, min(12, shutil.get_terminal_size().lines - 10))
        debut = max(0, min(position - visibles // 2, len(choix) - visibles))
        lignes = ["%s %d) %s" % ("▶" if i == position else " ", i + 1, c)
                  for i, c in enumerate(choix)][debut:debut + visibles]
        if debut:
            lignes.insert(0, "  ↑ ...")
        if debut + visibles < len(choix):
            lignes.append("  ↓ ...")
        menu = "\n".join(lignes)
        dessiner(haut() + texte + "\n\n" + mise_en_page(menu), teintes()[-1])
        k = touche()
        if k in ("i", "I") and PARTIE:
            inventaire()
            continue
        if k in ("z", "Z", "\033[A", "\033OA"):
            position = (position - 1) % len(choix)
        elif k in ("s", "S", "\033[B", "\033OB"):
            position = (position + 1) % len(choix)
        elif k in ("\r", "\n") or (k.isdigit() and 1 <= int(k) <= len(choix)):
            if k.isdigit():
                position = int(k) - 1
            fondu(haut() + texte, entree=False)
            return position


def message(texte, entete=""):
    choisir(texte, ["Continuer"], entete=entete)


def emplacement(n):
    return "%s/partie%d.json" % (DONNEES, n)


def charger(n):
    """Renvoie la partie, None si vide, False si le fichier est illisible."""
    if not os.path.exists(emplacement(n)):
        return None
    partie = lire(emplacement(n), False)
    cles = {"nom", "classe", "vie", "scene"}
    return partie if isinstance(partie, dict) and cles <= set(partie) else False


def resume(n, histoire):
    p = charger(n)
    if p is None:
        return "Emplacement %d : vide" % n
    if p is False or p["scene"] not in histoire:
        return "Emplacement %d : illisible" % n
    return "%d : %s (%s), %d PV, %s" % (
        n, p["nom"], p["classe"], p["vie"], histoire[p["scene"]]["lieu"])


def lancer_de(stat, bonus, difficulte, chanceux=False):
    de = random.randint(1, 20)
    if de == 1 and chanceux:
        de = random.randint(1, 20)
    titre = cadre("JET DE " + stat.upper(), "Bonus %+d  Objectif %d" % (bonus, difficulte))
    entete = titre + "\n\n"
    if OPTIONS["effets"]:
        for i in range(12):
            dessiner(entete + "     [ %2d ]" % random.randint(1, 20), teintes()[-1])
            pause(0.04 + i * 0.008)
    reussi = de == 20 or (de != 1 and de + bonus >= difficulte)
    verdict = "REUSSITE CRITIQUE !" if de == 20 else "ECHEC CRITIQUE !" if de == 1 \
        else "Reussi !" if reussi else "Rate."
    message("     [ %2d ]\n\n%d %+d = %d\n%s" % (de, de, bonus, de + bonus, verdict), titre)
    return reussi


def jouer(n, partie, histoire):
    global PARTIE
    completer(partie)
    PARTIE = (n, partie)
    try:
        aventure(n, partie, histoire)
    finally:
        PARTIE = None


def aventure(n, partie, histoire):
    while True:
        scene = histoire[partie["scene"]]
        texte = scene["texte"]
        objet = scene.get("objet")
        if objet and partie["scene"] not in partie["recus"]:
            partie["recus"].append(partie["scene"])
            partie["sac"].append(objet)
        if objet:
            texte += "\n\nObjet obtenu : " + objet
        ecrire(emplacement(n), partie)

        def barre():
            return hud(partie, scene["lieu"])
        if "fin" in scene:
            message(texte + "\n\nFIN : " + scene["fin"], barre)
            return
        possibles = scene["choix"]
        i = choisir(texte, [c["texte"] for c in possibles] + ["Menu principal (partie sauvee)"],
                    entete=barre)
        if i == len(possibles):
            return
        c = possibles[i]
        if "jet" not in c:
            partie["scene"] = c["vers"]
        elif lancer_de(c["jet"], total(partie, c["jet"]), c["difficulte"],
                       partie.get("espece") == "Halfelin"):
            partie["scene"] = c["vers"]
        else:
            partie["vie"] = max(0, partie["vie"] - c["degats"])
            perte = "Vous perdez %d PV." % c["degats"]
            if not partie["vie"] and partie.get("espece") == "Orc" and not partie.get("acharne"):
                partie["vie"], partie["acharne"] = 1, True
                perte += "\nAcharnement : vous restez debout avec 1 PV !"
            partie["scene"] = c["echec"] if partie["vie"] > 0 else "mort"
            message(perte)


def nouvelle_partie(histoire):
    n = choisir("Dans quel emplacement ?",
                [resume(i, histoire) for i in (1, 2, 3)] + ["Retour"]) + 1
    if n == 4:
        return
    if charger(n) is not None and choisir(
            "Cet emplacement contient deja une partie. L'effacer ?", ["Non", "Oui"]) != 1:
        return
    dessiner("Nom de votre heros (puis Entree) :", teintes()[-1])
    termios.tcflush(FD, termios.TCIFLUSH)
    nom = "".join(c for c in input("> ") if c.isprintable()).strip()[:20] or "Aldric"
    while True:
        partie = creation.creer(nom, sys.modules[__name__])
        if choisir(creation.fiche(partie), ["Commencer l'aventure", "Recommencer"],
                   anime=False) == 0:
            break
    jouer(n, partie, histoire)


def continuer(histoire):
    i = choisir("Quelle partie reprendre ?",
                [resume(n, histoire) for n in (1, 2, 3)] + ["Retour"])
    if i == 3:
        return
    partie = charger(i + 1)
    if not partie or partie["scene"] not in histoire:
        message("Aucune partie lisible dans cet emplacement.")
    else:
        jouer(i + 1, partie, histoire)


def parametres():
    while True:
        i = choisir("PARAMETRES\nLa taille du texte se regle dans iSH (icone d'engrenage).", [
            "Couleur : " + OPTIONS["couleur"],
            "Vitesse : " + OPTIONS["vitesse"],
            "Effets : " + ("oui" if OPTIONS["effets"] else "non"),
            "Fond de l'ecran : " + OPTIONS["fond"],
            "Retour"], anime=False)
        if i == 4:
            return
        if i == 2:
            OPTIONS["effets"] = not OPTIONS["effets"]
        else:
            cle, valeurs = [("couleur", list(TEINTES)), ("vitesse", list(VITESSES)),
                            None, ("fond", ["noir", "blanc"])][i]
            actuel = valeurs.index(OPTIONS[cle]) if OPTIONS[cle] in valeurs else 0
            OPTIONS[cle] = valeurs[(actuel + 1) % len(valeurs)]
        ecrire(DONNEES + "/options.json", OPTIONS)


def main():
    if not sys.stdin.isatty():
        sys.exit("Lancez le jeu dans un terminal.")
    histoire = lire(ICI + "/histoire.json", None)
    if not histoire:
        sys.exit("histoire.json introuvable ou mal ecrit.")
    titre = "\n\n   === %s ===\n\n   un jeu de role textuel" % TITRE
    fondu(titre)
    pause(0.8)
    fondu(titre, entree=False)
    while True:
        i = choisir("",
                    ["Nouvelle partie", "Continuer", "Parametres", "Aide", "Quitter"], anime=False,
                    entete=cadre(TITRE, "un jeu de role textuel"))
        if i == 0:
            nouvelle_partie(histoire)
        elif i == 1:
            continuer(histoire)
        elif i == 2:
            parametres()
        elif i == 3:
            message("AIDE\n\nz : monter\ns : descendre\nEntree : valider\n"
                    "1 a 9 : choisir directement\ni : inventaire (en jeu)\nCtrl+C : quitter (touche Control puis c)\n\n"
                    "La partie est sauvegardee a chaque scene.\n"
                    "De a 20 faces : 20 reussit toujours, 1 rate toujours.\n\n"
                    "Regles : SRD 5.2.1 de Wizards of the Coast LLC, licence CC BY 4.0\n"
                    "dndbeyond.com/srd\ncreativecommons.org/licenses/by/4.0/legalcode")
        else:
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        sys.stdout.write("\033[0m\033[2J\033[H")
