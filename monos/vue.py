# -*- coding: utf-8 -*-
"""Vue à la première personne : décors et monstres en pixel art, au-dessus du texte.

Chaque caractère « ▀ » affiche deux pixels (couleur du texte en haut, du fond en bas).
Les images sont calculées à l'avance (dossier vues/, fabriqué par atelier/) : le jeu n'a
plus qu'à les afficher, ce qui reste rapide sur iSH.

Fichier .vue : b"VUE1", largeur, hauteur (un octet chacun), puis, compressés (zlib) :
les pixels RVB, leurs couleurs les plus proches parmi les 256 du terminal et, pour les
monstres, la transparence de chaque pixel.
"""
import os
import unicodedata
import zlib

import ui

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(ICI, "vues")
L, H = 55, 28
MINI = 6        # en dessous de 6 lignes d'écran, l'image n'est plus montrée
FOCUS = 0.46    # hauteur du point d'intérêt (l'horizon) : on recadre autour
MODES = [("16m", "16 millions de couleurs"), ("256", "256 couleurs"), ("non", "Désactivée")]
_FICHIERS = {}


def mode():
    return ui.OPTIONS.get("vue", "16m")


def actif():
    return mode() in ("16m", "256")


def nom_fichier(texte):
    """« Salle d'invocation » -> « salle-d-invocation »."""
    s = unicodedata.normalize("NFD", texte.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = "".join(c if c.isalnum() else "-" for c in s)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")


class Image(object):
    __slots__ = ("l", "h", "rgb", "idx", "alpha", "cle")

    def __init__(self, l, h, rgb, idx, alpha=None, cle=None):
        self.l, self.h, self.rgb, self.idx, self.alpha, self.cle = l, h, rgb, idx, alpha, cle


def charger(chemin):
    if chemin in _FICHIERS:
        return _FICHIERS[chemin]
    img = None
    try:
        with open(chemin, "rb") as f:
            data = f.read()
        if data[:4] == b"VUE1":
            l, h = data[4], data[5]
            brut = zlib.decompress(data[6:])
            n = l * h
            if len(brut) >= 4 * n:
                img = Image(l, h, brut[:3 * n], brut[3 * n:4 * n],
                            brut[4 * n:5 * n] if len(brut) >= 5 * n else None, chemin)
    except (OSError, ValueError, zlib.error, IndexError):
        img = None
    _FICHIERS[chemin] = img
    return img


def decor(adv_id, lieu):
    """Image d'un lieu d'aventure, ou None (absente, ou vue désactivée)."""
    if not actif() or not lieu or not adv_id:
        return None
    img = charger(os.path.join(DOSSIER, adv_id, nom_fichier(lieu) + ".vue"))
    if img is None and adv_id.startswith("_") and adv_id != "_prologue":
        img = charger(os.path.join(DOSSIER, "_prologue", nom_fichier(lieu) + ".vue"))
    if img is None or img.alpha is not None:
        return None
    return img


def sprite(nom, taille=1):
    return charger(os.path.join(DOSSIER, "monstres", "%s-%d.vue" % (nom_fichier(nom), taille)))


# ------------------------------------------------------------------ combat

RECUL = {1: 0, 2: 1, 3: 2}  # plus petit = plus loin : les pieds remontent un peu


def fenetre(h, nb, focus=FOCUS):
    """Première ligne de pixels montrée quand l'image n'a que nb lignes d'écran."""
    nb = min(nb, h // 2)
    return max(0, min(h - 2 * nb, int(round(h * focus)) - nb))


def combat(fond, monstres, blesse=False, cadre=None):
    """Le décor avec les monstres encore debout. monstres : [(nom, touché)].
    cadre = (haut, bas) : les lignes de pixels visibles ; chaque monstre prend la plus
    grande taille qui y tient en entier, les pieds au sol."""
    if fond is None:
        return None
    l, h = fond.l, fond.h
    haut, bas = cadre or (0, h)
    k = len(monstres)
    maxi = 1 if k <= 2 else (2 if k == 3 else 3)
    lutins = []
    for nom, touche in monstres:
        choix = None
        for taille in range(maxi, 4):
            sp = sprite(nom, taille)
            if sp is not None:
                choix = (sp, taille)
                if sp.h <= bas - haut:
                    break
        lutins.append((choix, touche))
    if not any(c for c, _ in lutins) and not blesse:
        return fond
    rgb, idx = bytearray(fond.rgb), bytearray(fond.idx)
    for i, (choix, touche) in enumerate(lutins):
        if choix is None or choix[0].alpha is None:
            continue
        sp, taille = choix
        pied = bas - 1 - RECUL[taille]
        if pied - sp.h + 1 < haut:
            pied = min(bas - 1, haut + sp.h - 1)
        cx = l * (i + 1) / float(k + 1)
        x0 = int(round(cx - sp.l / 2.0))
        y0 = pied - sp.h + 1
        for sy in range(sp.h):
            y = y0 + sy
            if not 0 <= y < h:
                continue
            for sx in range(sp.l):
                a = sp.alpha[sy * sp.l + sx]
                x = x0 + sx
                if a < 16 or not 0 <= x < l:
                    continue
                o, s = y * l + x, sy * sp.l + sx
                if touche:
                    c, n = (255, 96, 72), 203
                else:
                    c, n = (sp.rgb[3 * s], sp.rgb[3 * s + 1], sp.rgb[3 * s + 2]), sp.idx[s]
                if a < 240:
                    t = a / 255.0
                    c = tuple(int(rgb[3 * o + j] + (c[j] - rgb[3 * o + j]) * t) for j in range(3))
                if a >= 128:
                    idx[o] = n
                rgb[3 * o:3 * o + 3] = bytes(c)
    if blesse:  # le héros est touché : l'image rougit un instant
        for o in range(l * h):
            r, g, b = rgb[3 * o], rgb[3 * o + 1], rgb[3 * o + 2]
            rgb[3 * o:3 * o + 3] = bytes((min(255, r + 60), g * 45 // 100, b * 40 // 100))
    cle = ("combat", fond.cle, tuple(monstres), blesse, cadre)
    return Image(l, h, bytes(rgb), bytes(idx), None, cle)


# ------------------------------------------------------------------ rangées d'écran

class Rangee(object):
    """Une ligne d'écran faite de pixels, que ui.peindre sait dessiner."""
    __slots__ = ("cle", "_img", "_y", "_cache")

    def __init__(self, img, y):
        self.cle, self._img, self._y, self._cache = (img.cle, y), img, y, {}

    def signature(self, niveau, cols, base):
        return (self.cle, _palier(niveau), cols, base, mode())

    def ansi(self, niveau, cols, base):
        cle = (_palier(niveau), cols, base, mode())
        s = self._cache.get(cle)
        if s is None:
            s = _ansi(self._img, self._y, cle[0] / 4.0, cols, base)
            self._cache[cle] = s
        return s


def _palier(niveau):
    """Les fondus de l'image se font en quatre paliers : peu de choses à redessiner."""
    return max(0, min(4, int(niveau * 4 + 0.001)))


def rangees(img, nb, focus=FOCUS):
    """L'image en nb lignes d'écran, recadrée autour de l'horizon (ou plus bas)."""
    if img is None or nb < MINI:
        return []
    nb = min(nb, img.h // 2)
    haut = fenetre(img.h, nb, focus)
    return [Rangee(img, haut + 2 * k) for k in range(nb)]


def _ansi(img, y, k, cols, base):
    l = img.l
    x0 = max(0, (l - cols) // 2)
    x1 = min(l, x0 + cols)
    gauche = max(0, (cols - l) // 2)
    droite = max(0, cols - gauche - (x1 - x0))
    out = [base, " " * gauche]
    if k <= 0:
        out.append(" " * (x1 - x0))
    elif mode() == "256":
        if k < 0.5:
            out.append(" " * (x1 - x0))
        else:
            idx, fg, bg = img.idx, None, None
            y2 = y + 1 if y + 1 < img.h else y
            for x in range(x0, x1):
                a, b = idx[y * l + x], idx[y2 * l + x]
                if a == b:
                    if bg != b:
                        out.append("\033[48;5;%dm" % b)
                        bg = b
                    out.append(" ")
                else:
                    if fg != a:
                        out.append("\033[38;5;%dm" % a)
                        fg = a
                    if bg != b:
                        out.append("\033[48;5;%dm" % b)
                        bg = b
                    out.append("▀")
    else:
        rgb, fg, bg = img.rgb, None, None
        y2 = y + 1 if y + 1 < img.h else y
        for x in range(x0, x1):
            i, j = 3 * (y * l + x), 3 * (y2 * l + x)
            a, b = (rgb[i], rgb[i + 1], rgb[i + 2]), (rgb[j], rgb[j + 1], rgb[j + 2])
            if k < 1:
                a = (int(a[0] * k), int(a[1] * k), int(a[2] * k))
                b = (int(b[0] * k), int(b[1] * k), int(b[2] * k))
            if a == b:
                if bg != b:
                    out.append("\033[48;2;%d;%d;%dm" % b)
                    bg = b
                out.append(" ")
            else:
                if fg != a:
                    out.append("\033[38;2;%d;%d;%dm" % a)
                    fg = a
                if bg != b:
                    out.append("\033[48;2;%d;%d;%dm" % b)
                    bg = b
                out.append("▀")
    out.append(base + " " * droite + "\033[K")
    return "".join(out)


def place(rows, occupe, maxi=14):
    """Nombre de lignes d'écran laissées à l'image (0 si trop peu de place)."""
    n = min(maxi, rows - occupe)
    return n if n >= MINI else 0
