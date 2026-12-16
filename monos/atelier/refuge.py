# -*- coding: utf-8 -*-
"""Décors du prologue : la route, la porte et les salles du Refuge, au pied de la Tour de Cendre.

Les personnages (Mâchefer, Brunehilde, Pépin, Ysolde) sont des silhouettes peintes, modelées
comme des volumes et éclairées par le feu.
"""
import math

from peintre import planches, hachage, bruit2, fbm2, mel, mul, add, flamme
from decors import nouveau, piece, exterieur, avec_escalier, CHAUD
import objets as O

BRAISE = (1.0, 0.55, 0.22)


def debut(**kw):
    return nouveau(**kw)


def chemin(Xc=0.0, larg=0.6, couleur=(112, 92, 68)):
    def fn(X, Z):
        if abs(X - Xc - 0.15 * math.sin(Z * 0.4)) < larg * (0.6 + 0.04 * Z):
            return mul(couleur, 0.8 + 0.3 * bruit2(X * 4, Z * 4, 3))
        return None
    return fn


def interieur(m, a=2.0, plaf=1.3, fond=4.5, fond_fn=None, g=1):
    m.decor(piece(m, a=a, plaf=plaf, fond=fond, murs="planches", sol_mat="planches",
                  plafond="poutres", fond_fn=fond_fn, g=g))


# ----------------------------------------------------------------------------- personnages
def _vol(u, c, demi):
    x = (u - c) / max(demi, 1e-3)
    return 0.55 + 0.5 * math.sqrt(max(0.0, 1 - x * x)) - 0.12 * x


def pnj(peau, habit, jambes=None, cheveux=None, capuche=None, barbe=None, large=1.0,
        robe=False, tablier=None, objet=None, tete=1.0):
    """Silhouette humaine (u, v dans [0, 1], v = 0 en haut) : tête, torse, bras, jambes."""
    jambes = jambes or mul(habit, 0.7)

    def motif(u, v):
        x = u - 0.5
        rt = 0.11 * tete
        cy = 0.1 * tete
        # objet tenu à droite
        if objet == "louche":
            if abs(u - 0.83) < 0.025 and 0.05 < v < 0.55:
                return mul((150, 150, 158), _vol(u, 0.83, 0.03))
            if (u - 0.83) ** 2 / 0.006 + (v - 0.06) ** 2 / 0.003 < 1:
                return mul((170, 170, 178), 0.9)
        if objet == "chope" and 0.36 < v < 0.46 and 0.74 < u < 0.86:
            return (200, 160, 80) if v < 0.39 else (150, 110, 60)
        # tête, capuche, cheveux
        if capuche and (x / (rt * 1.6)) ** 2 + ((v - cy - 0.01) / (cy * 1.25)) ** 2 < 1:
            if (x / (rt * 0.9)) ** 2 + ((v - cy - 0.02) / (cy * 0.8)) ** 2 < 1:
                return mul(peau, 0.45)  # visage dans l'ombre
            return mul(capuche, _vol(u, 0.5, rt * 1.6))
        if (x / rt) ** 2 + ((v - cy) / cy) ** 2 < 1:
            if cheveux and v < cy - 0.02:
                return mul(cheveux, _vol(u, 0.5, rt))
            return mul(peau, _vol(u, 0.5, rt))
        if barbe and abs(x) < rt * 0.9 and cy < v < cy + 0.16 * tete:
            return mul(barbe, 0.85 + 0.1 * math.sin(v * 80))
        haut_torse = cy * 2.0
        w = 0.17 * large
        if robe:
            w2 = (w + 0.18 * max(0.0, v - haut_torse)) * (0.9 + 0.1 * large)
            if haut_torse < v < 0.98 and abs(x) < w2:
                return mul(habit, _vol(u, 0.5, w2) * (0.92 + 0.1 * math.sin(x * 40)))
        else:
            if haut_torse < v < 0.56 and abs(x) < w:
                if tablier and abs(x) < w * 0.7 and v > 0.3:
                    return mul(tablier, _vol(u, 0.5, w))
                if abs(v - 0.5) < 0.025:
                    return (60, 40, 26)  # ceinture
                return mul(habit, _vol(u, 0.5, w))
            if tablier and 0.56 <= v < 0.8 and abs(x) < w * 0.75:
                return mul(tablier, _vol(u, 0.5, w))
            for c in (0.5 - w * 0.45, 0.5 + w * 0.45):
                if 0.56 <= v < 0.98 and abs(u - c) < w * 0.4:
                    return mul(jambes, _vol(u, c, w * 0.4))
        # bras
        for c in (0.5 - w - 0.05, 0.5 + w + 0.05):
            if haut_torse + 0.02 < v < 0.52 and abs(u - c) < 0.05 * large:
                if v > 0.47:
                    return mul(peau, 0.9)
                return mul(habit, _vol(u, c, 0.05 * large) * 0.9)
        return None
    return motif


def chat_noir(u, v):
    """Seigneur des Ténèbres, assis, l'air de juger le monde."""
    x = u - 0.5
    if (x / 0.22) ** 2 + ((v - 0.68) / 0.3) ** 2 < 1 and v < 0.98:
        return mul((26, 24, 30), 1.0 + 0.3 * (0.2 - x))
    if (x / 0.17) ** 2 + ((v - 0.3) / 0.15) ** 2 < 1:
        if abs(v - 0.3) < 0.04 and abs(abs(x) - 0.07) < 0.035:
            return (250, 210, 60, 1.0)  # yeux jaunes
        return mul((30, 28, 34), 1.0 + 0.3 * (0.2 - x))
    for sx in (-1, 1):  # oreilles
        if 0.08 < v < 0.2 and abs(x - sx * 0.1) < 0.06 * (v - 0.08) / 0.12:
            return (30, 28, 34)
    if 0.8 < v < 0.95 and 0.62 < u < 0.92:  # queue
        return (24, 22, 28)
    return None


# ----------------------------------------------------------------------------- la Tour
def tour(m, X, Z, sol=1.0, r=1.5, haut=17.0):
    """La Tour de Cendre : noire et friable comme du charbon, une lueur rouge au sommet."""
    def mat(info, x, y, z, n):
        k = 0.7 + 0.45 * bruit2(x * 2.5, y * 1.6, 7)
        if int((y + sol) * 1.6) % 2 == 0:
            k *= 0.88
        return mul((30, 26, 32), k)
    O.cylindre(m, X, Z, r, -sol, -sol + haut, mat, profil=lambda v: 1.0 - 0.3 * v,
               contour=0.15)
    # créneaux ébréchés
    for k in range(5):
        a = k * 1.25
        O.boite(m, X + math.cos(a) * r * 0.62 - 0.2, X + math.cos(a) * r * 0.62 + 0.2,
                -sol + haut, -sol + haut + 0.5 + 0.4 * hachage(k, 3, 0, 5),
                Z - 0.2 + math.sin(a) * 0.3, Z + 0.2 + math.sin(a) * 0.3,
                O.uni((28, 24, 30)), contour=0.1)
    yh = -sol + haut - 1.4
    m.sprite(X, yh, Z - r * 0.75 - 0.05, 0.9, 1.0,
             lambda u, v: (255, 70, 40) if (u - 0.5) ** 2 + (v - 0.5) ** 2 < 0.16 else None,
             emissif=True, eclat=((150, 30, 12), 3.5))


def tour_peinte(u, v):
    """La Tour vue par une fenêtre : silhouette noire et lueur rouge (sprite plat)."""
    x = u - 0.5
    w = 0.16 - 0.05 * (1 - v)
    if v > 0.12 and abs(x) < w:
        if abs(x) < 0.035 and abs(v - 0.2) < 0.03:
            return (255, 70, 40, 1.0)
        return (18, 16, 22)
    if 0.06 < v <= 0.12 and abs(x) < w and int(u * 18) % 2:
        return (18, 16, 22)
    return None


# ----------------------------------------------------------------------------- 1 : la route
def p_route():
    m = debut(horizon=0.56, ambiance=(0.3, 0.24, 0.32), torche=False, exposition=1.1)
    m.lumiere(-12, 2.5, 40, (1.0, 0.55, 0.35), 2.2, 70.0)
    m.decor(exterieur(m, "crepuscule", "herbe",
                      collines_c=[(0.56, 0.07, 2.6, 61, (64, 44, 74)),
                                  (0.58, 0.04, 5.0, 62, (48, 36, 58))],
                      sol_fn=chemin(-0.2, 0.55)))
    tour(m, 19.0, 46.0, r=6.5, haut=22.0)
    O.maison(m, -0.6, 8.5, larg=3.0, haut=1.8, prof=1.8, mur=(150, 128, 102),
             toit=(92, 54, 40), fenetre_allumee=True)
    O.lueur(m, -0.6, -0.2, 8.1, BRAISE, 0.8, 1.0, halo=(70, 40, 10), rayon=2.5)
    O.arbre(m, -2.4, 4.2, haut=2.6, couleur=(36, 50, 34))
    O.arbre(m, 3.0, 3.6, haut=2.0, mort=True)
    O.arbre(m, -4.2, 9.0, haut=2.5, couleur=(32, 46, 32))
    return m.finir()


# ----------------------------------------------------------------------------- 2 : la porte
def p_porte():
    m = debut(horizon=0.5, ambiance=(0.16, 0.14, 0.21), torche=False, exposition=1.1)
    m.lumiere(-8, 3, 12, (0.9, 0.55, 0.45), 0.8, 40.0)
    m.lumiere(0.55, 0.3, 2.0, BRAISE, 1.1, 1.0)
    m.decor(exterieur(m, "crepuscule", "terre", sol_fn=chemin(0.0, 0.7, (104, 88, 70))))

    def facade(info, x, y, z, n):
        face, u, v = info
        if face != "z":
            return O._bruit((110, 86, 60), x, y, z, 31, 0.08)
        if abs(x) < 0.42 and y < 0.35:  # la porte
            if abs(x) > 0.36 or y > 0.29:
                return (70, 56, 44)
            if abs(y + 0.55) < 0.04 or abs(y - 0.05) < 0.04:
                return O.FER
            return planches(x + 0.42, y + 1, 0.01, (118, 76, 42), (40, 25, 14))
        for fx in (-1.45, 1.45):  # fenêtres allumées
            if abs(x - fx) < 0.32 and -0.15 < y < 0.38:
                if abs(x - fx) < 0.025 or abs(y - 0.11) < 0.025 or abs(x - fx) > 0.27 or \
                        y < -0.1 or y > 0.33:
                    return (60, 44, 30)
                return (255, 196, 110, "e")
        if y < -0.6:  # soubassement de pierre
            return O._bruit((120, 112, 100), x, y, z, 32, 0.15)
        return planches(y * 1.3 + 3, x * 0.4 + 2, 0.01, (128, 92, 58), (54, 36, 22))

    def mat_facade(info, x, y, z, n):
        c = facade(info, x, y, z, n)
        return c[:3] if len(c) == 4 else c
    O.boite(m, -3.5, 3.5, -1.0, 0.9, 3.0, 3.6, mat_facade, contour=0.1)
    for fx in (-1.45, 1.45):  # la lumière des fenêtres
        m.sprite(fx, -0.15, 2.99, 0.5, 0.48, lambda u, v: (255, 196, 110)
                 if 0.12 < u < 0.88 and 0.1 < v < 0.9 and abs(u - 0.5) > 0.05 and
                 abs(v - 0.5) > 0.05 else None, emissif=True, eclat=((60, 40, 14), 3.0))
        m.lumiere(fx, 0.0, 2.6, BRAISE, 0.7, 0.9)
    # toit qui déborde
    O.boite(m, -3.8, 3.8, 0.9, 1.05, 2.7, 3.6, O.uni((70, 40, 30)), contour=0.15)
    # lanterne et enseigne
    O.lueur(m, 0.65, 0.5, 2.9, BRAISE, 1.2, 1.2, halo=(90, 55, 15), rayon=3.0)
    m.sprite(0.65, 0.36, 2.9, 0.14, 0.2, lambda u, v: (255, 210, 120) if 0.2 < u < 0.8 and
             0.15 < v < 0.85 else (40, 30, 24), emissif=True)

    def enseigne(u, v):
        if (u - 0.5) ** 2 / 0.12 + (v - 0.5) ** 2 / 0.16 < 1:
            if 0.32 < u < 0.62 and 0.28 < v < 0.78:  # une chope
                return (230, 190, 90) if v < 0.38 else (200, 150, 70)
            if 0.62 <= u < 0.72 and 0.4 < v < 0.65 and not 0.64 < u < 0.7:
                return (200, 150, 70)
            return (110, 74, 44)
        return None
    m.sprite(0, 0.42, 2.95, 0.5, 0.36, enseigne, contour=0.25)
    # l'écriteau et Mâchefer
    m.sprite(-0.85, -0.55, 2.9, 0.42, 0.42, lambda u, v: (210, 196, 160) if 0.08 < u < 0.92
             and v < 0.7 and not (0.2 < v < 0.6 and int(v * 14) % 2 and 0.2 < u < 0.8)
             else ((60, 40, 30) if abs(u - 0.5) < 0.06 else None), contour=0.25)
    m.sprite(1.0, -1.0, 2.3, 0.85, 1.6, pnj((90, 170, 84), (96, 70, 50), (60, 48, 40),
                                             cheveux=(30, 30, 30), large=1.45),
             contour=0.35)
    return m.finir()


# ----------------------------------------------------------------------------- 3 : la salle
def mur_cheminee(xc=0.9, larg=0.45, feu=0.7):
    def fn(X, v, ps):
        if abs(X - xc) < larg and v < 1.05:
            if abs(X - xc) < larg - 0.13 and v < feu:
                k = max(0.0, 1 - v / feu)
                return (70 + 185 * k, 34 + 100 * k, 12, "e")
            return O._bruit((126, 116, 104), X, v, 0, 41, 0.18)
        return None
    return fn


def p_salle():
    m = debut(ambiance=(0.09, 0.07, 0.05), exposition=1.15)
    tableau = tableau_affiches(-1.0, 0.55, 0.7, 0.5)

    def fond(X, v, ps):
        c = mur_cheminee(0.95, 0.5, 0.65)(X, v, ps)
        return c if c is not None else tableau(X, v, ps)
    interieur(m, a=2.1, plaf=1.35, fond=5.0, fond_fn=fond, g=11)
    m.lumiere(0.95, -0.6, 4.7, BRAISE, 2.4, 1.7)
    m.lumiere(-0.8, 0.6, 2.0, CHAUD, 0.6, 1.2)
    O.table(m, -0.9, 2.7, larg=0.9)
    O.table(m, 0.55, 3.4, larg=0.8)
    O.tonneau(m, -1.7, 3.6)
    O.tonneau(m, -1.75, 4.2)
    O.banc(m, 1.5, 2.6, larg=0.7)
    # les clients : un nain endormi, un aventurier balafré, une marchande
    m.sprite(-0.55, -1.0, 2.95, 0.4, 0.75, pnj((206, 160, 120), (90, 70, 110),
                                                cheveux=(120, 70, 40), barbe=(150, 90, 50),
                                                large=1.2), contour=0.3)
    m.sprite(0.95, -1.0, 3.75, 0.5, 1.2, pnj((190, 140, 110), (110, 50, 44),
                                              cheveux=(40, 30, 24), objet="chope"),
             contour=0.3)
    m.sprite(0.15, -1.0, 3.8, 0.48, 1.15, pnj((214, 170, 140), (60, 90, 110), robe=True,
                                               cheveux=(170, 120, 60)), contour=0.3)
    for x, z in ((-0.8, 2.62), (0.5, 3.33)):  # chandelles
        m.sprite(x, -0.38, z, 0.06, 0.12, lambda u, v: (255, 220, 140) if v < 0.5 else
                 (230, 220, 200), emissif=True, eclat=((80, 60, 20), 1.6))
        m.lumiere(x, -0.25, z, CHAUD, 0.5, 0.8)
    return m.finir()


# ----------------------------------------------------------------------------- 4 : le comptoir
def p_comptoir():
    m = debut(ambiance=(0.08, 0.06, 0.045))
    interieur(m, a=1.8, plaf=1.3, fond=3.4, g=12)
    O.etagere(m, -0.6, 3.15, larg=1.5, haut=1.5, contenu="jarres", g=13)
    O.tonneau(m, 0.9, 3.0, r=0.28)
    O.tonneau(m, 1.45, 3.0, r=0.28)
    # Brunehilde, sa louche Marguerite et son tablier
    m.sprite(0.15, -0.85, 2.45, 0.72, 1.1, pnj((214, 164, 130), (130, 60, 50),
                                                 cheveux=(200, 90, 40),
                                                 tablier=(210, 200, 180), large=1.35,
                                                 objet="louche", tete=1.1), contour=0.3)
    m.lumiere(0.1, 0.3, 1.7, CHAUD, 1.3, 1.4)

    def zinc(info, x, y, z, n):
        face, u, v = info
        if face == "dessus":
            return O._bruit((118, 78, 44), x, y, z, 51, 0.1)
        return planches(x * 1.2 + 4, y + 2, 0.01, (110, 70, 38), (44, 28, 16))
    O.boite(m, -1.8, 1.8, -1.0, -0.36, 1.75, 2.15, zinc, contour=0.2)
    m.sprite(-0.7, -0.36, 1.85, 0.16, 0.2, lambda u, v: (230, 190, 90) if v < 0.35 else
             (190, 140, 70) if 0.15 < u < 0.85 else None, contour=0.2)
    m.sprite(0.85, -0.36, 1.85, 0.12, 0.18, lambda u, v: (200, 200, 210) if abs(u - 0.5) < 0.3
             else None, contour=0.2)
    O.lueur(m, -0.2, 0.9, 2.2, CHAUD, 1.5, 1.4, halo=(70, 50, 15), rayon=3.0)
    m.sprite(-0.2, 0.75, 2.2, 0.14, 0.2, lambda u, v: (255, 210, 120) if 0.2 < u < 0.8 and
             0.2 < v < 0.85 else (50, 36, 26), emissif=True)
    return m.finir()


# ----------------------------------------------------------------------------- 5 : la table de jeu
def p_table_jeu():
    m = debut(ambiance=(0.06, 0.045, 0.035))
    interieur(m, a=1.8, plaf=1.3, fond=4.0, fond_fn=mur_cheminee(-1.3, 0.4, 0.6), g=14)
    m.lumiere(-1.3, -0.6, 3.8, BRAISE, 1.2, 1.4)
    # Pépin, petit, sourire en coin, gilet vert
    m.sprite(0.05, -0.85, 2.2, 0.6, 1.05, pnj((222, 176, 140), (60, 120, 60), (90, 70, 50),
                                                cheveux=(110, 70, 40), tete=1.15),
             contour=0.3)

    def plateau(info, x, y, z, n):
        face, u, v = info
        if face == "dessus":
            # cartes, pièces et dés sur le bois
            for cx, cz, a in ((-0.35, 1.7, 0), (-0.15, 1.75, 1), (0.05, 1.68, 2), (0.45, 1.8, 3)):
                if abs(x - cx) < 0.09 and abs(z - cz) < 0.13:
                    return (230, 226, 210) if a != 3 else (180, 50, 50)
            if hachage(int(x * 30), int(z * 30), 0, 52) > 0.93 and abs(x) < 0.5:
                return (240, 196, 70)
            return O._bruit((96, 62, 36), x, y, z, 53, 0.1)
        return O._bruit((70, 46, 28), x, y, z, 54, 0.1)
    O.boite(m, -1.0, 1.0, -1.0, -0.42, 1.45, 2.05, plateau, contour=0.2)
    m.sprite(0.25, -0.42, 1.8, 0.06, 0.13, lambda u, v: (255, 220, 140) if v < 0.5 else
             (235, 225, 205), emissif=True, eclat=((110, 80, 25), 2.4))
    m.lumiere(0.25, -0.2, 1.75, CHAUD, 1.1, 0.9)
    return m.finir()


# ----------------------------------------------------------------------------- 6 : la cheminée
def p_cheminee():
    m = debut(ambiance=(0.07, 0.05, 0.04))

    def fond(X, v, ps):
        if abs(X) < 0.95 and v < 1.35:
            if abs(X) < 0.62 and v < 0.85:
                k = max(0.0, 1 - v / 0.85) * (0.75 + 0.25 * math.sin(X * 9 + v * 4))
                return (60 + 195 * k, 28 + 110 * k, 10 + 20 * k, "e")
            if abs(v - 0.92) < 0.06:
                return (90, 60, 36)  # le manteau de bois
            return O._bruit((132, 120, 106), X, v, 0, 61, 0.2)
        return None
    interieur(m, a=1.8, plaf=1.35, fond=3.6, fond_fn=fond, g=15)
    m.lumiere(0.0, -0.5, 3.3, BRAISE, 2.8, 1.8)
    O.boite(m, -0.6, 0.6, -1.0, -0.88, 3.0, 3.6, O.uni((60, 56, 52)), contour=0.15)
    O.banc(m, 0.95, 2.4, larg=0.8)
    # Ysolde, capuche relevée, une chope à la main
    m.sprite(1.0, -1.0, 2.45, 0.5, 1.05, pnj((200, 196, 186), (54, 60, 80), robe=True,
                                              capuche=(60, 66, 88), objet="chope"),
             contour=0.35)
    O.tonneau(m, -1.3, 2.6)
    return m.finir()


# ----------------------------------------------------------------------------- 7 : le tableau
def tableau_affiches(xc, vc, larg, haut):
    """Un tableau de liège couvert d'affiches de contrats (fonction de mur du fond)."""
    def fn(X, v, ps):
        u = (X - (xc - larg / 2)) / larg
        w = (v - (vc - haut / 2)) / haut
        if not (0 <= u < 1 and 0 <= w < 1):
            return None
        if u < 0.04 or u > 0.96 or w < 0.05 or w > 0.95:
            return (86, 56, 32)
        cu, cw = int(u * 5), int(w * 3.2 + 0.3 * (int(u * 5) % 2))
        fu, fw = u * 5 - cu, w * 3.2 + 0.3 * (cu % 2) - cw
        if 0.1 < fu < 0.9 and 0.08 < fw < 0.92:
            teinte = hachage(cu, cw, 0, 71)
            papier = mel((214, 200, 160), (236, 226, 200), teinte)
            if 0.25 < fw < 0.7 and int(fw * 12) % 2 == 0 and 0.2 < fu < 0.8:
                return mul(papier, 0.6)
            if teinte > 0.8 and 0.68 < fw < 0.85 and abs(fu - 0.5) < 0.12:
                return (170, 40, 36)  # sceau de cire
            return papier
        return (150, 110, 70)
    return fn


def p_tableau():
    m = debut(ambiance=(0.07, 0.055, 0.04))
    interieur(m, a=1.6, plaf=1.3, fond=3.0, fond_fn=tableau_affiches(0.0, 0.85, 1.5, 0.95),
              g=16)
    O.torche(m, -1.15, 0.45, 2.9, 1.3)
    O.torche(m, 1.15, 0.45, 2.9, 1.3)
    O.tonneau(m, 1.1, 2.4, r=0.22, haut=0.55)
    m.sprite(1.1, -0.45, 2.36, 0.26, 0.38, chat_noir, contour=0.3)
    return m.finir()


# ----------------------------------------------------------------------------- 8 : la chambre
def p_chambre():
    m = debut(ambiance=(0.05, 0.045, 0.05))

    def fond(X, v, ps):
        if abs(X - 0.35) < 0.42 and 0.5 < v < 1.15:
            if abs(X - 0.35) > 0.36 or v < 0.56 or v > 1.09 or abs(X - 0.35) < 0.025 or \
                    abs(v - 0.83) < 0.025:
                return (70, 48, 30)
            vv = (v - 0.56) / 0.53
            return mel((40, 30, 70), (14, 14, 30), vv) + ("e",)
        return None
    interieur(m, a=1.4, plaf=1.15, fond=3.0, fond_fn=fond, g=17)
    # la Tour, au loin, dans la fenêtre
    m.sprite(0.42, -1.0 + 0.62, 2.98, 0.5, 0.48, tour_peinte, emissif=True,
             eclat=((120, 25, 10), 1.8))
    O.lit(m, -0.55, 2.0, drap=(150, 140, 110), pourri=False)
    O.boite(m, 0.75, 1.0, -1.0, -0.6, 2.2, 2.45, O.uni(O.BOIS), contour=0.2)
    m.sprite(0.87, -0.6, 2.3, 0.06, 0.12, lambda u, v: (255, 220, 140) if v < 0.5 else
             (235, 225, 205), emissif=True, eclat=((110, 80, 25), 2.2))
    m.lumiere(0.87, -0.4, 2.25, CHAUD, 1.0, 1.0)
    return m.finir()


# ----------------------------------------------------------------------------- 9 : la cave
def fantome(u, v):
    """Fernand Trémolo, ménestrel fantôme : bleuté, translucide, fraise autour du cou."""
    x = u - 0.5
    bleu = (150, 200, 230)
    a = 0.75 - 0.4 * max(0.0, v - 0.6)  # s'efface vers le bas
    if (x / 0.13) ** 2 + ((v - 0.12) / 0.1) ** 2 < 1:
        if abs(v - 0.12) < 0.025 and abs(abs(x) - 0.05) < 0.025:
            return (30, 50, 80, 0.9)  # yeux
        if abs(x) < 0.03 and 0.16 < v < 0.2:
            return (40, 60, 90, 0.9)  # bouche ouverte : il chante
        return bleu + (0.85,)
    if abs(v - 0.25) < 0.04 and abs(x) < 0.2:  # la fraise
        return (230, 240, 250, 0.9)
    w = 0.16 + 0.12 * max(0.0, v - 0.3)
    if 0.27 < v < 0.95 and abs(x) < w:
        return mul(bleu, 0.85 + 0.15 * math.sin(x * 30)) + (a,)
    for c in (0.25, 0.75):  # bras ouverts, en plein contre-ut
        if 0.28 < v < 0.42 and abs(u - c - (0.5 - c) * (v - 0.28) * 2) < 0.05:
            return bleu + (0.7,)
    return None


def p_escalier_cave():
    m = debut(ambiance=(0.05, 0.045, 0.045), exposition=1.2)
    base = piece(m, a=1.0, plaf=1.4, fond=8.0, murs="blocs", fond_mat="noir", g=18)
    m.decor(avec_escalier(m, base, 1.0, 1.0, 1.9, n=18, couleur=(160, 146, 124)))
    O.torche(m, -0.95, 0.35, 1.7, 1.3)
    # tout en bas, la lueur bleue qui filtre sous la porte de la cave
    m.sprite(0.0, -3.2, 9.3, 1.1, 0.12, lambda u, v: (120, 180, 230), emissif=True,
             eclat=((25, 55, 85), 3.0))
    return m.finir()


def p_cave():
    m = debut(ambiance=(0.04, 0.045, 0.06))
    m.decor(piece(m, a=1.7, plaf=1.2, fond=4.2, murs="blocs", sol_mat="dalles", g=19))
    for x, z in ((-1.35, 2.4), (-1.35, 3.0), (-1.35, 3.6), (1.35, 2.6), (1.35, 3.3)):
        O.tonneau(m, x, z, r=0.3, haut=0.7)
    O.tonneau(m, -0.25, 3.3, r=0.38, haut=0.75)
    O.tonneau(m, 0.75, 3.6, r=0.26, haut=0.6)
    O.toile(m, -1.5, 0.9, 3.9, 0.7)
    # le fantôme sur le gros tonneau, le chat sur le petit
    m.sprite(-0.25, -0.27, 3.2, 0.8, 1.2, fantome, emissif=True,
             eclat=((30, 50, 70), 4.0))
    m.lumiere(-0.25, 0.1, 3.0, (0.45, 0.65, 0.85), 1.2, 1.4)
    m.sprite(1.35, -0.32, 2.55, 0.3, 0.42, chat_noir, contour=0.3)
    O.lueur(m, 0.9, -0.8, 1.6, CHAUD, 1.3, 1.2, halo=(70, 50, 15), rayon=2.5)
    m.sprite(0.9, -1.0, 1.6, 0.14, 0.22, lambda u, v: (255, 210, 120) if 0.2 < u < 0.8 and
             0.25 < v < 0.85 else (50, 36, 26), emissif=True)
    return m.finir()


REFUGE = {
    "Route du Refuge": p_route,
    "Porte du Refuge": p_porte,
    "Salle commune": p_salle,
    "Comptoir": p_comptoir,
    "Table de jeu": p_table_jeu,
    "Coin de la cheminée": p_cheminee,
    "Tableau des contrats": p_tableau,
    "Chambre du Refuge": p_chambre,
    "Escalier de la cave": p_escalier_cave,
    "Cave du Refuge": p_cave,
}
