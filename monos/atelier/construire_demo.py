"""Fabrique monos/demo/vue_demo.py : démo autonome, images incluses."""
import base64, sys, zlib
import os
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import scenes_vue as S, vue_ansi as V

entrees = []
for nom, titre, fn in S.SCENES:
    img = fn()
    rgb = bytes(v for ligne in img for c in ligne for v in c)
    idx = bytes(n for ligne in V.quantifier(img, "aucune") for n in ligne)
    b1 = base64.b64encode(zlib.compress(rgb, 9)).decode()
    b2 = base64.b64encode(zlib.compress(idx, 9)).decode()
    entrees.append((titre, b1, b2))

def bloc(b):
    return "\n".join('        "%s"' % b[i:i + 88] for i in range(0, len(b), 88))

donnees = ",\n".join('    (%r,\n%s,\n%s)' % (t, bloc(b1), bloc(b2)) for t, b1, b2 in entrees)

CODE = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La Tour de Cendre : démo de la vue à la première personne, en pixel art.

Chaque caractère « ▀ » affiche deux pixels : couleur du texte en haut, du fond en bas.
Touches : ▶ ou Entrée image suivante · ◀ image précédente · c couleurs · q quitter.
"""
import base64
import os
import sys
import termios
import tty
import zlib

L, H = 55, 28
IMAGES = [
%(donnees)s,
]


def decoder(b64):
    return zlib.decompress(base64.b64decode("".join(b64.split())))


def lignes(image, mode):
    titre, b_rgb, b_256 = image
    if mode == "24":
        d = decoder(b_rgb)
        def px(y, x):
            i = (y * L + x) * 3
            return (d[i], d[i + 1], d[i + 2])
        def sgr(fond, c):
            return "\x1b[%%d;2;%%d;%%d;%%dm" %% ((48 if fond else 38,) + c)
    else:
        d = decoder(b_256)
        def px(y, x):
            return d[y * L + x]
        def sgr(fond, c):
            return "\x1b[%%d;5;%%dm" %% (48 if fond else 38, c)
    res = []
    for y in range(0, H, 2):
        s, fg, bg = [], None, None
        for x in range(L):
            haut, bas = px(y, x), px(y + 1, x)
            if haut == bas:
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append(" ")
            else:
                if fg != haut:
                    s.append(sgr(False, haut))
                    fg = haut
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append("▀")
        s.append("\x1b[0m")
        res.append("".join(s))
    return res


def degrade(mode):
    """Bande de test : lisse en 16 millions de couleurs, en marches en 256."""
    s = []
    for x in range(L):
        t = x / (L - 1.0)
        haut = (int(255 * t), int(120 * t), int(40 + 60 * (1 - t)))
        g = int(30 + 200 * t)
        bas = (g, g, g)
        if mode == "24":
            s.append("\x1b[38;2;%%d;%%d;%%dm\x1b[48;2;%%d;%%d;%%dm▀" %% (haut + bas))
        else:
            n = lambda v: 0 if v < 48 else (1 if v < 115 else min(5, (v - 35) // 40))
            ih = 16 + 36 * n(haut[0]) + 6 * n(haut[1]) + n(haut[2])
            ib = 232 + max(0, min(23, (g - 8) // 10))
            s.append("\x1b[38;5;%%dm\x1b[48;5;%%dm▀" %% (ih, ib))
    return "".join(s) + "\x1b[0m"


def afficher(i, mode):
    try:
        cols = os.get_terminal_size().columns
    except OSError:
        cols = L
    marge = " " * max(0, (cols - L) // 2)
    sortie = ["\x1b[H"]
    for ligne in lignes(IMAGES[i], mode):
        sortie.append(marge + ligne + "\x1b[K\r\n")
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + "\x1b[1m%%s\x1b[0m\x1b[K\r\n" %% IMAGES[i][0])
    sortie.append(marge + "\x1b[2mImage %%d / %%d · couleurs : %%s\x1b[0m\x1b[K\r\n" %% (
        i + 1, len(IMAGES), "16 millions" if mode == "24" else "256"))
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + degrade(mode) + "\x1b[K\r\n")
    sortie.append(marge + "\x1b[2mTest : ce dégradé doit être bien lisse.\x1b[0m\x1b[K\r\n")
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + "▶ suivante  ◀ précédente  c couleurs  q quitter\x1b[K\r\n\x1b[J")
    sys.stdout.write("".join(sortie))
    sys.stdout.flush()


def touche():
    b = os.read(0, 16)
    if b.startswith(b"\x1b[C") or b in (b"\r", b"\n", b" ", b"d"):
        return "suivante"
    if b.startswith(b"\x1b[D") or b == b"a":
        return "precedente"
    if b in (b"c", b"C"):
        return "couleurs"
    if b in (b"q", b"Q", b"\x1b", b"\x03", b"\x04"):
        return "quitter"
    return None


def main():
    fd = sys.stdin.fileno()
    ancien = termios.tcgetattr(fd)
    i, mode = 0, "24"
    try:
        tty.setcbreak(fd)
        sys.stdout.write("\x1b[?25l\x1b[2J")
        while True:
            afficher(i, mode)
            k = touche()
            if k == "suivante":
                i = (i + 1) %% len(IMAGES)
            elif k == "precedente":
                i = (i - 1) %% len(IMAGES)
            elif k == "couleurs":
                mode = "256" if mode == "24" else "24"
            elif k == "quitter":
                break
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, ancien)
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[2J\x1b[H")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
'''
open(os.path.join(ICI, '..', 'demo', 'vue_demo.py'), 'w', encoding='utf-8').write(
    CODE % {"donnees": donnees})
print("ok")
