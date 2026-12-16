# -*- coding: utf-8 -*-
"""Fabrique les fichiers des monstres : chaque créature sculptée (creatures.py) est rendue
en pixel art à trois tailles (taille 1 : un ou deux monstres ; 2 : trois ; 3 : quatre et plus).
"""
import multiprocessing
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

import fichiers as F  # noqa: E402

TAILLES = {1: 1.0, 2: 0.8, 3: 0.64}


def _rendre(tache):
    import creatures as C
    import sculpture as S
    nom, taille = tache
    fn, h, vue, leve = C.CREATURES[nom]
    k = TAILLES[taille]
    hp = max(6, int(round(h * k)))
    img, alpha = S.rendre(fn(), hp, vue=vue)
    vide = int(round(leve * k))  # créatures volantes : de l'air sous les pattes
    if vide:
        l = len(img[0])
        img = img + [[(0, 0, 0)] * l for _ in range(vide)]
        alpha = alpha + [[0] * l for _ in range(vide)]
    F.ecrire(F.chemin_monstre(nom, taille), img, alpha)
    return nom, taille, img, alpha


def fabriquer(noms=None):
    """Écrit les trois tailles de chaque monstre ; renvoie [(nom, aperçu de la taille 1)]."""
    import creatures as C
    taches = [(n, t) for n in C.CREATURES if not noms or n in noms for t in TAILLES]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_rendre, taches)
    apercus = []
    for nom, taille, img, alpha in res:
        if taille != 1:
            continue
        h, l = len(img), len(img[0])
        fond = [[(46, 40, 36)] * 46 for _ in range(30)]
        for y in range(h):
            for x in range(l):
                yy, xx = 30 - h + y, (46 - l) // 2 + x
                if 0 <= yy < 30 and 0 <= xx < 46 and alpha[y][x] >= 128:
                    fond[yy][xx] = img[y][x]
        apercus.append((nom, fond))
    return apercus
