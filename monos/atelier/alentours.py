# -*- coding: utf-8 -*-
"""Décors des alentours du Refuge (la balade libre) : croisée des chemins, lisière du bois,
clairière des fées, vieux pont, ferme des Merle et chapelle en ruine. En plein jour."""
import math

from peintre import hachage, bruit2, fbm2, mel, mul
from decors import nouveau, exterieur
from refuge import tour, BRAISE
import objets as O

FEUILLES = [(44, 70, 38), (36, 60, 34), (52, 80, 42), (30, 52, 30)]


def jour(horizon=0.52, ambiance=(0.52, 0.52, 0.54), soleil=1.1):
    m = nouveau(horizon=horizon, ambiance=ambiance, torche=False, exposition=1.0)
    m.lumiere(-8, 12, 2, (1.0, 0.95, 0.85), soleil, 40.0)
    return m


def sentier(Xc=0.0, larg=0.55, couleur=(124, 100, 72), serpente=0.15):
    def fn(X, Z):
        if abs(X - Xc - serpente * math.sin(Z * 0.4)) < larg * (0.6 + 0.04 * Z):
            return mul(couleur, 0.8 + 0.3 * bruit2(X * 4, Z * 4, 3))
        return None
    return fn


def herbe_fleurie(X, Z, g=7):
    """Une herbe un peu plus vive, piquée de fleurs des champs."""
    n = fbm2(X * 1.4, Z * 1.4, 40 + g)
    c = mel((46, 84, 40), (92, 126, 58), n)
    h = hachage(int(math.floor(X * 11)), int(math.floor(Z * 11)), 0, 41 + g)
    if h > 0.97:
        return (236, 226, 120) if h > 0.985 else (226, 232, 236)
    return c


def foret(m, cote, z0, z1, g=1, x0=1.3, x1=4.6, nb=12, haut=(2.2, 3.4)):
    """Des arbres serrés d'un côté du chemin (cote = -1 ou 1)."""
    for k in range(nb):
        x = cote * (x0 + (x1 - x0) * hachage(k, 1, g, 51))
        z = z0 + (z1 - z0) * hachage(k, 2, g, 52)
        h = haut[0] + (haut[1] - haut[0]) * hachage(k, 3, g, 53)
        O.arbre(m, x, z, haut=h, couleur=FEUILLES[(k + g) % 4])


def panneau(u, v, lignes=3, bois=(150, 110, 70)):
    """Un écriteau de bois : planche claire, lignes d'écriture sombres."""
    if v < 0.6:
        if 0.06 < u < 0.94 and 0.04 < v < 0.58:
            if 0.14 < u < 0.86 and int(v * 10 * lignes / 3) % 2 == 1 and v < 0.5:
                return (52, 36, 24)
            return mul(bois, 0.85 + 0.2 * hachage(int(u * 20), int(v * 8), 0, 3))
        return None
    if abs(u - 0.5) < 0.06:
        return (90, 64, 40)
    return None


# ----------------------------------------------------------------------------- croisée
def p_croisee():
    m = jour()

    def sol(X, Z):
        d1 = abs(X - 0.1 * math.sin(Z * 0.5)) < 0.55 * (0.6 + 0.04 * Z)
        d2 = abs(Z - 5.2 - 0.12 * math.sin(X * 0.7)) < 0.45 and abs(X) < 30
        if d1 or d2:
            return mul((132, 106, 76), 0.78 + 0.3 * bruit2(X * 4, Z * 4, 5))
        return herbe_fleurie(X, Z, 1)
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.52, 0.06, 2.4, 61, (120, 150, 170)),
                                                       (0.535, 0.04, 4.0, 62, (96, 126, 120))],
                      sol_fn=sol))
    tour(m, -16.0, 50.0, r=3.4, haut=14.0)

    def poteau(u, v):
        x = u - 0.5 - (1 - v) * 0.12  # il penche
        if abs(x) < 0.035 and v > 0.08:
            return mul((104, 76, 50), 0.9 + 0.2 * hachage(0, int(v * 20), 0, 7))
        for k, (vv, sens, long_) in enumerate(((0.16, 1, 0.42), (0.3, -1, 0.38),
                                                (0.44, 1, 0.3))):
            dy = v - vv
            if abs(dy) < 0.045:
                d = x * sens
                if 0 < d < long_ - 0.06 or (long_ - 0.06 <= d < long_ and abs(dy) < 0.045 *
                                            (long_ - d) / 0.06):
                    if abs(dy) < 0.012 and 0.04 < d < long_ - 0.1 and \
                            hachage(int(d * 40), k, 0, 8) > 0.4:
                        return (50, 34, 22)
                    return mul((214, 182, 128), 0.9 + 0.15 * hachage(int(d * 30), k, 0, 9))
        return None
    m.sprite(0.75, -1.0, 3.2, 1.5, 1.9, poteau, contour=0.35)
    O.arbre(m, -2.8, 4.0, haut=2.8, couleur=FEUILLES[0])
    O.arbre(m, -3.6, 7.5, haut=3.0, couleur=FEUILLES[2])
    O.arbre(m, 3.4, 8.5, haut=2.6, couleur=FEUILLES[1])
    O.arbre(m, 4.4, 3.6, haut=2.4, couleur=FEUILLES[3])
    O.arbre(m, -6.5, 12.0, haut=3.2, couleur=FEUILLES[1])
    for k in range(5):  # cailloux au bord du chemin
        O.ellipsoide(m, -0.9 + 1.9 * hachage(k, 1, 0, 70), -1.0, 2.6 + 3 * hachage(k, 2, 0, 70),
                     0.08, 0.05, 0.07, O.uni((150, 144, 136)))
    return m.finir()


# ----------------------------------------------------------------------------- lisière
def p_lisiere():
    m = jour(ambiance=(0.42, 0.44, 0.42), soleil=1.0)

    def sol(X, Z):
        c = sentier(0.0, 0.42, (118, 96, 68))(X, Z)
        if c:
            return c
        n = fbm2(X * 1.5, Z * 1.5, 44)
        c = mel((34, 58, 30), (66, 92, 46), n)
        if hachage(int(math.floor(X * 6)), int(math.floor(Z * 6)), 0, 45) > 0.9:
            c = mel(c, (104, 84, 50), 0.6)  # feuilles mortes
        return c
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.5, 0.2, 5.0, 63, (28, 48, 28)),
                                                       (0.52, 0.12, 7.0, 64, (40, 64, 36))],
                      sol_fn=sol))
    foret(m, -1, 2.5, 13.0, g=1, x0=1.0, x1=4.5, nb=14)
    foret(m, 1, 2.5, 13.0, g=2, x0=1.0, x1=4.5, nb=14)
    foret(m, -1, 13.0, 20.0, g=3, x0=0.6, x1=3.0, nb=6, haut=(2.6, 3.6))
    foret(m, 1, 13.0, 20.0, g=4, x0=0.6, x1=3.0, nb=6, haut=(2.6, 3.6))
    for k in range(9):  # champignons au pied des arbres
        cote = -1 if k % 2 else 1
        O.champignon(m, cote * (0.8 + 0.5 * hachage(k, 1, 0, 80)), 2.2 + 4 * hachage(k, 2, 0, 80),
                     haut=0.1 + 0.08 * hachage(k, 3, 0, 80), chapeau=(170, 120, 80))
    # trouées de lumière entre les arbres
    for x, z in ((-0.6, 7.0), (0.7, 10.0)):
        m.sprite(x, -1.0, z, 0.5, 2.4, lambda u, v: (255, 240, 190, 0.18 * (1 - abs(u - 0.5) * 2))
                 if abs(u - 0.5 - (v - 0.5) * 0.3) < 0.3 else None, emissif=True)
    return m.finir()


# ----------------------------------------------------------------------------- clairière
def p_clairiere():
    m = jour(ambiance=(0.5, 0.5, 0.48), soleil=1.25)

    def sol(X, Z):
        d = math.hypot(X, Z - 3.9)
        c = herbe_fleurie(X, Z, 3)
        if d < 0.95 and d > 0.55:  # l'herbe est plus sombre dans l'anneau des fées
            c = mul(c, 0.8)
        return c
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.5, 0.16, 4.0, 65, (30, 52, 30)),
                                                       (0.515, 0.1, 6.0, 66, (44, 70, 38))],
                      sol_fn=sol))
    for k in range(11):  # le cercle des fées
        a = k / 11.0 * 2 * math.pi + 0.2
        O.champignon(m, math.sin(a) * 0.8, 3.9 + math.cos(a) * 0.8,
                     haut=0.2 + 0.06 * hachage(k, 0, 0, 81), chapeau=(222, 44, 38),
                     r=0.13)
    foret(m, -1, 6.0, 14.0, g=5, x0=2.4, x1=5.5, nb=10)
    foret(m, 1, 6.0, 14.0, g=6, x0=2.4, x1=5.5, nb=10)
    O.arbre(m, -2.3, 3.0, haut=2.8, couleur=FEUILLES[2])
    # la souche creuse
    O.cylindre(m, -1.25, 3.2, 0.26, -1.0, -0.66,
               lambda i, x, y, z, n: (40, 28, 18) if i[0] == "dessus" else
               mul((112, 80, 52), 0.8 + 0.3 * bruit2(x * 12, y * 30, 9)))
    # le roncier (et quelque chose de pie qui dépasse)
    for k in range(6):
        O.ellipsoide(m, 1.55 + 0.5 * hachage(k, 1, 0, 82), -0.82, 4.3 + 0.5 * hachage(k, 2, 0, 82),
                     0.32, 0.3, 0.28, lambda i, x, y, z, n: (150, 30, 40)
                     if hachage(int(x * 25), int(y * 25 + z * 25), 0, 83) > 0.93
                     else mul((34, 62, 30), 0.7 + 0.4 * bruit2(x * 10, y * 10, 8)))
    # rayons de soleil
    for x, z in ((-0.5, 5.0), (0.4, 4.2)):
        m.sprite(x, -1.0, z, 0.6, 2.6, lambda u, v: (255, 244, 200, 0.16)
                 if abs(u - 0.5 - (v - 0.5) * 0.4) < 0.25 else None, emissif=True)
    # lucioles des fées
    for k in range(7):
        m.sprite(-0.6 + 1.2 * hachage(k, 1, 0, 84), -0.7 + 0.5 * hachage(k, 2, 0, 84),
                 3.6 + 0.8 * hachage(k, 3, 0, 84), 0.04, 0.04,
                 lambda u, v: (255, 250, 200), emissif=True, eclat=((80, 70, 30), 2.0))
    return m.finir()


# ----------------------------------------------------------------------------- vieux pont
def p_pont():
    m = jour(horizon=0.5)
    Z0, Z1 = 3.3, 7.6  # la rivière

    def sol(X, Z):
        if Z0 < Z < Z1:
            ride = 0.5 + 0.5 * math.sin(X * 3.0 + Z * 9.0 + 2 * bruit2(X, Z * 2, 6))
            c = mel((44, 92, 110), (96, 150, 168), ride * 0.5)
            if hachage(int(X * 6), int(Z * 14), 0, 85) > 0.94:
                c = (200, 226, 232)
            return c + (1,)
        if abs(Z - Z0) < 0.3 or abs(Z - Z1) < 0.3:
            return mul((120, 104, 80), 0.8 + 0.3 * bruit2(X * 5, Z * 5, 7))
        c = sentier(0.0, 0.5, (130, 106, 78), 0.05)(X, Z)
        return c or herbe_fleurie(X, Z, 5)
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.5, 0.07, 2.8, 67, (118, 148, 168))],
                      sol_fn=sol))

    def pierre(info, x, y, z, n):
        face, u, v = info
        k = 0.85 + 0.2 * hachage(int(math.floor(x * 3 + (math.floor(y * 6) % 2) * 0.5)),
                                 int(math.floor(y * 6)), int(z * 3), 86)
        if (y * 6) % 1 < 0.08:
            k *= 0.8
        c = mul((150, 142, 128), k)
        if hachage(int(x * 20), int(y * 20 + z * 7), 0, 87) > 0.9:
            c = mel(c, (70, 96, 50), 0.6)  # mousse
        return c
    def dalles(info, x, y, z, n):
        if info[0] == "dessus" or y > -0.9:
            k = 0.8 + 0.25 * hachage(int(math.floor(x * 3)), int(math.floor(z * 2.5)), 0, 98)
            if (z * 2.5) % 1 < 0.1:
                k *= 0.75
            return mul((176, 166, 148), k)
        return pierre(info, x, y, z, n)
    O.boite(m, -0.62, 0.62, -1.0, -0.86, 2.4, 8.6, dalles, contour=0.1)
    for s in (-1, 1):  # les parapets
        O.boite(m, s * 0.62, s * 0.8, -0.86, -0.42, 2.4, 8.6,
                lambda i, x, y, z, n: mul(pierre(i, x, y, z, n), 0.8), contour=0.18)
    # le panneau du péage et le tabouret
    m.sprite(-0.38, -0.86, 4.6, 0.36, 0.5, lambda u, v: panneau(u, v, 4), contour=0.25)
    O.boite(m, 0.2, 0.38, -0.86, -0.62, 5.0, 5.18, O.uni((120, 82, 50)), contour=0.15)
    # roseaux
    for k in range(26):
        x = (hachage(k, 1, 0, 88) - 0.5) * 9
        if abs(x) < 1.0:
            continue
        z = Z0 + (0.1 if k % 2 else Z1 - Z0 - 0.15)
        m.sprite(x, -1.0, z, 0.12, 0.5 + 0.3 * hachage(k, 2, 0, 88),
                 lambda u, v: (60, 100, 50) if abs(u - 0.5 - (1 - v) * 0.2) < 0.12 else
                 ((120, 90, 50) if v < 0.15 and abs(u - 0.5) < 0.2 else None), contour=0.1)
    # la ferme, de l'autre côté
    O.maison(m, 1.8, 13.0, larg=2.4, haut=1.4, prof=1.6, mur=(196, 176, 140),
             toit=(186, 150, 80), volets=True)
    O.arbre(m, -2.8, 11.0, haut=2.6, couleur=FEUILLES[0])
    O.arbre(m, 4.5, 12.0, haut=2.4, couleur=FEUILLES[2])
    O.arbre(m, -4.2, 2.6, haut=2.5, couleur=FEUILLES[1])
    return m.finir()


# ----------------------------------------------------------------------------- ferme
def p_ferme():
    m = jour()

    def sol(X, Z):
        if Z < 7.0 and abs(X) < 3.2:
            c = mul((138, 112, 80), 0.75 + 0.35 * bruit2(X * 3, Z * 3, 11))
            if hachage(int(X * 9), int(Z * 9), 0, 89) > 0.93:
                c = (190, 170, 110)  # paille
            return c
        return herbe_fleurie(X, Z, 7)
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.51, 0.07, 2.6, 68, (116, 146, 160))],
                      sol_fn=sol))
    O.maison(m, 0.6, 6.6, larg=3.2, haut=1.7, prof=2.2, mur=(200, 182, 146),
             toit=(186, 150, 80), volets=True)
    O.maison(m, -3.4, 8.2, larg=2.4, haut=2.0, prof=2.0, mur=(150, 86, 58), toit=(112, 70, 50))
    # la clôture
    for k in range(9):
        x = -4.2 + k * 1.05
        if abs(x) < 0.5:
            continue
        O.boite(m, x - 0.05, x + 0.05, -1.0, -0.5, 3.2, 3.3, O.uni((118, 88, 56)), contour=0.15)
    for y in (-0.62, -0.8):
        O.boite(m, -4.3, -0.5, y - 0.03, y, 3.22, 3.28, O.uni((140, 104, 66)), contour=0.1)
        O.boite(m, 0.5, 4.3, y - 0.03, y, 3.22, 3.28, O.uni((140, 104, 66)), contour=0.1)
    # meules de foin
    for x, z in ((2.7, 5.0), (3.4, 5.6)):
        O.cylindre(m, x, z, 0.42, -1.0, -0.4, lambda i, x_, y_, z_, n: mul(
            (206, 176, 96), 0.8 + 0.3 * bruit2(x_ * 14, y_ * 20, 12)),
            profil=lambda v: 1.0 - 0.5 * v * v)
    # les poules
    for k in range(5):
        x = -1.6 + 3.2 * hachage(k, 1, 0, 90)
        z = 3.9 + 1.8 * hachage(k, 2, 0, 90)

        def poule(u, v, k=k):
            if (u - 0.45) ** 2 / 0.16 + (v - 0.6) ** 2 / 0.12 < 1:
                return (240, 236, 226) if k % 3 else (170, 110, 60)
            if (u - 0.75) ** 2 / 0.02 + (v - 0.3) ** 2 / 0.03 < 1:
                return (240, 236, 226) if k % 3 else (170, 110, 60)
            if (u - 0.8) ** 2 / 0.004 + (v - 0.14) ** 2 / 0.005 < 1:
                return (210, 40, 40)
            if 0.88 < u < 0.97 and 0.26 < v < 0.33:
                return (230, 170, 50)
            if 0.85 < v and (abs(u - 0.35) < 0.03 or abs(u - 0.55) < 0.03):
                return (230, 170, 50)
            return None
        m.sprite(x, -1.0, z, 0.22, 0.22, poule, contour=0.2)
    O.arbre(m, 4.6, 9.0, haut=2.8, couleur=FEUILLES[0])
    O.arbre(m, -5.6, 5.0, haut=2.6, couleur=FEUILLES[3])
    return m.finir()


# ----------------------------------------------------------------------------- chapelle
def sans_tete(u, v):
    r = O._humanoide(u, v, "ronde", robe=True, ample=0.9)
    if r is None or v < 0.2:
        return None
    return r


def p_chapelle():
    m = nouveau(horizon=0.56, ambiance=(0.5, 0.5, 0.53), torche=False, exposition=1.0)
    m.lumiere(-8, 12, 2, (1.0, 0.96, 0.9), 1.1, 40.0)

    def sol(X, Z):
        if abs(X) < 1.8 and 2.6 < Z < 7.6:  # dallage envahi d'herbe
            k = 0.8 + 0.25 * hachage(int(math.floor(X * 2.5)), int(math.floor(Z * 2.5)), 0, 91)
            if (X * 2.5) % 1 < 0.08 or (Z * 2.5) % 1 < 0.08 or \
                    hachage(int(X * 7), int(Z * 7), 0, 92) > 0.8:
                return mul((70, 100, 52), k)
            return mul((150, 144, 132), k)
        return herbe_fleurie(X, Z, 9)
    m.decor(exterieur(m, "jour", "herbe", collines_c=[(0.58, 0.05, 2.2, 69, (126, 150, 166))],
                      sol_fn=sol))

    def mur(info, x, y, z, n):
        k = 0.9 + 0.12 * hachage(int(math.floor(z * 2.4 + (math.floor(y * 4) % 2) * 0.5)),
                                 int(math.floor(y * 4)), int(x * 2), 93)
        c = mul((164, 156, 142), k)
        if (y * 4) % 1 < 0.08:
            c = mul(c, 0.72)
        lierre = bruit2(x * 3 + z * 3, y * 4, 94)
        if lierre > 0.72 - 0.1 * (y + 1):
            c = mul((54, 92, 46), 0.7 + 0.5 * bruit2(x * 20, y * 20 + z * 20, 95))
        return c
    # mur gauche, éboulé en escalier
    for k, (z0, z1, h) in enumerate(((3.0, 4.6, 1.4), (4.6, 6.0, 0.9), (6.0, 7.6, 0.45))):
        O.boite(m, -2.3, -2.0, -1.0, -1.0 + h, z0, z1, mur, contour=0.15)
    # mur droit, presque entier
    O.boite(m, 2.0, 2.3, -1.0, 0.6, 3.0, 6.4, mur, contour=0.15)
    O.boite(m, 2.0, 2.3, -1.0, -0.3, 6.4, 7.6, mur, contour=0.15)

    def fond(u, v):  # le mur du fond, avec sa fenêtre en ogive brisée
        x = u - 0.5
        if v > 0.12 + 0.25 * abs(x) * (1 if x > 0 else 0.6) or abs(x) > 0.46:
            arc = (x / 0.16) ** 2 + ((v - 0.38) / 0.22) ** 2 < 1 or (abs(x) < 0.16 and
                                                                       0.38 < v < 0.75)
            if arc:
                return None
            k = 0.86 + 0.14 * hachage(int(u * 10 + (int(v * 14) % 2) * 0.5), int(v * 14), 0,
                                      96)
            if bruit2(u * 6, v * 6, 97) > 0.68:
                return mul((54, 92, 46), 0.8)
            if (v * 14) % 1 < 0.1:
                k *= 0.75
            return mul((160, 152, 138), k)
        return None
    m.sprite(0.0, -1.0, 8.4, 3.0, 2.4, fond, contour=0.2)
    O.autel(m, 0.0, 5.4, larg=1.2, couleur=(184, 176, 162))
    m.sprite(0.0, -0.31, 5.09, 0.12, 0.32, lambda u, v: (40, 38, 36) if abs(u - 0.5 - (v - 0.5)
                                                                              * 0.6) < 0.2
             else None)  # la fêlure
    statue = O.FORMES.get("_sans_tete")
    if statue is None:
        O.FORMES["_sans_tete"] = sans_tete
    O.statue(m, -1.05, 4.2, haut=1.25, forme="_sans_tete", couleur=(226, 220, 206))
    for x, z, y in ((-2.15, 3.6, 0.4), (2.15, 4.0, 0.6), (2.12, 6.9, -0.3)):  # corbeaux
        m.sprite(x, y, z, 0.2, 0.16, lambda u, v: (22, 20, 26) if (
            (u - 0.45) ** 2 / 0.1 + (v - 0.6) ** 2 / 0.12 < 1 or
            (u - 0.75) ** 2 / 0.03 + (v - 0.35) ** 2 / 0.04 < 1 or
            (0.85 < u < 0.98 and 0.3 < v < 0.4)) else None, contour=0.1)
    return m.finir()


def p_route_matin():
    m = nouveau(horizon=0.56, ambiance=(0.42, 0.38, 0.42), torche=False, exposition=1.1)
    m.lumiere(12, 3, 40, (1.0, 0.8, 0.6), 2.0, 70.0)
    m.decor(exterieur(m, "aube", "herbe",
                      collines_c=[(0.56, 0.07, 2.6, 61, (110, 96, 130)),
                                  (0.58, 0.04, 5.0, 62, (88, 80, 104))],
                      sol_fn=sentier(-0.2, 0.55, (126, 104, 76))))
    tour(m, 19.0, 46.0, r=6.5, haut=22.0)
    O.maison(m, -0.6, 8.5, larg=3.0, haut=1.8, prof=1.8, mur=(160, 138, 110),
             toit=(100, 60, 44), fenetre_allumee=True)
    O.lueur(m, -0.6, -0.2, 8.1, BRAISE, 0.5, 0.8, halo=(50, 30, 10), rayon=2.0)
    O.arbre(m, -2.4, 4.2, haut=2.6, couleur=FEUILLES[0])
    O.arbre(m, 3.0, 3.6, haut=2.0, mort=True)
    O.arbre(m, -4.2, 9.0, haut=2.5, couleur=FEUILLES[2])
    return m.finir()


ALENTOURS = {
    "Route du Refuge": p_route_matin,
    "Croisée des chemins": p_croisee,
    "Lisière du bois": p_lisiere,
    "Clairière des fées": p_clairiere,
    "Vieux pont": p_pont,
    "Ferme des Merle": p_ferme,
    "Chapelle en ruine": p_chapelle,
}
