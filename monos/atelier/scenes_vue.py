# -*- coding: utf-8 -*-
"""Décors de démonstration de la vue à la première personne."""
import math
from peintre import (Monde, boite, galerie, briques, planches, motif_carte, flamme,
                     torche_support, hachage, bruit2, fbm2, mel, mul, add, bosselage)

CHAUD = (1.0, 0.7, 0.42)
TORCHE_HEROS = (0.62, 0.56, 0.48)
HEROS = (0.9, 0.73, 0.52)
NUIT = (0.035, 0.038, 0.05)


def torche(m, X, Y, Z, puissance=1.5):
    """Torche fixée au mur : support, flamme, halo et lumière."""
    m.sprite(X, Y - 0.22, Z, 0.07, 0.24, torche_support)
    m.sprite(X, Y, Z, 0.17, 0.29, flamme, emissif=True, eclat=((80, 42, 12), 3.0))
    m.lumiere(X * 0.92, Y + 0.12, Z, CHAUD, puissance, 1.05)


def toile_araignee(m, droite=False):
    """Toile d'araignée dans un coin haut de l'image."""
    for py in range(0, 7):
        for px in range(0, 9):
            x = (m.l - 1 - px) if droite else px
            d = math.hypot(px + 0.5, py + 0.5)
            ang = math.atan2(py + 0.5, px + 0.5)
            rayon = abs(math.sin(ang * 4.0)) < 0.16
            anneau = abs(math.sin(d * 1.55)) < 0.2 and d < 8.5
            if (rayon or anneau) and d < 9:
                a = 0.45 * (1 - d / 10.0)
                m.px[py][x] = mel(m.px[py][x], (200, 200, 205), a)


# ----------------------------------------------------------------------------- squelette
SQUELETTE = [
    "..S.............",
    "..S...wWWWw.....",
    "..S..WWWWWWW....",
    "..S..WkkWkkW....",
    "..S..WkrWrkW....",
    "..S..wWWkWWw....",
    "..S...WkWkW.....",
    ".ggg...wWw......",
    "..b.....W.......",
    ".WbW.WWWWWWW....",
    "..Ww.W.WW.W.ooo.",
    "...W.WkWWkWoOgOo",
    "...W.WWWWWWoggOo",
    "...w.WkWWkWoOgOo",
    "...W.WWWWWWoOOOo",
    "...W..kWWk..ooo.",
    "..WWW..WW.......",
    "......wWWWw.....",
    "......WW.WW.....",
    "......W...W.....",
    "......W...W.....",
    "......w...w.....",
    "......W...W.....",
    "......W...W.....",
    ".....WW...WW....",
]
PALETTE_SQUELETTE = {
    "W": (226, 220, 198), "w": (150, 142, 124), "k": (30, 24, 22), "r": (255, 70, 40),
    "S": (200, 205, 215), "s": (120, 125, 138), "g": (215, 170, 60), "b": (95, 60, 32),
    "o": (110, 72, 40), "O": (150, 100, 55),
}


# ----------------------------------------------------------------------------- couloir
def couloir(avec_porte=True, ennemi=None):
    m = Monde(horizon=0.46, ss=4, exposition=1.2)
    m.ambiance = NUIT
    a, sol, plaf, fond = 1.25, 1.0, 1.35, 7.0
    pierre, joint = (132, 124, 112), (42, 38, 34)
    dalle, joint_sol = (112, 104, 96), (32, 29, 26)
    voute = (92, 86, 80)
    bois, bois_sombre, fer = (128, 82, 44), (40, 25, 14), (78, 78, 86)
    m.lumiere(0.3, 0.15, -0.6, TORCHE_HEROS, 1.4, 2.3)

    def surface(dx, dy, px, py):
        s, X, Y, Z = boite(dx, dy, a, sol, plaf, fond)
        ps = Z / (m.f * m.ss)
        if s == "mur":
            c = briques(Z, Y + sol, Z * Z / (a * m.f * m.ss), ps, pierre, joint,
                        g=1 if X < 0 else 2)
            n = (1.0, 0.0, 0.0) if X < 0 else (-1.0, 0.0, 0.0)
        elif s == "sol":
            c = briques(X + 7.3, Z, ps, Z * Z / (sol * m.f * m.ss), dalle, joint_sol,
                        lb=0.62, hb=0.62, g=4, ecart=0.25)
            n = (0.0, 1.0, 0.0)
        elif s == "plafond":
            c = briques(X + 3.1, Z, ps, Z * Z / (plaf * m.f * m.ss), voute, joint,
                        lb=0.7, hb=0.5, g=5)
            n = (0.0, -1.0, 0.0)
        else:
            v = Y + sol
            porte = avec_porte and abs(X) < 0.5 and (
                v < 1.3 or (X / 0.5) ** 2 + ((v - 1.3) / 0.32) ** 2 < 1)
            cadre = avec_porte and abs(X) < 0.62 and (
                v < 1.3 or (X / 0.62) ** 2 + ((v - 1.3) / 0.44) ** 2 < 1)
            if porte:
                c = planches(X + 0.5, v, ps, bois, bois_sombre)
                if 0.28 < v < 0.36 or 1.02 < v < 1.1:
                    c = fer
                if math.hypot(X - 0.27, v - 0.72) < 0.06:
                    c = (150, 140, 110)
            elif cadre:
                c = mul(pierre, 1.15)
            else:
                c = briques(X + 2.0, v, ps, ps, pierre, joint, g=6)
            n = (0.0, 0.0, -1.0)
        return m.eclairer(c, X, Y, Z, 1.0, n), Z

    torche(m, -a + 0.08, 0.35, 2.3)
    torche(m, a - 0.08, 0.35, 4.6)
    if avec_porte:
        m.lumiere(0.0, 0.4, 6.2, CHAUD, 0.45, 1.0)
    m.decor(surface)
    toile_araignee(m)
    if ennemi == "squelette":
        m.sprite(0.05, -sol, 1.95, 0.98, 1.72, motif_carte(SQUELETTE, PALETTE_SQUELETTE),
                 contour=0.65)
        for ex in (-0.075, 0.035):
            m.eclats.append(m.ecran(0.05 + ex, 0.47, 1.95) + ((120, 25, 10), 1.6))
    return m.finir()


# ----------------------------------------------------------------------------- grottes
def stalactite(u, v):
    w = (1 - v) ** 1.3 * 0.5
    if abs(u - 0.5) > w:
        return None
    k = 0.8 + 0.5 * (0.5 - (u - 0.5)) - 0.3 * v
    return mul((128, 114, 100), k)


def stalagmite(u, v):
    w = v ** 0.8 * 0.5
    if abs(u - 0.5) > w:
        return None
    k = 0.7 + 0.5 * (0.5 - (u - 0.5)) + 0.25 * (1 - v)
    return mul((118, 106, 92), k)


def cristal(u, v):
    x = abs(u - 0.5) * 2
    if x > v * 0.95:
        return None
    k = 1.0 - 0.35 * x
    return (110 * k, 235 * k, 255 * k) if x < 0.4 else (40 * k, 150 * k, 200 * k)


def caverne(m, a, sol, plaf, rocher, terre, g=5, fond=9.0, sol_special=None, rugosite=0.3):
    """Galerie de roche : sol plat, parois bosselées éclairées selon le relief."""
    def surface(dx, dy, px, py):
        s, X, Y, Z = galerie(dx, dy, a, sol, plaf, fond, g, rugosite)
        if s == "fond":
            return (3, 3, 4), Z
        if s == "sol":
            if sol_special:
                r = sol_special(dx, dy, X, Y, Z)
                if r is not None:
                    return r
            n, bz = bosselage((0.0, 1.0, 0.0), X, Y, Z, g + 2, 3.0, 0.3)
            c = mul(terre, 0.7 + 0.55 * bz)
            if hachage(int(math.floor(X * 7)), int(math.floor(Z * 7)), 0, g) > 0.9:
                c = mul(rocher, 1.1)
            return m.eclairer(c, X, Y, Z, 1.0, n), Z
        if s == "plafond":
            n0 = (0.0, -1.0, 0.0)
        else:
            n0 = (1.0, 0.0, 0.0) if X < 0 else (-1.0, 0.0, 0.0)
        n, bz = bosselage(n0, X, Y, Z, g, 1.8, 0.6)
        c = mul(rocher, 0.62 + 0.62 * bz)
        if abs(bruit2(X * 3 + Z * 2, Y * 5, g + 9) - 0.5) < 0.025:
            c = mul(c, 0.5)
        return m.eclairer(c, X, Y, Z, 1.0, n), Z
    return surface


def concretions(m, sol, plaf, liste_haut, liste_bas):
    for X, Z, lg in liste_haut:
        m.sprite(X, plaf * 1.05 - lg, Z, 0.1 + lg * 0.3, lg, stalactite, contour=0.3)
    for X, Z, lg in liste_bas:
        m.sprite(X, -sol, Z, 0.12 + lg * 0.3, lg, stalagmite, contour=0.3)


def grotte():
    m = Monde(horizon=0.44, ss=4, exposition=1.25)
    m.ambiance = NUIT
    a, sol, plaf = 1.35, 1.0, 1.25
    m.lumiere(0.35, 0.2, -0.5, HEROS, 1.7, 2.4)
    m.lumiere(0.85, -0.6, 5.6, (0.25, 0.8, 1.0), 1.5, 1.2)
    m.decor(caverne(m, a, sol, plaf, (128, 114, 100), (98, 86, 72)))
    concretions(m, sol, plaf,
                [(-0.7, 2.2, 0.42), (0.35, 3.0, 0.35), (-0.2, 4.2, 0.3), (0.8, 2.6, 0.28),
                 (-0.8, 5.2, 0.35), (0.45, 6.0, 0.3)],
                [(-1.0, 2.6, 0.4), (1.05, 3.5, 0.5), (-0.95, 5.4, 0.32)])
    for X, Z, l, h in [(0.85, 5.6, 0.24, 0.6), (0.66, 5.7, 0.15, 0.38), (1.02, 5.5, 0.13, 0.32)]:
        m.sprite(X, -sol, Z, l, h, cristal, emissif=True, eclat=((10, 55, 75), 3.2))
    return m.finir()


def ruche(u, v):
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    if x * x / 0.75 + y * y > 1:
        return None
    if math.hypot(x, y - 0.35) < 0.2:
        return (30, 18, 8)
    bande = int((y + 1) * 4.5) % 2
    k = 0.75 + 0.4 * (1 - abs(x))
    return mul((220, 160, 45) if bande else (165, 108, 30), k)


def gouffre():
    m = Monde(horizon=0.4, ss=4, exposition=1.3)
    m.ambiance = NUIT
    a, sol, plaf = 1.45, 1.0, 1.3
    z1, z2, demi = 2.0, 4.3, 0.18
    rocher, terre, bois = (128, 114, 100), (98, 86, 72), (160, 112, 64)
    m.lumiere(0.35, 0.2, -0.5, HEROS, 1.8, 2.5)
    m.lumiere(0.95, 0.3, z2 + 0.5, (0.95, 0.72, 0.25), 0.9, 1.0)

    def vide(dx, dy, X, Y, Z):
        if not (z1 < Z < z2):
            if z1 - 0.07 < Z <= z1 or z2 <= Z < z2 + 0.07:
                return mul(m.eclairer(terre, X, Y, Z, 1.0, (0, 1, 0)), 1.35), Z
            return None
        if abs(X) < demi:
            c = planches(Z * 0.45, X + demi, Z / (m.f * m.ss), bois, (60, 38, 20), larg=2.0)
            if abs(X) > demi - 0.035:
                c = mul(c, 0.55)
            return m.eclairer(c, X, Y, Z, 1.0, (0, 1, 0)), Z
        t = z2 / Z
        Yf = Y * t
        prof = -sol - Yf
        n, bz = bosselage((0.0, 0.0, -1.0), X * t, Yf, z2, 8, 1.8, 0.5)
        c = m.eclairer(mul(rocher, 0.65 + 0.5 * bz), X * t, Yf, z2, math.exp(-prof * 0.8), n)
        if prof > 3.0:
            c = (2, 2, 3)
        return c, z2 + prof

    m.decor(caverne(m, a, sol, plaf, rocher, terre, g=7, sol_special=vide))
    concretions(m, sol, plaf, [(-0.8, 2.5, 0.4), (0.25, 3.5, 0.32), (-0.35, 5.4, 0.35)],
                [(-1.1, 4.8, 0.38)])
    m.sprite(0.95, 0.0, z2 + 0.5, 0.55, 0.75, ruche, contour=0.4, eclat=((55, 35, 5), 2.5))
    for X, Y in [(0.6, 0.6), (0.72, 0.1), (1.25, 0.8), (0.5, 0.3), (1.3, 0.3)]:
        m.sprite(X, Y, z2 + 0.3, 0.05, 0.045, lambda u, v: (255, 215, 50), emissif=True)
    m.eclats.append(m.ecran(-0.6, -2.8, 3.4) + ((170, 160, 90), 1.3))
    return m.finir()


# ----------------------------------------------------------------------------- lac
def hutte(u, v):
    x, y = (u - 0.5) * 2, 1 - v
    if x * x + y * y > 1:
        return None
    if abs(x) < 0.2 and y < 0.5:
        return (16, 11, 7)
    k = 0.6 + 0.5 * (0.5 - x * 0.5) + 0.15 * bruit2(u * 9, v * 9, 4)
    if hachage(int(u * 10), int(v * 8), 0, 3) > 0.85:
        k *= 0.75
    return mul((128, 100, 66), k)


def cone_lumineux(u, v):
    x = abs(u - 0.5) * 2
    if x > v:
        return None
    return mel((170, 255, 220), (40, 170, 130), x)


def reflet(u, v):
    x = abs(u - 0.5) * 2
    if hachage(int(v * 14), 0, 0, 5) > 0.6:
        return None
    return (90, 230, 180, max(0.0, 0.6 - x * 0.65) * (1 - v * 0.8))


def lac():
    m = Monde(horizon=0.4, ss=4, exposition=1.3)
    m.ambiance = NUIT
    a, eau, plaf = 2.2, 0.9, 1.5
    rocher = (116, 108, 100)
    m.lumiere(0.35, 0.2, -0.5, HEROS, 1.5, 2.3)
    m.lumiere(0.6, -0.3, 5.4, (0.3, 1.0, 0.78), 1.9, 1.6)
    paroi = caverne(m, a, 99.0, plaf, rocher, rocher, g=11, fond=10.0)

    def surface(dx, dy, px, py):
        if dy < 0:
            tf = eau / -dy
            s, X, Y, Z = galerie(dx, dy, a, 99.0, plaf, 10.0, 11, 0.3)
            if tf < Z:
                Xe, Ze = dx * tf, tf
                ond = 0.03 * math.sin(Ze * 6.0 + Xe * 2.0) + 0.018 * math.sin(Xe * 13 - Ze * 4)
                refl, _ = paroi(dx, -dy + ond, px, py)
                fres = 0.4 + 0.45 * (1 - min(1.0, -dy * 2.4))
                fond_eau = m.eclairer((20, 44, 52), Xe, -eau, Ze)
                c = mel(fond_eau, refl, fres)
                if math.sin(Ze * 9.0 + math.sin(Xe * 3.0) * 2) > 0.93:
                    c = mul(c, 1.4)
                return c, Ze
        return paroi(dx, dy, px, py)

    m.decor(surface)
    m.sprite(0.6, -eau - 1.0, 5.4, 0.34, 1.0, reflet, emissif=True)
    for X, Z, l, h in [(-1.25, 2.8, 1.0, 0.75), (1.4, 3.9, 0.95, 0.68), (-0.6, 6.0, 0.8, 0.55)]:
        m.sprite(X, -eau - 0.05, Z, l, h, hutte, contour=0.35)
    m.sprite(0.6, -eau, 5.4, 0.3, 0.95, cone_lumineux, emissif=True, eclat=((20, 85, 60), 4.0))
    return m.finir()


# ----------------------------------------------------------------------------- trésor
COFFRE = [
    "..kkkkkkkkkk..",
    ".kbbbbbbbbbbk.",
    ".kbddddddddbk.",
    ".kgYyYgYyYygk.",
    "kgYyYgyYgYyYgk",
    "kBBBBBffBBBBBk",
    "kBbbbbffbbbbBk",
    "kbbbbbllbbbbbk",
    "kBbbbbbbbbbbBk",
    "kffffffffffffk",
    "kBbbbbbbbbbbBk",
    "kkkkkkkkkkkkkk",
]
PALETTE_COFFRE = {
    "k": (30, 20, 12), "b": (120, 76, 40), "B": (90, 56, 30), "d": (60, 38, 20),
    "g": (200, 150, 40), "Y": (255, 220, 90), "y": (230, 180, 50), "f": (110, 110, 118),
    "l": (230, 200, 90),
}


def pilier(u, v):
    k = 0.4 + 0.75 * math.sin(u * math.pi)
    if v < 0.05 or v > 0.93:
        k *= 1.1
    elif abs(u - 0.33) < 0.04 or abs(u - 0.66) < 0.04:
        k *= 0.7
    return mul((150, 138, 122), k)


def tresor():
    m = Monde(horizon=0.46, ss=4, exposition=1.2)
    m.ambiance = NUIT
    a, sol, plaf, fond = 2.1, 1.0, 1.45, 4.8
    bloc, joint = (138, 126, 110), (46, 41, 36)
    dalle, joint_sol = (118, 110, 100), (36, 33, 30)
    m.lumiere(0.3, 0.15, -0.6, TORCHE_HEROS, 0.9, 2.0)
    m.lumiere(0.0, -0.4, 2.5, (1.0, 0.8, 0.3), 1.2, 0.8)

    def surface(dx, dy, px, py):
        s, X, Y, Z = boite(dx, dy, a, sol, plaf, fond)
        ps = Z / (m.f * m.ss)
        if s == "mur":
            c = briques(Z, Y + sol, Z * Z / (a * m.f * m.ss), ps, bloc, joint, lb=0.8, hb=0.4,
                        g=1 if X < 0 else 2)
            n = (1.0, 0.0, 0.0) if X < 0 else (-1.0, 0.0, 0.0)
        elif s == "sol":
            c = briques(X + 7.3, Z, ps, Z * Z / (sol * m.f * m.ss), dalle, joint_sol,
                        lb=0.7, hb=0.7, g=4, ecart=0.22)
            n = (0.0, 1.0, 0.0)
            d = math.hypot(X, (Z - 2.5) * 1.3)
            if d < 0.95 and hachage(int(math.floor(X * 14)), int(math.floor(Z * 14)), 0, 9) > (
                    0.72 + d * 0.25):
                return (225, 185, 65), Z
        elif s == "plafond":
            c, n = mul(bloc, 0.6), (0.0, -1.0, 0.0)
        else:
            c = briques(X + 2.0, Y + sol, ps, ps, bloc, joint, lb=0.8, hb=0.4, g=6)
            n = (0.0, 0.0, -1.0)
        return m.eclairer(c, X, Y, Z, 1.0, n), Z

    torche(m, -1.05, 0.4, fond - 0.05, 1.3)
    torche(m, 1.05, 0.4, fond - 0.05, 1.3)
    m.decor(surface)
    for X in (-1.35, 1.35):
        m.sprite(X, -sol, 2.7, 0.42, sol + plaf, pilier, contour=0.3)
    m.sprite(0.0, -sol, 2.5, 0.95, 0.8, motif_carte(COFFRE, PALETTE_COFFRE),
             eclat=((70, 50, 10), 3.0), contour=0.4)
    toile_araignee(m, droite=True)
    return m.finir()


# ----------------------------------------------------------------------------- entrée
def entree():
    m = Monde(horizon=0.5, ss=4)
    lune = (0.8, 0.17)

    def peint(u, v, px, py):
        c = mel((10, 12, 38), (64, 44, 92), min(1.0, v / 0.6))
        dl = math.hypot((u - lune[0]) * m.l / m.h, v - lune[1])
        if dl < 0.075:
            k = 0.9 + 0.1 * bruit2(u * 60, v * 60, 3)
            c = mul((240, 236, 205), k)
            if math.hypot((u - 0.81) * m.l / m.h, v - 0.16) < 0.02:
                c = (200, 196, 170)
        elif hachage(px, py, 0, 77) > 0.965 and v < 0.45:
            c = add(c, mul((200, 200, 230), hachage(px, py, 1, 77)))
        crete = 0.47 - 0.1 * fbm2(u * 3.0, 0.5, 21) - 0.05 * math.sin(u * 7)
        if v > crete:
            c = mel((40, 36, 74), (26, 24, 48), min(1.0, (v - crete) * 6))
        colline = 0.2 + 0.42 * (u / 0.9) ** 1.7 + 0.03 * fbm2(u * 9, 1.5, 5)
        if u > 0.9:
            colline = 0.62 + 0.03 * fbm2(u * 9, 1.5, 5)
        if v > colline:
            n = fbm2(u * 14, v * 14, 6)
            lum = 0.7 + 0.5 * n + 0.4 * u
            c = mul((60, 58, 48), lum)
            if v < colline + 0.025:
                c = mel(c, (150, 150, 175), 0.5)
            bx, bw, bh, sol = 0.36, 0.11, 0.25, 0.665
            dxb = (u - bx) / bw
            dyb = (sol - v) / bh
            r2 = dxb * dxb + max(0.0, dyb - 0.35) ** 2 / 0.42
            if dyb > 0 and r2 < 1:
                c = mul((14, 10, 8), 0.35 + 0.65 * dyb)
            elif dyb > 0 and r2 < 1.5:
                c = mul(c, 0.6)
            if dyb > 0 and abs(dxb) < 1.0 and r2 < 1.0:
                # rideau de lianes mortes qui pend du haut de l'ouverture
                sommet = 0.35 + math.sqrt(max(0.0, 0.42 * (1 - dxb * dxb)))
                if hachage(px, 0, 0, 40) > 0.38:
                    longueur = 0.3 + 0.45 * hachage(px, 1, 0, 40)
                    if dyb > sommet - longueur:
                        c = mel((120, 112, 72), (70, 80, 46), hachage(px, 2, 0, 40))
                        c = mul(c, 0.55 + 0.45 * (dyb - (sommet - longueur)) / longueur)
            if 0.315 < v < 0.345 and 0.31 < u < 0.42 and hachage(int(u * 160), 0, 0, 5) > 0.3:
                c = (175, 42, 32)
        if v > 0.665:
            n = fbm2(u * 20, v * 30, 12)
            c = mel((26, 52, 30), (58, 84, 46), n)
            if abs(u - (0.36 + (v - 0.665) * 0.5)) < 0.03 + (v - 0.665) * 0.35:
                c = mul((90, 76, 58), 0.8 + 0.4 * n)
        if v > 0.9 and hachage(int(u * m.l * 3), 5, 0, 8) > 0.5:
            if v > 0.9 + 0.1 * hachage(int(u * m.l * 3), 6, 0, 8):
                c = (16, 32, 18)
        return c

    m.peinture(peint)
    m.eclats.append((lune[0] * m.l, lune[1] * m.h, (40, 40, 60), 7.0))
    return m.finir()


SCENES = [
    ("couloir", "Couloir de la crypte", lambda: couloir()),
    ("grotte", "Galerie de la grotte", grotte),
    ("gouffre", "Gouffre aux abeilles", gouffre),
    ("lac", "Caverne inondée", lac),
    ("tresor", "Salle du trésor", tresor),
    ("entree", "Entrée de la grotte, la nuit", entree),
    ("squelette", "Combat : un squelette vous barre la route",
     lambda: couloir(avec_porte=False, ennemi="squelette")),
]
