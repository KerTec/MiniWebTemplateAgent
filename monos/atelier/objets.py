# -*- coding: utf-8 -*-
"""Mobilier et objets des décors : cercueils, statues, coffres, tonneaux, colonnes…

Chaque fonction pose un objet dans le monde m (coordonnées : X à droite, Y vers le haut,
Z en profondeur ; le sol est en Y = -sol). Les objets sont de vraies formes 3D (boîtes,
cylindres, dômes, cônes) éclairées par les torches, ou des silhouettes peintes.
"""
import math

from peintre import (inter_boite, inter_cylindre, inter_ellipsoide, inter_cone, flamme,
                     torche_support, motif_carte, hachage, bruit2, fbm2, mel, mul, add, normer,
                     planches)
from decors import CHAUD

BOIS = (124, 80, 44)
BOIS_SOMBRE = (78, 50, 28)
FER = (84, 86, 94)
OR = (222, 178, 64)
ARGENT = (196, 200, 210)
PIERRE = (140, 132, 120)
ARGILE = (164, 100, 64)
CUIVRE = (190, 110, 60)
BRONZE = (170, 120, 60)
OS = (222, 214, 190)


def _bruit(c, X, Y, Z, g=0, force=0.1):
    k = 1 - force + 2 * force * hachage(int(math.floor(X * 20)), int(math.floor(Y * 20)),
                                        int(math.floor(Z * 20)), g)
    return mul(c, k)


def boite(m, x0, x1, y0, y1, z0, z1, matiere, contour=0.25, emissif=False):
    b = (x0, x1, y0, y1, z0, z1)
    return m.objet(b, lambda dx, dy: inter_boite(dx, dy, b), matiere, emissif, contour)


def uni(c, g=0, force=0.08):
    return lambda info, X, Y, Z, n: _bruit(c, X, Y, Z, g, force)


def cylindre(m, X, Z, r, y0, y1, matiere, profil=None, contour=0.25, emissif=False):
    rm = r * (max(profil(k / 8.0) for k in range(9)) if profil else 1.0)
    bb = (X - rm, X + rm, y0, y1, Z - rm, Z + rm)
    return m.objet(bb, lambda dx, dy: inter_cylindre(dx, dy, X, Z, r, y0, y1, profil),
                   matiere, emissif, contour)


def ellipsoide(m, X, Y, Z, rx, ry, rz, matiere, ymin=-1e9, contour=0.25, emissif=False):
    bb = (X - rx, X + rx, max(Y - ry, ymin), Y + ry, Z - rz, Z + rz)
    return m.objet(bb, lambda dx, dy: inter_ellipsoide(dx, dy, X, Y, Z, rx, ry, rz, ymin),
                   matiere, emissif, contour)


def cone(m, X, Z, r, y0, h, matiere, contour=0.25, emissif=False):
    bb = (X - r, X + r, y0, y0 + h, Z - r, Z + r)
    return m.objet(bb, lambda dx, dy: inter_cone(dx, dy, X, Z, r, y0, h), matiere, emissif,
                   contour)


# ----------------------------------------------------------------------------- lumière
def torche(m, X, Y, Z, puissance=1.4):
    m.sprite(X, Y - 0.22, Z, 0.07, 0.24, torche_support)
    m.sprite(X, Y, Z, 0.17, 0.29, flamme, emissif=True, eclat=((80, 42, 12), 3.0))
    m.lumiere(X * 0.92, Y + 0.12, Z, CHAUD, puissance, 1.05)


def lueur(m, X, Y, Z, couleur, puissance=1.5, portee=1.4, halo=None, rayon=4.0):
    m.lumiere(X, Y, Z, couleur, puissance, portee)
    if halo:
        m.eclats.append(m.ecran(X, Y, Z) + (halo, rayon))


def brasero(m, X, Z, sol=1.0):
    cylindre(m, X, Z, 0.16, -sol, -sol + 0.5, uni(FER), profil=lambda v: 0.5 + 0.6 * v)
    m.sprite(X, -sol + 0.48, Z, 0.32, 0.4, flamme, emissif=True, eclat=((100, 55, 15), 4.0))
    m.lumiere(X, -sol + 0.9, Z, CHAUD, 1.8, 1.3)


def grand_feu(m, X, Z, sol=1.0, taille=1.0, couleur=CHAUD):
    m.sprite(X, -sol, Z, 0.7 * taille, 0.9 * taille, flamme, emissif=True,
             eclat=((120, 60, 15), 6.0 * taille))
    m.lumiere(X, -sol + 0.6 * taille, Z, couleur, 2.6 * taille, 1.8 * taille)


# ----------------------------------------------------------------------------- mobilier
def cercueil(m, X, Z, sol=1.0, longueur=1.3, larg=0.5, haut=0.42, couleur=BOIS, dore=False,
             peint=False, pierre=False, couvercle=True):
    """Cercueil posé de face (long côté vers nous)."""
    def mat(info, x, y, z, n):
        face, u, v = info
        c = couleur
        if face == "y":
            c = mul(c, 1.12)
            if abs(u - 0.5) < 0.03:
                c = mul(c, 0.7)
        elif peint and 0.25 < v < 0.75:
            k = int(u * 8) % 3
            c = mel(c, [(150, 50, 40), (60, 110, 80), (200, 170, 90)][k], 0.55)
        if dore and (u < 0.06 or u > 0.94 or v < 0.12 or v > 0.88 or
                     (face == "y" and abs(u - 0.5) < 0.05)):
            c = OR
        if not pierre:
            c = mul(c, 0.85 + 0.3 * bruit2(u * 3, v * 25, 7))
        return _bruit(c, x, y, z, 3, 0.06)
    boite(m, X - longueur / 2, X + longueur / 2, -sol, -sol + haut, Z - larg / 2, Z + larg / 2,
          mat)


def sarcophage(m, X, Z, sol=1.0, couleur=(150, 142, 132), socle=None):
    """Sarcophage vu par le bout (dans l'axe), éventuellement sur un socle."""
    y0 = -sol
    if socle:
        boite(m, X - 0.5, X + 0.5, y0, y0 + 0.25, Z - 0.75, Z + 0.75, socle)
        y0 += 0.25
    boite(m, X - 0.36, X + 0.36, y0, y0 + 0.5, Z - 0.65, Z + 0.65,
          lambda i, x, y, z, n: _bruit(mul(couleur, 1.1 if i[0] == "y" else 1.0), x, y, z, 4))
    boite(m, X - 0.4, X + 0.4, y0 + 0.5, y0 + 0.6, Z - 0.7, Z + 0.7, uni(mul(couleur, 1.15)))


def coffre(m, X, Z, sol=1.0, larg=0.6, prof=0.4, haut=0.38, ouvert=False, plein=True,
           couleur=BOIS):
    def corps(info, x, y, z, n):
        face, u, v = info
        if abs(v - 0.3) < 0.07 or u < 0.06 or u > 0.94:
            return FER
        if face == "z" and abs(u - 0.5) < 0.07 and 0.35 < v < 0.6:
            return OR
        return _bruit(couleur, x, y, z, 5)
    boite(m, X - larg / 2, X + larg / 2, -sol, -sol + haut, Z - prof / 2, Z + prof / 2, corps)
    if ouvert:
        # couvercle relevé vers l'arrière, et l'or qui déborde
        boite(m, X - larg / 2, X + larg / 2, -sol + haut, -sol + haut + 0.32, Z + prof / 2 - 0.06,
              Z + prof / 2, uni(mul(couleur, 0.7)))
        if plein:
            ellipsoide(m, X, -sol + haut, Z, larg * 0.45, 0.12, prof * 0.42,
                       lambda i, x, y, z, n: (255, 214, 90) if hachage(int(x * 40), int(z * 40), 0, 2)
                       > 0.5 else (210, 160, 50), ymin=-sol + haut, emissif=False)
    else:
        boite(m, X - larg / 2, X + larg / 2, -sol + haut, -sol + haut + 0.12, Z - prof / 2,
              Z + prof / 2, uni(mul(couleur, 1.1)))


def tonneau(m, X, Z, sol=1.0, r=0.24, haut=0.62, couleur=BOIS):
    def mat(info, x, y, z, n):
        face, u, v = info
        if face == "dessus":
            return mul(couleur, 0.85)
        if abs(v - 0.15) < 0.04 or abs(v - 0.85) < 0.04:
            return FER
        return mul(couleur, 0.8 + 0.3 * (int(u * 14) % 2))
    cylindre(m, X, Z, r, -sol, -sol + haut, mat, profil=lambda v: 0.86 + 0.14 * math.sin(v * math.pi))


def jarre(m, X, Z, sol=1.0, r=0.16, haut=0.42, couleur=ARGILE, y0=None):
    base = -sol if y0 is None else y0
    def mat(info, x, y, z, n):
        face, u, v = info
        if face == "dessus":
            return (30, 22, 16)
        c = couleur
        if abs(v - 0.3) < 0.03:
            c = mul(c, 0.7)
        return _bruit(c, x, y, z, 6, 0.06)
    cylindre(m, X, Z, r, base, base + haut, mat,
             profil=lambda v: 0.45 + 0.55 * math.sin(min(1.0, v * 1.15 + 0.05) * math.pi * 0.95))


def caisse(m, X, Z, sol=1.0, cote=0.45, couleur=(140, 100, 60), y0=None):
    base = -sol if y0 is None else y0
    def mat(info, x, y, z, n):
        face, u, v = info
        if u < 0.08 or u > 0.92 or v < 0.08 or v > 0.92 or abs(u - v) < 0.06:
            return mul(couleur, 0.62)
        return _bruit(couleur, x, y, z, 8)
    boite(m, X - cote / 2, X + cote / 2, base, base + cote, Z - cote / 2, Z + cote / 2, mat)


def table(m, X, Z, sol=1.0, larg=1.0, prof=0.6, haut=0.62, couleur=BOIS):
    boite(m, X - larg / 2, X + larg / 2, -sol + haut - 0.07, -sol + haut, Z - prof / 2,
          Z + prof / 2, uni(couleur))
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = X + sx * (larg / 2 - 0.06), Z + sz * (prof / 2 - 0.06)
            boite(m, px - 0.035, px + 0.035, -sol, -sol + haut - 0.07, pz - 0.035, pz + 0.035,
                  uni(mul(couleur, 0.8)), contour=0.15)


def etagere(m, X, Z, sol=1.0, larg=1.2, haut=1.6, prof=0.3, couleur=BOIS, contenu="pots",
            g=1, cote=None):
    """Étagère contre un mur (cote = 'gauche' / 'droite' : contre le mur latéral)."""
    def mat(info, x, y, z, n):
        face, u, v = info
        etage = (1 - v) * 4
        k = etage - math.floor(etage)
        if k < 0.1 or u < 0.04 or u > 0.96:
            return couleur
        if face == "y":
            return couleur
        # objets posés sur les rayons
        slot = int(u * 9) + int(etage) * 13
        h = hachage(slot, 0, 0, g)
        if k > 0.15 + 0.5 * h:
            return mul(couleur, 0.35)
        if contenu == "livres":
            return [(130, 40, 30), (40, 70, 110), (60, 90, 50), (150, 120, 60)][int(h * 4)]
        if contenu == "pieces":
            return [FER, CUIVRE, (150, 150, 150), BRONZE][int(h * 4)]
        if contenu == "jarres":
            return mul(ARGILE, 0.8 + 0.4 * h)
        if contenu == "fioles":
            return [(80, 160, 90), (160, 60, 60), (80, 110, 180), (200, 180, 90)][int(h * 4)]
        return mul(ARGILE, 0.7 + 0.5 * h)
    if cote:
        boite(m, X - prof / 2, X + prof / 2, -sol, -sol + haut, Z - larg / 2, Z + larg / 2, mat)
    else:
        boite(m, X - larg / 2, X + larg / 2, -sol, -sol + haut, Z - prof / 2, Z + prof / 2, mat)


def lit(m, X, Z, sol=1.0, couleur=BOIS, drap=(120, 110, 80), pourri=True, cote=None):
    lx, lz = (0.6, 1.3) if cote else (1.3, 0.6)
    boite(m, X - lx / 2, X + lx / 2, -sol, -sol + 0.32, Z - lz / 2, Z + lz / 2, uni(couleur))
    def tissu(info, x, y, z, n):
        c = drap
        if pourri:
            c = mul(c, 0.6 + 0.5 * bruit2(x * 9, z * 9, 3))
        return c
    boite(m, X - lx / 2 + 0.04, X + lx / 2 - 0.04, -sol + 0.32, -sol + 0.42, Z - lz / 2 + 0.04,
          Z + lz / 2 - 0.04, tissu)


def paillasse(m, X, Z, sol=1.0):
    ellipsoide(m, X, -sol, Z, 0.55, 0.1, 0.35,
               lambda i, x, y, z, n: mul((170, 140, 80), 0.6 + 0.5 * bruit2(x * 20, z * 6, 2)),
               ymin=-sol)


def banc(m, X, Z, sol=1.0, larg=1.2):
    boite(m, X - larg / 2, X + larg / 2, -sol + 0.3, -sol + 0.38, Z - 0.17, Z + 0.17, uni(BOIS))
    for sx in (-1, 1):
        boite(m, X + sx * (larg / 2 - 0.1) - 0.04, X + sx * (larg / 2 - 0.1) + 0.04, -sol,
              -sol + 0.3, Z - 0.14, Z + 0.14, uni(BOIS_SOMBRE), contour=0.1)


def colonne(m, X, Z, sol=1.0, plaf=1.4, r=0.2, couleur=PIERRE, brisee=None):
    """Colonne cannelée ; brisee = hauteur restante (fraction) pour un fût cassé."""
    haut = (sol + plaf) * (brisee or 1.0)
    def mat(info, x, y, z, n):
        face, u, v = info
        if face == "dessus":
            return mul(couleur, 0.9)
        c = couleur
        if (u * 10) % 1 < 0.18:
            c = mul(c, 0.72)
        return _bruit(c, x, y, z, 9, 0.07)
    boite(m, X - r * 1.4, X + r * 1.4, -sol, -sol + 0.15, Z - r * 1.4, Z + r * 1.4,
          uni(couleur))
    cylindre(m, X, Z, r, -sol + 0.15, -sol + haut - (0.15 if not brisee else 0), mat)
    if not brisee:
        boite(m, X - r * 1.4, X + r * 1.4, plaf - 0.15, plaf, Z - r * 1.4, Z + r * 1.4,
              uni(couleur))


def socle(m, X, Z, sol=1.0, larg=0.6, haut=0.35, couleur=PIERRE):
    boite(m, X - larg / 2, X + larg / 2, -sol, -sol + haut, Z - larg / 2, Z + larg / 2,
          lambda i, x, y, z, n: _bruit(mul(couleur, 1.08 if i[0] == "y" else 1.0), x, y, z, 11))
    return -sol + haut


def autel(m, X, Z, sol=1.0, larg=1.0, couleur=PIERRE, sang=False):
    def mat(info, x, y, z, n):
        face, u, v = info
        c = couleur
        if sang and hachage(int(x * 15), int(z * 15 + y * 15), 0, 5) > 0.6 and (
                face == "y" or v < 0.5):
            c = (100, 26, 20)
        return _bruit(c, x, y, z, 12)
    boite(m, X - larg / 2, X + larg / 2, -sol, -sol + 0.7, Z - 0.3, Z + 0.3, mat)
    return -sol + 0.7


def trone(m, X, Z, sol=1.0, couleur=(120, 60, 50), dore=True):
    def mat(info, x, y, z, n):
        face, u, v = info
        if dore and (u < 0.08 or u > 0.92 or v < 0.08):
            return OR
        return _bruit(couleur, x, y, z, 13)
    boite(m, X - 0.42, X + 0.42, -sol, -sol + 0.5, Z - 0.3, Z + 0.3, mat)
    boite(m, X - 0.42, X + 0.42, -sol, -sol + 1.6, Z + 0.22, Z + 0.36, mat)
    for sx in (-1, 1):
        boite(m, X + sx * 0.42 - 0.07, X + sx * 0.42 + 0.07, -sol + 0.5, -sol + 0.78, Z - 0.3,
              Z + 0.3, mat)


def miroir(m, X, Z, sol=1.0, haut=1.4, larg=0.5, terni=True):
    def mat(info, x, y, z, n):
        face, u, v = info
        if u < 0.1 or u > 0.9 or v < 0.06 or v > 0.94:
            return OR
        k = 0.55 + 0.35 * bruit2(u * 4, v * 6, 3) if terni else 0.9
        return mul((150, 160, 170), k)
    boite(m, X - larg / 2, X + larg / 2, -sol + 0.1, -sol + 0.1 + haut, Z - 0.04, Z + 0.04, mat)


def fontaine(m, X, Z, sol=1.0, r=0.8, eau=(60, 110, 120), seche=False, verte=False):
    def bord(info, x, y, z, n):
        if info[0] == "dessus" and math.hypot(x - X, z - Z) < r * 0.86:
            return None  # le bassin est creux : on voit l'eau dedans
        return _bruit(PIERRE, x, y, z, 14)
    def surface(info, x, y, z, n):
        if seche:
            return mul(PIERRE, 0.55)
        c = (90, 160, 70) if verte else eau
        return mul(c, 0.8 + 0.4 * bruit2(x * 8, z * 8, 4))
    cylindre(m, X, Z, r, -sol, -sol + 0.42, bord)
    cylindre(m, X, Z, r * 0.88, -sol + 0.3, -sol + 0.36, surface, contour=0)
    cylindre(m, X, Z, 0.12, -sol + 0.36, -sol + 1.1, uni(PIERRE))
    cylindre(m, X, Z, 0.32, -sol + 1.05, -sol + 1.15, uni(PIERRE))


def bassin(m, X, Z, sol=1.0, r=0.9, liquide=(40, 36, 30), bord=PIERRE, emissif=False):
    def rebord(info, x, y, z, n):
        if info[0] == "dessus" and math.hypot(x - X, z - Z) < r * 0.86:
            return None
        return _bruit(bord, x, y, z, 15)
    cylindre(m, X, Z, r, -sol, -sol + 0.25, rebord)
    cylindre(m, X, Z, r * 0.86, -sol + 0.12, -sol + 0.17,
             lambda i, x, y, z, n: mul(liquide, 0.8 + 0.4 * bruit2(x * 6, z * 6, 9)),
             contour=0, emissif=emissif)


def enclume(m, X, Z, sol=1.0):
    boite(m, X - 0.18, X + 0.18, -sol, -sol + 0.45, Z - 0.15, Z + 0.15, uni((70, 70, 76)))
    boite(m, X - 0.38, X + 0.3, -sol + 0.45, -sol + 0.62, Z - 0.16, Z + 0.16, uni((96, 96, 104)))


def engrenage(m, X, Y, Z, r=0.3, couleur=BRONZE):
    """Roue dentée posée face à nous."""
    def motif(u, v):
        x, y = (u - 0.5) * 2, (v - 0.5) * 2
        d = math.hypot(x, y)
        ang = math.atan2(y, x)
        dents = 0.82 + 0.18 * (math.cos(ang * 10) > 0)
        if d > dents or d < 0.18:
            return None
        if 0.45 < d < 0.6:
            return mul(couleur, 0.7)
        return mul(couleur, 0.8 + 0.35 * (1 - d))
    m.sprite(X, Y - r, Z, 2 * r, 2 * r, motif, contour=0.3)


def chaines(m, X, Z, haut=1.4, sol=1.0, nb=3, ecart=0.25):
    for k in range(nb):
        x = X + (k - (nb - 1) / 2.0) * ecart
        long_ = haut * (0.55 + 0.4 * hachage(k, 0, 0, 3))
        m.sprite(x, 1.2 - long_, Z, 0.06, long_,
                 lambda u, v: (110, 90, 70) if int(v * 18) % 2 else (70, 60, 50))


def boucliers(m, Z, cote, sol=1.0, nb=4, ecart=0.8, y=0.4, a=2.0):
    """Boucliers ronds accrochés à un mur latéral."""
    couleurs = [(150, 50, 40), (60, 90, 140), (170, 140, 60), (70, 110, 60)]
    for k in range(nb):
        z = Z + k * ecart
        x = -a + 0.05 if cote == "gauche" else a - 0.05
        c = couleurs[k % 4]
        def motif(u, v, c=c):
            d = math.hypot(u - 0.5, v - 0.5) * 2
            if d > 1:
                return None
            if d < 0.2:
                return OR
            if d > 0.85:
                return FER
            return c
        m.sprite(x, y, z, 0.42, 0.42, motif, normale=(1.0 if cote == "gauche" else -1.0, 0.0, 0.0))


def racines(m, X, Z, plaf=1.3, nb=5, long_=0.7, g=1):
    for k in range(nb):
        x = X + (hachage(k, 1, 0, g) - 0.5) * 1.6
        z = Z + hachage(k, 2, 0, g) * 2.5
        lg = long_ * (0.5 + hachage(k, 3, 0, g))
        def motif(u, v, k=k):
            off = math.sin(v * 7 + k) * 0.25
            if abs(u - 0.5 - off) > 0.18 * (1 - v * 0.7):
                return None
            return mul((96, 70, 44), 0.8 + 0.3 * (u - 0.5))
        m.sprite(x, plaf - lg, z, 0.12, lg, motif)


def toile(m, X, Y, Z, taille=1.0, densite=1.0):
    """Grande toile d'araignée tendue face à nous."""
    def motif(u, v):
        x, y = (u - 0.5) * 2, (v - 0.5) * 2
        d = math.hypot(x, y)
        if d > 1:
            return None
        ang = math.atan2(y, x)
        rayon = abs(math.sin(ang * 4)) < 0.06 / max(d, 0.15)
        anneau = abs(math.sin(d * 9 * densite)) < 0.18
        if rayon or anneau:
            return (220, 220, 225, 0.55 * (1 - d * 0.5))
        return None
    m.sprite(X, Y - taille / 2, Z, taille, taille, motif)


def os_au_sol(m, X, Z, sol=1.0, nb=10, etendue=1.4, g=3, cranes=2):
    for k in range(nb):
        x = X + (hachage(k, 1, 0, g) - 0.5) * etendue * 2
        z = Z + (hachage(k, 2, 0, g) - 0.5) * etendue
        if z < 1.2:
            continue
        long_ = 0.18 + 0.2 * hachage(k, 3, 0, g)
        m.sprite(x, -sol, z, long_, 0.05,
                 lambda u, v: OS if 0.15 < v < 0.85 or u < 0.12 or u > 0.88 else None)
    for k in range(cranes):
        x = X + (hachage(k, 4, 0, g) - 0.5) * etendue * 1.6
        z = Z + (hachage(k, 5, 0, g) - 0.3) * etendue * 0.8
        if z < 1.2:
            continue
        def crane(u, v):
            d = math.hypot((u - 0.5) * 2, (v - 0.55) * 2.2)
            if d > 1:
                return None
            if (abs(u - 0.33) < 0.1 or abs(u - 0.67) < 0.1) and 0.4 < v < 0.62:
                return (30, 24, 20)
            return OS
        m.sprite(x, -sol, z, 0.2, 0.16, crane)


def eboulis(m, X, Z, sol=1.0, larg=1.6, haut=1.4, g=5, couleur=(120, 108, 94)):
    rng = [(hachage(k, 1, 0, g), hachage(k, 2, 0, g), hachage(k, 3, 0, g)) for k in range(14)]
    for k, (a, b, c) in enumerate(rng):
        x = X + (a - 0.5) * larg
        hauteur = haut * (1 - abs(a - 0.5) * 1.6) * (0.4 + 0.6 * c)
        r = 0.18 + 0.22 * b
        ellipsoide(m, x, -sol + hauteur * 0.5, Z + (c - 0.5) * 0.6, r, r * 0.8, r,
                   lambda i, xx, y, z, n, k=k: _bruit(mul(couleur, 0.8 + 0.3 * hachage(k, 9, 0, g)),
                                                      xx, y, z, k, 0.12))


def champignon(m, X, Z, sol=1.0, haut=0.35, chapeau=(200, 190, 170), pied=(210, 205, 190),
               lumineux=False, r=None):
    r = r or haut * 0.55
    cylindre(m, X, Z, r * 0.25, -sol, -sol + haut, uni(pied), contour=0.15, emissif=False)
    ellipsoide(m, X, -sol + haut, Z, r, r * 0.55, r,
               lambda i, x, y, z, n: mul(chapeau, 0.8 + 0.3 * bruit2(x * 20, z * 20, 2)),
               ymin=-sol + haut - 0.02, contour=0.2, emissif=lumineux)
    if lumineux:
        m.lumiere(X, -sol + haut, Z, tuple(v / 255.0 for v in chapeau), 0.8 * haut / 0.35, 0.9)
        m.eclats.append(m.ecran(X, -sol + haut, Z) + (mul(chapeau, 0.18), 3.0 * haut / 0.35))


def champignons(m, Z0, Z1, sol=1.0, nb=12, a=1.2, g=4, **kw):
    for k in range(nb):
        x = (hachage(k, 1, 0, g) - 0.5) * 2 * a
        z = Z0 + hachage(k, 2, 0, g) * (Z1 - Z0)
        h = 0.12 + 0.2 * hachage(k, 3, 0, g)
        champignon(m, x, z, sol, h, **kw)


def statue(m, X, Z, sol=1.0, haut=1.6, forme="guerrier", couleur=PIERRE, socle_h=0.3,
           larg=None):
    """Statue en silhouette modelée, éclairée comme un volume, sur un socle."""
    larg = larg or haut * 0.5
    base = -sol
    if socle_h:
        base = socle(m, X, Z, sol, larg + 0.15, socle_h, mul(couleur, 0.9))
    forme_fn = FORMES[forme]

    def motif(u, v):
        r = forme_fn(u, v)
        if r is None:
            return None
        return mul(couleur, r[0])
    m.sprite(X, base, Z, larg, haut, motif, contour=0.35)


def _volume(u, centre, demi):
    """Éclairement d'un cylindre vu de face : plus clair à gauche (la torche)."""
    x = (u - centre) / max(demi, 1e-3)
    return 0.55 + 0.5 * math.sqrt(max(0.0, 1 - x * x)) - 0.12 * x


def _humanoide(u, v, tete="ronde", robe=False, arme=None, ample=1.0):
    # tête
    if tete == "serpent":
        if (u - 0.5) ** 2 / 0.018 + (v - 0.09) ** 2 / 0.006 < 1:
            return (_volume(u, 0.5, 0.13),)
        if 0.46 < u < 0.6 and 0.09 < v < 0.16:
            return (_volume(u, 0.53, 0.07) * 0.9,)
    elif tete == "voile":
        if (u - 0.5) ** 2 / 0.016 + (v - 0.1) ** 2 / 0.008 < 1:
            return (_volume(u, 0.5, 0.13),)
    else:
        if (u - 0.5) ** 2 / 0.012 + (v - 0.08) ** 2 / 0.0055 < 1:
            return (_volume(u, 0.5, 0.11),)
    if 0.45 < u < 0.55 and 0.13 < v < 0.18:
        return (0.7,)
    # arme
    if arme == "lance" and 0.8 < u < 0.86 and 0.0 < v < 0.98:
        return (0.8,)
    if arme == "epee" and 0.8 < u < 0.86 and 0.25 < v < 0.75:
        return (1.0,)
    if arme == "rouleau" and 0.55 < u < 0.8 and 0.33 < v < 0.42:
        return (1.1,)
    # torse ou robe
    if robe:
        w = (0.17 + 0.2 * max(0.0, v - 0.18)) * ample
        if 0.17 < v < 0.97 and abs(u - 0.5) < w:
            pli = 0.92 + 0.12 * math.sin((u - 0.5) * 40)
            return (_volume(u, 0.5, w) * pli,)
    else:
        if 0.17 < v < 0.55 and abs(u - 0.5) < 0.17 * ample:
            return (_volume(u, 0.5, 0.17 * ample),)
        if 0.55 < v < 0.97 and (abs(u - 0.42) < 0.065 or abs(u - 0.58) < 0.065):
            return (_volume(u, 0.42 if u < 0.5 else 0.58, 0.065),)
    # bras
    if 0.19 < v < 0.5 and (abs(u - 0.28) < 0.05 or abs(u - 0.72) < 0.05):
        return (_volume(u, 0.28 if u < 0.5 else 0.72, 0.05) * 0.9,)
    if arme in ("lance", "epee") and 0.18 < v < 0.24 and 0.7 < u < 0.85:
        return (0.85,)
    return None


def _cobra(u, v):
    x = u - 0.5
    # capuchon
    if (x / 0.32) ** 2 + ((v - 0.2) / 0.17) ** 2 < 1 and v < 0.32:
        k = _volume(u, 0.5, 0.32)
        if abs(x) < 0.05 and 0.12 < v < 0.3:
            k *= 0.75
        return (k,)
    if (x / 0.1) ** 2 + ((v - 0.06) / 0.07) ** 2 < 1:
        return (_volume(u, 0.5, 0.1),)
    # corps qui descend en ondulant
    cx = 0.5 + 0.08 * math.sin(v * 9)
    if 0.3 < v < 0.8 and abs(u - cx) < 0.09 + 0.05 * v:
        return (_volume(u, cx, 0.1 + 0.05 * v),)
    # anneaux enroulés en bas
    if v >= 0.78 and ((u - 0.5) / 0.45) ** 2 + ((v - 0.9) / 0.12) ** 2 < 1:
        return (_volume(u, 0.5, 0.45) * (0.85 + 0.15 * math.sin(u * 30)),)
    return None


def _crapaud(u, v):
    x = (u - 0.5) * 2
    corps = (x / 0.95) ** 2 + ((v - 0.62) / 0.4) ** 2 < 1
    tete = (x / 0.7) ** 2 + ((v - 0.28) / 0.24) ** 2 < 1
    coulure = abs(math.sin(u * 23)) > 0.82 and v > 0.55
    if corps or tete or (coulure and abs(x) < 1.0):
        k = _volume(u, 0.5, 0.48)
        if tete and abs(v - 0.27) < 0.03 and (abs(x - 0.3) < 0.1 or abs(x + 0.3) < 0.1):
            return (0.4,)
        if tete and abs(v - 0.4) < 0.015 and abs(x) < 0.4:
            return (0.5,)
        return (k * (0.9 + 0.1 * math.sin(v * 40)),)
    return None


def _gnome(u, v):
    x = u - 0.5
    if (x / 0.18) ** 2 + ((v - 0.22) / 0.15) ** 2 < 1:
        return (_volume(u, 0.5, 0.18),)
    if 0.35 < v < 0.95 and abs(x) < 0.24:
        return (_volume(u, 0.5, 0.24),)
    if 0.45 < v < 0.52 and 0.72 < u < 0.95:
        return (0.9,)
    if 0.35 < v < 0.6 and 0.9 < u < 0.97:
        return (0.8,)
    return None


def _brisee(u, v):
    r = _humanoide(u, v, arme=None)
    if r is None or v < 0.35 + 0.25 * u:
        return None
    return r


FORMES = {
    "guerrier": lambda u, v: _humanoide(u, v, "serpent", arme="lance"),
    "serpent_rage": lambda u, v: _humanoide(u, v, "serpent", arme="epee", ample=1.1),
    "lettre": lambda u, v: _humanoide(u, v, "ronde", robe=True, arme="rouleau", ample=0.8),
    "sorcier": lambda u, v: _humanoide(u, v, "voile", robe=True),
    "argile": lambda u, v: _humanoide(u, v, "ronde", arme="epee"),
    "voilee": lambda u, v: _humanoide(u, v, "voile", robe=True, ample=1.15),
    "cobra": _cobra,
    "crapaud": _crapaud,
    "gnome": _gnome,
    "brisee": _brisee,
}


def tortue(m, X, Z, sol=1.0, taille=1.0):
    ellipsoide(m, X, -sol + 0.12 * taille, Z, 0.45 * taille, 0.32 * taille, 0.35 * taille,
               lambda i, x, y, z, n: mul((120, 110, 80), 0.75 + 0.35 * (int(x * 9 + z * 9) % 2)),
               ymin=-sol + 0.1 * taille)
    ellipsoide(m, X + 0.48 * taille, -sol + 0.22 * taille, Z, 0.13 * taille, 0.1 * taille,
               0.1 * taille, uni((130, 120, 96)))
    m.sprite(X, -sol + 0.4 * taille, Z, 0.5 * taille, 0.3 * taille,
             lambda u, v: (230, 230, 235, 0.25 * (1 - v)) if hachage(int(u * 6), int(v * 6), 0, 4)
             > 0.5 else None, emissif=True)


def hutte(m, X, Z, sol=1.0, r=0.5, haut=0.7, couleur=(120, 94, 62)):
    def mat(info, x, y, z, n):
        if abs(x - X) < r * 0.22 and y < -sol + haut * 0.45 and z < Z:
            return (16, 11, 7)
        return mul(couleur, 0.7 + 0.4 * bruit2(x * 9, y * 9, 4))
    ellipsoide(m, X, -sol, Z, r, haut, r * 0.9, mat, ymin=-sol, contour=0.3)


def tente(m, X, Z, sol=1.0, r=0.6, haut=1.0, couleur=(150, 130, 100)):
    def mat(info, x, y, z, n):
        k = 0.8 + 0.2 * math.sin(info[1] * 6)
        if abs(x - X) < 0.12 * (1 - (y + sol) / haut) and z < Z and y < -sol + haut * 0.6:
            return (20, 16, 12)
        return mul(couleur, k)
    cone(m, X, Z, r, -sol, haut, mat, contour=0.3)


def arbre(m, X, Z, sol=1.0, haut=2.0, couleur=(40, 60, 34), tronc=(70, 52, 36), mort=False):
    boite(m, X - 0.08, X + 0.08, -sol, -sol + haut * 0.55, Z - 0.08, Z + 0.08, uni(tronc))
    if mort:
        return
    for k in range(4):
        ellipsoide(m, X + (hachage(k, 1, 0, 9) - 0.5) * 0.5, -sol + haut * (0.62 + 0.15 * k / 3),
                   Z + (hachage(k, 2, 0, 9) - 0.5) * 0.3, 0.42 - 0.06 * k, 0.32, 0.36,
                   lambda i, x, y, z, n: mul(couleur, 0.7 + 0.4 * bruit2(x * 7, y * 7, k)))


def maison(m, X, Z, sol=1.0, larg=1.6, haut=1.2, prof=1.2, mur=(170, 150, 120),
           toit=(110, 60, 45), fenetre_allumee=False, volets=False):
    def mat(info, x, y, z, n):
        face, u, v = info
        if face == "z":
            if abs(u - 0.5) < 0.12 and v > 0.45:
                return (60, 40, 26)  # porte
            if 0.25 < v < 0.5 and (abs(u - 0.2) < 0.08 or abs(u - 0.8) < 0.08):
                if volets:
                    return (70, 90, 70)
                return (255, 200, 110) if fenetre_allumee else (30, 30, 36)
            if (u * 5 % 1 < 0.05) and v < 0.1:
                return mul(mur, 0.7)
        return _bruit(mur, x, y, z, 20, 0.06)
    boite(m, X - larg / 2, X + larg / 2, -sol, -sol + haut, Z, Z + prof, mat)
    # toit : pignon face à nous (triangle) peint en sprite, débordant
    def toit_motif(u, v):
        w = v * 0.55
        if abs(u - 0.5) > w:
            return None
        return mul(toit, 0.75 + 0.35 * (int(v * 8) % 2))
    m.sprite(X, -sol + haut - 0.02, Z - 0.02, larg * 1.15, haut * 0.75, toit_motif, contour=0.2)
    if fenetre_allumee:
        m.lumiere(X, -sol + 0.6, Z - 0.3, CHAUD, 0.6, 0.8)
