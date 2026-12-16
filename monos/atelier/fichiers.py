# -*- coding: utf-8 -*-
"""Écriture des fichiers .vue lus par le jeu (voir vue.py)."""
import os
import struct
import zlib

import vue_ansi as V

ICI = os.path.dirname(os.path.abspath(__file__))
VUES = os.path.join(ICI, "..", "vues")


def nom_fichier(texte):
    import unicodedata
    s = unicodedata.normalize("NFD", texte.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = "".join(c if c.isalnum() else "-" for c in s)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")


def ecrire(chemin, img, alpha=None):
    """img : lignes de (r, g, b) ; alpha : lignes de 0..255 (monstres) ou None (décors)."""
    h, l = len(img), len(img[0])
    rgb = bytes(v for ligne in img for c in ligne for v in c)
    if alpha is None:
        q = V.quantifier(img, "aucune")
    else:
        q = V.quantifier([[c if a else (0, 0, 0) for c, a in zip(li, la)]
                          for li, la in zip(img, alpha)], "aucune")
    idx = bytes(n for ligne in q for n in ligne)
    brut = rgb + idx + (bytes(a for ligne in alpha for a in ligne) if alpha else b"")
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    if os.path.exists(chemin):
        os.remove(chemin)
    with open(chemin, "wb") as f:
        f.write(b"VUE1" + struct.pack("BB", l, h) + zlib.compress(brut, 9))


def chemin_decor(adv_id, lieu):
    return os.path.join(VUES, adv_id, nom_fichier(lieu) + ".vue")


def chemin_monstre(nom, taille):
    return os.path.join(VUES, "monstres", "%s-%d.vue" % (nom_fichier(nom), taille))
