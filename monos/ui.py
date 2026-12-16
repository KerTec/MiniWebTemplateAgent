"""Moteur d'affichage de La Tour de Cendre.

Plein écran en 256 couleurs pour iSH : rendu sans scintillement, fondus,
listes avec aperçu en direct, cases à cocher, champs ◀ ▶, saisie de texte.
"""
import os
import random
import select
import sys
import termios
import time
import tty
import unicodedata

FD = sys.stdin.fileno()
M = "\x0e"  # marqueur de couleur : M suivi de la lettre du rôle
PUCES = "▸•◆●■□-*"

OPTIONS = {"couleur": "ambre", "fond": "noir", "effets": True, "vitesse": "normale",
           "difficulte": "solo", "vue": "16m"}
THEMES = [  # clé, nom, couleur sur fond noir, couleur sur fond blanc
    ("ambre", "Ambre", (255, 175, 55), (175, 95, 0)),
    ("emeraude", "Émeraude", (95, 215, 135), (0, 128, 64)),
    ("azur", "Azur", (95, 175, 255), (0, 95, 175)),
    ("rubis", "Rubis", (255, 105, 115), (175, 25, 45)),
    ("amethyste", "Améthyste", (185, 145, 255), (110, 55, 175)),
    ("argent", "Argent", (218, 222, 230), (68, 72, 80)),
]
ANCIENS = {"blanc": "argent", "vert": "emeraude", "bleu": "azur", "rouge": "rubis"}
VITESSES = [("lente", "Lente"), ("normale", "Normale"), ("rapide", "Rapide")]
FACTEURS = {"lente": 1.7, "normale": 1.0, "rapide": 0.45}

HAUT = ("haut", "z", "Z")
BAS = ("bas", "s", "S")
GAUCHE = ("gauche", "q", "Q")
DROITE = ("droite", "d", "D")
VALIDER = ("entree", "espace")
RETOUR = ("echap", "effacer")


def m(role):
    return M + role


# ------------------------------------------------------------------ couleurs

_CACHE = {}
_PAL = {}
_NIVEAUX = (0, 95, 135, 175, 215, 255)


def reinitialiser():
    """À appeler après un changement de couleur ou de fond."""
    _CACHE.clear()
    _PAL.clear()


def _melange(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def xterm(rgb):
    """Couleur 256 la plus proche d'un triplet RVB."""
    idx = [min(range(6), key=lambda i: abs(_NIVEAUX[i] - v)) for v in rgb]
    cube = [_NIVEAUX[i] for i in idx]
    d_cube = sum((cube[i] - rgb[i]) ** 2 for i in range(3))
    gris = max(0, min(23, int(round((sum(rgb) / 3.0 - 8) / 10.0))))
    valeur = 8 + 10 * gris
    if sum((valeur - c) ** 2 for c in rgb) < d_cube:
        return 232 + gris
    return 16 + 36 * idx[0] + 6 * idx[1] + idx[2]


def theme():
    for t in THEMES:
        if t[0] == OPTIONS.get("couleur"):
            return t
    return THEMES[0]


def palette():
    if _PAL:
        return _PAL
    t = theme()
    if OPTIONS.get("fond") == "blanc":
        fond, acc = (255, 255, 255), t[3]
        texte, discret, filet, inactif = (40, 40, 44), (112, 112, 120), (200, 200, 206), (165, 165, 172)
        vif, vert, rouge = (0, 0, 0), (0, 130, 60), (195, 30, 45)
        sel = _melange(fond, acc, 0.15)
    else:
        fond, acc = (0, 0, 0), t[2]
        texte, discret, filet, inactif = (210, 210, 214), (128, 128, 136), (62, 62, 70), (92, 92, 100)
        vif, vert, rouge = (255, 255, 255), (110, 215, 125), (255, 100, 100)
        sel = _melange(fond, acc, 0.22)
    _PAL.update(fond=fond, roles={
        "t": (texte, None, False), "d": (discret, None, False), "f": (filet, None, False),
        "x": (inactif, None, False), "a": (acc, None, False), "A": (acc, None, True),
        "o": (_melange(fond, acc, 0.5), None, False), "b": (vif, None, True),
        "S": (acc, sel, True), "s": (texte, sel, False), "z": (discret, sel, False),
        "H": (fond, acc, True), "v": (vert, None, True), "r": (rouge, None, True),
    })
    return _PAL


def sgr(role, niveau=1.0):
    cle = (role, int(niveau * 100))
    code = _CACHE.get(cle)
    if code is None:
        p = palette()
        fond = p["fond"]
        avant, arriere, gras = p["roles"].get(role) or p["roles"]["t"]
        code = "\033[0;%s38;5;%d;48;5;%dm" % (
            "1;" if gras and niveau > 0.55 else "",
            xterm(_melange(fond, avant, niveau)),
            xterm(_melange(fond, arriere, niveau) if arriere else fond))
        _CACHE[cle] = code
    return code


# ------------------------------------------------------------------ texte

def _l(ch):
    if ord(ch) < 0x300:
        return 1
    if unicodedata.combining(ch):
        return 0
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def largeur(s):
    n, i = 0, 0
    while i < len(s):
        if s[i] == M:
            i += 2
            continue
        n += _l(s[i])
        i += 1
    return n


def sans_marques(s):
    morceaux = s.split(M)
    return morceaux[0] + "".join(p[1:] for p in morceaux[1:])


def couper(s, n, ellipse=True):
    if n <= 0:
        return ""
    if largeur(s) <= n:
        return s
    limite = n - 1 if ellipse else n
    out, w, i = [], 0, 0
    while i < len(s):
        if s[i] == M:
            out.append(s[i:i + 2])
            i += 2
            continue
        lc = _l(s[i])
        if w + lc > limite:
            break
        out.append(s[i])
        w += lc
        i += 1
    return "".join(out) + ("…" if ellipse else "")


def remplir(s, n):
    s = couper(s, n)
    return s + " " * max(0, n - largeur(s))


def centrer(s, n):
    s = couper(s, n)
    gauche = (n - largeur(s)) // 2
    return " " * gauche + s


def _dernier_role(s, defaut):
    i = s.rfind(M)
    return s[i + 1] if 0 <= i < len(s) - 1 else defaut


def _jetons(para):
    jetons, mot, marques, espaces, i = [], "", "", 0, 0
    while i < len(para):
        c = para[i]
        if c == M:
            if mot:
                mot += para[i:i + 2]
            else:
                marques += para[i:i + 2]
            i += 2
            continue
        if c == " ":
            if mot:
                jetons.append(("m", mot))
                mot = ""
            espaces += 1
        else:
            if espaces:
                jetons.append(("e", espaces))
                espaces = 0
            mot += marques + c
            marques = ""
        i += 1
    if mot:
        jetons.append(("m", mot))
    if marques:
        jetons.append(("m", marques))
    return jetons


def envelopper(texte, n):
    """Coupe un texte balisé en lignes de largeur n (retrait suspendu pour les puces)."""
    n = max(6, n)
    lignes, role = [], None
    for para in texte.split("\n"):
        vis = sans_marques(para)
        retrait = len(vis) - len(vis.lstrip(" "))
        reste = vis[retrait:]
        if len(reste) > 1 and reste[0] in PUCES and reste[1] == " ":
            retrait += 2
        retrait = min(retrait, n // 2)
        cur, w, attente, vide = (m(role) if role else ""), 0, 0, True
        for genre, val in _jetons(para):
            if genre == "e":
                attente += val
                continue
            lw = largeur(val)
            if not vide and w + attente + lw > n:
                lignes.append(cur)
                cur, w, attente = (m(role) if role else "") + " " * retrait, retrait, 0
            while lw > n - w - attente and lw > 0:  # mot plus long que la ligne
                morceau = couper(val, n - w - attente, ellipse=False)
                if not sans_marques(morceau):
                    break
                lignes.append(cur + " " * attente + morceau)
                role = _dernier_role(morceau, role)
                val = val[len(morceau):]
                lw = largeur(val)
                cur, w, attente = (m(role) if role else "") + " " * retrait, retrait, 0
            cur += " " * attente + val
            w += attente + lw
            attente, vide = 0, False
            role = _dernier_role(val, role)
        lignes.append(cur)
    return lignes


# ------------------------------------------------------------------ écran

_ECRAN = {"lignes": [], "rangs": {}, "taille": None}


def taille():
    try:
        t = os.get_terminal_size(sys.stdout.fileno())
        return max(30, t.columns), max(10, t.lines)
    except OSError:
        return 55, 24


def largeur_utile():
    return min(taille()[0] - 2, 64)


def _convertir(s, niveau):
    morceaux = s.split(M)
    out = [morceaux[0]]
    for p in morceaux[1:]:
        if p:
            out.append(sgr(p[0], niveau) + p[1:])
    return "".join(out)


def peindre(lignes, niveau=1.0):
    """Dessine un écran complet par-dessus le précédent (pas d'effacement).

    Une ligne peut être une rangée de pixels (vue.Rangee) : elle n'est redessinée que si
    elle a changé, ce qui garde la navigation fluide sous une image."""
    cols, rows = taille()
    W = largeur_utile()
    marge = (cols - W) // 2
    droite = max(0, cols - marge - W - 1)
    base = sgr("t", niveau)
    deja = _ECRAN["rangs"]
    if _ECRAN["taille"] != (cols, rows):
        deja.clear()
        _ECRAN["taille"] = (cols, rows)
    out = ["\033[H"]
    for i in range(rows):
        ligne = lignes[i] if i < len(lignes) else ""
        if hasattr(ligne, "ansi"):
            sig = ligne.signature(niveau, cols, base)
            if deja.get(i) != sig:
                out.append(ligne.ansi(niveau, cols, base))
                deja[i] = sig
        else:
            out.append(base + " " * marge + _convertir(remplir(ligne, W), niveau)
                       + base + " " * droite + "\033[K")
            deja.pop(i, None)
        if i < rows - 1:
            out.append("\r\n")
    sys.stdout.write("".join(out))
    sys.stdout.flush()
    if niveau >= 1:
        _ECRAN["lignes"] = list(lignes)


def pause(secondes):
    if OPTIONS.get("effets"):
        time.sleep(secondes * FACTEURS.get(OPTIONS.get("vitesse"), 1.0))


def fondu(lignes, entree=True):
    if not OPTIONS.get("effets"):
        if entree:
            peindre(lignes)
        return
    n = {"lente": 9, "normale": 6, "rapide": 3}.get(OPTIONS.get("vitesse"), 6)
    for k in (range(1, n + 1) if entree else range(n - 1, -1, -1)):
        peindre(lignes, k / float(n))
        time.sleep(0.014)


def oublier():
    """L'écran a pu être modifié ailleurs : tout sera redessiné."""
    _ECRAN["rangs"].clear()


def transition(lignes):
    """Fondu de l'écran actuel vers le nouvel écran."""
    oublier()
    if OPTIONS.get("effets") and _ECRAN["lignes"]:
        fondu(_ECRAN["lignes"], entree=False)
    fondu(lignes, entree=True)
    _ECRAN["lignes"] = list(lignes)
    vider()


def taper(lignes, debut, fin):
    """Affiche l'écran en écrivant lettre à lettre les lignes debut..fin-1."""
    if not OPTIONS.get("effets"):
        transition(lignes)
        return
    transition(lignes[:debut] + [""] * (fin - debut) + lignes[fin:])
    cols, rows = taille()
    marge = (cols - largeur_utile()) // 2
    delai = 0.011 * FACTEURS.get(OPTIONS.get("vitesse"), 1.0)
    for i in range(debut, min(fin, rows - 1, len(lignes))):
        ligne = couper(lignes[i], largeur_utile())
        sys.stdout.write("\033[%d;%dH%s" % (i + 1, marge + 1, sgr("t")))
        j = 0
        while j < len(ligne):
            if ligne[j] == M:
                sys.stdout.write(sgr(ligne[j + 1]) if j + 1 < len(ligne) else "")
                j += 2
                continue
            sys.stdout.write(ligne[j])
            j += 1
            if ligne[j - 1] != " ":
                sys.stdout.flush()
                if _attendre(delai):  # une touche : on affiche tout d'un coup
                    peindre(lignes)
                    vider()
                    return
    peindre(lignes)
    vider()


# ------------------------------------------------------------------ clavier

_FILE = []


class Session(object):
    """Mode caractère, écran alternatif et curseur caché pendant le jeu."""

    def __enter__(self):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
        self.ancien = termios.tcgetattr(FD)
        tty.setcbreak(FD)
        sys.stdout.write("\033[?1049h\033[?25l\033[?7l\033[2J")
        sys.stdout.flush()
        oublier()
        return self

    def __exit__(self, *erreur):
        oublier()
        sys.stdout.write("\033[0m\033[2J\033[H\033[?7h\033[?25h\033[?1049l")
        sys.stdout.flush()
        termios.tcsetattr(FD, termios.TCSADRAIN, self.ancien)
        return False


def _attendre(delai):
    try:
        return bool(select.select([FD], [], [], delai)[0])
    except (OSError, ValueError):
        return True


def _decouper(txt):
    cles, i = [], 0
    while i < len(txt):
        c = txt[i]
        if c == "\x1b":
            if i + 1 < len(txt) and txt[i + 1] in "[O":
                j = i + 2
                while j < len(txt) and not ("@" <= txt[j] <= "~"):
                    j += 1
                fin = txt[j] if j < len(txt) else ""
                cles.append({"A": "haut", "B": "bas", "C": "droite", "D": "gauche"}.get(fin, "?"))
                i = j + 1
            else:
                cles.append("echap")
                i += 1
            continue
        i += 1
        if c == "\r" and i < len(txt) and txt[i] == "\n":
            i += 1
        if c in "\r\n":
            cles.append("entree")
        elif c == " ":
            cles.append("espace")
        elif c in "\x7f\x08":
            cles.append("effacer")
        elif c == "\t":
            cles.append("tab")
        elif c == "\x03":
            raise KeyboardInterrupt
        elif c.isprintable():
            cles.append(c)
    return cles


def touche(delai=None):
    """Prochaine touche ('haut', 'entree', 'a'...) ou None si le délai expire."""
    while not _FILE:
        if delai is not None and not _attendre(delai):
            return None
        data = os.read(FD, 64)
        if not data:
            raise EOFError
        if data == b"\x1b" and _attendre(0.06):
            data += os.read(FD, 64)
        try:
            txt = data.decode("utf-8")
        except UnicodeDecodeError:
            if _attendre(0.05):
                data += os.read(FD, 64)
            txt = data.decode("utf-8", "ignore")
        _FILE.extend(c for c in _decouper(txt) if c != "?")
    return _FILE.pop(0)


def vider():
    try:
        termios.tcflush(FD, termios.TCIFLUSH)
    except termios.error:
        pass
    del _FILE[:]


# ------------------------------------------------------------------ briques

def bandeau(gauche, droite=""):
    W = largeur_utile()
    g = " " + gauche
    d = (droite + " ") if droite else ""
    if largeur(g) + largeur(d) + 1 > W:
        g = couper(g, W - largeur(d) - 1)
    return m("H") + g + " " * (W - largeur(g) - largeur(d)) + d


def barre(k, n, role="a"):
    W = largeur_utile()
    plein = min(W, int(round(W * float(k) / n))) if n else W
    return m(role) + "━" * plein + m("f") + "─" * (W - plein)


def entete(titre, etape=None, droite=None):
    if etape:
        k, n = etape
        return [bandeau(titre, droite or "%d / %d" % (k, n)), barre(k, n), ""]
    return [bandeau(titre, droite or ""), m("f") + "─" * largeur_utile(), ""]


def pied(*paires):
    return "  ".join(m("a") + t + " " + m("d") + a for t, a in paires)


def boite(titre, texte, hauteur=None):
    W = largeur_utile()
    interieur = W - 4
    contenu = envelopper(texte, interieur) if texte else []
    if hauteur is not None:
        place = max(0, hauteur - 2)
        if len(contenu) > place:
            contenu = (contenu[:place - 1] + [m("d") + "…"]) if place else []
        contenu += [""] * (place - len(contenu))
    if titre:
        t = couper(titre, W - 6)
        haut = m("f") + "╭─ " + m("A") + t + m("f") + " " + "─" * (W - 5 - largeur(t)) + "╮"
    else:
        haut = m("f") + "╭" + "─" * (W - 2) + "╮"
    corps = [m("f") + "│ " + m("t") + remplir(l, interieur) + m("f") + " │" for l in contenu]
    return [haut] + corps + [m("f") + "╰" + "─" * (W - 2) + "╯"]


def _barre_defilement(n, hauteur, debut):
    if n <= hauteur:
        return [" "] * hauteur
    pouce = max(1, int(round(hauteur * hauteur / float(n))))
    pos = int(round((hauteur - pouce) * debut / float(n - hauteur)))
    return [(m("a") + "┃") if pos <= i < pos + pouce else (m("f") + "│") for i in range(hauteur)]


def _debut(n, hauteur, focus, debut):
    if n <= hauteur:
        return 0
    if focus < debut + 1:
        debut = focus - 1
    if focus > debut + hauteur - 2:
        debut = focus - hauteur + 2
    return max(0, min(debut, n - hauteur))


def _composer(haut, corps, bas):
    rows = taille()[1]
    lignes = (haut + corps)[:rows - 1]
    return lignes + [""] * (rows - 1 - len(lignes)) + [bas]


class Option(object):
    def __init__(self, label, tag="", apercu=None, actif=True, cle=None):
        self.label, self.tag, self.apercu, self.actif = label, tag, apercu, actif
        self.cle = label if cle is None else cle


def _apercu(objet):
    a = objet.apercu
    if callable(a):
        a = a()
    if a is None or isinstance(a, tuple):
        return a
    return (objet.label.upper(), a)


def _rangee(etiquette, tag, choisi, flash=False, inactif=False, marque=None, fin=" "):
    """Une ligne de liste ; marque = (symbole, rôle) ; fin = barre de défilement."""
    W = largeur_utile() - 2
    if choisi:
        r1, r2 = ("H", "H") if flash else ("S", "z")
    else:
        r1, r2 = ("x", "x") if inactif else ("t", "d")
    gauche = m(r1) + (" ▶ " if choisi else "   ")
    if marque:
        gauche += m(r1 if choisi or inactif else marque[1]) + marque[0] + " "
    gauche += m(r1) + etiquette
    droite = (m(r2) + tag + " ") if tag else ""
    if largeur(gauche) + largeur(droite) + 1 > W:
        gauche = couper(gauche, max(4, W - largeur(droite) - 1))
    return gauche + m(r1) + " " * (W - largeur(gauche) - largeur(droite)) + droite + m("t") + " " + fin


def _besoin(objets):
    W = largeur_utile() - 4
    besoin = 0
    for o in objets:
        a = _apercu(o)
        if a and a[1]:
            besoin = max(besoin, len(envelopper(a[1], W)))
    return besoin


def _eclair(lignes):
    if OPTIONS.get("effets"):
        peindre(lignes)
        time.sleep(0.07)


# ------------------------------------------------------------------ écrans

def choisir(titre, options, etape=None, intro=None, defaut=0, retour=True, droite=None,
            aide=None):
    """Liste avec aperçu en direct. Renvoie l'index choisi, ou None pour revenir."""
    actifs = [i for i, o in enumerate(options) if o.actif]
    if not actifs:
        return None
    pos = defaut if 0 <= defaut < len(options) and options[defaut].actif else actifs[0]
    besoin, debut, premier, message = _besoin(options), 0, True, None
    aide = aide or pied(("↑↓", "parcourir"), ("→", "choisir"), *([("←", "retour")] if retour else []))

    def ecran(flash=False):
        cols, rows = taille()
        haut = entete(titre, etape, droite)
        n = len(options)
        if intro and (rows >= 24 or not besoin):
            lignes_intro = envelopper(intro, largeur_utile())
            place = rows - len(haut) - 2 - min(n, 4)
            haut += lignes_intro[:max(0, place)] + [""]
        dispo = rows - len(haut) - 1
        hl = min(n, dispo)
        hb = 0
        if besoin:
            hl = min(n, max(min(n, 6), dispo - 1 - (besoin + 2)))
            hb = min(dispo - hl - 1, besoin + 2)
            if hb < 3:
                hl, hb = min(n, dispo), 0
        d = _debut(n, hl, pos, ecran.debut)
        ecran.debut = d
        barres = _barre_defilement(n, hl, d)
        corps = [_rangee(options[i].label, options[i].tag, i == pos, flash, not options[i].actif,
                         fin=barres[i - d]) for i in range(d, d + hl)]
        if hb:
            a = _apercu(options[pos])
            corps += [""] + (boite(a[0], a[1], hb) if a else [])
        return _composer(haut, corps, message or aide)
    ecran.debut = debut

    while True:
        lignes = ecran()
        if premier:
            transition(lignes)
            premier = False
        else:
            peindre(lignes)
        message = None
        k = touche()
        if k in HAUT or k in BAS:
            sens = -1 if k in HAUT else 1
            i = pos
            for _ in range(len(options)):
                i = (i + sens) % len(options)
                if options[i].actif:
                    break
            pos = i
        elif k in VALIDER or k in DROITE or (len(k) == 1 and k in "123456789"):
            if k.isdigit():
                i = int(k) - 1
                if i >= len(options) or not options[i].actif:
                    continue
                pos = i
            _eclair(ecran(True))
            return pos
        elif (k in GAUCHE or k in RETOUR) and retour:
            return None


class Groupe(object):
    """Un ensemble de cases à cocher avec un nombre de choix imposé."""

    def __init__(self, titre, quota, options, deja=None, choisis=None):
        self.titre, self.quota, self.options = titre, quota, options
        self.deja = dict(deja or {})
        cles = set(o.cle for o in options)
        self.choisis = []
        for c in choisis or []:
            if c in cles and c not in self.deja and c not in self.choisis:
                self.choisis.append(c)
        del self.choisis[quota:]

    def besoin(self, pris):
        libres = [o for o in self.options if o.actif and o.cle not in self.deja
                  and (o.cle not in pris or o.cle in self.choisis)]
        return min(self.quota, len(libres))


def _pris(groupes, sauf):
    pris = {}
    for g in groupes:
        if g is not sauf:
            for c in g.choisis:
                pris[c] = g
    return pris


def complet(groupes):
    return all(len(g.choisis) == g.besoin(_pris(groupes, g)) for g in groupes)


def cocher(titre, groupes, etape=None, intro=None, droite=None):
    """Cases à cocher par groupes. Renvoie True (validé) ou False (retour).

    Le curseur saute les cases verrouillées et passe tout seul au groupe suivant
    dès qu'un groupe est complet."""
    modele = []
    for g in groupes:
        modele.append(("t", g, None))
        modele += [("o", g, o) for o in g.options]
    modele.append(("c", None, None))
    fin = len(modele) - 1

    def libre(i):
        genre, g, o = modele[i]
        if genre == "c":
            return True
        if genre != "o" or not o.actif or o.cle in g.deja:
            return False
        return o.cle not in _pris(groupes, g)

    def prochain_manque(apres=-1):
        """Première case libre d'un groupe incomplet (après l'index donné), sinon Continuer."""
        ordre = list(range(apres + 1, len(modele))) + list(range(0, apres + 1))
        for i in ordre:
            genre, g, o = modele[i]
            if genre == "o" and len(g.choisis) < g.besoin(_pris(groupes, g)) and libre(i) \
                    and o.cle not in g.choisis:
                return i
        return fin

    pos = prochain_manque()
    if complet(groupes):  # déjà rempli (retour sur l'écran) : on montre les cases cochées
        pos = next((i for i, (genre, g, o) in enumerate(modele)
                    if genre == "o" and o.cle in g.choisis), fin)
    besoin = max(_besoin([r[2] for r in modele if r[2]]), 3)
    etat = {"debut": 0, "message": None, "premier": True}
    aide = pied(("↑↓", "parcourir"), ("Entrée", "cocher"), ("→", "valider"), ("←", "retour"))

    def resume_choix():
        lignes = []
        for g in groupes:
            noms = [o.label for o in g.options if o.cle in g.choisis]
            lignes.append(m("A") + g.titre + m("t") + " : " + (", ".join(noms) if noms else m("x") + "rien"))
        return ("VOS CHOIX", "\n".join(lignes))

    def ecran(flash=False):
        cols, rows = taille()
        W = largeur_utile()
        haut = entete(titre, etape, droite)
        if intro and rows >= 24:
            haut += envelopper(intro, W) + [""]
        dispo = rows - len(haut) - 1
        hl = min(len(modele), max(min(len(modele), 6), dispo - 1 - (besoin + 2)))
        hb = min(dispo - hl - 1, besoin + 2)
        if hb < 3:
            hl, hb = min(len(modele), dispo), 0
        d = _debut(len(modele), hl, pos, etat["debut"])
        if 0 < d == pos - 1 and modele[d - 1][0] == "t":
            d -= 1  # garder le titre du groupe visible
        etat["debut"] = d
        barres = _barre_defilement(len(modele), hl, d)
        corps = []
        for i in range(d, min(d + hl, len(modele))):
            genre, g, o = modele[i]
            fin_l = barres[i - d]
            if genre == "t":
                faits, total = len(g.choisis), g.besoin(_pris(groupes, g))
                compte = "%d/%d" % (faits, total)
                role = "a" if faits == total else "d"
                titre_g = couper(g.titre.upper(), W - 12)
                trait = W - 2 - largeur(titre_g) - len(compte) - 4
                corps.append(m("A") + " " + titre_g + " " + m("f") + "─" * max(1, trait) + " "
                             + m(role) + compte + m("t") + "  " + fin_l)
            elif genre == "o":
                pris = _pris(groupes, g)
                if o.cle in g.deja:
                    marque, tag, inactif = ("■", "x"), g.deja[o.cle], True
                elif o.cle in pris:
                    marque, tag, inactif = ("■", "x"), "déjà pris", True
                elif o.cle in g.choisis:
                    marque, tag, inactif = ("■", "a"), o.tag, False
                else:
                    marque, tag, inactif = ("□", "d"), o.tag, not o.actif
                corps.append(_rangee(o.label, tag, i == pos, flash, inactif, marque, fin_l))
            else:
                ok = complet(groupes)
                if i == pos:
                    corps.append(_rangee("Continuer", "" if ok else "il manque des choix", True,
                                         flash, fin=fin_l))
                else:
                    corps.append(m("A" if ok else "x") + "   Continuer " + ("▶" if ok else ""))
        if hb:
            genre, g, o = modele[pos]
            a = _apercu(o) if genre == "o" else resume_choix()
            corps += [""] + (boite(a[0], a[1], hb) if a else [])
        return _composer(haut, corps, etat["message"] or aide)

    while True:
        lignes = ecran()
        if etat["premier"]:
            transition(lignes)
            etat["premier"] = False
        else:
            peindre(lignes)
        etat["message"] = None
        k = touche()
        genre, g, o = modele[pos]
        if k in HAUT or k in BAS:
            sens = -1 if k in HAUT else 1
            i = pos
            for _ in range(len(modele)):
                i = (i + sens) % len(modele)
                if libre(i):
                    break
            pos = i
        elif k in VALIDER and genre == "o":
            avant = len(g.choisis)
            etat["message"] = _basculer(g, o, groupes)
            if len(g.choisis) > avant and len(g.choisis) == g.besoin(_pris(groupes, g)):
                pos = prochain_manque(pos)  # groupe complet : on passe à la suite
        elif k in VALIDER or k in DROITE:
            if complet(groupes):
                pos = fin
                _eclair(ecran(True))
                return True
            pos = prochain_manque()
            h = modele[pos][1]
            if h:
                reste = h.besoin(_pris(groupes, h)) - len(h.choisis)
                etat["message"] = m("r") + "Encore %d choix : %s" % (reste, h.titre)
        elif k in GAUCHE or k in RETOUR:
            return False


def _basculer(g, o, groupes):
    pris = _pris(groupes, g)
    if o.cle in g.deja:
        return m("d") + "%s : déjà acquis (%s)." % (o.label, g.deja[o.cle])
    if o.cle in pris:
        return m("d") + "%s : déjà choisi dans « %s »." % (o.label, pris[o.cle].titre)
    if not o.actif:
        return m("d") + "%s : indisponible." % o.label
    if o.cle in g.choisis:
        g.choisis.remove(o.cle)
        return None
    if g.quota <= 0:
        return None
    note = None
    if len(g.choisis) >= g.quota:
        ancien = g.choisis.pop(0)
        if g.quota > 1:
            nom = next((x.label for x in g.options if x.cle == ancien), ancien)
            note = m("d") + "« %s » remplace « %s »." % (o.label, nom)
    g.choisis.append(o.cle)
    return note


class Champ(object):
    """Un réglage modifiable avec ◀ ▶ : valeurs = [(clé, texte), ...]."""

    def __init__(self, label, valeurs, index=0, apercu=None):
        self.label, self.valeurs, self.apercu = label, valeurs, apercu
        self.index = max(0, min(index, len(valeurs) - 1))

    @property
    def cle(self):
        return self.valeurs[self.index][0]

    def regler(self, cle):
        for i, (c, _) in enumerate(self.valeurs):
            if c == cle:
                self.index = i


def formulaire(titre, champs, etape=None, intro=None, bouton="Continuer", au_changement=None,
               droite=None, apercu_bouton=None):
    """Champs réglables avec ◀ ▶. Renvoie True (bouton) ou False (retour)."""
    pos = 0
    premier = True
    aide = pied(("↑↓", "champ"), ("◀▶", "modifier"), ("Entrée", "valider"), ("Échap", "retour"))

    def ecran(flash=False):
        W = largeur_utile()
        haut = entete(titre, etape, droite)
        if intro:
            haut += envelopper(intro, W) + [""]
        corps = []
        for i, c in enumerate(champs):
            choisi = i == pos
            r1 = "S" if choisi else "t"
            valeur = c.valeurs[c.index][1]
            fl = m("S" if choisi else "f")
            droite_txt = fl + "◀ " + m("S" if choisi else "a") + valeur + " " + fl + "▶ "
            gauche = m(r1) + (" ▶ " if choisi else "   ") + c.label
            place = W - largeur(gauche) - largeur(droite_txt)
            if place < 1:
                gauche = couper(gauche, W - largeur(droite_txt) - 1)
                place = W - largeur(gauche) - largeur(droite_txt)
            corps.append(gauche + m(r1) + " " * place + droite_txt)
        corps.append("")
        if pos == len(champs):
            corps.append(_rangee(bouton, "", True, flash))
        else:
            corps.append(m("A") + "   " + bouton + " ▶")
        rows = taille()[1]
        hb = rows - len(haut) - len(corps) - 2
        if pos < len(champs) and champs[pos].apercu:
            a = champs[pos].apercu(champs[pos].cle)
        else:
            a = apercu_bouton() if apercu_bouton else None
        if a and hb >= 3:
            corps += [""] + boite(a[0], a[1], min(hb, len(envelopper(a[1], W - 4)) + 2))
        return _composer(haut, corps, aide)

    while True:
        lignes = ecran()
        if premier:
            transition(lignes)
            premier = False
        else:
            peindre(lignes)
        k = touche()
        if k in HAUT:
            pos = (pos - 1) % (len(champs) + 1)
        elif k in BAS:
            pos = (pos + 1) % (len(champs) + 1)
        elif pos < len(champs) and (k in GAUCHE or k in DROITE or k == "espace"):
            c = champs[pos]
            c.index = (c.index + (-1 if k in GAUCHE else 1)) % len(c.valeurs)
            if au_changement:
                au_changement(c)
        elif k == "entree" or (pos == len(champs) and k in DROITE):
            pos = len(champs)
            _eclair(ecran(True))
            return True
        elif k in RETOUR:
            return False


def saisir(titre, question, valeur="", suggestions=(), etape=None, intro=None, maxi=22,
           apercu=None):
    """Saisie d'un texte court. Renvoie le texte, ou None pour revenir."""
    texte = valeur
    idees = list(suggestions) or ["Aldric"]
    random.shuffle(idees)
    n = [0]
    premier = True
    aide = pied(("Entrée", "valider"), ("Tab", "une idée"), ("Échap", "retour"))
    while True:
        W = largeur_utile()
        haut = entete(titre, etape)
        if intro:
            haut += envelopper(intro, W) + [""]
        champ = (m("b") + texte + m("a") + "▌") if texte else (
            m("a") + "▌" + m("x") + idees[n[0] % len(idees)] + m("d") + "  (Entrée pour garder)")
        corps = [m("b") + question, ""] + boite("", champ, 3)
        corps.append(m("d") + "  %d / %d lettres" % (len(texte), maxi))
        if apercu:
            a = apercu(texte or idees[n[0] % len(idees)])
            if a:
                rows = taille()[1]
                hb = rows - len(haut) - len(corps) - 2
                if hb >= 3:
                    corps += [""] + boite(a[0], a[1], min(hb, len(envelopper(a[1], W - 4)) + 2))
        lignes = _composer(haut, corps, aide)
        if premier:
            transition(lignes)
            premier = False
        else:
            peindre(lignes)
        k = touche()
        if k == "entree":
            return texte.strip() or idees[n[0] % len(idees)]
        if k == "echap":
            return None
        if k == "effacer":
            texte = texte[:-1]
        elif k == "tab" or (k in ("haut", "bas") and not texte):
            n[0] += 1
            if k == "tab":
                texte = idees[n[0] % len(idees)]
        elif k == "espace":
            if texte and len(texte) < maxi:
                texte += " "
        elif len(k) == 1 and len(texte) < maxi:
            texte += k


def lire(titre, texte, etape=None, droite=None):
    """Texte qui défile avec ↑↓ ; toute autre touche revient."""
    W = largeur_utile()
    corps = envelopper(texte, W - 2)
    debut, premier = 0, True
    while True:
        rows = taille()[1]
        haut = entete(titre, etape, droite)
        h = rows - len(haut) - 1
        debut = max(0, min(debut, len(corps) - h))
        barres = _barre_defilement(len(corps), h, debut)
        vue = [remplir(l, W - 2) + m("t") + " " + barres[i]
               for i, l in enumerate(corps[debut:debut + h])]
        aide = pied(("↑↓", "défiler"), ("←", "retour")) if len(corps) > h else pied(("←", "retour"))
        lignes = _composer(haut, vue, aide)
        if premier:
            transition(lignes)
            premier = False
        else:
            peindre(lignes)
        k = touche()
        if k in HAUT:
            debut -= 1
        elif k in BAS:
            debut += 1
        elif k == "espace":
            debut += h - 1
        else:
            return


def annonce(titre, texte, bouton="Continuer", droite=None):
    choisir(titre, [Option(bouton)], intro=texte, droite=droite,
            aide=pied(("Entrée", bouton.lower())))
