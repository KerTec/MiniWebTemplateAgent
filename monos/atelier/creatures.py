# -*- coding: utf-8 -*-
"""Les monstres sculptés en volume (voir sculpture.py), un par nom de monstre du jeu.

Repère : Y vers le haut (les pieds en Y = 0), la créature regarde vers -Z (vers nous).
CREATURES[nom] = (fonction, hauteur en pixels, (lacet, tangage), lignes vides sous les pieds).
"""
import math

import numpy as np

from sculpture import Creature, rot


def melange(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def V(*a):
    return np.array(a, dtype=float)


# ----------------------------------------------------------------------------- motifs
def rayures(axe=1, freq=30.0, force=0.35, seuil=0.55):
    def motif(p, n):
        return 1.0 - force * (np.sin(p[:, axe] * freq) > seuil)
    return motif


def ecailles(freq=60.0, force=0.22):
    def motif(p, n):
        v = np.sin(p[:, 0] * freq) * np.sin(p[:, 1] * freq * 1.1 + p[:, 2] * freq * 0.7)
        return 1.0 - force * (v > 0.4)
    return motif


def verrues(freq=35.0, force=0.3):
    def motif(p, n):
        v = np.sin(p[:, 0] * freq + 1.3) * np.sin(p[:, 1] * freq * 1.2) * np.sin(p[:, 2] * freq)
        return 1.0 + force * (v > 0.55) - 0.1
    return motif


def bandelettes(freq=45.0, force=0.3):
    def motif(p, n):
        v = np.sin(p[:, 1] * freq + np.sin(p[:, 0] * 9) * 1.5)
        return 1.0 - force * (v > 0.7)
    return motif


def fissures(freq=28.0, force=0.45):
    def motif(p, n):
        v = np.abs(np.sin(p[:, 0] * freq + np.sin(p[:, 1] * 17) * 2) *
                   np.sin(p[:, 1] * freq * 0.8 + p[:, 2] * 11))
        return 1.0 - force * (v < 0.08)
    return motif


# ----------------------------------------------------------------------------- humanoïde
class Corps(object):
    pass


def humanoide(cr, H=1.7, carrure=1.0, tete=0.115, peau="peau", haut="haut", bas="bas",
              mains=None, pieds=None, bras_g=None, bras_d=None, jambes=1.0, ventre=1.0,
              cou=1.0, dos=0.0, k=0.02, maigre=1.0, jambe_mat=None, ceinture=None,
              avant_bras=None, epaulettes=True, ecart_jambes=1.0):
    """Humanoïde de hauteur H ; bras_x = (coude, main) en fractions de H (x : vers l'extérieur)."""
    c = Corps()
    s = H
    lg = 0.47 * jambes
    hanche_y = lg * s
    c.bassin = V(0, hanche_y + 0.02 * s, 0.0)
    c.pieds = []
    for cote in (-1, 1):
        hx = cote * 0.09 * s * carrure * ecart_jambes
        hanche = (hx, hanche_y, 0)
        genou = (hx * 1.12, hanche_y * 0.52, -0.015 * s)
        cheville = (hx * 1.18, 0.05 * s, 0.01 * s)
        cr.membre(hanche, genou, 0.064 * s * maigre * carrure, 0.046 * s * maigre, bas, 0.0)
        cr.membre(genou, cheville, 0.046 * s * maigre, 0.033 * s * maigre, jambe_mat or bas, 0.0)
        pied = V(hx * 1.18, 0.03 * s, -0.045 * s)
        cr.ellipsoide(pied, (0.05 * s, 0.032 * s, 0.085 * s), pieds or jambe_mat or bas, 0.01 * s)
        c.pieds.append(pied)
    cr.ellipsoide(c.bassin, (0.15 * s * carrure, 0.08 * s, 0.095 * s), bas, k)
    if ceinture:
        cr.tore(c.bassin + V(0, 0.06 * s, 0), 0.14 * s * carrure * min(ventre, 1.1), 0.022 * s,
                ceinture)
    torse_y = hanche_y + 0.17 * s
    cr.ellipsoide((0, torse_y, dos * s), (0.15 * s * carrure * ventre, 0.15 * s,
                                          0.1 * s * ventre), haut, k * 1.5)
    poitrine_y = hanche_y + 0.27 * s
    cr.ellipsoide((0, poitrine_y, dos * s * 1.5), (0.19 * s * carrure, 0.1 * s, 0.1 * s), haut, k)
    epaule_y = poitrine_y + 0.06 * s
    c.poitrine = V(0, poitrine_y, dos * s * 1.5 - 0.1 * s)
    c.cou = V(0, epaule_y + 0.04 * s * cou, dos * s * 2)
    cr.membre((0, epaule_y - 0.02 * s, dos * s * 2), c.cou, 0.05 * s, 0.045 * s, peau, k)
    c.tete = V(0, epaule_y + (0.05 * cou + tete) * s, dos * s * 2 - 0.01 * s)
    c.r_tete = tete * s
    c.epaules, c.mains, c.coudes = [], [], []
    for cote, pose in ((-1, bras_g), (1, bras_d)):
        ep = V(cote * 0.2 * s * carrure, epaule_y, dos * s * 1.5)
        if pose is None:
            coude = ep + V(cote * 0.05 * s, -0.17 * s, 0.02 * s)
            main = coude + V(cote * 0.02 * s, -0.16 * s, -0.05 * s)
        else:
            coude = V(*pose[0]) * s
            main = V(*pose[1]) * s
            coude[0] *= cote
            main[0] *= cote
        if epaulettes:
            cr.ellipsoide(ep, (0.065 * s, 0.06 * s, 0.065 * s), haut, k)
        cr.membre(ep, coude, 0.05 * s * maigre * carrure, 0.04 * s * maigre, haut, k)
        cr.membre(coude, main, 0.04 * s * maigre, 0.032 * s * maigre, avant_bras or peau, k)
        cr.sphere(main, 0.042 * s, mains or peau, 0.012 * s)
        c.epaules.append(ep)
        c.coudes.append(coude)
        c.mains.append(main)
    c.s = s
    return c


def visage(cr, c, yeux=(255, 220, 60), ecart=0.42, hauteur=0.15, avance=0.9, sourcils=True,
           bouche=True, dents=False, bouche_y=-0.42, large=1.0):
    """Yeux, sourcils froncés, bouche : des marques d'un pixel, posées sur le visage."""
    r = c.r_tete
    t = c.tete
    for cote in (-1, 1):
        cr.marque(t + V(cote * ecart * r, hauteur * r, -avance * r), yeux)
        if sourcils:
            cr.marque(t + V(cote * ecart * 0.95 * r, (hauteur + 0.32) * r, -avance * 0.95 * r),
                      (24, 18, 14))
    if bouche:
        for dx in (-0.25, 0.0, 0.25):
            cr.marque(t + V(dx * r * large, bouche_y * r, -0.95 * r),
                      (240, 234, 210) if dents and dx != 0.0 else (30, 16, 14))


def oreilles_pointues(cr, c, mat, long_=2.0, haut=0.55):
    t, r = c.tete, c.r_tete
    for cote in (-1, 1):
        cr.membre(t + V(cote * 0.75 * r, 0.15 * r, 0.1 * r),
                  t + V(cote * long_ * r, haut * r, 0.25 * r), 0.28 * r, 0.03 * r, mat, 0.02)


def arme_lance(cr, main, mat="bois", pointe="fer", haut=0.8, bas=0.5):
    a, b = main - V(0, bas, 0), main + V(0, haut, 0)
    cr.membre(a, b, 0.02, 0.02, mat)
    cr.membre(b, b + V(0, 0.2, 0), 0.05, 0.004, pointe)
    cr.ellipsoide(b - V(0, 0.01, 0), (0.045, 0.02, 0.045), pointe)


def arme_epee(cr, main, longueur=0.9, larg=0.035, mat="fer", garde="or", vers=(0.0, 1.0, 0.0)):
    d = V(*vers)
    d = d / np.linalg.norm(d)
    poignee = "cuir" if "cuir" in cr.mats else mat
    cr.membre(main - d * 0.12, main + d * 0.05, 0.022, 0.022, poignee)
    p = main + d * 0.06
    perp = np.cross(d, V(0, 0, 1))
    if np.linalg.norm(perp) < 1e-6:
        perp = V(1, 0, 0)
    perp = perp / np.linalg.norm(perp)
    cr.membre(p - perp * 0.1, p + perp * 0.1, 0.025, 0.025, garde)
    cr.membre(p, p + d * longueur, larg, larg * 0.4, mat)


# ----------------------------------------------------------------------------- gobelins
def gobelin(arme="lance", peau=(118, 176, 72), habit=(150, 96, 52), extra=None,
            yeux_c=(255, 230, 70), haut_c=None):
    cr = Creature()
    cr.matiere("peau", peau)
    cr.matiere("haut", haut_c or habit)
    cr.matiere("bas", melange(habit, (40, 30, 20), 0.45))
    cr.matiere("bois", (130, 86, 46))
    cr.matiere("fer", (200, 206, 214), brillance=0.7)
    cr.matiere("dent", (240, 234, 204))
    cr.matiere("ceinture", (64, 42, 26))
    bras_d = ((0.24, 0.47, -0.08), (0.27, 0.42, -0.16)) if arme else None
    c = humanoide(cr, H=1.0, carrure=1.05, tete=0.185, peau="peau", haut="haut", bas="bas",
                  bras_d=bras_d, jambes=0.82, ventre=1.1, k=0.02, jambe_mat="peau",
                  ceinture="ceinture", pieds="peau")
    t, r = c.tete, c.r_tete
    cr.sphere(t, r, "peau", 0.02)
    cr.ellipsoide(t + V(0, -0.45 * r, -0.25 * r), (0.72 * r, 0.42 * r, 0.75 * r), "peau", 0.03)
    cr.membre(t + V(0, 0.05 * r, -0.8 * r), t + V(0, -0.3 * r, -1.35 * r), 0.24 * r, 0.13 * r,
              "peau", 0.02)
    oreilles_pointues(cr, c, "peau")
    for cote in (-1, 1):
        cr.membre(t + V(cote * 0.35 * r, -0.62 * r, -0.85 * r),
                  t + V(cote * 0.4 * r, -0.3 * r, -0.98 * r), 0.08 * r, 0.01 * r, "dent")
    visage(cr, c, yeux=yeux_c, ecart=0.42, hauteur=0.2, avance=0.88, bouche_y=-0.55,
           dents=True)
    main = c.mains[1]
    if arme == "lance":
        arme_lance(cr, main, haut=0.62, bas=0.4)
    elif arme == "fourche":
        b = main + V(0, 0.55, 0)
        cr.membre(main - V(0, 0.35, 0), b, 0.018, 0.018, "bois")
        cr.membre(b - V(0.08, 0, 0), b + V(0.08, 0, 0), 0.016, 0.016, "fer")
        for dx in (-0.08, 0.0, 0.08):
            cr.membre(b + V(dx, 0, 0), b + V(dx, 0.16, 0), 0.014, 0.004, "fer")
    elif arme == "pioche":
        b = main + V(0, 0.42, 0)
        cr.membre(main - V(0, 0.25, 0), b, 0.02, 0.02, "bois")
        cr.membre(b + V(-0.18, -0.05, 0), b + V(0.2, 0.0, 0), 0.014, 0.034, "fer", 0.01)
    elif arme == "louche":
        b = main + V(0, 0.45, 0)
        cr.membre(main - V(0, 0.12, 0), b, 0.016, 0.016, "fer")
        cr.ellipsoide(b + V(0, 0.06, 0), (0.08, 0.055, 0.08), "fer")
    elif arme == "baton":
        b = main + V(0, 0.5, 0)
        cr.membre(main - V(0, 0.3, 0), b, 0.024, 0.03, "bois", 0.01)
        cr.sphere(b, 0.045, "bois", 0.01)
    elif arme == "os":
        cr.matiere("os", (232, 222, 192))
        b = main + V(0, 0.45, 0)
        cr.membre(main - V(0, 0.15, 0), b, 0.024, 0.018, "os")
        cr.sphere(b + V(-0.03, 0.03, 0), 0.04, "os", 0.01)
        cr.sphere(b + V(0.03, 0.03, 0), 0.04, "os", 0.01)
    if extra:
        extra(cr, c)
    return cr


def _chapeau_peage(cr, c):
    """Grinbok : un chapeau de feutre bien trop grand, avec une plume."""
    cr.matiere("feutre", (96, 66, 44))
    cr.matiere("plume", (220, 60, 50))
    t, r = c.tete, c.r_tete
    cr.ellipsoide(t + V(0, 0.62 * r, 0), (1.45 * r, 0.12 * r, 1.35 * r), "feutre", 0.02)
    cr.ellipsoide(t + V(0, 0.95 * r, 0), (0.72 * r, 0.5 * r, 0.7 * r), "feutre", 0.03)
    cr.membre(t + V(0.5 * r, 1.0 * r, 0.3 * r), t + V(1.3 * r, 1.9 * r, 0.6 * r), 0.1 * r,
              0.03 * r, "plume")


def _casserole(cr, c):
    """Grunk : une casserole en guise de casque, et un gros ventre."""
    cr.matiere("cuivre", (186, 112, 60), brillance=0.7)
    t, r = c.tete, c.r_tete
    cr.ellipsoide(t + V(0, 0.55 * r, 0), (0.95 * r, 0.55 * r, 0.95 * r), "cuivre", 0.02)
    cr.membre(t + V(0.8 * r, 0.6 * r, 0), t + V(1.9 * r, 0.75 * r, 0), 0.1 * r, 0.1 * r,
              "cuivre")
    cr.ellipsoide(c.bassin + V(0, 0.2, -0.06), (0.2, 0.18, 0.17), "haut", 0.03)


def _champignons(cr, c):
    cr.matiere("chapeau", (214, 116, 150))
    cr.matiere("pied", (232, 222, 204))
    t, r = c.tete, c.r_tete
    for dx, h, rr in ((-0.45, 0.95, 0.45), (0.35, 1.05, 0.55), (0.05, 1.35, 0.32)):
        base = t + V(dx * r, 0.6 * r, 0.1 * r)
        cr.membre(base, base + V(0, (h - 0.6) * r, 0), 0.11 * r, 0.09 * r, "pied")
        cr.ellipsoide(base + V(0, (h - 0.55) * r, 0), (rr * r, 0.2 * r, rr * r), "chapeau", 0.01)


def _couronne(cr, c):
    cr.matiere("or", (236, 190, 60), brillance=0.8)
    cr.matiere("manteau", (166, 40, 56))
    t, r = c.tete, c.r_tete
    for k in range(7):
        a = k / 7.0 * 2 * math.pi
        p = t + V(math.sin(a) * 0.64 * r, 0.72 * r, math.cos(a) * 0.64 * r)
        cr.membre(p, p + V(0, 0.42 * r, 0), 0.08 * r, 0.03 * r, "or")
    cr.tore(t + V(0, 0.7 * r, 0), 0.64 * r, 0.11 * r, "or")
    cr.ellipsoide(c.bassin + V(0, 0.33, 0.07), (0.27, 0.3, 0.14), "manteau", 0.03)


def _grigris(cr, c):
    cr.matiere("plume", (200, 60, 50))
    cr.matiere("os", (232, 222, 192))
    cr.matiere("perle", (90, 170, 220), brillance=0.5)
    t, r = c.tete, c.r_tete
    for dx in (-0.45, 0.0, 0.45):
        cr.membre(t + V(dx * r, 0.7 * r, 0.2 * r), t + V(dx * 1.7 * r, 1.8 * r, 0.4 * r),
                  0.09 * r, 0.02 * r, "plume")
    for k in range(7):
        a = (k - 3) * 0.33
        cr.sphere(c.cou + V(math.sin(a) * 0.15, -0.1, -0.09 * math.cos(a)), 0.026,
                  "os" if k % 2 else "perle")


def _malade(cr, c):
    cr.matiere("plaie", (170, 120, 110))
    t, r = c.tete, c.r_tete
    for p in ((-0.5, 0.35, -0.7), (0.45, -0.15, -0.78), (0.1, 0.6, -0.6)):
        cr.sphere(t + V(*p) * r, 0.17 * r, "plaie")


# ----------------------------------------------------------------------------- morts-vivants
def squelette(cr, H=1.75, os_="os", bras_g=None, bras_d=None, crane_serpent=False):
    s = H
    c = Corps()
    c.s = s
    hanche_y = 0.47 * s
    c.bassin = V(0, hanche_y + 0.03 * s, 0)
    cr.ellipsoide(c.bassin, (0.13 * s, 0.06 * s, 0.07 * s), os_, 0.01)
    for cote in (-1, 1):
        hx = cote * 0.09 * s
        genou = V(hx * 1.1, hanche_y * 0.52, -0.01 * s)
        cheville = V(hx * 1.15, 0.05 * s, 0.0)
        cr.membre((hx, hanche_y, 0), genou, 0.03 * s, 0.025 * s, os_)
        cr.sphere(genou, 0.034 * s, os_)
        cr.membre(genou, cheville, 0.026 * s, 0.022 * s, os_)
        cr.ellipsoide((hx * 1.15, 0.025 * s, -0.04 * s), (0.04 * s, 0.025 * s, 0.07 * s), os_)
    cr.membre(c.bassin, c.bassin + V(0, 0.33 * s, 0.01 * s), 0.025 * s, 0.025 * s, os_)
    cr.ellipsoide(c.bassin + V(0, 0.26 * s, 0.0), (0.16 * s, 0.14 * s, 0.1 * s), "cotes", 0.01)
    epaule_y = hanche_y + 0.34 * s
    c.cou = V(0, epaule_y + 0.05 * s, 0)
    cr.membre((-0.2 * s, epaule_y, 0), (0.2 * s, epaule_y, 0), 0.025 * s, 0.025 * s, os_)
    cr.membre(c.cou - V(0, 0.05 * s, 0), c.cou + V(0, 0.03 * s, 0), 0.022 * s, 0.022 * s, os_)
    c.tete = V(0, epaule_y + 0.15 * s, -0.01 * s)
    r = 0.12 * s
    c.r_tete = r
    if crane_serpent:
        cr.ellipsoide(c.tete, (0.75 * r, 0.7 * r, 1.0 * r), os_, 0.01)
        cr.ellipsoide(c.tete + V(0, -0.25 * r, -0.85 * r), (0.5 * r, 0.35 * r, 0.75 * r), os_,
                      0.02)
        for cote in (-1, 1):
            cr.membre(c.tete + V(cote * 0.25 * r, -0.4 * r, -1.25 * r),
                      c.tete + V(cote * 0.25 * r, -0.85 * r, -1.25 * r), 0.07 * r, 0.01 * r, os_)
    else:
        cr.sphere(c.tete, r, os_, 0.01)
        cr.ellipsoide(c.tete + V(0, -0.65 * r, -0.25 * r), (0.62 * r, 0.32 * r, 0.62 * r), os_,
                      0.02)
    for cote in (-1, 1):
        cr.trou_sphere(c.tete + V(cote * 0.36 * r, 0.05 * r, -0.92 * r), 0.3 * r)
    cr.trou_sphere(c.tete + V(0, -0.3 * r, -1.0 * r), 0.14 * r)
    c.mains, c.epaules = [], []
    for cote, pose in ((-1, bras_g), (1, bras_d)):
        ep = V(cote * 0.2 * s, epaule_y, 0)
        if pose is None:
            coude = ep + V(cote * 0.04 * s, -0.17 * s, 0.02 * s)
            main = coude + V(cote * 0.01 * s, -0.16 * s, -0.05 * s)
        else:
            coude, main = V(*pose[0]) * s, V(*pose[1]) * s
            coude[0] *= cote
            main[0] *= cote
        cr.sphere(ep, 0.04 * s, os_)
        cr.membre(ep, coude, 0.026 * s, 0.022 * s, os_)
        cr.membre(coude, main, 0.022 * s, 0.02 * s, os_)
        cr.sphere(main, 0.032 * s, os_)
        d = main - coude
        d = d / np.linalg.norm(d)
        for kk in (-1, 0, 1):
            cr.membre(main, main + d * 0.07 * s + V(kk * 0.025 * s, 0, 0), 0.011 * s, 0.004 * s,
                      os_)
        c.mains.append(main)
        c.epaules.append(ep)
    return c


def m_squelette_pare():
    cr = Creature()
    cr.matiere("os", (232, 222, 192))
    cr.matiere("cotes", (232, 222, 192), motif=rayures(1, 55.0, 0.55, 0.3))
    cr.matiere("or", (240, 194, 64), brillance=0.9)
    cr.matiere("robe", (110, 40, 60))
    c = squelette(cr, bras_g=((0.33, 0.78, -0.08), (0.36, 0.98, -0.12)),
                  bras_d=((0.33, 0.78, -0.08), (0.36, 0.98, -0.12)))
    t, r = c.tete, c.r_tete
    for k in range(8):
        a = k / 8.0 * 2 * math.pi
        p = t + V(math.sin(a) * 0.78 * r, 0.62 * r, math.cos(a) * 0.78 * r)
        cr.membre(p, p + V(0, 0.48 * r, 0), 0.1 * r, 0.03 * r, "or")
    cr.tore(t + V(0, 0.6 * r, 0), 0.78 * r, 0.12 * r, "or")
    cr.tore(c.cou - V(0, 0.07 * c.s, 0.0), 0.12 * c.s, 0.018 * c.s, "or", Rm=rot(0, 25, 0))
    cr.ellipsoide(c.bassin + V(0, -0.02 * c.s, 0.02), (0.17 * c.s, 0.1 * c.s, 0.1 * c.s), "robe",
                  0.02)
    for cote in (-1, 1):
        cr.marque(t + V(cote * 0.36 * r, 0.05 * r, -0.75 * r), (255, 70, 40))
        cr.marque(c.mains[0 if cote < 0 else 1] - V(0, 0.02, 0), (240, 194, 64))
    return cr


def m_sparamuntar():
    cr = Creature()
    cr.matiere("os", (220, 214, 186))
    cr.matiere("cotes", (220, 214, 186), motif=rayures(1, 55.0, 0.55, 0.3))
    cr.matiere("fer", (180, 186, 196), brillance=0.7)
    cr.matiere("bois", (110, 72, 40))
    c = squelette(cr, H=1.85, crane_serpent=True,
                  bras_g=((0.25, 0.68, -0.1), (0.05, 0.86, -0.18)),
                  bras_d=((0.22, 0.66, -0.12), (0.02, 0.8, -0.2)))
    m = (c.mains[0] + c.mains[1]) / 2
    cr.membre(m - V(0.25, 0.5, 0), m + V(0.15, 0.55, 0), 0.024, 0.024, "bois")
    tete = m + V(0.15, 0.55, 0)
    cr.ellipsoide(tete + V(0.13, -0.05, 0), (0.15, 0.17, 0.025), "fer", R=rot(0, 0, 15))
    for cote in (-1, 1):
        cr.marque(c.tete + V(cote * 0.3 * c.r_tete, 0.05 * c.r_tete, -0.8 * c.r_tete),
                  (130, 255, 90))
    return cr


def m_franbinzar():
    cr = Creature()
    cr.matiere("peau", (180, 176, 130), motif=bandelettes(40.0, 0.32))
    cr.matiere("pourri", (110, 150, 70))
    cr.matiere("bave", (120, 220, 80), brillance=0.6)
    c = humanoide(cr, H=1.7, carrure=1.08, tete=0.11, peau="peau", haut="peau", bas="peau",
                  dos=0.04, bras_g=((0.3, 0.6, -0.14), (0.3, 0.55, -0.32)),
                  bras_d=((0.3, 0.6, -0.14), (0.28, 0.52, -0.33)), k=0.03)
    cr.sphere(c.tete, c.r_tete, "peau", 0.02)
    for p in ((-0.12, 1.05, -0.08), (0.1, 0.8, -0.1), (-0.05, 1.25, -0.1), (0.14, 1.2, -0.06)):
        cr.sphere(p, 0.06, "pourri", 0.02)
    for p in ((-0.16, 0.95, -0.1), (0.12, 0.62, -0.1)):
        cr.membre(p, V(*p) - V(0, 0.18, 0), 0.03, 0.012, "bave")
    visage(cr, c, yeux=(170, 255, 90), sourcils=False, bouche_y=-0.45)
    return cr


def m_gilliard():
    cr = Creature()
    cr.matiere("peau", (150, 162, 140))
    cr.matiere("haut", (128, 140, 118))
    cr.matiere("bas", (70, 58, 46))
    cr.matiere("fer", (176, 182, 192), brillance=0.6)
    cr.matiere("cuir", (80, 54, 34))
    cr.matiere("or", (200, 160, 60))
    c = humanoide(cr, H=2.0, carrure=1.0, tete=0.1, peau="peau", haut="haut", bas="bas",
                  maigre=0.82, jambe_mat="peau", dos=0.03,
                  bras_g=((0.24, 0.62, -0.12), (0.06, 0.6, -0.24)),
                  bras_d=((0.22, 0.6, -0.12), (0.03, 0.58, -0.24)), k=0.02)
    t, r = c.tete, c.r_tete
    cr.sphere(t, r, "peau", 0.02)
    cr.ellipsoide(t + V(0, -0.5 * r, -0.2 * r), (0.6 * r, 0.45 * r, 0.7 * r), "peau", 0.03)
    for cote in (-1, 1):
        cr.trou_sphere(t + V(cote * 0.38 * r, 0.05 * r, -0.9 * r), 0.24 * r)
    visage(cr, c, yeux=(255, 236, 140), sourcils=False, dents=True, bouche_y=-0.6, large=1.3)
    m = (c.mains[0] + c.mains[1]) / 2
    arme_epee(cr, m, longueur=1.15, larg=0.05, vers=(0.25, 1.0, -0.15), garde="or")
    return cr


def m_skazic():
    cr = Creature()
    cr.matiere("peau", (238, 214, 192))
    cr.matiere("haut", (66, 120, 74))
    cr.matiere("bas", (100, 72, 46))
    cr.matiere("cuir", (84, 58, 36))
    cr.matiere("cheveux", (42, 30, 24))
    cr.matiere("fer", (206, 212, 222), brillance=0.8)
    cr.matiere("or", (220, 180, 60))
    c = humanoide(cr, H=1.75, carrure=0.92, tete=0.11, peau="peau", haut="haut", bas="bas",
                  maigre=0.9, ceinture="cuir", pieds="cuir",
                  bras_d=((0.26, 0.6, -0.1), (0.3, 0.56, -0.24)))
    t, r = c.tete, c.r_tete
    cr.sphere(t, r, "peau", 0.02)
    cr.ellipsoide(t + V(0, 0.3 * r, 0.15 * r), (1.05 * r, 0.85 * r, 1.0 * r), "cheveux", 0.0)
    cr.membre(t + V(0, 0.2 * r, 0.5 * r), t + V(0, -1.6 * r, 0.9 * r), 0.7 * r, 0.3 * r,
              "cheveux", 0.02)
    oreilles_pointues(cr, c, "peau", long_=1.6, haut=0.45)
    for dx in (-0.45, -0.22, 0.0, 0.22, 0.45):  # sourire bien trop large
        cr.marque(t + V(dx * r, -0.45 * r + abs(dx) * 0.4 * r, -0.95 * r),
                  (250, 246, 236) if dx != 0 else (40, 20, 20))
    visage(cr, c, yeux=(110, 200, 140), bouche=False)
    arme_epee(cr, c.mains[1], longueur=0.8, vers=(0.15, 1.0, -0.3))
    return cr


def m_ortolan():
    cr = Creature()
    cr.matiere("peau", (190, 198, 212), brillance=0.5, motif=fissures(30.0, 0.5))
    cr.matiere("haut", (150, 116, 76))
    cr.matiere("bas", (76, 66, 60))
    cr.matiere("cuir", (90, 62, 40))
    c = humanoide(cr, H=1.75, carrure=1.05, tete=0.115, peau="peau", haut="haut", bas="bas",
                  ventre=1.08, ceinture="cuir", pieds="cuir",
                  bras_g=((0.3, 0.64, -0.12), (0.26, 0.62, -0.28)),
                  bras_d=((0.32, 0.6, -0.08), (0.34, 0.48, -0.16)))
    cr.sphere(c.tete, c.r_tete, "peau", 0.02)
    cr.boite(c.bassin + V(0, 0.05, -0.1), (0.15, 0.3, 0.015), "haut", R=rot(0, -6, 0),
             arrondi=0.01)
    visage(cr, c, yeux=(220, 255, 120), bouche_y=-0.45)
    for p in ((-0.3, 0.6, -0.95), (0.35, -0.1, -0.95)):
        cr.marque(c.tete + V(*p) * c.r_tete, (240, 255, 200))
    return cr


def m_homme_lezard():
    cr = Creature()
    cr.matiere("peau", (104, 168, 92), motif=ecailles(70.0, 0.25))
    cr.matiere("ventre", (196, 196, 120))
    cr.matiere("cuir", (110, 74, 44))
    cr.matiere("bois", (120, 80, 44))
    cr.matiere("fer", (196, 202, 212), brillance=0.7)
    c = humanoide(cr, H=1.8, carrure=1.05, tete=0.1, peau="peau", haut="peau", bas="cuir",
                  jambe_mat="peau", pieds="peau", ceinture="cuir", dos=0.03,
                  bras_d=((0.27, 0.62, -0.1), (0.29, 0.58, -0.22)))
    t, r = c.tete, c.r_tete
    cr.ellipsoide(t, (0.85 * r, 0.8 * r, 1.0 * r), "peau", 0.02)
    cr.ellipsoide(t + V(0, -0.25 * r, -1.0 * r), (0.55 * r, 0.42 * r, 0.9 * r), "peau", 0.03)
    for k in range(5):
        cr.membre(t + V(0, 0.7 * r, (k * 0.35 - 0.4) * r), t + V(0, 1.25 * r, (k * 0.35 - 0.2) * r),
                  0.12 * r, 0.02 * r, "peau", 0.01)
    cr.ellipsoide(c.poitrine + V(0, -0.1, 0.02), (0.12, 0.18, 0.05), "ventre", 0.02)
    b = c.bassin
    cr.chaine([b + V(0, -0.02, 0.08), b + V(0.12, -0.25, 0.35), b + V(0.35, -0.55, 0.45),
               b + V(0.55, -0.75, 0.3)], [0.09, 0.07, 0.045, 0.015], "peau", 0.02)
    visage(cr, c, yeux=(255, 200, 40), ecart=0.55, hauteur=0.25, avance=0.7, bouche=False)
    for dx in (-0.25, 0.25):
        cr.marque(t + V(dx * r, -0.55 * r, -1.6 * r), (240, 234, 210))
    m = c.mains[1]
    b2 = m + V(0, 0.85, 0)
    cr.membre(m - V(0, 0.65, 0), b2, 0.022, 0.022, "bois")
    cr.membre(b2 - V(0.1, 0, 0), b2 + V(0.1, 0, 0), 0.018, 0.018, "fer")
    for dx in (-0.1, 0.0, 0.1):
        cr.membre(b2 + V(dx, 0, 0), b2 + V(dx, 0.2 if dx == 0 else 0.16, 0), 0.018, 0.004, "fer")
    return cr


def m_kobold():
    cr = Creature()
    cr.matiere("peau", (176, 96, 70), motif=ecailles(80.0, 0.2))
    cr.matiere("bernacle", (226, 222, 206))
    cr.matiere("cuir", (100, 70, 44))
    cr.matiere("corail", (240, 140, 150))
    c = humanoide(cr, H=0.95, carrure=1.0, tete=0.14, peau="peau", haut="peau", bas="cuir",
                  jambe_mat="peau", pieds="peau", ceinture="cuir",
                  bras_d=((0.25, 0.5, -0.1), (0.28, 0.46, -0.2)))
    t, r = c.tete, c.r_tete
    cr.ellipsoide(t, (0.85 * r, 0.85 * r, 1.0 * r), "peau", 0.02)
    cr.ellipsoide(t + V(0, -0.2 * r, -0.95 * r), (0.5 * r, 0.4 * r, 0.8 * r), "peau", 0.03)
    for cote in (-1, 1):
        cr.membre(t + V(cote * 0.4 * r, 0.6 * r, 0.2 * r), t + V(cote * 0.7 * r, 1.3 * r, 0.6 * r),
                  0.15 * r, 0.03 * r, "bernacle")
    for p in ((-0.1, 0.62, -0.09), (0.08, 0.7, -0.1), (0.15, 0.5, -0.07), (-0.15, 0.4, -0.06),
              (-0.2, 0.75, -0.04), (0.02, 0.82, -0.09)):
        cr.sphere(p, 0.035, "bernacle", 0.0)
    visage(cr, c, yeux=(255, 230, 70), ecart=0.5, hauteur=0.25, avance=0.75, bouche=False)
    m = c.mains[1]
    cr.membre(m - V(0, 0.3, 0), m + V(0, 0.55, 0), 0.018, 0.018, "corail")
    cr.membre(m + V(0, 0.55, 0), m + V(0, 0.72, 0), 0.045, 0.004, "corail")
    return cr


# ----------------------------------------------------------------------------- bêtes
def quadrupede(cr, L=1.4, H=0.9, peau="peau", pattes=None, queue=None, cou=0.0, ventre=None,
               epais=1.0):
    """Quadrupède tête vers -Z. Renvoie les points de la tête."""
    c = Corps()
    hb = H * 0.62
    cr.ellipsoide((0, hb, 0), (0.27 * L * 0.55 * epais, 0.24 * H, 0.5 * L * 0.55), peau, 0.04)
    cr.ellipsoide((0, hb + 0.04 * H, -0.28 * L), (0.24 * L * 0.55 * epais, 0.27 * H,
                                                  0.22 * L), peau, 0.05)
    if ventre:
        cr.ellipsoide((0, hb - 0.08 * H, 0.0), (0.2 * L * 0.55 * epais, 0.16 * H, 0.42 * L * 0.55),
                      ventre, 0.03)
    for (x, z) in ((-1, -0.3), (1, -0.3), (-1, 0.3), (1, 0.3)):
        hx = x * 0.13 * L * epais
        haut_ = V(hx, hb - 0.05 * H, z * L)
        genou = V(hx * 1.05, 0.3 * H, z * L + (0.04 if z > 0 else -0.02) * L)
        pied = V(hx * 1.05, 0.03 * H, z * L - 0.03 * L)
        cr.membre(haut_, genou, 0.085 * L, 0.05 * L, peau, 0.03)
        cr.membre(genou, pied, 0.05 * L, 0.035 * L, pattes or peau, 0.01)
        cr.ellipsoide(pied, (0.045 * L, 0.03 * H, 0.06 * L), pattes or peau, 0.01)
    c.cou = V(0, hb + (0.16 + cou) * H, -0.45 * L)
    cr.membre((0, hb + 0.1 * H, -0.32 * L), c.cou, 0.15 * L, 0.11 * L, peau, 0.04)
    c.tete = c.cou + V(0, 0.08 * H, -0.12 * L)
    c.L, c.H = L, H
    if queue:
        cr.chaine([V(0, hb + 0.05 * H, 0.48 * L), V(0, hb + 0.15 * H, 0.65 * L),
                   V(0, hb + 0.05 * H, 0.85 * L)], [0.05 * L, 0.035 * L, 0.012 * L], queue, 0.02)
    return c


def m_loup():
    cr = Creature()
    def fourrure(p, n):
        return 1.0 - 0.18 * (np.sin(p[:, 0] * 80 + p[:, 1] * 60) > 0.5)
    cr.matiere("peau", (150, 142, 128), motif=fourrure)
    cr.matiere("sombre", (96, 90, 82), motif=fourrure)
    cr.matiere("nez", (30, 26, 24))
    c = quadrupede(cr, L=1.6, H=1.0, peau="peau", queue="sombre", ventre="peau", cou=0.05)
    t = c.tete
    cr.ellipsoide(t, (0.15, 0.14, 0.17), "peau", 0.03)
    cr.membre(t + V(0, -0.03, -0.1), t + V(0, -0.07, -0.33), 0.09, 0.055, "peau", 0.03)
    cr.sphere(t + V(0, -0.05, -0.36), 0.035, "nez")
    for cote in (-1, 1):
        cr.membre(t + V(cote * 0.09, 0.1, 0.02), t + V(cote * 0.12, 0.27, 0.06), 0.055, 0.008,
                  "sombre")
        cr.marque(t + V(cote * 0.075, 0.04, -0.15), (255, 196, 60))
    for dx in (-0.04, 0.04):
        cr.marque(t + V(dx, -0.12, -0.3), (240, 234, 214))
    cr.ellipsoide((0, 0.78, -0.25), (0.2, 0.2, 0.22), "sombre", 0.05)
    return cr


def m_rat():
    cr = Creature()
    cr.matiere("peau", (126, 104, 86))
    cr.matiere("rose", (214, 150, 140))
    c = quadrupede(cr, L=1.0, H=0.5, peau="peau", pattes="rose", cou=-0.1, epais=1.15)
    t = c.tete
    cr.ellipsoide(t + V(0, -0.02, -0.04), (0.1, 0.09, 0.13), "peau", 0.03)
    cr.membre(t + V(0, -0.03, -0.1), t + V(0, -0.06, -0.24), 0.06, 0.025, "peau", 0.02)
    cr.sphere(t + V(0, -0.06, -0.26), 0.02, "rose")
    for cote in (-1, 1):
        cr.ellipsoide(t + V(cote * 0.08, 0.09, 0.04), (0.05, 0.06, 0.02), "rose", 0.01)
        cr.marque(t + V(cote * 0.06, 0.0, -0.12), (255, 70, 50))
    cr.chaine([V(0, 0.32, 0.5), V(0.05, 0.25, 0.75), V(0.15, 0.12, 0.95), V(0.3, 0.06, 1.05)],
              [0.035, 0.025, 0.017, 0.008], "rose", 0.02)
    return cr


def m_crapaud():
    cr = Creature()
    cr.matiere("peau", (120, 140, 64), motif=verrues(34.0, 0.25))
    cr.matiere("ventre", (206, 196, 120))
    cr.matiere("oeil", (232, 210, 70), brillance=0.6)
    cr.matiere("bouche", (60, 40, 30))
    cr.ellipsoide((0, 0.42, 0.1), (0.62, 0.42, 0.55), "peau", 0.05)
    cr.ellipsoide((0, 0.5, -0.32), (0.55, 0.3, 0.32), "peau", 0.08)
    cr.ellipsoide((0, 0.3, -0.38), (0.48, 0.2, 0.24), "ventre", 0.04)
    for cote in (-1, 1):
        cr.sphere((cote * 0.3, 0.78, -0.38), 0.13, "oeil", 0.02)
        cr.marque((cote * 0.31, 0.79, -0.52), (16, 12, 10))
        cr.membre((cote * 0.45, 0.35, -0.25), (cote * 0.6, 0.06, -0.55), 0.11, 0.07, "peau", 0.03)
        cr.ellipsoide((cote * 0.62, 0.03, -0.62), (0.12, 0.03, 0.1), "peau", 0.01)
        cr.ellipsoide((cote * 0.55, 0.2, 0.3), (0.2, 0.2, 0.32), "peau", 0.05)
    cr.membre((-0.45, 0.42, -0.62), (0.45, 0.42, -0.62), 0.018, 0.018, "bouche")
    return cr


def m_basilic():
    cr = Creature()
    cr.matiere("peau", (112, 140, 70), motif=ecailles(50.0, 0.25))
    cr.matiere("dos", (80, 104, 54), motif=ecailles(50.0, 0.25))
    cr.matiere("fer", (150, 152, 160), brillance=0.6)
    cr.ellipsoide((0, 0.42, 0.2), (0.38, 0.28, 0.95), "peau", 0.05)
    cr.ellipsoide((0, 0.58, 0.2), (0.28, 0.14, 0.85), "dos", 0.04)
    for k in range(4):
        z = -0.45 + k * 0.42
        for cote in (-1, 1):
            cr.membre((cote * 0.28, 0.38, z), (cote * 0.55, 0.25, z - 0.05), 0.08, 0.06, "peau",
                      0.03)
            cr.membre((cote * 0.55, 0.25, z - 0.05), (cote * 0.6, 0.03, z - 0.08), 0.06, 0.04,
                      "peau", 0.02)
    cr.membre((0, 0.45, -0.7), (0, 0.55, -1.05), 0.2, 0.17, "peau", 0.05)
    cr.ellipsoide((0, 0.52, -1.25), (0.2, 0.15, 0.28), "peau", 0.04)
    cr.chaine([V(0, 0.45, 1.1), V(0.15, 0.35, 1.6), V(0.4, 0.2, 2.0), V(0.7, 0.12, 2.2)],
              [0.18, 0.12, 0.07, 0.02], "peau", 0.03)
    cr.tore((0, 0.52, -0.95), 0.2, 0.03, "fer", Rm=rot(0, 90, 0))
    cr.chaine([V(0.15, 0.6, -0.95), V(0.4, 0.75, -0.8), V(0.7, 0.62, -0.5), V(0.9, 0.3, -0.2)],
              [0.025] * 4, "fer")
    for cote in (-1, 1):
        cr.marque((cote * 0.13, 0.6, -1.4), (255, 230, 70))
    return cr


def m_derkomai():
    cr = Creature()
    cr.matiere("peau", (56, 56, 66), motif=ecailles(40.0, 0.3))
    cr.matiere("ventre", (90, 88, 96))
    cr.matiere("corne", (200, 194, 176))
    cr.ellipsoide((0, 0.8, 0.4), (0.62, 0.55, 1.2), "peau", 0.08)
    cr.ellipsoide((0, 0.6, 0.2), (0.45, 0.35, 1.0), "ventre", 0.05)
    for (x, z) in ((-1, -0.35), (1, -0.35), (-1, 1.0), (1, 1.0)):
        cr.membre((x * 0.48, 0.75, z), (x * 0.68, 0.38, z - 0.1), 0.2, 0.13, "peau", 0.05)
        cr.membre((x * 0.68, 0.38, z - 0.1), (x * 0.7, 0.05, z - 0.25), 0.13, 0.09, "peau", 0.03)
        for kk in (-1, 0, 1):
            cr.membre((x * 0.7 + kk * 0.06, 0.04, z - 0.3), (x * 0.7 + kk * 0.09, 0.02, z - 0.45),
                      0.03, 0.01, "corne")
    cr.chaine([V(0, 1.05, -0.6), V(0, 1.35, -1.0), V(0, 1.45, -1.35)], [0.38, 0.3, 0.27],
              "peau", 0.06)
    t = V(0, 1.42, -1.55)
    cr.ellipsoide(t, (0.32, 0.26, 0.38), "peau", 0.05)
    cr.ellipsoide(t + V(0, -0.1, -0.42), (0.22, 0.14, 0.36), "peau", 0.05)
    cr.ellipsoide(t + V(0, -0.24, -0.38), (0.18, 0.07, 0.32), "peau", 0.03)
    for cote in (-1, 1):
        cr.membre(t + V(cote * 0.2, 0.18, 0.1), t + V(cote * 0.38, 0.45, 0.45), 0.08, 0.01,
                  "corne")
        cr.marque(t + V(cote * 0.18, 0.06, -0.3), (228, 232, 236))
        for kk in range(3):
            cr.marque(t + V(cote * (0.06 + 0.05 * kk), -0.2, -0.68 + 0.08 * kk), (236, 232, 220))
    cr.chaine([V(0, 0.9, 1.5), V(0.25, 0.6, 2.0), V(0.55, 0.35, 2.25), V(0.75, 0.2, 2.3)],
              [0.4, 0.26, 0.14, 0.03], "peau", 0.05)
    for kk in range(6):
        z = -0.8 + kk * 0.45
        cr.membre((0, 1.25 - 0.05 * kk, z), (0, 1.55 - 0.08 * kk, z + 0.12), 0.07, 0.01, "corne")
    return cr


# ----------------------------------------------------------------------------- insectes et cie
def pattes_arachnide(cr, centre, n=4, portee=1.0, haut=0.6, mat="patte", ep=0.04, avant=0.0):
    for k in range(n):
        z = centre[2] + (k - (n - 1) / 2.0) * 0.18 * portee + avant
        for cote in (-1, 1):
            a = V(cote * 0.15 * portee, centre[1], z)
            genou = V(cote * 0.55 * portee, centre[1] + haut, z + (k - 1.5) * 0.08 * portee)
            pied = V(cote * 0.95 * portee, 0.02, z + (k - 1.5) * 0.22 * portee)
            cr.membre(a, genou, ep, ep * 0.8, mat, 0.01)
            cr.membre(genou, pied, ep * 0.8, ep * 0.4, mat, 0.01)


def m_veuve():
    cr = Creature()
    cr.matiere("corps", (40, 36, 48), brillance=0.6)
    cr.matiere("patte", (34, 30, 40), brillance=0.4)
    cr.matiere("rouge", (220, 30, 34))
    cr.ellipsoide((0, 0.55, 0.45), (0.45, 0.42, 0.5), "corps", 0.02)
    cr.ellipsoide((0, 0.42, -0.15), (0.24, 0.2, 0.26), "corps", 0.04)
    cr.ellipsoide((0, 0.35, -0.04), (0.08, 0.12, 0.05), "rouge", 0.0)
    pattes_arachnide(cr, V(0, 0.42, -0.15), portee=1.25, haut=0.55, ep=0.045)
    for dx in (-0.08, -0.03, 0.03, 0.08):
        cr.marque((dx, 0.52, -0.4), (255, 60, 50))
    for cote in (-1, 1):
        cr.membre((cote * 0.06, 0.34, -0.38), (cote * 0.05, 0.22, -0.46), 0.04, 0.015, "patte")
    return cr


def m_crabe():
    cr = Creature()
    cr.matiere("carapace", (214, 96, 62), brillance=0.4)
    cr.matiere("clair", (240, 170, 120))
    cr.matiere("oeil", (20, 18, 18), brillance=0.8)
    cr.ellipsoide((0, 0.42, 0.1), (0.7, 0.28, 0.52), "carapace", 0.02)
    cr.ellipsoide((0, 0.32, -0.05), (0.6, 0.16, 0.45), "clair", 0.02)
    for cote in (-1, 1):
        cr.membre((cote * 0.5, 0.4, -0.25), (cote * 0.85, 0.6, -0.45), 0.1, 0.09, "carapace", 0.02)
        cr.ellipsoide((cote * 0.95, 0.78, -0.55), (0.24, 0.2, 0.16), "carapace", 0.03)
        cr.membre((cote * 0.9, 0.95, -0.6), (cote * 0.75, 1.18, -0.62), 0.07, 0.03, "carapace",
                  0.02)
        cr.membre((cote * 1.05, 0.92, -0.6), (cote * 1.05, 1.12, -0.62), 0.06, 0.02, "carapace",
                  0.02)
        cr.membre((cote * 0.16, 0.6, -0.3), (cote * 0.2, 0.8, -0.35), 0.025, 0.025, "carapace")
        cr.sphere((cote * 0.2, 0.84, -0.36), 0.05, "oeil")
        for k in range(3):
            z = 0.0 + k * 0.22
            cr.membre((cote * 0.6, 0.35, z), (cote * 0.95, 0.45, z + 0.05), 0.05, 0.04,
                      "carapace", 0.01)
            cr.membre((cote * 0.95, 0.45, z + 0.05), (cote * 1.15, 0.02, z + 0.1), 0.04, 0.015,
                      "carapace", 0.01)
    return cr


def m_scarabee():
    cr = Creature()
    cr.matiere("carapace", (150, 60, 40), brillance=0.6)
    cr.matiere("sombre", (60, 30, 24))
    cr.matiere("feu", (255, 160, 50), emissif=True)
    cr.ellipsoide((0, 0.3, 0.1), (0.4, 0.26, 0.55), "carapace", 0.02)
    cr.ellipsoide((0, 0.28, -0.45), (0.25, 0.18, 0.18), "sombre", 0.03)
    cr.membre((0, 0.5, -0.4), (0, 0.5, 0.65), 0.012, 0.012, "sombre")
    for cote in (-1, 1):
        cr.sphere((cote * 0.14, 0.4, -0.55), 0.07, "feu")
        cr.membre((cote * 0.12, 0.25, -0.6), (cote * 0.05, 0.2, -0.8), 0.04, 0.01, "sombre")
        for k in range(3):
            z = -0.2 + k * 0.3
            cr.membre((cote * 0.3, 0.2, z), (cote * 0.55, 0.15, z - 0.05), 0.035, 0.025, "sombre")
            cr.membre((cote * 0.55, 0.15, z - 0.05), (cote * 0.65, 0.01, z), 0.025, 0.012,
                      "sombre")
    cr.sphere((0, 0.36, 0.55), 0.06, "feu")
    return cr


def m_mille_pattes():
    cr = Creature()
    cr.matiere("corps", (120, 66, 36), motif=rayures(2, 18.0, 0.35, 0.5), brillance=0.4)
    cr.matiere("patte", (236, 150, 60))
    cr.matiere("pince", (40, 24, 18), brillance=0.5)
    pts = []
    for k in range(9):
        u = k / 8.0
        y = 0.16 + max(0.0, 0.45 - u) * 1.6
        z = -0.35 + u * 1.7
        x = 0.28 * math.sin(u * 4.5)
        pts.append(V(x, y, z))
    for k, p in enumerate(pts):
        r = 0.17 if k else 0.19
        cr.sphere(p, r, "corps", 0.05)
        if k:
            for cote in (-1, 1):
                genou = p + V(cote * 0.3, 0.06, -0.02)
                cr.membre(p, genou, 0.04, 0.032, "patte", 0.01)
                cr.membre(genou, V(genou[0] + cote * 0.08, 0.02, genou[2] - 0.04), 0.032, 0.012,
                          "patte")
    h = pts[0]
    for cote in (-1, 1):
        cr.membre(h + V(cote * 0.08, -0.06, -0.14), h + V(cote * 0.03, -0.14, -0.32), 0.045,
                  0.012, "pince")
        cr.membre(h + V(cote * 0.07, 0.1, -0.12), h + V(cote * 0.28, 0.38, -0.34), 0.02, 0.006,
                  "patte")
        cr.marque(h + V(cote * 0.08, 0.05, -0.18), (255, 70, 40))
    return cr


def m_abeille():
    cr = Creature()
    cr.matiere("jaune", (250, 206, 40), motif=rayures(2, 20.0, 0.82, 0.25))
    cr.matiere("noir", (52, 42, 34))
    cr.matiere("poil", (230, 176, 60))
    cr.matiere("aile", (226, 240, 250), brillance=0.7)
    cr.ellipsoide((0, 0.5, 0.42), (0.27, 0.27, 0.46), "jaune", 0.03)
    cr.ellipsoide((0, 0.56, -0.08), (0.22, 0.22, 0.22), "poil", 0.04)
    cr.sphere((0, 0.58, -0.36), 0.16, "noir", 0.03)
    cr.membre((0, 0.45, 0.85), (0, 0.38, 1.05), 0.06, 0.005, "noir")
    for cote in (-1, 1):
        cr.ellipsoide((cote * 0.2, 0.92, 0.12), (0.14, 0.05, 0.38), "aile", 0.0,
                      R=rot(cote * 15, 20, 0))
        cr.marque((cote * 0.09, 0.62, -0.5), (255, 80, 50))
        cr.membre((cote * 0.06, 0.7, -0.45), (cote * 0.12, 0.9, -0.6), 0.015, 0.008, "noir")
        for k in range(3):
            cr.membre((cote * 0.12, 0.42, -0.15 + k * 0.12), (cote * 0.22, 0.2, -0.22 + k * 0.16),
                      0.025, 0.014, "noir")
    return cr


def m_pecheur():
    cr = Creature()
    cr.matiere("chitine", (176, 160, 128), brillance=0.3)
    cr.matiere("sombre", (110, 96, 74))
    cr.matiere("fil", (240, 240, 232), emissif=True)
    cr.ellipsoide((0, 0.45, 0.35), (0.35, 0.26, 0.6), "chitine", 0.04)
    cr.ellipsoide((0, 0.5, -0.25), (0.26, 0.22, 0.25), "chitine", 0.04)
    for cote in (-1, 1):
        cr.membre((cote * 0.2, 0.55, -0.35), (cote * 0.4, 0.95, -0.55), 0.07, 0.05, "chitine",
                  0.02)
        cr.membre((cote * 0.4, 0.95, -0.55), (cote * 0.3, 0.55, -0.85), 0.05, 0.02, "sombre",
                  0.01)
        for k in range(3):
            z = 0.05 + k * 0.28
            cr.membre((cote * 0.28, 0.4, z), (cote * 0.55, 0.45, z + 0.05), 0.04, 0.03, "sombre",
                      0.01)
            cr.membre((cote * 0.55, 0.45, z + 0.05), (cote * 0.65, 0.02, z + 0.1), 0.03, 0.012,
                      "sombre")
        cr.marque((cote * 0.09, 0.6, -0.48), (255, 90, 40))
    cr.membre((0, 0.62, -0.42), (0.25, 1.25, -0.55), 0.008, 0.008, "fil")
    return cr


# ----------------------------------------------------------------------------- divers
def m_main_momie():
    cr = Creature()
    cr.matiere("peau", (196, 176, 130), motif=bandelettes(70.0, 0.3))
    cr.matiere("sec", (120, 70, 50))
    cr.ellipsoide((0, 0.12, 0.05), (0.18, 0.1, 0.2), "peau", 0.03)
    for x, a in ((-0.14, -0.5), (-0.06, -0.15), (0.03, 0.1), (0.12, 0.35)):
        b = V(x, 0.14, -0.12)
        m = b + V(math.sin(a) * 0.06, 0.12, -0.1)
        cr.membre(b, m, 0.035, 0.03, "peau", 0.02)
        cr.membre(m, m + V(math.sin(a) * 0.05, -0.12, -0.08), 0.03, 0.02, "peau", 0.01)
    cr.membre((0.16, 0.1, 0.0), (0.26, 0.05, -0.1), 0.035, 0.02, "peau", 0.02)
    cr.membre((0, 0.12, 0.2), (0.02, 0.1, 0.38), 0.08, 0.06, "sec", 0.02)
    return cr


def m_gelee():
    cr = Creature()
    cr.matiere("gelee", (120, 210, 130), brillance=0.8)
    cr.matiere("os", (236, 230, 206))
    cr.ellipsoide((0, 0.5, 0), (0.75, 0.52, 0.55), "gelee", 0.0)
    for p, q, r in (((-0.35, 0.55, -0.45), (-0.1, 0.75, -0.48), 0.04),
                    ((0.2, 0.35, -0.5), (0.45, 0.45, -0.42), 0.035),
                    ((0.05, 0.85, -0.38), (0.3, 0.92, -0.3), 0.03)):
        cr.membre(p, q, r, r, "os", 0.0)
    cr.sphere((-0.2, 0.3, -0.48), 0.09, "os", 0.0)
    cr.trou_sphere((-0.23, 0.32, -0.56), 0.035)
    for p in ((0.4, 0.75, -0.35), (-0.5, 0.35, -0.3)):
        cr.marque(p, (240, 255, 240))
    return cr


def m_cobra():
    cr = Creature()
    cr.matiere("pierre", (150, 148, 140), motif=fissures(22.0, 0.35))
    cr.matiere("or", (220, 176, 64), brillance=0.8)
    cr.matiere("fer", (190, 196, 206), brillance=0.7)
    pts = [V(0, 0.2, 0.2), V(0.15, 0.5, 0.0), V(0.0, 0.9, -0.1), V(-0.1, 1.3, -0.05),
           V(0.0, 1.7, -0.1)]
    cr.ellipsoide((0, 0.16, 0.15), (0.6, 0.16, 0.5), "pierre", 0.05)
    cr.chaine(pts, [0.22, 0.2, 0.18, 0.16, 0.15], "pierre", 0.05)
    cr.ellipsoide((0, 1.75, -0.05), (0.42, 0.38, 0.1), "pierre", 0.04)
    cr.ellipsoide((0, 1.95, -0.18), (0.16, 0.12, 0.22), "pierre", 0.04)
    cr.tore((0, 1.15, -0.05), 0.2, 0.035, "or")
    cr.tore((0, 0.75, -0.05), 0.22, 0.035, "or")
    for cote in (-1, 1):
        cr.marque((cote * 0.07, 1.98, -0.38), (255, 80, 40))
        cr.membre((cote * 0.3, 1.2, -0.1), (cote * 0.75, 1.55, -0.3), 0.05, 0.05, "or")
        cr.membre((cote * 0.75, 1.55, -0.3), (cote * 0.95, 2.1, -0.4), 0.06, 0.008, "fer")
    return cr


def m_mephite():
    cr = Creature()
    cr.matiere("boue", (130, 104, 70))
    cr.matiere("clair", (170, 140, 96))
    cr.matiere("aile", (110, 92, 66))
    cr.ellipsoide((0, 0.5, 0), (0.22, 0.26, 0.2), "boue", 0.04)
    cr.sphere((0, 0.82, -0.04), 0.16, "boue", 0.05)
    for cote in (-1, 1):
        cr.ellipsoide((cote * 0.32, 0.72, 0.08), (0.24, 0.16, 0.03), "aile", 0.0,
                      R=rot(0, 0, cote * 20))
        cr.membre((cote * 0.15, 0.55, -0.05), (cote * 0.28, 0.32, -0.15), 0.05, 0.03, "clair",
                  0.02)
        cr.membre((cote * 0.08, 0.3, 0.0), (cote * 0.1, 0.08, -0.05), 0.05, 0.035, "clair", 0.02)
        cr.membre((cote * 0.06, 0.94, 0.0), (cote * 0.14, 1.06, 0.05), 0.04, 0.01, "boue")
        cr.marque((cote * 0.06, 0.85, -0.18), (255, 240, 120))
    for p in ((0.1, 0.2, -0.1), (-0.12, 0.15, -0.05)):
        cr.membre(p, V(*p) - V(0, 0.15, 0), 0.03, 0.008, "boue")
    return cr


def m_chapardeur():
    cr = Creature()
    cr.matiere("chair", (140, 92, 140), motif=verrues(40.0, 0.25))
    cr.matiere("oeil", (250, 240, 160), emissif=True)
    cr.matiere("dent", (240, 236, 220))
    cr.ellipsoide((0, 0.35, 0), (0.55, 0.36, 0.45), "chair", 0.0)
    cr.ellipsoide((0, 0.28, -0.38), (0.4, 0.12, 0.08), "dent", 0.02)
    cr.boite((0, 0.28, -0.44), (0.34, 0.03, 0.05), "chair", arrondi=0.02)
    for k, a in enumerate((-0.6, -0.2, 0.25, 0.6)):
        base = V(math.sin(a) * 0.35, 0.6, -0.15)
        bout = base + V(math.sin(a) * 0.25, 0.4 + 0.1 * (k % 2), -0.12)
        cr.membre(base, bout, 0.05, 0.025, "chair", 0.03)
        cr.sphere(bout, 0.06, "oeil")
        cr.marque(bout + V(0, 0, -0.06), (30, 20, 20))
    for cote in (-1, 1):
        cr.membre((cote * 0.4, 0.15, -0.2), (cote * 0.6, 0.01, -0.35), 0.07, 0.03, "chair", 0.02)
    return cr


def m_harpie():
    cr = Creature()
    cr.matiere("peau", (226, 188, 158))
    cr.matiere("plume", (130, 98, 76), motif=rayures(0, 30.0, 0.25, 0.3))
    cr.matiere("cheveux", (60, 40, 32))
    cr.matiere("serre", (220, 180, 60))
    c = humanoide(cr, H=1.5, carrure=0.85, tete=0.12, peau="peau", haut="peau", bas="plume",
                  jambe_mat="serre", pieds="serre", maigre=0.8, epaulettes=False,
                  bras_g=((0.4, 0.75, 0.05), (0.7, 0.85, 0.12)),
                  bras_d=((0.4, 0.75, 0.05), (0.7, 0.85, 0.12)))
    t, r = c.tete, c.r_tete
    cr.sphere(t, r, "peau", 0.02)
    cr.ellipsoide(t + V(0, 0.25 * r, 0.25 * r), (1.15 * r, 0.95 * r, 1.05 * r), "cheveux", 0.0)
    cr.membre(t + V(0, 0, 0.5 * r), t + V(0.2 * r, -2.2 * r, 1.1 * r), 0.9 * r, 0.4 * r,
              "cheveux", 0.03)
    for cote in (-1, 1):
        for k in range(4):
            a = V(cote * (0.25 + 0.2 * k), 1.15 - 0.03 * k, 0.12)
            b = V(cote * (0.55 + 0.32 * k), 1.45 - 0.22 * k, 0.15)
            cr.membre(a, b, 0.09, 0.03, "plume", 0.04)
        cr.membre(V(cote * 0.2, 1.12, 0.1), V(cote * 1.05, 1.32, 0.15), 0.07, 0.04, "plume", 0.04)
    visage(cr, c, yeux=(200, 60, 40), ecart=0.38, hauteur=0.05, bouche_y=-0.45)
    return cr


def m_charognard():
    cr = Creature()
    cr.matiere("corps", (120, 152, 82), motif=rayures(1, 26.0, 0.3, 0.45))
    cr.matiere("tete", (98, 124, 66))
    cr.matiere("tentacule", (226, 232, 170))
    pts = [V(0.3, 0.12, 0.9), V(0.15, 0.2, 0.45), V(0.0, 0.45, 0.1), V(-0.05, 0.85, -0.05),
           V(0.0, 1.25, -0.15), V(0.05, 1.55, -0.3)]
    cr.chaine(pts, [0.2, 0.24, 0.26, 0.25, 0.23, 0.22], "corps", 0.06)
    for k in range(9):
        cr.membre(V(-0.2, 0.15, 0.95 - 0.1 * k), V(-0.32, 0.02, 0.9 - 0.1 * k), 0.025, 0.01,
                  "tete")
    h = V(0.05, 1.7, -0.35)
    cr.ellipsoide(h, (0.22, 0.18, 0.2), "tete", 0.05)
    for k in range(8):
        a = k / 8.0 * 2 * math.pi
        base = h + V(math.cos(a) * 0.13, -0.05 + math.sin(a) * 0.08, -0.15)
        bout = base + V(math.cos(a) * 0.25, 0.15 + math.sin(a) * 0.2, -0.2)
        cr.membre(base, bout, 0.025, 0.012, "tentacule", 0.01)
    for cote in (-1, 1):
        cr.marque(h + V(cote * 0.1, 0.1, -0.18), (30, 20, 20))
    return cr


def m_mimique():
    cr = Creature()
    cr.matiere("bois", (140, 90, 50), motif=rayures(0, 40.0, 0.25, 0.75))
    cr.matiere("fer", (120, 120, 130), brillance=0.6)
    cr.matiere("dent", (246, 240, 220))
    cr.matiere("langue", (200, 60, 90), brillance=0.5)
    cr.matiere("gorge", (60, 20, 30))
    cr.boite((0, 0.3, 0.05), (0.5, 0.3, 0.32), "bois", arrondi=0.03)
    cr.boite((0, 0.82, 0.18), (0.5, 0.2, 0.32), "bois", R=rot(0, -28, 0), arrondi=0.03)
    cr.boite((0, 0.62, -0.08), (0.46, 0.08, 0.24), "gorge", arrondi=0.02)
    for cote in (-1, 1):
        cr.boite((cote * 0.44, 0.3, 0.05), (0.04, 0.3, 0.33), "fer")
    for k in range(9):
        x = -0.4 + k * 0.1
        cr.membre((x, 0.6, -0.27), (x, 0.7, -0.27), 0.03, 0.003, "dent")
        cr.membre((x + 0.05, 0.75, -0.25), (x + 0.05, 0.66, -0.28), 0.03, 0.003, "dent")
    cr.chaine([V(0.0, 0.62, -0.2), V(0.05, 0.6, -0.45), V(0.15, 0.4, -0.6), V(0.1, 0.2, -0.65)],
              [0.09, 0.08, 0.06, 0.03], "langue", 0.03)
    cr.marque((-0.22, 0.95, -0.1), (255, 220, 80))
    cr.marque((0.22, 0.95, -0.1), (255, 220, 80))
    return cr


def m_brigand():
    """Brigand de grand chemin : foulard rouge, tunique de cuir, gourdin levé."""
    cr = Creature()
    cr.matiere("peau", (222, 176, 140))
    cr.matiere("haut", (118, 88, 60))
    cr.matiere("bas", (84, 74, 64))
    cr.matiere("cuir", (70, 50, 34))
    cr.matiere("foulard", (170, 44, 40))
    cr.matiere("bois", (128, 88, 52))
    c = humanoide(cr, H=1.72, carrure=1.0, tete=0.115, peau="peau", haut="haut", bas="bas",
                  ceinture="cuir", pieds="cuir",
                  bras_d=((0.27, 0.62, -0.08), (0.3, 0.76, -0.2)))
    t, r = c.tete, c.r_tete
    cr.sphere(t, r, "peau", 0.02)
    cr.ellipsoide(t + V(0, -0.5 * r, -0.12 * r), (1.04 * r, 0.48 * r, 0.98 * r), "foulard", 0.01)
    cr.ellipsoide(t + V(0, 0.38 * r, 0.1 * r), (1.06 * r, 0.72 * r, 1.06 * r), "foulard", 0.0)
    visage(cr, c, yeux=(250, 248, 236), bouche=False)
    main = c.mains[1]
    cr.membre(main, main + V(0.06, 0.42, 0.12), 0.03, 0.065, "bois", 0.01)
    return cr


def m_chauve_souris():
    """Grosse chauve-souris affolée, ailes déployées, petits yeux rouges."""
    cr = Creature()
    cr.matiere("corps", (84, 66, 58))
    cr.matiere("aile", (104, 74, 70), motif=rayures(0, 22.0, 0.3, 0.6))
    cr.matiere("oreille", (130, 86, 80))
    corps = V(0, 0.55, 0)
    cr.ellipsoide(corps, (0.15, 0.22, 0.13), "corps", 0.04)
    tete = V(0, 0.84, -0.05)
    cr.sphere(tete, 0.12, "corps", 0.03)
    for cote in (-1, 1):
        cr.membre(tete + V(cote * 0.06, 0.08, 0), tete + V(cote * 0.13, 0.27, 0.02), 0.05, 0.01,
                  "oreille", 0.01)
        cr.ellipsoide(V(cote * 0.42, 0.62, 0.04), (0.34, 0.2, 0.025), "aile", 0.02)
        cr.ellipsoide(V(cote * 0.78, 0.7, 0.06), (0.24, 0.15, 0.025), "aile", 0.02)
        cr.membre(V(cote * 0.12, 0.7, 0.0), V(cote * 1.0, 0.92, 0.06), 0.03, 0.014, "corps",
                  0.01)
        cr.membre(V(cote * 0.55, 0.8, 0.03), V(cote * 0.62, 0.45, 0.05), 0.018, 0.01, "corps",
                  0.01)
        cr.marque(tete + V(cote * 0.05, 0.02, -0.11), (255, 70, 40))
    cr.marque(tete + V(-0.025, -0.07, -0.11), (244, 240, 226))
    cr.marque(tete + V(0.025, -0.07, -0.11), (244, 240, 226))
    return cr


# ----------------------------------------------------------------------------- catalogue
def _gob(**kw):
    return lambda: gobelin(**kw)


CREATURES = {
    "Squelette paré": (m_squelette_pare, 27, (12.0, 5.0), 0),
    "Sparamuntar": (m_sparamuntar, 27, (18.0, 5.0), 0),
    "Fragment de momie": (m_main_momie, 13, (20.0, 32.0), 0),
    "Franbinzar": (m_franbinzar, 26, (15.0, 5.0), 0),
    "Gilliard la goule": (m_gilliard, 27, (15.0, 5.0), 0),
    "Gelée d'os": (m_gelee, 20, (15.0, 10.0), 0),
    "Gobelin fongique": (_gob(arme="fourche", peau=(160, 176, 112), extra=_champignons),
                         23, (20.0, 6.0), 0),
    "Roi gobelin": (_gob(arme="louche", extra=_couronne), 23, (20.0, 6.0), 0),
    "Gobelin à lance": (_gob(arme="lance"), 23, (20.0, 6.0), 0),
    "Blehk le sorcier": (_gob(arme="os", peau=(130, 150, 84), habit=(100, 76, 120),
                              extra=_grigris), 23, (20.0, 6.0), 0),
    "Gobelin malade": (_gob(arme="pioche", peau=(160, 160, 148), habit=(110, 100, 84),
                            yeux_c=(240, 240, 230), extra=_malade), 23, (20.0, 6.0), 0),
    "Gobelin": (_gob(arme="lance"), 23, (20.0, 6.0), 0),
    "Skazic l'elfe": (m_skazic, 27, (15.0, 5.0), 0),
    "Ortolan l'alchimiste": (m_ortolan, 27, (15.0, 5.0), 0),
    "Homme-lézard brigand": (m_homme_lezard, 27, (25.0, 5.0), 0),
    "Kobold à bernacles": (m_kobold, 20, (20.0, 6.0), 0),
    "Loup du totem": (m_loup, 19, (58.0, 10.0), 0),
    "Rat géant affamé": (m_rat, 11, (60.0, 14.0), 0),
    "Crapaud des mares": (m_crapaud, 17, (20.0, 12.0), 0),
    "Basilic enchaîné": (m_basilic, 15, (62.0, 14.0), 0),
    "Scarabée de feu": (m_scarabee, 10, (40.0, 22.0), 0),
    "Mille-pattes": (m_mille_pattes, 16, (72.0, 12.0), 0),
    "Veuve noire géante": (m_veuve, 17, (10.0, 16.0), 0),
    "Crabe énorme": (m_crabe, 17, (8.0, 12.0), 0),
    "Molluetuesk": (m_mimique, 17, (25.0, 10.0), 0),
    "Pêcheur des cavernes": (m_pecheur, 17, (40.0, 12.0), 0),
    "Abeille tueuse": (m_abeille, 14, (68.0, 10.0), 9),
    "Méphite de vase": (m_mephite, 14, (15.0, 6.0), 9),
    "Chapardeur des égouts": (m_chapardeur, 15, (15.0, 10.0), 0),
    "Harpie chanteuse": (m_harpie, 21, (8.0, 5.0), 5),
    "Charognard rampant": (m_charognard, 26, (30.0, 6.0), 0),
    "Gardien cobra de pierre": (m_cobra, 27, (12.0, 6.0), 0),
    "Derkomai": (m_derkomai, 25, (36.0, 8.0), 0),
    # alentours du Refuge
    "Loup affamé": (m_loup, 19, (58.0, 10.0), 0),
    "Grinbok le péager": (_gob(arme="baton", habit=(120, 70, 46), extra=_chapeau_peage), 23,
                          (20.0, 6.0), 0),
    "Grunk le cousin": (_gob(arme="baton", peau=(100, 150, 64), habit=(96, 86, 70),
                             extra=_casserole), 26, (20.0, 6.0), 0),
    # imprévus
    "Coffre affamé": (m_mimique, 17, (25.0, 10.0), 0),
    "Brigand maladroit": (m_brigand, 27, (15.0, 5.0), 0),
    "Chauve-souris affolée": (m_chauve_souris, 13, (8.0, 10.0), 9),
}
