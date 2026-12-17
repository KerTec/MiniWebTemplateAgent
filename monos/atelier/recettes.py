# -*- coding: utf-8 -*-
"""Recettes des décors : une image par lieu de chaque aventure.

RECETTES[id_aventure][nom du lieu] = fonction qui renvoie l'image (lignes de pixels).
Le nom du lieu est celui des scènes (« == id | Lieu ») ; le jeu retrouve le fichier par là.
"""
import math

from peintre import planches, hachage, bruit2, fbm2, mel, mul, add, flamme
from decors import (nouveau, piece, caverne, eau_reflets, avec_escalier, exterieur, mat_mur,
                    CHAUD, HEROS, NUIT, PIERRE, GRES, ROUGE, TERRE, BOIS, ROCHE)
import objets as O

FER = O.FER
SOMBRE = (4, 4, 5, "e")


# ----------------------------------------------------------------------------- murs du fond
def f_porte_bois(larg=0.5, haut=1.3, arche=0.32, cadre=(150, 140, 126)):
    def fn(X, v, ps):
        if abs(X) < larg and (v < haut or (X / larg) ** 2 + ((v - haut) / arche) ** 2 < 1):
            if 0.28 < v < 0.36 or haut - 0.25 < v < haut - 0.17:
                return FER
            if math.hypot(X - larg * 0.55, v - 0.72) < 0.05:
                return (150, 140, 110)
            return planches(X + larg, v, ps, O.BOIS, (40, 25, 14))
        lc, ac = larg + 0.13, arche + 0.13
        if cadre and abs(X) < lc and (v < haut or (X / lc) ** 2 + ((v - haut) / ac) ** 2 < 1):
            return cadre
        return None
    return fn


def f_ouverture(larg=0.55, haut=1.35, arche=0.35, lueur=None, cadre=(146, 136, 122)):
    def fn(X, v, ps):
        if abs(X) < larg and (v < haut or (X / larg) ** 2 + ((v - haut) / arche) ** 2 < 1):
            if lueur:
                k = max(0.0, 1 - math.hypot(X / larg, (v - haut * 0.6) / haut))
                return mul(lueur, 0.25 + 0.75 * k) + ("e",)
            return SOMBRE
        lc, ac = larg + 0.12, arche + 0.12
        if cadre and abs(X) < lc and (v < haut or (X / lc) ** 2 + ((v - haut) / ac) ** 2 < 1):
            return cadre
        return None
    return fn


def f_porte_pierre(larg=0.7, haut=1.75, barre=False, couleur=(168, 160, 146)):
    def fn(X, v, ps):
        if barre and abs(v - 1.0) < 0.1 and abs(X) < larg + 0.35:
            return (196, 186, 166) if v > 0.97 else (120, 112, 100)
        if barre and abs(v - 0.86) < 0.05 and abs(abs(X) - (larg + 0.18)) < 0.06:
            return (60, 60, 66)
        if abs(X) < larg and v < haut:
            k = 0.85 + 0.2 * bruit2(X * 4, v * 4, 3)
            if abs(X - 0.5 * math.sin(v * 3) * 0) < 0.025 and False:
                k *= 0.7
            if abs(X) > larg - 0.06 or v > haut - 0.06:
                k *= 0.75
            # serpent gravé
            if abs(X - 0.18 * math.sin(v * 5.0)) < 0.035 and 0.3 < v < haut - 0.25:
                k *= 0.6
            return mul(couleur, k)
        if abs(X) < larg + 0.14 and v < haut + 0.14:
            return SOMBRE
        return None
    return fn


def f_porte_fer(larg=0.55, haut=1.5):
    def fn(X, v, ps):
        if abs(X) < larg and v < haut:
            c = (80, 82, 90)
            if (abs((X + larg) % 0.3 - 0.15) < 0.03 and abs(v % 0.4 - 0.2) < 0.03):
                return (150, 150, 160)
            if abs(v - 0.75) < 0.04:
                return (60, 60, 66)
            return mul(c, 0.85 + 0.25 * bruit2(X * 6, v * 6, 8))
        if abs(X) < larg + 0.1 and v < haut + 0.1:
            return (120, 112, 100)
        return None
    return fn


def f_porte_ronde(r=0.85, centre=0.9, couleur=(130, 124, 112), poussiere=False):
    def fn(X, v, ps):
        d = math.hypot(X, v - centre)
        if d < r:
            ang = math.atan2(v - centre, X)
            k = 0.85 + 0.2 * math.sin(ang * 7 + d * 9)
            if abs(d - r * 0.7) < 0.04 or abs(d - r * 0.35) < 0.04:
                k *= 0.65
            c = mul(couleur, k)
            if poussiere and hachage(int(X * 20), int(v * 20), 0, 3) > 0.7:
                c = mel(c, (110, 150, 80), 0.6)
            return c
        if d < r + 0.1:
            return (40, 36, 32)
        return None
    return fn


def f_grille(larg=0.6, haut=1.6):
    def fn(X, v, ps):
        if abs(X) < larg and v < haut:
            if (X + larg) % 0.2 < 0.04 or abs(v - haut * 0.5) < 0.03:
                return (70, 72, 78)
            return SOMBRE
        return None
    return fn


def m_ouvertures(zs, larg=0.35, haut=1.3, cotes=(-1, 1), lueur=None):
    def fn(X, Y, Z, u, v, pu, ps):
        cote = -1 if X < 0 else 1
        if cote in cotes:
            for zc in zs:
                if abs(Z - zc) < larg and v < haut:
                    return (mul(lueur, 0.5) + ("e",)) if lueur else SOMBRE
                if abs(Z - zc) < larg + 0.1 and v < haut + 0.1:
                    return (146, 136, 122)
        return None
    return fn


def p_fente(z, larg=0.08):
    def fn(X, Z, pu, pv):
        if abs(Z - z) < larg:
            return SOMBRE
        return None
    return fn


def debut(**kw):
    return nouveau(**kw)


# ----------------------------------------------------------------------------- figures
def cercueil_debout(m, X, Z, sol=1.0, forme="guerrier", couleur_statue=O.ARGILE, peint=False,
                    motifs=False):
    """Cercueil dressé contre le mur du fond, ouvert, la statue à l'intérieur."""
    def caisse(info, x, y, z, n):
        face, u, v = info
        c = O.BOIS
        if face == "z" and 0.12 < u < 0.88 and 0.06 < v < 0.95:
            return (24, 18, 12)
        if peint and int(v * 10) % 3 == 0:
            c = mel(c, (150, 60, 40), 0.5)
        if motifs and (int(u * 12) + int(v * 16)) % 4 == 0:
            c = mel(c, (200, 180, 120), 0.4)
        return mul(c, 0.85 + 0.3 * bruit2(u * 3, v * 25, 7))
    O.boite(m, X - 0.42, X + 0.42, -sol, -sol + 2.0, Z, Z + 0.3, caisse)
    O.statue(m, X, Z - 0.02, sol, 1.75, forme, couleur_statue, socle_h=0.05, larg=0.62)
    m.lumiere(X + 0.4, 0.4, Z - 1.0, CHAUD, 0.7, 0.9)


def chauves_souris(m, n=6, plaf=2.0, g=3):
    for k in range(n):
        x = (hachage(k, 1, 0, g) - 0.5) * 3
        z = 2.5 + hachage(k, 2, 0, g) * 4
        m.sprite(x, plaf - 0.16, z, 0.22, 0.12,
                 lambda u, v: (20, 16, 18) if abs(v - 0.5 + 0.3 * abs(u - 0.5)) < 0.3 else None)


def flaque_or(m, X, Z, sol=1.0):
    m.sprite(X, -sol, Z, 0.08, 0.05, lambda u, v: (255, 230, 120), emissif=True,
             eclat=((120, 100, 40), 1.4))


# ----------------------------------------------------------------------------- 01 : la tombe
def t_couloir_entree():
    m = debut(ambiance=(0.03, 0.04, 0.06))
    m.decor(piece(m, a=1.0, plaf=1.15, fond=9, murs="taille", sol_mat="terre", plafond="roche",
                  fond_mat="noir", mur_fn=m_ouvertures([2.7, 4.6], larg=0.3, haut=1.2)))
    O.racines(m, 0, 1.4, plaf=1.15, nb=10, long_=0.6)
    return m.finir()


def t_tombes_gardes():
    m = debut()
    m.decor(piece(m, a=1.3, plaf=1.25, fond=3.0, murs="blocs"))
    cercueil_debout(m, 0, 2.95, forme="guerrier")
    O.torche(m, -1.22, 0.4, 2.2, 1.2)
    return m.finir()


def t_tombe_lettre():
    m = debut()
    m.decor(piece(m, a=1.3, plaf=1.3, fond=3.1, murs="fresque"))
    cercueil_debout(m, 0, 3.05, forme="lettre", motifs=True)
    O.torche(m, 1.22, 0.4, 2.1, 1.2)
    return m.finir()


def t_tombe_sorcier():
    m = debut()
    m.decor(piece(m, a=1.3, plaf=1.3, fond=3.1, murs="blocs", c_murs=(120, 116, 112)))
    cercueil_debout(m, 0, 3.05, forme="sorcier", peint=True)
    m.sprite(0.2, 0.25, 2.9, 0.05, 0.05, lambda u, v: (240, 240, 255), emissif=True,
             eclat=((70, 70, 90), 1.2))
    O.torche(m, -1.22, 0.4, 2.0, 1.1)
    return m.finir()


def t_grande_porte_barree():
    m = debut()
    m.decor(piece(m, a=1.15, plaf=1.4, fond=3.8, murs="blocs",
                  fond_fn=f_porte_pierre(barre=True), plafond_fn=p_fente(2.4)))
    O.torche(m, -1.08, 0.45, 2.6, 1.2)
    return m.finir()


def t_grande_porte():
    m = debut()
    m.decor(piece(m, a=1.15, plaf=1.4, fond=4.2, murs="blocs",
                  fond_fn=f_ouverture(larg=0.7, haut=1.6), plafond_fn=p_fente(2.4)))
    O.torche(m, -1.08, 0.45, 2.6, 1.2)
    return m.finir()


def t_faux_roi():
    m = debut()

    def filet(X, Y, Z, u, v, pu, ps):
        if X > 0 and abs(Z - 2.6 - 0.05 * math.sin(v * 9)) < 0.05:
            return (70, 110, 130)
        return None
    m.decor(piece(m, a=2.2, plaf=1.5, fond=4.4, murs="blocs", mur_fn=filet))
    for x, dore in ((-1.25, False), (0.0, True), (1.25, False)):
        O.cercueil(m, x, 4.0, longueur=1.0 if not dore else 1.25, haut=0.42 if not dore else 0.55,
                   dore=dore, peint=True, larg=0.5)
    O.torche(m, -2.12, 0.5, 3.0, 1.3)
    O.torche(m, 2.12, 0.5, 3.0, 1.1)
    return m.finir()


def t_faux_temple():
    m = debut()

    def ruissellement(X, Y, Z, u, v, pu, ps):
        if X < 0 and abs(math.sin(Z * 7.0)) > 0.92:
            return (80, 96, 104)
        return None

    def sol_creuse(X, Z, pu, pv):
        if math.hypot(X + 0.8, Z - 3.2) < 0.5 + 0.2 * bruit2(X * 3, Z * 3, 2):
            return (40, 56, 62)
        return None
    m.decor(piece(m, a=2.0, plaf=2.0, fond=4.6, murs="blocs", mur_fn=ruissellement,
                  sol_fn=sol_creuse))
    O.statue(m, 0.15, 3.8, 1.0, 2.5, "crapaud", (112, 120, 96), socle_h=0.25, larg=2.1)
    O.torche(m, 1.9, 0.5, 2.6, 1.4)
    return m.finir()


def t_passage_secret():
    m = debut(ambiance=(0.03, 0.04, 0.05))

    def mouille(X, Z, pu, pv):
        c = mat_mur("blocs", X + 3, Z, pu, pv, 9, (104, 108, 104))
        if bruit2(X * 4, Z * 2, 3) > 0.6:
            c = mul(c, 1.25)
        return c
    m.decor(piece(m, a=0.62, plaf=0.95, fond=9, murs="blocs", sol_fn=mouille, pente=0.2,
                  fond_mat="noir", c_murs=(122, 120, 112)))
    return m.finir()


def t_salle_statues():
    m = debut()
    m.decor(piece(m, a=2.0, plaf=2.0, fond=8.5, murs="blocs",
                  fond_fn=f_ouverture(larg=0.9, haut=1.6, lueur=(40, 34, 30))))
    for i, z in enumerate((2.3, 4.0, 5.7)):
        for cote in (-1, 1):
            dec = 0.12 if (i == 1 and cote == 1) else 0.0
            O.statue(m, cote * (1.45 - dec), z, 1.0, 2.3, "guerrier", (138, 134, 126),
                     socle_h=0.25, larg=0.95)
    O.torche(m, -1.92, 0.5, 3.1, 1.3)
    O.torche(m, 1.92, 0.5, 4.8, 1.1)
    return m.finir()


def t_garde_secrete():
    m = debut()
    m.decor(piece(m, a=1.4, plaf=1.25, fond=3.6, murs="blocs"))
    O.table(m, -0.2, 2.9, couleur=(84, 62, 40))
    O.boite(m, 0.4, 0.95, -1.0, -0.85, 2.5, 2.9, O.uni((70, 50, 32)))  # débris de banc
    for x in (0.75, 1.0):
        m.sprite(x, -1.0, 3.5, 0.08, 1.9,
                 lambda u, v: O.FER if v < 0.15 or (u > 0.3 and v < 0.25) else (96, 70, 42))
    m.sprite(-0.6, 0.3, 3.55, 0.22, 0.3,
             lambda u, v: (215, 220, 230) if 0.1 < u < 0.9 and 0.1 < v < 0.9 else O.OR,
             eclat=((60, 60, 70), 1.8))
    return m.finir()


def _atrium(m, r=2.6, pres=False):
    def portes(X, Y, Z, u, v, pu, ps):
        if v < 1.35 and abs(math.sin(u * 1.2)) < 0.18:
            return SOMBRE
        return None
    m.decor(piece(m, ronde=r, plaf=1.9, murs="blocs", mur_fn=portes))
    if pres:
        O.bassin(m, 0.0, 1.9, r=1.0, liquide=(52, 44, 60))
    else:
        O.bassin(m, 0.0, 2.6, r=0.9, liquide=(52, 44, 60))
        for x, z in ((-1.7, 3.2), (1.7, 3.2), (-0.9, 4.0), (0.9, 4.0)):
            O.statue(m, x, z, 1.0, 1.5, "argile", (140, 134, 122), socle_h=0.2, larg=0.6)
    O.torche(m, -1.6, 0.5, 2.4, 1.2)
    return m


def t_atrium():
    m = debut()
    _atrium(m)
    return m.finir()


def t_bassin_huileux():
    m = debut()
    _atrium(m, pres=True)
    for k in range(5):
        m.sprite(-0.6 + k * 0.3, -0.8, 1.9 + 0.1 * k, 0.12, 0.02,
                 lambda u, v: (120, 90, 140, 0.6), emissif=True)
    return m.finir()


def t_xisor():
    m = debut()
    m.decor(piece(m, a=0.95, plaf=1.3, fond=6.0, murs="blocs"))
    O.cercueil(m, 0, 5.6, longueur=1.2, haut=0.45, couleur=(90, 110, 80))
    m.sprite(0, 0.15, 5.9, 0.45, 0.45,
             lambda u, v: (210, 235, 210) if math.hypot(u - 0.5, v - 0.5) < 0.5 else None,
             emissif=True, eclat=((50, 80, 55), 4.5))
    O.lueur(m, 0, 0.2, 5.5, (0.6, 0.9, 0.65), 1.3, 1.3)
    return m.finir()


def t_sparamuntar():
    m = debut()
    m.decor(piece(m, a=1.0, plaf=1.3, fond=4.5, murs="blocs"))
    O.eboulis(m, 0, 3.4, larg=2.2, haut=2.0, g=7)
    return m.finir()


def t_franbinzar():
    m = debut(ambiance=(0.04, 0.05, 0.03))
    m.decor(piece(m, a=1.5, plaf=1.35, fond=3.8, murs="blocs", c_murs=(118, 122, 104)))
    O.sarcophage(m, 0, 2.8, couleur=(128, 132, 116), socle=O.uni((100, 100, 92)))
    O.lueur(m, 0, 0.0, 2.6, (0.45, 0.7, 0.35), 0.6, 1.2)
    return m.finir()


def t_chambre_pretres():
    m = debut()
    m.decor(piece(m, a=1.9, plaf=1.4, fond=4.2, murs="blocs"))
    for z in (2.2, 3.0, 3.8):
        O.lit(m, -1.35, z, drap=(110, 90, 70), cote=True)
    O.etagere(m, 1.6, 3.4, larg=1.0, haut=1.3, contenu="jarres", cote="droite")
    O.boite(m, 0.2, 0.62, -1.0, -0.15, 3.3, 3.55, O.uni((96, 66, 40)))
    O.boite(m, 0.16, 0.66, -0.15, -0.05, 3.25, 3.6, O.uni((210, 196, 160)))
    m.sprite(0.0, 0.35, 4.15, 0.3, 0.38, lambda u, v: (90, 200, 120) if math.hypot(
        u - 0.5, v - 0.5) < 0.12 else ((215, 220, 230) if 0.1 < u < 0.9 and 0.1 < v < 0.9 else None),
        eclat=((40, 70, 50), 2.0))
    return m.finir()


def t_tombe_inachevee():
    m = debut()
    m.decor(piece(m, a=1.5, plaf=1.3, fond=4.0, murs="taille", sol_mat="dalles",
                  c_sol=(130, 124, 114)))
    for x, h in ((-1.25, 0.9), (-1.05, 0.7)):
        m.sprite(x, -1.0, 2.8, 0.25, h,
                 lambda u, v: (120, 120, 126) if v < 0.2 else ((96, 70, 42) if abs(u - 0.5) < 0.12
                                                               else None))
    O.caisse(m, 0.9, 3.3, cote=0.5)
    O.torche(m, 1.42, 0.45, 2.5, 1.5)
    return m.finir()


def t_guerriers_argile():
    m = debut()
    m.decor(piece(m, a=2.3, plaf=1.7, fond=7.0, murs="blocs"))
    for rang, z in enumerate((2.9, 4.0, 5.1)):
        for k in range(6):
            x = -1.75 + k * 0.7 + (0.1 if rang % 2 else 0)
            O.statue(m, x, z, 1.0, 1.5, "argile", O.ARGILE, socle_h=0, larg=0.6)
    O.torche(m, -2.22, 0.5, 2.4, 1.4)
    O.torche(m, 2.22, 0.5, 3.4, 1.2)
    return m.finir()


def t_escalier_sculpte():
    m = debut(ambiance=(0.03, 0.035, 0.05))
    base = piece(m, a=1.0, plaf=1.4, fond=8.0, murs="fresque", fond_mat="noir")
    m.decor(avec_escalier(m, base, 1.0, 1.0, 1.9, n=18, couleur=(150, 140, 122)))
    return m.finir()


def t_arene():
    m = debut(horizon=0.44)

    def boucliers(X, Y, Z, u, v, pu, ps):
        uu, vv = (u * 1.1) % 1.0, v - 1.0
        if abs(vv) < 0.3 and math.hypot(uu - 0.5, vv / 0.9) < 0.3:
            d = math.hypot(uu - 0.5, vv / 0.9) / 0.3
            if d < 0.2:
                return O.OR
            return [(150, 50, 40), (60, 90, 140), (170, 140, 60), (70, 110, 60)][int(u * 1.1) % 4] \
                if d < 0.85 else O.FER
        return None
    m.decor(piece(m, ronde=3.4, plaf=2.4, murs="blocs", mur_fn=boucliers))
    O.socle(m, 0, 3.6, larg=1.1, haut=0.45)
    O.torche(m, -2.4, 0.6, 2.4, 1.6)
    O.torche(m, 2.4, 0.6, 2.4, 1.6)
    return m.finir()


def _gouffre_lateral(m, bernacles=False):
    def vide(dx, dy, X, Y, Z):
        if X < -0.15 + 0.08 * math.sin(Z * 2):  # le gouffre, à gauche du sentier
            k = max(0.0, 0.25 - 0.06 * Z)
            return (8 * k + 2, 7 * k + 2, 9 * k + 3), Z + 5
        if X < -0.05 + 0.08 * math.sin(Z * 2):  # le bord du sentier
            return m.eclairer((150, 136, 118), X, Y, Z, 1.0, (0.0, 1.0, 0.0)), Z
        return None
    m.decor(caverne(m, a=1.8, plaf=1.4, fond=9, sol_fn=vide, g=13))
    if bernacles:
        for k in range(16):
            x = 0.1 + hachage(k, 1, 0, 4) * 1.4
            z = 1.6 + hachage(k, 2, 0, 4) * 4.5
            O.ellipsoide(m, x, -1.0, z, 0.09, 0.07, 0.09,
                         lambda i, xx, y, zz, n: mul((150, 150, 140), 0.8 + 0.3 * hachage(
                             int(xx * 50), int(zz * 50), 0, 2)), ymin=-1.0, contour=0.2)
        for k in range(7):
            x = 0.3 + hachage(k, 3, 0, 5) * 1.2
            z = 2.0 + hachage(k, 4, 0, 5) * 3
            m.sprite(x, -0.2, z, 0.03, 1.1, lambda u, v: (230, 235, 225, 0.5), emissif=True)


def t_chemin_gouffre():
    m = debut()
    _gouffre_lateral(m)
    return m.finir()


def t_bernacles():
    m = debut()
    _gouffre_lateral(m, bernacles=True)
    return m.finir()


def t_porte_pierre():
    m = debut()
    m.decor(piece(m, a=1.0, plaf=1.3, fond=3.4, murs="blocs",
                  fond_fn=f_porte_pierre(larg=0.6, haut=1.6, barre=True), plafond_fn=p_fente(2.2)))
    return m.finir()


def t_ceremonies():
    m = debut()

    def tentures(X, Y, Z, u, v, pu, ps):
        if 0.5 < v < 2.0 and int(Z / 1.1) % 2 == 0 and (Z % 1.1) < 0.75:
            if hachage(int(Z * 20), int(v * 6), 0, 3) > 0.25 or v > 1.5:
                return mul((110, 40, 40), 0.7 + 0.3 * math.sin(Z * 30))
        return None
    m.decor(piece(m, a=2.2, plaf=1.9, fond=5.0, murs="blocs", mur_fn=tentures))
    for z in (2.2, 2.9):
        O.banc(m, -1.0, z)
        O.banc(m, 1.0, z)
    O.fontaine(m, 0, 4.0, r=0.6, seche=True)
    O.socle(m, 1.4, 4.3, larg=0.5, haut=0.6)
    O.torche(m, -2.12, 0.6, 3.6, 1.3)
    return m.finir()


def t_couloir_pente():
    m = debut()
    m.decor(piece(m, a=1.0, plaf=1.25, fond=9, murs="blocs", pente=0.24, fond_mat="noir"))
    return m.finir()


def squelette_affaisse(m, X, Z, sol=1.0, taille=1.0, sombre=0.75):
    """Un squelette de pilleur, affaissé contre la paroi."""
    import scenes_vue as SV
    pal = dict((k, mul(v, sombre)) for k, v in SV.PALETTE_SQUELETTE.items())
    pal["r"] = pal["k"]
    pal["S"] = pal["s"] = pal["g"] = pal["b"] = pal["o"] = pal["O"] = pal["w"]
    lignes = SV.SQUELETTE[:17]
    m.sprite(X, -sol, Z, 0.62 * taille, 0.85 * taille, O.motif_carte(lignes, pal), contour=0.3)


def t_fosse():
    m = debut(horizon=0.36, torche=False, ambiance=(0.05, 0.05, 0.06))
    m.lumiere(0.2, 2.6, 1.0, (0.95, 0.82, 0.6), 2.6, 2.2)
    m.decor(piece(m, a=1.5, fond=3.9, plaf=3.0, murs="taille", sol_mat="gravats",
                  c_murs=(112, 102, 90)))
    O.os_au_sol(m, 0, 2.6, nb=30, etendue=1.2, cranes=4)
    squelette_affaisse(m, -0.75, 3.6)
    squelette_affaisse(m, 0.65, 3.7, taille=0.95)
    flaque_or(m, 0.15, 2.4)
    return m.finir()


def t_esclaves():
    m = debut(ambiance=(0.06, 0.035, 0.025))
    m.decor(piece(m, a=1.9, plaf=1.4, fond=4.4, murs="blocs", c_murs=(136, 116, 100)))
    O.chaines(m, -0.9, 4.3, nb=4, ecart=0.4)
    O.chaines(m, 0.8, 4.3, nb=3, ecart=0.45)
    for z in (2.0, 3.0):
        m.sprite(-1.85, 1.2 - 1.0, z, 0.06, 1.0,
                 lambda u, v: (110, 90, 70) if int(v * 18) % 2 else (70, 60, 50),
                 normale=(1.0, 0.0, 0.0))
    O.lueur(m, 0, -0.5, 3.0, (0.8, 0.45, 0.25), 0.7, 1.6)
    return m.finir()


def t_dome():
    m = debut()

    def portes(X, Y, Z, u, v, pu, ps):
        if v < 1.45 and abs(u - 0.0) < 0.42:
            return f_porte_fer(0.42, 1.45)(u, v, ps)
        if v < 1.35 and abs(u - 2.6) < 0.38:
            k = max(0.0, 1 - abs(u - 2.6) / 0.38)
            return (170 * k + 40, 30 * k + 10, 20, "e")
        if v < 1.35 and abs(u + 2.4) < 0.36:
            return SOMBRE
        return None
    m.decor(piece(m, ronde=2.7, plaf=2.6, plafond="fresque", murs="fresque", mur_fn=portes))
    O.lueur(m, 1.4, 0.0, 2.6, (1.0, 0.3, 0.15), 0.8, 1.2)
    O.torche(m, -1.9, 0.6, 2.2, 1.1)
    return m.finir()


def t_fosse_sacrifices():
    m = debut(ambiance=(0.06, 0.03, 0.02))
    cx, cz, r = 0.0, 3.2, 1.5

    def fosse(X, Z, pu, pv):
        d = math.hypot(X - cx, Z - cz)
        if d < r:
            k = 1 - d / r
            return (60 + 170 * k * k, 26 + 60 * k * k, 10, "e")
        if d < r + 0.12:
            return (170, 120, 70)
        return None
    m.decor(piece(m, a=2.4, plaf=1.8, fond=6.0, murs="blocs", sol_fn=fosse))
    m.sprite(cx, -1.6, cz, 0.5, 0.9, flamme, emissif=True, eclat=((140, 70, 15), 6.5))
    m.lumiere(cx, -0.4, cz, (1.0, 0.55, 0.2), 3.0, 1.8)
    return m.finir()


def t_gardiens():
    m = debut()
    m.decor(piece(m, a=1.9, plaf=1.5, fond=4.0, murs="blocs"))
    for cote in (-1, 1):
        O.statue(m, cote * 1.3, 3.5, 1.0, 1.9, "serpent_rage", (128, 128, 120), socle_h=0.2,
                 larg=0.85)
    O.torche(m, 0, 0.5, 3.95, 1.2)
    return m.finir()


def t_invocation():
    m = debut()
    m.decor(piece(m, a=2.0, plaf=1.6, fond=5.0, murs="blocs"))
    O.eboulis(m, 0, 2.9, larg=3.4, haut=1.7, g=11)
    for k in range(3):
        O.boite(m, -1.0 + k * 0.9, -0.2 + k * 0.9, -0.5 + 0.2 * k, -0.38 + 0.2 * k,
                2.6, 2.75, O.uni((90, 64, 40)))
    return m.finir()


def t_alcove_cobra():
    m = debut()
    m.decor(piece(m, a=1.2, plaf=1.6, fond=2.7, murs="blocs"))

    def socle_troue(info, x, y, z, n):
        face, u, v = info
        if face == "z" and (int(u * 5) % 2 == 1) and 0.3 < v < 0.7:
            return (20, 18, 16)
        if face == "y" and hachage(int(x * 30), int(z * 30), 0, 2) > 0.85:
            return (90, 86, 80)
        return O._bruit(O.PIERRE, x, y, z, 2)
    O.boite(m, -0.55, 0.55, -1.0, -0.55, 2.0, 2.55, socle_troue)
    O.statue(m, 0, 2.3, 1.0, 1.7, "cobra", (136, 130, 116), socle_h=0, larg=0.95)
    return m.finir()


def t_repos_pretres():
    m = debut()
    m.decor(piece(m, a=1.7, plaf=1.3, fond=3.8, murs="blocs"))
    for x, z, c in ((-1.0, 2.6, (130, 70, 90)), (-0.4, 3.1, (90, 100, 140)),
                    (1.0, 2.8, (140, 120, 70))):
        O.ellipsoide(m, x, -1.0, z, 0.35, 0.14, 0.3,
                     lambda i, xx, y, zz, n, c=c: mul(c, 0.55 + 0.4 * bruit2(xx * 8, zz * 8, 3)),
                     ymin=-1.0)
    O.cylindre(m, 0.35, 3.3, 0.32, -1.0, -0.75, O.uni(O.ARGILE),
               profil=lambda v: 0.7 + 0.3 * v)
    for dx in (-0.12, 0.0, 0.12):
        O.ellipsoide(m, 0.35 + dx, -0.66, 3.3 + abs(dx) * 0.5, 0.09, 0.12, 0.09,
                     O.uni((150, 146, 138)), contour=0.2)
    return m.finir()


def t_couloir_lames():
    m = debut()

    def fentes(X, Y, Z, u, v, pu, ps):
        if (Z % 0.75) < 0.05 and 0.15 < v < 1.7:
            return SOMBRE
        return None
    m.decor(piece(m, a=1.0, plaf=1.3, fond=8.0, murs="blocs", sol_mat="stries", mur_fn=fentes,
                  fond_mat="noir"))
    return m.finir()


def t_vestibule():
    m = debut()
    m.decor(piece(m, a=1.6, plaf=1.5, fond=8.0, murs="blocs", sol_mat="geometrique",
                  pente=0.14, fond_mat="noir"))
    O.torche(m, -1.52, 0.5, 2.4, 1.2)
    return m.finir()


def t_basilic():
    m = debut(horizon=0.44)
    m.decor(piece(m, a=3.0, plaf=2.4, fond=8.0, murs="blocs", fond_mat="noir"))
    for x, z, h in ((-1.9, 2.6, 0.5), (1.9, 3.0, 0.75), (-1.6, 4.6, 0.35), (1.7, 5.4, 1.0)):
        O.colonne(m, x, z, plaf=2.4, r=0.24, brisee=h)
    for x, z in ((-0.9, 3.2), (0.7, 4.0), (-0.2, 5.2), (1.2, 2.4)):
        O.statue(m, x, z, 1.0, 1.4, "brisee", (140, 136, 128), socle_h=0, larg=0.6)
    O.cylindre(m, 0.15, 3.6, 0.14, -1.0, -0.94, O.uni(O.FER))
    chauves_souris(m, plaf=2.4)
    O.torche(m, -2.9, 0.6, 2.6, 1.4)
    return m.finir()


def t_tresor():
    m = debut()
    m.decor(piece(m, a=1.9, plaf=1.5, fond=4.2, murs="blocs"))
    O.coffre(m, -0.8, 3.0, ouvert=True)
    O.coffre(m, 0.6, 3.3, ouvert=True)
    O.coffre(m, 1.3, 2.4, ouvert=False)
    for x, c in ((-1.4, (150, 60, 160)), (-1.6, (60, 160, 120))):
        O.jarre(m, x, 3.7, r=0.15, haut=0.45)
        m.sprite(x, -0.56, 3.6, 0.16, 0.06, lambda u, v, c=c: c, emissif=True,
                 eclat=(mul(c, 0.25), 1.5))
    m.sprite(0.0, -0.2, 4.15, 0.6, 1.1,
             lambda u, v: (205, 210, 225) if abs(u - 0.5) < 0.2 + 0.25 * v else None,
             eclat=((50, 50, 60), 2.5))
    O.lueur(m, 0, -0.3, 3.0, (1.0, 0.8, 0.35), 1.2, 1.0)
    O.torche(m, -1.82, 0.5, 2.2, 1.1)
    return m.finir()


def t_trone():
    m = debut(ambiance=(0.05, 0.03, 0.04))
    m.decor(piece(m, a=2.4, plaf=2.0, fond=5.2, murs="rouge", sol_mat="dalles",
                  c_sol=(130, 70, 60), fond_fn=f_ouverture(larg=0.5, haut=1.5,
                                                          lueur=(150, 70, 200), cadre=None)))
    O.trone(m, 0, 4.4)
    for z in (2.3, 3.3, 4.3):
        for cote in (-1, 1):
            O.miroir(m, cote * 2.2, z, larg=0.5)
    O.lueur(m, 0, 0.3, 5.0, (0.6, 0.3, 0.9), 1.3, 1.6)
    O.torche(m, -2.32, 0.6, 2.0, 1.2)
    return m.finir()


def t_xiximanter():
    m = debut(ambiance=(0.06, 0.03, 0.08))
    m.decor(piece(m, a=2.0, plaf=1.7, fond=4.4, murs="chair", plafond="roche",
                  c_plafond=(90, 60, 96), sol_mat="dalles", c_sol=(110, 90, 116)))

    def soie(u, v):
        r = O.FORMES["sorcier"](u, v)
        if r is None:
            r = O._humanoide(u, v, "serpent", robe=True, ample=1.2)
        if r is None:
            return None
        if v < 0.18:
            if 0.08 < v < 0.11 and (abs(u - 0.44) < 0.03 or abs(u - 0.56) < 0.03):
                return (255, 210, 60)
            return mul((110, 140, 90), r[0])
        return mul((120, 60, 150) if int(u * 8) % 2 else (190, 150, 60), r[0])
    O.boite(m, -0.5, 0.5, -1.0, -0.55, 3.5, 3.9, O.uni((80, 60, 84)))
    m.sprite(0, -0.55, 3.6, 0.85, 1.6, soie, contour=0.4)
    O.lueur(m, 0, 0.6, 3.0, (0.65, 0.35, 0.95), 1.8, 1.8)
    return m.finir()


def t_galeries_gobelins():
    m = debut()
    m.decor(caverne(m, a=0.95, plaf=0.85, fond=8, sol_mat="fumier", g=17))
    O.os_au_sol(m, 0, 2.6, nb=8, etendue=0.7, cranes=1, g=7)
    for k in range(6):
        x = (hachage(k, 1, 0, 6) - 0.5) * 1.4
        z = 1.8 + hachage(k, 2, 0, 6) * 3
        m.sprite(x, -1.0, z, 0.25, 0.08,
                 lambda u, v, k=k: [(90, 70, 50), (60, 80, 60), (120, 100, 70)][k % 3])
    return m.finir()


def t_trone_gobelins():
    m = debut()
    m.decor(caverne(m, a=1.9, plaf=1.6, fond=7, sol_mat="fumier", g=19))
    rebut = [(110, 100, 90), (90, 70, 50), (140, 120, 60), (80, 90, 100)]
    for k in range(18):
        x = (hachage(k, 1, 0, 8) - 0.5) * 1.8
        z = 3.4 + (hachage(k, 2, 0, 8) - 0.5) * 0.8
        h = 0.9 * (1 - abs(x) / 1.2) * (0.5 + 0.5 * hachage(k, 3, 0, 8))
        c = rebut[k % 4]
        O.ellipsoide(m, x, -1.0 + h * 0.5, z, 0.22, 0.18, 0.2,
                     lambda i, xx, y, zz, n, c=c: O._bruit(c, xx, y, zz, k, 0.2), contour=0.2)
    O.boite(m, -0.35, 0.35, -0.25, 0.6, 3.6, 3.75, O.uni((100, 70, 40)))
    O.brasero(m, -1.2, 2.6)
    O.brasero(m, 1.3, 2.8)
    return m.finir()


def t_fermes_gobelins():
    m = debut()
    m.decor(caverne(m, a=2.0, plaf=1.5, fond=8, sol_mat="boue", g=21))
    O.champignons(m, 1.8, 5.5, nb=26, a=1.6, chapeau=(200, 196, 180), pied=(214, 210, 196))
    flaque_or(m, 0.5, 2.4)
    return m.finir()


def t_escalier_racines():
    m = debut(ambiance=(0.04, 0.045, 0.07))

    def ciel(X, Z, pu, pv):
        if Z > 3.2:
            return (30, 40, 80, "e")
        return None
    base = piece(m, a=0.9, plaf=1.6, fond=6.0, murs="terre", sol_mat="terre", plafond="terre",
                 fond_fn=lambda X, v, ps: (40, 52, 96, "e") if v > 1.5 else None,
                 plafond_fn=ciel)
    m.decor(avec_escalier(m, base, 0.9, 1.0, 1.8, ds=0.32, hs=0.2, n=12, montant=True,
                          couleur=(150, 122, 88)))
    O.racines(m, 0, 1.2, plaf=1.6, nb=14, long_=1.0, g=5)
    O.lueur(m, 0, 2.0, 4.0, (0.35, 0.45, 0.8), 0.9, 2.0)
    return m.finir()


def t_surface():
    m = debut(horizon=0.55, ambiance=(0.25, 0.28, 0.42), torche=False)
    m.lumiere(-3, 4, 6, (0.5, 0.55, 0.8), 2.5, 8.0)
    m.decor(exterieur(m, "nuit", "herbe", lune=(0.78, 0.18, 0.07),
                      collines_c=[(0.5, 0.12, 3.0, 21, (40, 36, 74)),
                                  (0.56, 0.08, 5.0, 22, (24, 26, 40))]))
    for k, (x, z) in enumerate(((-1.4, 2.0), (1.5, 2.3), (-0.7, 1.6), (0.9, 1.7))):
        def racine(u, v, k=k):
            off = math.sin(v * 5 + k) * 0.2
            if abs(u - 0.5 - off) > 0.2 * (0.3 + v):
                return None
            return mul((70, 52, 36), 0.8 + 0.3 * (u - 0.5))
        m.sprite(x, -1.0, z, 0.45, 1.2 + 0.4 * k % 2, racine, contour=0.4)
    m.eclats.append((0.78 * m.l, 0.18 * m.h, (40, 40, 60), 7.0))
    return m.finir()


TOMBE = {
    "Couloir d'entrée": t_couloir_entree,
    "Tombes des gardes": t_tombes_gardes,
    "Tombe du lettré": t_tombe_lettre,
    "Tombe du sorcier": t_tombe_sorcier,
    "Grande porte barrée": t_grande_porte_barree,
    "Grande porte": t_grande_porte,
    "Tombe du faux roi": t_faux_roi,
    "Faux temple": t_faux_temple,
    "Passage secret": t_passage_secret,
    "Salle des statues": t_salle_statues,
    "Salle de garde secrète": t_garde_secrete,
    "Atrium des tombes": t_atrium,
    "Bassin huileux": t_bassin_huileux,
    "Tombe de Xisor le Vert": t_xisor,
    "Tombe de Sparamuntar": t_sparamuntar,
    "Tombe de Franbinzar": t_franbinzar,
    "Chambre des prêtres": t_chambre_pretres,
    "Tombe inachevée": t_tombe_inachevee,
    "Salle des guerriers d'argile": t_guerriers_argile,
    "Escalier sculpté": t_escalier_sculpte,
    "Arène du gardien": t_arene,
    "Chemin du gouffre": t_chemin_gouffre,
    "Bernacles des profondeurs": t_bernacles,
    "Porte de pierre": t_porte_pierre,
    "Salle des cérémonies": t_ceremonies,
    "Couloir en pente": t_couloir_pente,
    "Fosse": t_fosse,
    "Salle des esclaves": t_esclaves,
    "Salle du dôme": t_dome,
    "Fosse des sacrifices": t_fosse_sacrifices,
    "Salle des gardiens": t_gardiens,
    "Salle d'invocation": t_invocation,
    "Alcôve au cobra": t_alcove_cobra,
    "Salle de repos des prêtres": t_repos_pretres,
    "Couloir des lames": t_couloir_lames,
    "Vestibule": t_vestibule,
    "Salle du basilic": t_basilic,
    "Salle du trésor": t_tresor,
    "Salle du trône": t_trone,
    "Antre de Xiximanter": t_xiximanter,
    "Galeries des gobelins": t_galeries_gobelins,
    "Trône des gobelins": t_trone_gobelins,
    "Fermes des gobelins": t_fermes_gobelins,
    "Escalier des racines": t_escalier_racines,
    "Surface": t_surface,
}

RECETTES = {"01-tombe-rois-serpents": TOMBE}


# ----------------------------------------------------------------------------- extérieurs
def nuit_dehors(horizon=0.55, lune=True):
    m = debut(horizon=horizon, ambiance=(0.13, 0.15, 0.26), torche=False, exposition=1.1)
    m.lumiere(6, 8, 10, (0.45, 0.5, 0.75), 1.3, 30.0)
    return m


def jour_dehors(horizon=0.52, gris=False):
    amb = (0.42, 0.43, 0.46) if gris else (0.5, 0.5, 0.52)
    m = debut(horizon=horizon, ambiance=amb, torche=False, exposition=1.0)
    m.lumiere(-8, 12, 2, (1.0, 0.95, 0.85) if not gris else (0.75, 0.77, 0.8), 1.1, 40.0)
    return m


def aube_dehors(horizon=0.52, crepuscule=False):
    m = debut(horizon=horizon, ambiance=(0.35, 0.3, 0.38), torche=False, exposition=1.1)
    m.lumiere(10, 3, 30, (1.0, 0.7, 0.5), 2.0, 60.0)
    return m


def puits(m, X, Z, sol=1.0, verte=False):
    def pierre(info, x, y, z, n):
        if info[0] == "dessus" and math.hypot(x - X, z - Z) < 0.36:
            return None
        return O._bruit(mul(O.PIERRE, 1.0 if int((y + 1) * 9) % 2 else 0.85), x, y, z, 3)
    O.cylindre(m, X, Z, 0.48, -sol, -sol + 0.6, pierre)
    O.cylindre(m, X, Z, 0.36, -sol + 0.5, -sol + 0.52,
               O.uni((40, 90, 50) if verte else (12, 12, 16)), contour=0,
               emissif=verte)
    for sx in (-1, 1):
        O.boite(m, X + sx * 0.45 - 0.04, X + sx * 0.45 + 0.04, -sol, -sol + 1.4, Z - 0.04,
                Z + 0.04, O.uni(O.BOIS_SOMBRE), contour=0.15)
    O.boite(m, X - 0.6, X + 0.6, -sol + 1.4, -sol + 1.48, Z - 0.3, Z + 0.3, O.uni((110, 60, 45)))
    m.sprite(X, -sol + 0.55, Z - 0.01, 0.02, 0.85, lambda u, v: (150, 130, 90))


def village(m, fenetres=False, volets=False, gris=False):
    murs = [(176, 156, 124), (160, 146, 128), (186, 170, 140)]
    toits = [(110, 60, 45), (90, 70, 60), (120, 80, 50)]
    for k, (x, z, l) in enumerate(((-2.4, 6.0, 1.8), (2.6, 7.0, 2.0), (-0.2, 11.0, 1.6),
                                   (4.8, 11.5, 1.8), (-4.5, 9.0, 1.7))):
        O.maison(m, x, z, larg=l, haut=1.3, prof=1.3, mur=murs[k % 3], toit=toits[k % 3],
                 fenetre_allumee=fenetres, volets=volets)


def chemin(Xc=0.0, larg=0.6, couleur=(112, 92, 68)):
    def fn(X, Z):
        if abs(X - Xc - 0.15 * math.sin(Z * 0.4)) < larg * (0.6 + 0.04 * Z):
            return mul(couleur, 0.8 + 0.3 * bruit2(X * 4, Z * 4, 3))
        return None
    return fn


def chene_tordu(u, v):
    """Chêne mort, noirci, tordu comme une main crispée."""
    x = u - 0.5 - 0.06 * math.sin(v * 6)
    if v > 0.45 and abs(x) < 0.07 + 0.05 * (v - 0.45):
        return mul((40, 32, 28), 0.8 + 0.4 * (0.5 - x))
    for k, (a, l) in enumerate(((-1.0, 0.42), (-0.4, 0.38), (0.2, 0.4), (0.8, 0.44),
                                (1.4, 0.36))):
        # cinq branches crochues, comme des doigts
        t = (0.5 - v) / l
        if 0 <= t <= 1:
            bx = 0.5 + math.sin(a) * t * 0.42 + 0.1 * t * t * (1 if a > 0 else -1)
            if abs(u - bx) < 0.045 * (1 - t * 0.6):
                return mul((44, 36, 30), 0.9)
        if 0.42 < v < 0.52 and abs(u - 0.5) < 0.1:
            return (44, 36, 30)
    return None


def louve_totem(u, v):
    """Totem de bois sculpté : une tête de louve aux yeux d'ambre sur un poteau."""
    x = u - 0.5
    bois = (128, 88, 52)
    # oreilles pointues
    for sx in (-1, 1):
        if 0.02 < v < 0.17 and abs(x - sx * 0.2) < 0.09 * (v - 0.02) / 0.15:
            return mul(bois, 0.85)
    # tête large qui s'affine en museau
    larg = 0.34 - 0.5 * max(0.0, v - 0.28) if v < 0.5 else 0.0
    if 0.12 < v < 0.5 and abs(x) < larg:
        if abs(v - 0.24) < 0.035 and abs(abs(x) - 0.12) < 0.05:
            return (255, 176, 36)  # yeux d'ambre
        if 0.43 < v < 0.5 and abs(x) < 0.05:
            return (40, 26, 16)  # truffe
        k = 0.75 + 0.45 * (0.5 - x) + 0.08 * math.sin(v * 60)
        return mul(bois, k)
    # poteau gravé
    if 0.5 <= v < 1.0 and abs(x) < 0.12:
        k = 0.7 + 0.4 * (0.5 - x * 2)
        if int(v * 14) % 3 == 0:
            k *= 0.7
        return mul((110, 74, 44), k)
    return None


def corps_gisant(couleur, tete=None):
    def motif(u, v):
        if (u - 0.5) ** 2 / 0.2 + (v - 0.6) ** 2 / 0.12 < 1:
            return mul(couleur, 0.8 + 0.3 * (1 - v))
        if tete and (u - 0.12) ** 2 / 0.012 + (v - 0.45) ** 2 / 0.06 < 1:
            return mul(tete, 0.9)
        return None
    return motif


# ----------------------------------------------------------------------------- 02 : le tertre
def g_village_tooley():
    m = aube_dehors(crepuscule=True)
    m.decor(exterieur(m, "crepuscule", "herbe", collines_c=[(0.5, 0.1, 3.0, 31, (60, 40, 70))],
                      sol_fn=chemin()))
    village(m, fenetres=True)
    O.arbre(m, -1.4, 3.2, haut=2.2)
    return m.finir()


def g_chene_tordu():
    m = nuit_dehors(horizon=0.6)

    def tertre(X, Z):
        return None
    m.decor(exterieur(m, "nuit", "herbe", lune=(0.82, 0.16, 0.06),
                      collines_c=[(0.56, 0.1, 3.0, 33, (30, 30, 56))]))
    O.ellipsoide(m, 0, -1.0, 7.0, 5.0, 1.2, 3.5,
                 lambda i, x, y, z, n: mul((48, 70, 42), 0.7 + 0.4 * bruit2(x * 3, z * 3, 5)),
                 ymin=-1.0, contour=0.0)
    m.sprite(0.6, 0.1, 5.6, 2.6, 2.8, chene_tordu, contour=0.25)
    for k in range(6):
        O.boite(m, -0.9 + k * 0.17, -0.75 + k * 0.17, 0.1, 0.1 + 0.18 + 0.12 * (k % 3), 4.6,
                4.8, O.uni((120, 116, 108)), contour=0.2)
    m.lumiere(-0.4, 0.35, 4.5, (1.0, 0.55, 0.2), 1.4, 0.9)
    for x in (-0.65, -0.45, -0.25):
        m.sprite(x, 0.18, 4.5, 0.05, 0.04, lambda u, v: (255, 150, 40), emissif=True,
                 eclat=((90, 40, 10), 1.6))
    m.eclats.append((0.82 * m.l, 0.16 * m.h, (40, 40, 60), 6.0))
    return m.finir()


def g_cave_jarres():
    m = debut()
    m.decor(piece(m, a=1.5, plaf=0.95, fond=3.6, murs="terre", sol_mat="terre", plafond="poutres",
                  mur_fn=m_ouvertures([2.4], larg=0.35, haut=1.2, cotes=(1,))))
    O.etagere(m, -0.3, 3.4, larg=2.0, haut=1.5, contenu="jarres", g=5)
    for x in (-1.1, -0.85, 0.8):
        O.jarre(m, x, 2.9)
    return m.finir()


def g_couloir_est():
    m = debut()

    def creux(X, Z, pu, pv):
        if 3.0 < Z < 3.7 and abs(X) < 0.6:
            return mul((92, 78, 62), 0.8 + 0.2 * bruit2(X * 5, Z * 5, 2))
        return None
    m.decor(piece(m, a=0.9, plaf=1.05, fond=8, murs="terre", sol_mat="terre", plafond="poutres",
                  fond_mat="noir", sol_fn=creux))
    return m.finir()


def g_sanctuaire_loup():
    m = debut()
    m.decor(piece(m, a=1.3, plaf=1.25, fond=2.8, murs="taille", c_murs=(118, 104, 90),
                  sol_mat="terre"))
    m.sprite(0, -1.0, 2.6, 0.9, 1.6, louve_totem, contour=0.4)
    for k in range(9):
        x = (hachage(k, 1, 0, 4) - 0.5) * 1.5
        z = 2.0 + hachage(k, 2, 0, 4) * 0.5
        m.sprite(x, -1.0, z, 0.14, 0.07, lambda u, v, k=k: [(120, 100, 40), (90, 110, 60),
                                                             (140, 90, 60)][k % 3])
    m.lumiere(0, 0.5, 1.8, CHAUD, 0.6, 1.0)
    return m.finir()


def g_fissure():
    m = debut()

    def fente(X, Z, pu, pv):
        if abs(X + 0.35 - 0.12 * math.sin(Z * 1.5)) < 0.22:
            return (4, 3, 3, "e")
        return None
    m.decor(piece(m, a=1.1, plaf=1.1, fond=8, murs="terre", sol_mat="terre", plafond="terre",
                  fond_mat="noir", sol_fn=fente))
    return m.finir()


def g_porte_ronde():
    m = debut()
    m.decor(piece(m, a=1.1, plaf=1.45, fond=3.6, murs="taille", c_murs=(120, 110, 96),
                  sol_mat="terre", fond_fn=f_porte_ronde(r=0.8, centre=0.82, poussiere=True)))
    m.sprite(-0.45, -1.0, 2.6, 0.75, 0.22, corps_gisant((70, 96, 60), (90, 110, 70)), contour=0.3)
    m.sprite(0.5, -1.0, 2.9, 0.7, 0.2, corps_gisant((80, 90, 66), (96, 104, 76)), contour=0.3)
    return m.finir()


def g_camp_gobelins():
    m = debut(ambiance=(0.06, 0.05, 0.04))
    m.decor(caverne(m, a=2.0, plaf=1.4, fond=7, g=23, sol_mat="terre"))
    O.grand_feu(m, 0.2, 3.6, taille=0.7)
    for x, z in ((-1.2, 3.0), (-1.4, 3.6)):
        O.tonneau(m, x, z)
    O.caisse(m, 1.1, 3.1, cote=0.55)
    O.caisse(m, 1.3, 3.8, cote=0.5)
    for py in range(m.h // 2):
        for px in range(m.l):
            m.px[py][px] = mel(m.px[py][px], (70, 66, 62), 0.25 * (1 - py / (m.h / 2.0)))
    return m.finir()


def g_trappe():
    m = debut(ambiance=(0.03, 0.04, 0.045))
    m.decor(caverne(m, a=0.9, plaf=0.95, fond=8, g=25, roche=(112, 100, 86),
                    terre=(84, 74, 60)))
    return m.finir()


def g_tombeau():
    m = debut()
    m.decor(piece(m, ronde=2.4, plaf=1.6, murs="taille", c_murs=(118, 106, 92), sol_mat="terre"))
    O.boite(m, -0.75, 0.75, -1.0, -0.45, 2.6, 3.5, O.uni((150, 144, 132)))
    O.os_au_sol(m, 0, 2.6, nb=24, etendue=1.4, cranes=4, g=9)
    O.torche(m, -1.9, 0.4, 2.8, 1.2)
    return m.finir()


def g_retour_village():
    m = aube_dehors()
    m.decor(exterieur(m, "aube", "herbe", collines_c=[(0.5, 0.1, 3.0, 31, (110, 100, 130))],
                      sol_fn=chemin()))
    village(m)
    O.arbre(m, 1.6, 3.4, haut=2.2)
    return m.finir()


TERTRE = {
    "Village de Tooley": g_village_tooley,
    "Chêne tordu": g_chene_tordu,
    "Cave aux jarres": g_cave_jarres,
    "Couloir de l'est": g_couloir_est,
    "Sanctuaire du loup": g_sanctuaire_loup,
    "Fissure": g_fissure,
    "Porte ronde": g_porte_ronde,
    "Camp des gobelins": g_camp_gobelins,
    "Trappe": g_trappe,
    "Tombeau de Gilliard": g_tombeau,
    "Retour au village": g_retour_village,
}


# ----------------------------------------------------------------------------- 03 : la crypte
def c_place_fontaine():
    m = jour_dehors()
    m.decor(exterieur(m, "jour", "paves", collines_c=[(0.5, 0.06, 3.0, 41, (120, 140, 160))],
                      sol_fn=lambda X, Z: mul((118, 110, 98), 0.45) if (
                          (X * 2.2 + 0.5 * (math.floor(Z * 3) % 2)) % 1 < 0.1 or (Z * 3) % 1 < 0.12)
                      else mul((150, 140, 124), 0.75 + 0.3 * hachage(int(math.floor(X * 2.2)),
                                                                     int(math.floor(Z * 3)), 0, 5))))
    village(m)
    O.fontaine(m, 0, 3.4, r=1.1, verte=True)
    for k in range(5):
        m.sprite(-0.3 + k * 0.15, 0.2, 4.0, 0.22, 0.5,
                 lambda u, v: (200, 230, 190, 0.35 * (1 - v)) if abs(u - 0.5 - 0.2 * math.sin(
                     v * 8)) < 0.2 else None, emissif=True)
    return m.finir()


def c_citerne():
    m = debut()
    base = piece(m, a=1.8, plaf=1.3, fond=6, murs="blocs", c_murs=(120, 124, 120),
                 mur_fn=lambda X, Y, Z, u, v, pu, ps: O.CUIVRE if abs(v - 1.6) < 0.08 or (
                     abs(Z - 3.0) < 0.06 and v > 0.9) else None)
    m.decor(eau_reflets(m, base, 0.75, (20, 42, 50)))
    return m.finir()


def c_bassin_collecteur():
    m = debut(ambiance=(0.04, 0.05, 0.07))

    def glyphes(X, Y, Z, u, v, pu, ps):
        if 1.0 < v < 1.2 and (Z * 1.5) % 1 < 0.35 and hachage(int(Z * 14), int(v * 14), 0, 3) > 0.62:
            return (120, 150, 210, "e")
        return None
    base = piece(m, a=2.0, plaf=1.6, fond=6, murs="blocs", mur_fn=glyphes,
                 fond_fn=lambda X, v, ps: (120, 150, 210, "e") if 1.0 < v < 1.2 and hachage(
                     int(X * 14), int(v * 14), 0, 4) > 0.62 else None)
    m.decor(eau_reflets(m, base, 0.8, (30, 60, 40)))
    O.lueur(m, 0, 0.3, 4.0, (0.55, 0.7, 1.0), 1.2, 2.0)
    return m.finir()


def c_atelier():
    m = debut()
    m.decor(piece(m, a=2.0, plaf=1.5, fond=4.2, murs="blocs", plafond="poutres"))
    O.table(m, -1.0, 3.5, larg=1.4, prof=0.6, couleur=(110, 76, 44))
    for k in range(5):
        O.engrenage(m, -1.6 + k * 0.32, -0.3 + 0.1 * (k % 2), 3.6, r=0.12 + 0.04 * (k % 3))
    for x, y, r in ((0.6, 0.6, 0.32), (1.2, 0.3, 0.22), (1.5, 0.8, 0.18), (0.9, 1.0, 0.15)):
        O.engrenage(m, x, y, 4.15, r=r)
    O.enclume(m, 0.3, 2.6)
    m.sprite(0.3, -1.0, 2.45, 0.5, 0.04, lambda u, v: (150, 200, 255), emissif=True,
             eclat=((40, 60, 90), 2.0))
    O.torche(m, 1.92, 0.5, 2.6, 1.2)
    return m.finir()


def c_reserve():
    m = debut()
    m.decor(piece(m, a=1.4, plaf=1.4, fond=4.0, murs="blocs"))
    O.etagere(m, -1.15, 2.8, larg=1.6, haut=1.7, contenu="pieces", cote="gauche", g=2)
    O.etagere(m, 1.15, 2.8, larg=1.6, haut=1.7, contenu="fioles", cote="droite", g=3)
    O.etagere(m, 0, 3.8, larg=1.8, haut=1.7, contenu="pieces", g=4)
    return m.finir()


def c_porte_secrete():
    m = debut()

    def pivot(X, v, ps):
        if -0.1 < X < 0.15 and v < 1.8:
            return SOMBRE
        if 0.15 <= X < 0.75 and v < 1.8:
            return mul((150, 140, 124), 0.7 + 0.2 * (X - 0.15))
        return None
    m.decor(piece(m, a=1.0, plaf=1.3, fond=3.2, murs="blocs", fond_fn=pivot))
    m.sprite(-0.7, 0.3, 3.15, 0.32, 0.32,
             lambda u, v: mul(O.CUIVRE, 0.6 + 0.6 * (1 - math.hypot(u - 0.5, v - 0.5) * 2))
             if math.hypot(u - 0.5, v - 0.5) < 0.5 else None, contour=0.3)
    return m.finir()


def c_escalier_inverse():
    m = debut()
    base = piece(m, a=1.0, plaf=1.6, fond=6, murs="blocs", fond_mat="noir")
    m.decor(avec_escalier(m, base, 1.0, 1.0, 1.9, ds=0.3, hs=0.2, n=12, montant=True,
                          couleur=(176, 166, 148)))
    O.statue(m, -0.6, 1.8, 1.0, 0.95, "gnome", O.BRONZE, socle_h=0, larg=0.6)
    O.torche(m, 0.92, 0.4, 1.9, 1.1)
    return m.finir()


def _crypte(m, cuivre=False):
    m.decor(piece(m, a=1.8, plaf=1.5, fond=4.4, murs="blocs", sol_mat="dalles",
                  c_sol=(150, 146, 140)))
    if cuivre:
        O.sarcophage(m, 0, 3.4, couleur=O.CUIVRE)
    else:
        O.sarcophage(m, 0, 3.4, couleur=(220, 218, 210), socle=O.uni(O.BRONZE))
        for x in (-0.55, 0.55):
            O.engrenage(m, x, -0.85, 2.6, r=0.14)
    O.table(m, -1.2, 2.8, larg=0.8, prof=0.5)
    O.boite(m, -1.45, -1.05, -0.38, -0.25, 2.7, 2.95, O.uni((110, 40, 30)))


def c_fausse_crypte():
    m = debut()
    _crypte(m)
    O.coffre(m, 1.2, 3.0, ouvert=True)
    O.torche(m, 1.72, 0.5, 2.2, 1.2)
    return m.finir()


def c_vraie_crypte():
    m = debut()
    _crypte(m, cuivre=True)
    for k in range(3):
        O.boite(m, 0.95 + k * 0.25, 1.15 + k * 0.25, -1.0, -0.82, 2.6, 2.8,
                O.uni([(140, 90, 60), (90, 60, 100), (60, 110, 100)][k]))
    m.sprite(-1.2, -0.38, 2.7, 0.3, 0.12, lambda u, v: O.ARGENT if v < 0.5 or abs(u - 0.5) < 0.1
             else None, eclat=((50, 50, 60), 1.2))
    O.torche(m, -1.72, 0.5, 2.2, 1.2)
    return m.finir()


CRYPTE = {
    "Place de la fontaine": c_place_fontaine,
    "Citerne": c_citerne,
    "Bassin collecteur": c_bassin_collecteur,
    "Atelier": c_atelier,
    "Réserve": c_reserve,
    "Porte secrète": c_porte_secrete,
    "Escalier inversé": c_escalier_inverse,
    "Fausse crypte": c_fausse_crypte,
    "Vraie crypte": c_vraie_crypte,
}


# ----------------------------------------------------------------------------- 04 : la source
def s_place():
    m = jour_dehors(gris=True)
    m.decor(exterieur(m, "gris", "terre", collines_c=[(0.5, 0.08, 3.0, 51, (120, 126, 120))],
                      sol_fn=lambda X, Z: mul((92, 80, 62), 0.7 + 0.5 * fbm2(X * 1.5, Z * 1.5, 5))))
    village(m, volets=True)
    puits(m, 0.3, 4.0)
    return m.finir()


def interieur_bois(m, a=2.0, plaf=1.3, fond=4.5, sol_mat="planches", fond_fn=None, g=1):
    m.decor(piece(m, a=a, plaf=plaf, fond=fond, murs="planches", sol_mat=sol_mat,
                  plafond="poutres", fond_fn=fond_fn, g=g))


def s_taverne():
    m = debut(ambiance=(0.07, 0.05, 0.035))

    def cheminee(X, v, ps):
        if abs(X - 0.9) < 0.45 and v < 1.0:
            if abs(X - 0.9) < 0.32 and v < 0.7:
                k = max(0.0, 1 - v / 0.7)
                return (60 + 190 * k, 30 + 90 * k, 10, "e")
            return (110, 100, 90)
        return None
    interieur_bois(m, fond_fn=cheminee)
    m.lumiere(0.9, -0.6, 4.2, (1.0, 0.6, 0.25), 2.0, 1.5)
    O.table(m, -0.7, 2.6)
    O.table(m, 0.6, 3.0, larg=0.8)
    for x, z in ((-1.6, 3.4), (-1.6, 3.9)):
        O.tonneau(m, x, z)
    m.sprite(-0.6, -0.38, 2.6, 0.12, 0.16, lambda u, v: (200, 180, 120) if v > 0.2 else (240, 240,
                                                                                     230))
    return m.finir()


def s_grange():
    m = debut(ambiance=(0.05, 0.05, 0.05))
    interieur_bois(m, a=2.2, plaf=1.6, fond=5, sol_mat="paille", g=3)
    for x, z in ((-1.2, 2.6), (-0.4, 3.4), (0.8, 2.9), (1.4, 3.8)):
        m.sprite(x, -1.0, z, 0.8, 0.28, corps_gisant((96, 90, 84), (120, 116, 110)),
                 contour=0.3)
    O.chaines(m, -0.6, 4.9, nb=3, ecart=0.5)
    O.lueur(m, 0.5, 0.8, 3.0, (0.8, 0.8, 0.75), 0.7, 2.0)
    return m.finir()


def s_maison_mazmul():
    m = debut(ambiance=(0.06, 0.05, 0.04))
    interieur_bois(m, a=1.6, plaf=1.3, fond=3.6, g=5)
    O.etagere(m, -1.35, 2.6, larg=1.6, haut=1.7, contenu="livres", cote="gauche", g=6)
    O.etagere(m, 0.3, 3.45, larg=1.6, haut=1.6, contenu="jarres", g=7)
    O.table(m, 0.8, 2.4, larg=0.9, prof=0.55)
    O.boite(m, 0.5, 1.05, -0.38, -0.36, 2.25, 2.55, O.uni((210, 200, 170)))
    m.sprite(0.75, -0.36, 2.4, 0.06, 0.12, lambda u, v: (255, 220, 140), emissif=True,
             eclat=((90, 70, 30), 2.0))
    m.lumiere(0.75, -0.2, 2.4, CHAUD, 1.0, 1.0)
    return m.finir()


def s_cave_mazmul():
    m = debut()
    base = piece(m, a=1.0, plaf=1.3, fond=7, murs="briques", c_murs=(150, 90, 70),
                 fond_mat="noir")
    m.decor(avec_escalier(m, base, 1.0, 1.0, 1.9, n=16, couleur=(150, 110, 90)))
    return m.finir()


def s_vieux_puits():
    """Vue plongeante : on regarde au fond du puits."""
    m = debut(torche=False)

    def peint(u, v, px, py):
        x, y = (u - 0.5) * 55 / 28.0, v - 0.5
        d = math.hypot(x, y) + 1e-6
        prof = 0.16 / d  # plus le cercle est petit, plus c'est loin
        if d < 0.07:
            k = 1 - d / 0.07
            return (30 + 60 * k, 120 + 120 * k, 60 + 60 * k)
        rang = int(prof * 10)
        ang = math.atan2(y, x)
        brique = int(ang * 6 / math.pi + 0.5 * (rang % 2))
        k = min(1.0, d * 1.6) * (0.75 + 0.3 * hachage(rang, brique, 0, 3))
        if (prof * 10) % 1 < 0.12:
            k *= 0.6
        c = mul((140, 128, 112), k)
        vert = max(0.0, 0.25 - d) * 2.2
        c = add(c, (10 * vert, 90 * vert, 30 * vert))
        if abs(x - 0.02) < 0.012 and d > 0.07:
            c = (150, 130, 90)
        return c
    m.peinture(peint)
    m.eclats.append((m.l / 2.0, m.h / 2.0, (20, 90, 40), 5.0))
    return m.finir()


def s_profondeurs():
    m = debut(ambiance=(0.04, 0.045, 0.05))
    base = caverne(m, a=1.1, plaf=1.3, fond=8, g=27)
    m.decor(avec_escalier(m, base, 1.1, 1.0, 1.9, n=16, couleur=(140, 126, 108)))
    m.sprite(-0.95, 0.05, 2.6, 0.12, 0.14, lambda u, v: (255, 240, 170), emissif=True,
             eclat=((110, 95, 40), 3.0))
    m.lumiere(-0.85, 0.2, 2.6, (1.0, 0.92, 0.6), 1.2, 1.2)
    m.sprite(0.9, -1.0, 2.4, 0.3, 0.9, lambda u, v: (120, 120, 126) if v < 0.12 else (
        (96, 70, 42) if abs(u - 0.5) < 0.1 else None))
    return m.finir()


def s_abri_mineurs():
    m = debut()
    m.decor(caverne(m, a=1.7, plaf=1.3, fond=7, g=29))
    O.paillasse(m, -1.0, 2.6)
    O.paillasse(m, -0.9, 3.6)
    O.caisse(m, 0.9, 3.0, cote=0.55)
    for x in (0.8, 1.0):
        O.jarre(m, x, 3.0, r=0.1, haut=0.25, y0=-0.45)
    O.brasero(m, 0.0, 4.4)
    return m.finir()


def s_champignons():
    m = debut()
    m.decor(caverne(m, a=1.8, plaf=1.4, fond=8, g=31))
    O.champignons(m, 1.8, 6.0, nb=34, a=1.5, chapeau=(150, 110, 70), pied=(200, 190, 170), g=8)
    return m.finir()


def s_galerie_verte():
    m = debut(ambiance=(0.03, 0.06, 0.04))
    m.decor(caverne(m, a=1.3, plaf=1.2, fond=9, g=33, roche=(110, 124, 104)))
    O.lueur(m, 0.2, 0.0, 5.0, (0.35, 1.0, 0.45), 2.2, 2.0, halo=(20, 70, 30), rayon=6)
    return m.finir()


def s_source():
    m = debut()
    base = caverne(m, a=2.0, plaf=1.6, fond=8, g=35)
    m.decor(eau_reflets(m, base, 0.95, (30, 56, 60)))
    O.boite(m, -0.2, 1.0, -1.0, 1.4, 3.6, 4.0,
            lambda i, x, y, z, n: (60, 255, 120) if (i[0] == "z" and abs(i[1] - 0.5) < 0.08 and
                                                    0.3 < i[2] < 0.5) else O._bruit((168, 44, 40),
                                                                                    x, y, z, 3),
            contour=0.35)
    m.sprite(0.4, 0.0, 3.55, 0.16, 0.16, lambda u, v: (60, 255, 120), emissif=True,
             eclat=((20, 100, 40), 3.0))
    m.sprite(-1.2, -0.3, 4.4, 0.2, 1.4, lambda u, v: (150, 200, 220, 0.6), emissif=True)
    return m.finir()


def s_sanctuaire():
    m = debut()
    m.decor(piece(m, a=2.0, plaf=1.7, fond=4.6, murs="blocs", c_murs=GRES))
    y = O.autel(m, 0, 3.4, larg=0.9)
    m.sprite(0, y, 3.35, 0.6, 0.45, lambda u, v: O.OR if (abs(u - 0.5) < 0.04 or v < 0.1 or (
        0.7 < v < 0.8 and (u < 0.3 or u > 0.7))) else None, eclat=((70, 55, 15), 2.0))
    for x, z in ((-1.3, 3.2), (1.3, 3.2), (0, 4.3)):
        O.statue(m, x, z, 1.0, 1.7, "voilee", (176, 172, 160), socle_h=0.2, larg=0.7)
    O.torche(m, -1.92, 0.5, 2.4, 1.2)
    return m.finir()


SOURCE = {
    "Place de Moulinbas": s_place,
    "Taverne": s_taverne,
    "Grange des malades": s_grange,
    "Maison de Mazmul": s_maison_mazmul,
    "Cave de Mazmul": s_cave_mazmul,
    "Vieux puits": s_vieux_puits,
    "Vers les profondeurs": s_profondeurs,
    "Abri des mineurs": s_abri_mineurs,
    "Grotte aux champignons": s_champignons,
    "Galerie verte": s_galerie_verte,
    "La source": s_source,
    "Sanctuaire oublié": s_sanctuaire,
}


# ----------------------------------------------------------------------------- 05 : bernacles
def brume(m, couleur=(170, 170, 176), force=0.4, bas=0.0):
    for py in range(m.h):
        for px in range(m.l):
            k = force * (0.6 + 0.4 * bruit2(px * 0.15, py * 0.3, 7))
            if bas:
                k *= min(1.0, (py / float(m.h)) * bas + 0.3)
            m.px[py][px] = mel(m.px[py][px], couleur, k)


def b_campement():
    m = nuit_dehors(horizon=0.56)
    m.decor(exterieur(m, "nuit", "terre", lune=(0.2, 0.15, 0.05),
                      collines_c=[(0.42, 0.22, 2.0, 61, (36, 34, 56)),
                                  (0.55, 0.06, 5.0, 62, (24, 24, 34))],
                      sol_fn=lambda X, Z: mul((70, 60, 50), 0.6 + 0.5 * fbm2(X * 2, Z * 2, 6))))
    O.tente(m, -1.6, 4.0, r=0.8, haut=1.2)
    O.tente(m, 1.8, 5.0, r=0.8, haut=1.2, couleur=(130, 120, 100))
    O.grand_feu(m, 0.2, 3.2, taille=0.6)
    O.coffre(m, 0.9, 2.6, ouvert=True, plein=False)
    m.eclats.append((0.2 * m.l, 0.15 * m.h, (40, 40, 60), 5.0))
    return m.finir()


def b_entree():
    m = nuit_dehors(horizon=0.5)
    m.decor(exterieur(m, "nuit", "terre",
                      sol_fn=lambda X, Z: mul((66, 58, 50), 0.6 + 0.5 * fbm2(X * 2, Z * 2, 7))))

    def falaise(X, v, ps):
        return None
    O.boite(m, -6, 6, -1.0, 4.0, 5.0, 6.0,
            lambda i, x, y, z, n: (6, 5, 5) if (abs(x) < 1.1 and y < 0.5 - x * x * 0.35) else
            mul((92, 84, 74), 0.6 + 0.5 * bruit2(x * 2.5, y * 2.5, 2)), contour=0)
    O.os_au_sol(m, 0, 3.4, nb=22, etendue=1.5, cranes=3, g=11)
    for k in range(5):
        m.sprite(-0.4 + k * 0.2, -0.6 + k * 0.35, 4.8, 0.9, 1.2,
                 lambda u, v, k=k: (205, 205, 210, 0.28 * (1 - v) * (1 - abs(u - 0.5) * 2))
                 if bruit2(u * 4 + k, v * 4, 3) > 0.35 else None, emissif=True)
    brume(m, force=0.18, bas=1.4)
    return m.finir()


def b_cristal():
    m = debut(ambiance=(0.06, 0.06, 0.07))
    def cristal_chaud(dx, dy, X, Y, Z):
        n = bruit2(X * 3, Z * 3, 4)
        return mul((236, 232, 226), (0.75 + 0.3 * n) * max(0.35, 1.1 - Z * 0.08)), Z
    m.decor(caverne(m, a=2.4, plaf=1.9, fond=9, g=37, sol_fn=cristal_chaud,
                    roche=(150, 146, 150)))
    for x, z, h in ((-1.5, 3.6, 1.2), (1.6, 4.6, 1.5), (-0.4, 6.0, 1.0)):
        O.champignon(m, x, z, haut=h, r=h * 0.6, chapeau=(190, 150, 170), pied=(220, 210, 200))
    for x, z in ((-0.6, 2.8), (0.9, 3.4), (0.1, 4.8)):
        O.tortue(m, x, z, taille=0.9)
    O.lueur(m, 0, -0.5, 3.0, (1.0, 0.9, 0.8), 1.2, 2.5)
    return m.finir()


def b_cascade():
    m = debut(ambiance=(0.04, 0.05, 0.07))

    def chute(X, v, ps):
        if abs(X) < 1.0:
            k = 0.6 + 0.4 * math.sin(X * 25 + v * 3)
            return (110 * k, 160 * k, 190 * k, "e")
        return None
    base = caverne(m, a=2.4, plaf=1.9, fond=7.5, g=39)
    m.decor(eau_reflets(m, base, 0.9, (20, 40, 60), ondes=2.0))
    m.sprite(0, -0.9, 7.2, 2.2, 3.0, lambda u, v: (120 + 60 * math.sin(u * 40), 180, 210, 0.75),
             emissif=True)
    for x, z, h, c in ((-1.6, 3.0, 1.5, (90, 220, 200)), (1.7, 3.8, 1.8, (150, 120, 255)),
                       (-1.2, 5.2, 1.3, (120, 255, 160))):
        O.champignon(m, x, z, sol=0.9, haut=h, r=h * 0.55, chapeau=c, pied=(200, 210, 210),
                     lumineux=True)
    return m.finir()


def b_bassins():
    m = debut()
    m.decor(caverne(m, a=2.2, plaf=1.6, fond=8, g=41))
    for x, z, y0, c in ((-0.8, 2.6, -1.0, (240, 210, 40)), (0.9, 3.5, -0.85, (120, 90, 60)),
                        (-0.1, 4.7, -0.7, (70, 150, 255))):
        O.bassin(m, x, z, sol=-y0, r=0.75, liquide=c, bord=(160, 150, 130), emissif=True)
    for k in range(6):
        m.sprite(-0.2 + (hachage(k, 1, 0, 3) - 0.5) * 0.8, -0.3 + k * 0.25, 4.8, 0.03, 0.06,
                 lambda u, v: (120, 180, 255), emissif=True)
    return m.finir()


def b_plateau():
    m = debut(ambiance=(0.07, 0.07, 0.08))
    m.decor(caverne(m, a=2.8, plaf=2.2, fond=10, g=43))
    O.boite(m, -1.2, 1.4, -1.0, -0.55, 3.4, 5.2,
            lambda i, x, y, z, n: O._bruit((210, 140, 130), x, y, z, 5, 0.2))
    for k in range(8):
        x = -1.0 + k * 0.32
        m.sprite(x, -0.55, 4.0 + 0.3 * (k % 2), 0.22, 0.3 + 0.2 * (k % 3),
                 lambda u, v: (230, 160, 150) if abs(u - 0.5) < 0.15 + 0.2 * math.sin(v * 9) ** 2
                 else None)
    brume(m, force=0.45)
    return m.finir()


def b_geyser():
    m = debut()

    def perles(X, Y, Z, bz):
        if hachage(int(X * 9), int(Y * 9), int(Z * 9), 4) > 0.985:
            return (240, 240, 235)
        return None
    m.decor(caverne(m, a=2.0, plaf=1.8, fond=8, g=45, mur_fn=perles))
    O.cylindre(m, 0.2, 3.6, 0.45, -1.0, -0.85, O.uni((90, 74, 54)))
    m.sprite(0.2, -0.9, 3.6, 1.0, 2.7,
             lambda u, v: (mul((150, 118, 84), 0.8 + 0.4 * bruit2(u * 8, v * 8, 2)) + (0.95,))
             if abs(u - 0.5) < 0.1 + 0.32 * (1 - v) ** 3 + 0.04 * math.sin(v * 30) else None,
             contour=0.3)
    for k in range(8):
        m.sprite(0.2 + (hachage(k, 1, 0, 2) - 0.5) * 1.4, 0.2 + hachage(k, 2, 0, 2) * 1.2, 3.5,
                 0.08, 0.08, lambda u, v: (140, 110, 80))
    return m.finir()


def b_flaque():
    m = debut()

    def flaque(dx, dy, X, Y, Z):
        if math.hypot(X * 1.3, Z - 2.8) < 0.8:
            c = (90, 200, 220)
            if hachage(int(X * 14), int(Z * 14), 0, 6) > 0.92:
                c = (230, 240, 255)
            return c, Z
        return None
    m.decor(caverne(m, a=1.4, plaf=1.3, fond=8, g=47, sol_fn=flaque))
    O.lueur(m, 0, -0.8, 2.8, (0.4, 0.85, 1.0), 1.4, 1.5, halo=(20, 50, 60), rayon=5)
    return m.finir()


def b_antre_sucre():
    m = debut(ambiance=(0.07, 0.05, 0.03))

    def miel(X, Y, Z, bz):
        if Y > 0.4 and abs(math.sin(X * 6 + Z * 4)) > 0.93:
            return (200, 140, 40)
        return None

    def pieces(dx, dy, X, Y, Z):
        if math.hypot(X, Z - 4.0) < 1.6:
            n = hachage(int(math.floor(X * 16)), int(math.floor(Z * 16)), 0, 3)
            return m.eclairer((240, 200, 80) if n > 0.4 else (180, 140, 50), X, Y, Z, 1.0,
                              (0.0, 1.0, 0.0)), Z
        return None
    m.decor(caverne(m, a=2.2, plaf=1.6, fond=8, g=49, mur_fn=miel, sol_fn=pieces))
    O.lueur(m, 0, -0.5, 4.0, (1.0, 0.75, 0.35), 1.6, 1.6)
    return m.finir()


BERNACLES = {
    "Campement": b_campement,
    "Entrée de la grotte": b_entree,
    "Salle de cristal": b_cristal,
    "Cascade et tourbillon": b_cascade,
    "Bassins minéraux": b_bassins,
    "Plateau embrumé": b_plateau,
    "Geyser": b_geyser,
    "Flaque lumineuse": b_flaque,
    "Antre sucré": b_antre_sucre,
}


# ----------------------------------------------------------------------------- 06 : chantante
def _sv(nom):
    def fn():
        import scenes_vue as SV
        return {"entree": SV.entree, "gouffre": SV.gouffre, "lac": SV.lac}[nom]()
    return fn


def h_flanc():
    m = nuit_dehors(horizon=0.45)
    m.decor(exterieur(m, "nuit", "herbe", lune=(0.15, 0.2, 0.06)))
    O.ellipsoide(m, 0.5, -1.0, 4.5, 3.5, 2.6, 1.2,
                 lambda i, x, y, z, n: (6, 5, 5) if math.hypot(x - 0.3, y + 0.2) < 0.22 else
                 mul((84, 78, 66), 0.55 + 0.6 * bruit2(x * 4, y * 4, 2) * (1 if int(
                     (x + y) * 5) % 2 else 0.8)), ymin=-1.0, contour=0)
    m.eclats.append((0.15 * m.l, 0.2 * m.h, (40, 40, 60), 5.0))
    return m.finir()


def h_fond_gouffre():
    m = debut(horizon=0.4, ambiance=(0.05, 0.05, 0.06))

    def flaque(dx, dy, X, Y, Z):
        if math.hypot(X * 1.2, Z - 2.4) < 0.6:
            return (40, 60, 70), Z
        return None
    m.decor(caverne(m, a=1.2, plaf=3.0, fond=4, g=51, sol_fn=flaque))
    m.sprite(0.1, -1.0, 2.4, 0.6, 3.0, lambda u, v: (255, 250, 220, 0.12 * (1 - abs(u - 0.5) * 2)),
             emissif=True)
    m.lumiere(0.1, 2.0, 2.4, (0.9, 0.85, 0.7), 1.6, 2.5)
    flaque_or(m, 0.15, 2.3)
    return m.finir()


def _carrefour(m):
    def tunnels(X, Y, Z, bz):
        if abs(math.sin(Z * 1.3)) < 0.25 and Y < 0.4:
            return (5, 5, 6, "e")
        return None
    m.decor(caverne(m, a=2.2, plaf=1.7, fond=8, g=53, mur_fn=tunnels))
    O.boite(m, -0.45, 0.45, -1.0, 0.0, 3.6, 4.1,
            lambda i, x, y, z, n: (30, 24, 20) if i[0] == "z" and (
                (abs(i[1] - 0.3) < 0.08 or abs(i[1] - 0.7) < 0.08) and abs(i[2] - 0.35) < 0.08 or
                abs(i[1] - 0.5) < 0.12 and abs(i[2] - 0.65) < 0.06) else O._bruit((130, 120, 106),
                                                                                  x, y, z, 2),
            contour=0.35)
    m.sprite(0.0, -1.0, 3.55, 0.12, 0.62, lambda u, v: (140, 190, 220, 0.8), emissif=True)


def h_carrefour():
    m = debut()
    _carrefour(m)
    return m.finir()


def h_source_sculptee():
    m = debut()
    _carrefour(m)
    for k in range(6):
        x = (hachage(k, 1, 0, 9) - 0.5) * 3.6
        def tentacule(u, v, k=k):
            off = math.sin(v * 6 + k) * 0.25
            if abs(u - 0.5 - off) > 0.2 * (1 - v * 0.6):
                return None
            if int(v * 10) % 3 == 0 and abs(u - 0.5 - off) < 0.06:
                return (255, 200, 220)
            return (230, 110, 160)
        m.sprite(x, -1.0 + (k % 2) * 0.6, 2.0 + k * 0.3, 0.35, 1.6, tentacule, emissif=True)
    return m.finir()


def h_nid_rats():
    m = debut()
    m.decor(caverne(m, a=1.7, plaf=1.3, fond=7, g=55, sol_mat="fumier"))
    O.os_au_sol(m, 0, 3.0, nb=10, etendue=1.0, cranes=1, g=13)
    return m.finir()


def h_toiles():
    m = debut()
    m.decor(caverne(m, a=1.4, plaf=1.3, fond=7, g=57))
    for k in range(7):
        x = (hachage(k, 1, 0, 11) - 0.5) * 1.8
        y = (hachage(k, 2, 0, 11) - 0.4) * 1.2
        O.toile(m, x, y, 2.2 + k * 0.5, taille=1.4 + hachage(k, 3, 0, 11))
    m.sprite(0.3, -1.0, 5.0, 0.2, 0.05, lambda u, v: O.OS)
    return m.finir()


def h_araignee():
    m = debut()
    m.decor(caverne(m, a=1.8, plaf=1.5, fond=7, g=59))
    for k in range(5):
        O.toile(m, (hachage(k, 1, 0, 12) - 0.5) * 2.4, 0.4, 3.0 + k * 0.6, taille=1.8)
    O.os_au_sol(m, 0, 3.2, nb=14, etendue=1.3, cranes=2, g=17)
    for x, z in ((-1.2, 3.6), (1.1, 4.0)):
        O.ellipsoide(m, x, 0.6, z, 0.16, 0.32, 0.16, O.uni((220, 218, 210)), contour=0.3)
    return m.finir()


def h_salle_os():
    m = debut()
    m.decor(caverne(m, a=1.8, plaf=1.4, fond=7, g=61))
    O.os_au_sol(m, 0, 2.8, nb=40, etendue=1.6, cranes=6, g=19)
    O.cylindre(m, 1.3, 2.8, 0.22, -1.0, -0.88, lambda i, x, y, z, n: (176, 150, 100) if int(
        math.hypot(x - 1.3, z - 2.8) * 40) % 2 else (130, 110, 70))
    return m.finir()


def h_eboulis():
    m = debut()
    m.decor(caverne(m, a=1.8, plaf=1.5, fond=7, g=63))
    O.eboulis(m, -0.9, 3.2, larg=1.8, haut=1.3, g=21)
    m.sprite(0.6, -1.0, 3.4, 1.0, 0.3, corps_gisant((70, 110, 70), (80, 120, 80)), contour=0.3)
    return m.finir()


def h_tunnel_cache():
    m = debut()

    def mare(dx, dy, X, Y, Z):
        if math.hypot(X - 0.3, (Z - 3.0) * 1.2) < 1.0:
            return m.eclairer((40, 60, 56), X, Y, Z, 1.0, (0, 1, 0)), Z
        return None
    m.decor(caverne(m, a=1.6, plaf=1.4, fond=5.2, g=65, sol_fn=mare))
    O.boite(m, -0.7, 0.7, -1.0, 0.8, 5.0, 5.2,
            lambda i, x, y, z, n: mul((130, 124, 112), 0.6 if abs(i[1] - 0.5) < 0.02 else 0.9))
    return m.finir()


def h_corniche():
    m = debut()

    def eau_noire(dx, dy, X, Y, Z):
        if X < -0.1 + 0.05 * math.sin(Z * 2):
            k = 0.5 + 0.5 * math.sin(Z * 5 + X * 2)
            return (6 + 8 * k, 10 + 10 * k, 14 + 12 * k), Z
        return None
    m.decor(caverne(m, a=2.0, plaf=1.6, fond=9, g=67, sol_fn=eau_noire))
    return m.finir()


def h_autel():
    m = debut()
    base = caverne(m, a=2.2, plaf=1.7, fond=8, g=69)
    m.decor(eau_reflets(m, lambda dx, dy, px, py: base(dx, dy, px, py), 0.95))
    y = O.autel(m, 0, 2.6, larg=1.2, sang=True)
    O.chaines(m, -1.4, 3.4, nb=2, ecart=0.4)
    O.chaines(m, 1.4, 3.4, nb=2, ecart=0.4)
    return m.finir()


def h_antre_harpies():
    m = debut()
    base = caverne(m, a=2.4, plaf=1.9, fond=8, g=71)
    m.decor(eau_reflets(m, base, 0.9))
    O.ellipsoide(m, 0.3, -1.0, 4.2, 1.2, 0.5, 0.8, O.uni((100, 92, 80)), ymin=-1.0)
    O.os_au_sol(m, 0.3, 4.0, nb=20, etendue=0.9, cranes=3, sol=0.55, g=23)
    return m.finir()


def h_village():
    m = nuit_dehors()
    m.decor(exterieur(m, "nuit", "herbe", lune=(0.75, 0.14, 0.06), sol_fn=chemin()))
    village(m, fenetres=True)
    m.eclats.append((0.75 * m.l, 0.14 * m.h, (40, 40, 60), 6.0))
    return m.finir()


CHANTANTE = {
    "Entrée de la grotte": _sv("entree"),
    "Flanc de colline": h_flanc,
    "Gouffre aux abeilles": _sv("gouffre"),
    "Fond du gouffre": h_fond_gouffre,
    "Carrefour des galeries": h_carrefour,
    "Source sculptée": h_source_sculptee,
    "Nid de rats": h_nid_rats,
    "Salle des toiles": h_toiles,
    "Repaire de l'araignée": h_araignee,
    "Salle des os": h_salle_os,
    "Éboulis": h_eboulis,
    "Tunnel caché": h_tunnel_cache,
    "Caverne inondée": _sv("lac"),
    "Corniche": h_corniche,
    "Autel des harpies": h_autel,
    "Antre des harpies": h_antre_harpies,
    "Village": h_village,
}

RECETTES.update({
    "02-tertre-gilliard": TERTRE,
    "03-crypte-mecanique": CRYPTE,
    "04-source-volee": SOURCE,
    "05-grotte-bernacles": BERNACLES,
    "06-grotte-chantante": CHANTANTE,
})

from refuge import REFUGE  # noqa: E402  (décors du prologue, au Refuge)

RECETTES["_prologue"] = REFUGE

from alentours import ALENTOURS  # noqa: E402  (décors de la balade libre)

RECETTES["_alentours"] = ALENTOURS
