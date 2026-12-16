# -*- coding: utf-8 -*-
"""Bases des décors : pièces, couloirs, galeries, intérieurs de bois, extérieurs.

Chaque base renvoie la fonction surface(dx, dy, px, py) -> (couleur, profondeur) que
Monde.decor() appelle pour chaque rayon. Les matières sont choisies par nom.
"""
import math

from peintre import (Monde, briques, planches, hachage, bruit2, fbm2, fbm3, mel, mul, add,
                     normer, bosselage, galerie)

CHAUD = (1.0, 0.7, 0.42)
HEROS = (0.9, 0.74, 0.54)
NUIT = (0.035, 0.038, 0.05)

PIERRE = (134, 126, 114)
GRES = (150, 128, 100)
ROUGE = (150, 70, 58)
TERRE = (112, 90, 66)
BOIS = (128, 84, 48)
ROCHE = (128, 114, 100)


def nouveau(horizon=0.46, exposition=1.2, ss=4, ambiance=NUIT, torche=True):
    m = Monde(horizon=horizon, ss=ss, exposition=exposition)
    m.ambiance = ambiance
    if torche:
        m.lumiere(0.35, 0.2, -0.5, HEROS, 1.6, 2.4)
    return m


# ----------------------------------------------------------------------------- matières
def grain(c, X, Y, Z, g, force=0.12):
    return mul(c, 1 - force + 2 * force * hachage(int(math.floor(X * 13)),
                                                   int(math.floor(Y * 13)),
                                                   int(math.floor(Z * 13)), g))


def mat_mur(nom, u, v, pu, pv, g, c=None, X=0.0, Y=0.0, Z=0.0):
    """u : le long du mur, v : hauteur depuis le sol."""
    if nom == "briques":
        return briques(u, v, pu, pv, c or PIERRE, (42, 38, 34), g=g)
    if nom == "blocs":
        return briques(u, v, pu, pv, c or PIERRE, (44, 40, 36), lb=0.85, hb=0.42, g=g)
    if nom == "rouge":
        return briques(u, v, pu, pv, c or ROUGE, (50, 26, 22), lb=0.9, hb=0.45, g=g, ecart=0.2)
    if nom == "fresque":
        base = briques(u, v, pu, pv, c or GRES, (60, 48, 38), lb=0.9, hb=0.45, g=g, ecart=0.15)
        if 0.75 < v < 1.25:  # frise peinte : serpents ondulants
            onde = math.sin(u * 5.0) * 0.13 + 1.0
            if abs(v - onde) < 0.07:
                return mel(base, (60, 120, 70), 0.75)
            if abs(v - 0.8) < 0.025 or abs(v - 1.2) < 0.025:
                return mel(base, (150, 50, 40), 0.7)
            return mel(base, (190, 160, 110), 0.25)
        return base
    if nom == "taille":  # roche taillée à la hâte
        n = fbm3(X * 2.2, Y * 2.2, Z * 2.2, g, 3)
        k = 0.72 + 0.5 * n
        if abs(math.sin(u * 9.0 + v * 3.0) * 0.5 + 0.5 - n) < 0.035:
            k *= 0.7  # traces d'outils
        return mul(c or (126, 116, 104), k)
    if nom == "terre":
        n = fbm3(X * 2.5, Y * 2.5, Z * 2.5, g, 3)
        k = 0.7 + 0.55 * n
        if hachage(int(u * 9), int(v * 9), 0, g) > 0.95:
            return mul((150, 140, 125), k)  # caillou
        return mul(c or TERRE, k)
    if nom == "planches":
        return planches(u, v, pu, c or BOIS, (44, 28, 16), larg=0.22, g=g)
    if nom == "chair":  # nervures de chair pétrifiée
        n = fbm3(X * 2, Y * 2, Z * 2, g, 2)
        nerv = abs(math.sin(u * 6.0 + n * 2.0))
        base = c or (120, 86, 120)
        return mul(base, 0.55 + 0.6 * nerv * (0.7 + 0.5 * n))
    if nom == "cristal":
        n = bruit2(u * 4, v * 4, g)
        return mul(c or (210, 214, 222), 0.75 + 0.35 * n)
    return briques(u, v, pu, pv, c or PIERRE, (42, 38, 34), g=g)


def mat_sol(nom, X, Z, pu, pv, g, c=None):
    if nom == "dalles":
        return briques(X + 7.3, Z, pu, pv, c or (116, 108, 98), (34, 31, 28),
                       lb=0.62, hb=0.62, g=g, ecart=0.25)
    if nom == "geometrique":
        i, j = math.floor(X / 0.35), math.floor(Z / 0.35)
        fx, fz = X / 0.35 - i, Z / 0.35 - j
        tri = (fx > fz) ^ ((i + j) & 1 == 1)
        base = c or (140, 120, 90)
        return mul(base, 1.0 if tri else 0.62)
    if nom == "stries":
        base = c or (112, 104, 94)
        return mul(base, 0.7 + 0.35 * (math.sin(Z * 30.0) > 0))
    if nom == "planches":
        return planches(X + 3.0, Z, pu, c or (120, 82, 50), (40, 26, 16), larg=0.25, g=g)
    if nom == "paille":
        n = bruit2(X * 18, Z * 4, g)
        return mul(c or (176, 146, 80), 0.6 + 0.55 * n)
    if nom == "boue":
        n = fbm2(X * 3, Z * 3, g)
        k = 0.65 + 0.5 * n
        if n > 0.62:
            return mul((70, 64, 50), 1.2)  # flaque luisante
        return mul(c or (84, 70, 52), k)
    if nom == "fumier":
        n = fbm2(X * 5, Z * 5, g)
        return mul(c or (88, 72, 40), 0.55 + 0.6 * n)
    if nom == "cristal":
        n = bruit2(X * 3, Z * 3, g)
        return mul(c or (220, 224, 230), 0.8 + 0.3 * n)
    if nom == "or":
        n = hachage(int(math.floor(X * 16)), int(math.floor(Z * 16)), 0, g)
        return (230, 190, 70) if n > 0.4 else (170, 130, 40)
    if nom == "gravats":
        n = fbm2(X * 4, Z * 4, g)
        k = 0.6 + 0.6 * n
        if hachage(int(math.floor(X * 6)), int(math.floor(Z * 6)), 0, g) > 0.8:
            k *= 1.25
        return mul(c or (110, 100, 88), k)
    # terre battue
    n = fbm2(X * 2.5, Z * 2.5, g)
    c = mul(c or (100, 86, 70), 0.72 + 0.5 * n)
    if hachage(int(math.floor(X * 7)), int(math.floor(Z * 7)), 0, g) > 0.92:
        c = mul(c, 1.3)
    return c


def mat_plafond(nom, X, Z, pu, pv, g, c=None):
    if nom == "poutres":
        if (Z % 1.2) < 0.22:
            return mul(c or BOIS, 0.8)
        return planches(X + 4.0, Z, pu, mul(c or BOIS, 0.75), (30, 20, 12), larg=0.3, g=g)
    if nom == "roche" or nom == "terre":
        n = fbm2(X * 2.5, Z * 2.5, g)
        return mul(c or (100, 90, 80), 0.6 + 0.5 * n)
    if nom == "fresque":
        n = math.sin(X * 3.0) * math.sin(Z * 2.0)
        return mel(c or (150, 125, 95), (70, 110, 120), 0.3 + 0.3 * n)
    return briques(X + 3.1, Z, pu, pv, c or (94, 88, 82), (40, 36, 32), lb=0.7, hb=0.5, g=g)


# ----------------------------------------------------------------------------- géométrie
def inter_piece(dx, dy, a, sol, plaf, fond, pente=0.0, ronde=0.0):
    """Pièce rectangulaire (ou ronde si ronde > 0 : rayon), sol en pente éventuelle."""
    t, s = 1e9, None
    if ronde:
        # mur cylindrique de rayon R centré en (0, R*0.85) : on est près du bord
        cz = ronde * 0.82
        A = dx * dx + 1.0
        B = cz
        C = cz * cz - ronde * ronde
        disc = B * B - A * C
        tw = (B + math.sqrt(max(0.0, disc))) / A
        if tw < t:
            t, s = tw, "mur"
    elif dx:
        tw = a / abs(dx)
        if tw < t:
            t, s = tw, "mur"
    if dy + pente < 0:
        tf = sol / -(dy + pente)
        if tf < t:
            t, s = tf, "sol"
    if dy + pente > 0:
        tc = plaf / (dy + pente)
        if tc < t:
            t, s = tc, "plafond"
    if not ronde and t > fond:
        t, s = fond, "fond"
    return s, dx * t, dy * t, t


def piece(m, a=1.25, sol=1.0, plaf=1.3, fond=7.0, murs="blocs", sol_mat="dalles",
          plafond="pierre", fond_mat=None, c_murs=None, c_sol=None, c_plafond=None,
          pente=0.0, ronde=0.0, g=1, fond_fn=None, sol_fn=None, mur_fn=None,
          plafond_fn=None):
    """Fonction surface d'une pièce ou d'un couloir taillé dans la pierre.
    fond_fn(X, v, ps) -> couleur ou None : ce qui est dessiné sur le mur du fond."""
    def surface(dx, dy, px, py):
        s, X, Y, Z = inter_piece(dx, dy, a, sol, plaf, fond, pente, ronde)
        ps = Z / (m.f * m.ss)
        Ysol = -sol - pente * Z
        if s == "mur":
            if ronde:
                ang = math.atan2(X, Z - ronde * 0.82)  # 0 : droit devant
                u = ang * ronde
                n = normer(-X, 0.0, ronde * 0.82 - Z)
            else:
                u = Z
                n = (1.0, 0.0, 0.0) if X < 0 else (-1.0, 0.0, 0.0)
            v = Y - Ysol
            pu = Z * Z / (max(0.3, abs(X)) * m.f * m.ss) if not ronde else ps
            c = mur_fn(X, Y, Z, u, v, pu, ps) if mur_fn else None
            if c is None:
                c = mat_mur(murs, u, v, pu, ps, g + (0 if X < 0 else 1), c_murs, X, Y, Z)
            elif len(c) == 4:
                return c[:3], Z
            return m.eclairer(c, X, Y, Z, 1.0, n), Z
        if s == "sol":
            pv = Z * Z / (sol * m.f * m.ss)
            c = sol_fn(X, Z, ps, pv) if sol_fn else None
            if c is None:
                c = mat_sol(sol_mat, X, Z, ps, pv, g + 4, c_sol)
            elif len(c) == 4:  # (r, g, b, 'e') : émissif
                return c[:3], Z
            return m.eclairer(c, X, Y, Z, 1.0, (0.0, 1.0, 0.0)), Z
        if s == "plafond":
            pv = Z * Z / (plaf * m.f * m.ss)
            c = plafond_fn(X, Z, ps, pv) if plafond_fn else None
            if c is None:
                c = mat_plafond(plafond, X, Z, ps, pv, g + 5, c_plafond)
            elif len(c) == 4:
                return c[:3], Z
            return m.eclairer(c, X, Y, Z, 1.0, (0.0, -1.0, 0.0)), Z
        v = Y - Ysol
        c = fond_fn(X, v, ps) if fond_fn else None
        if c is None:
            if fond_mat == "noir":
                return (2, 2, 3), Z
            c = mat_mur(murs, X + 2.0, v, ps, ps, g + 6, c_murs, X, Y, Z)
        elif len(c) == 4:
            return c[:3], Z
        return m.eclairer(c, X, Y, Z, 1.0, (0.0, 0.0, -1.0)), Z
    return surface


def caverne(m, a=1.35, sol=1.0, plaf=1.25, fond=9.0, roche=ROCHE, terre=(98, 86, 72),
            g=5, rugosite=0.3, sol_fn=None, sol_mat=None, mur_fn=None):
    """Galerie de roche : sol plat, parois bosselées."""
    def surface(dx, dy, px, py):
        s, X, Y, Z = galerie(dx, dy, a, sol, plaf, fond, g, rugosite)
        if s == "fond":
            return (3, 3, 4), Z
        if s == "sol":
            if sol_fn:
                r = sol_fn(dx, dy, X, Y, Z)
                if r is not None:
                    return r
            if sol_mat:
                c = mat_sol(sol_mat, X, Z, Z / (m.f * m.ss), Z * Z / (sol * m.f * m.ss), g + 2)
                return m.eclairer(c, X, Y, Z, 1.0, (0.0, 1.0, 0.0)), Z
            n, bz = bosselage((0.0, 1.0, 0.0), X, Y, Z, g + 2, 3.0, 0.3)
            c = mul(terre, 0.7 + 0.55 * bz)
            if hachage(int(math.floor(X * 7)), int(math.floor(Z * 7)), 0, g) > 0.9:
                c = mul(roche, 1.1)
            return m.eclairer(c, X, Y, Z, 1.0, n), Z
        n0 = (0.0, -1.0, 0.0) if s == "plafond" else ((1.0, 0.0, 0.0) if X < 0 else
                                                       (-1.0, 0.0, 0.0))
        n, bz = bosselage(n0, X, Y, Z, g, 1.8, 0.6)
        c = mur_fn(X, Y, Z, bz) if mur_fn else None
        if c is None:
            c = mul(roche, 0.62 + 0.62 * bz)
            if abs(bruit2(X * 3 + Z * 2, Y * 5, g + 9) - 0.5) < 0.025:
                c = mul(c, 0.5)
        elif len(c) == 4:
            return c[:3], Z
        return m.eclairer(c, X, Y, Z, 1.0, n), Z
    return surface


def eau_reflets(m, base, hauteur, profondeur_eau=(18, 40, 48), ondes=1.0):
    """Ajoute une surface d'eau en Y = -hauteur qui reflète la fonction base."""
    def surface(dx, dy, px, py):
        if dy < 0:
            tf = hauteur / -dy
            c, Z = base(dx, dy, px, py)
            if tf < Z:
                Xe, Ze = dx * tf, tf
                ond = ondes * (0.03 * math.sin(Ze * 6.0 + Xe * 2.0) +
                               0.018 * math.sin(Xe * 13 - Ze * 4))
                refl, _ = base(dx, -dy + ond, px, py)
                fres = 0.4 + 0.45 * (1 - min(1.0, -dy * 2.4))
                fond_eau = m.eclairer(profondeur_eau, Xe, -hauteur, Ze)
                c = mel(fond_eau, refl, fres)
                if math.sin(Ze * 9.0 + math.sin(Xe * 3.0) * 2) > 0.93:
                    c = mul(c, 1.35)
                return c, Ze
        return base(dx, dy, px, py)
    return surface


# ----------------------------------------------------------------------------- extérieurs
CIELS = {
    "nuit": ((8, 10, 34), (52, 40, 86)),
    "crepuscule": ((40, 30, 70), (220, 120, 80)),
    "aube": ((70, 90, 140), (240, 190, 150)),
    "gris": ((110, 116, 128), (168, 170, 172)),
    "jour": ((80, 130, 200), (190, 215, 235)),
}


def ciel(nom, u, v, px, py, horizon, lune=None, etoiles=True):
    haut, bas = CIELS[nom]
    c = mel(haut, bas, min(1.0, max(0.0, v / horizon)))
    if nom in ("nuit", "crepuscule") and etoiles and hachage(px, py, 0, 77) > 0.965:
        c = add(c, mul((200, 200, 230), hachage(px, py, 1, 77) * (1 - v / horizon)))
    if lune:
        lu, lv, r = lune
        d = math.hypot((u - lu) * 55 / 28.0, v - lv)
        if d < r:
            c = mul((240, 236, 205), 0.92 + 0.08 * bruit2(u * 60, v * 60, 3))
    if nom == "gris":
        n = fbm2(u * 4, v * 8, 31)
        c = mel(c, (150, 152, 158), 0.4 * n)
    return c


def collines(u, v, base, amplitude, freq, g, couleur, brume=None):
    """Silhouette de collines : renvoie la couleur si (u, v) est sous la crête, sinon None."""
    crete = base - amplitude * fbm2(u * freq, 0.5, g)
    if v > crete:
        c = couleur
        if brume:
            c = mel(c, brume, 0.35)
        return c
    return None


def herbe(u, v, horizon, g=12, c1=(26, 52, 30), c2=(58, 84, 46)):
    n = fbm2(u * 20, v * 30, g)
    return mel(c1, c2, n)


def paves(u, v, horizon, g=14, c=(120, 112, 100)):
    """Pavés vus en perspective (sol d'une place de village)."""
    p = (v - horizon) + 1e-3
    Z = 0.5 / p
    X = (u - 0.5) * Z * 2.0
    i, j = math.floor(X / 0.5 + 0.5 * (math.floor(Z / 0.35) & 1)), math.floor(Z / 0.35)
    fx = X / 0.5 + 0.5 * (j & 1) - i
    fz = Z / 0.35 - j
    var = 0.8 + 0.4 * hachage(i, j, 0, g)
    if fx < 0.08 or fz < 0.1:
        return mul(c, 0.45)
    return mul(c, var)


# ----------------------------------------------------------------------------- escaliers
def inter_escalier(dx, dy, a, sol, z1, ds, hs, n, montant):
    """Marches entre X = -a et +a, à partir de z1 : descendantes ou montantes.
    Renvoie (genre, X, Y, Z) ou None ; genre = 'marche' (dessus) ou 'contre' (face)."""
    signe = 1.0 if montant else -1.0
    for k in range(1, n + 1):
        zk = z1 + (k - 1) * ds
        h_avant = -sol + signe * (k - 1) * hs
        h_k = -sol + signe * k * hs
        if montant:
            # dessus de la marche précédente (ou du sol) avant d'atteindre la contremarche
            if dy < 0:
                t = h_avant / dy
                if (z1 + (k - 2) * ds if k > 1 else 0) <= t <= zk:
                    if abs(dx * t) <= a:
                        return ("marche", dx * t, h_avant, t) if k > 1 else None
            y = dy * zk
            if h_avant <= y <= h_k and abs(dx * zk) <= a:
                return ("contre", dx * zk, y, zk)
        else:
            y = dy * zk
            if h_k <= y <= h_avant and abs(dx * zk) <= a:
                return ("contre", dx * zk, y, zk)
            if dy < 0:
                t = h_k / dy
                if zk <= t <= zk + ds and abs(dx * t) <= a:
                    return ("marche", dx * t, h_k, t)
    return None


def avec_escalier(m, base, a, sol, z1, ds=0.42, hs=0.12, n=14, montant=False,
                  couleur=(150, 140, 124), noirceur=0.35):
    """Remplace le sol (descente) ou s'ajoute devant le fond (montée) à partir de z1."""
    def surface(dx, dy, px, py):
        c, Z = base(dx, dy, px, py)
        e = inter_escalier(dx, dy, a, sol, z1, ds, hs, n, montant)
        trou = (not montant) and dy < 0 and sol / -dy > z1  # le sol s'arrête en z1
        if e is None:
            if trou and abs(dx * sol / -dy) < a:
                return (3, 3, 4), Z  # la cage d'escalier plonge dans le noir
            return c, Z
        genre, X, Y, Ze = e
        if not trou and Ze > Z:
            return c, Z
        nrm = (0.0, 1.0, 0.0) if genre == "marche" else (0.0, 0.0, -1.0)
        k = 1.15 if genre == "marche" else 0.62
        if genre == "marche" and ((Ze - z1) % ds) < ds * 0.12:
            k = 1.45  # nez de marche éclairé
        col = mul(couleur, k * (0.88 + 0.2 * hachage(int(Ze * 9), int(X * 5), 0, 3)))
        if not montant:
            col = mul(col, math.exp(-max(0.0, -sol - Y) * noirceur))
        return m.eclairer(col, X, Y, Ze, 1.0, nrm), Ze
    return surface


# ----------------------------------------------------------------------------- extérieur 3D
def exterieur(m, ciel_nom="nuit", sol="herbe", horizon_px=None, lune=None, collines_c=None,
              brume=None, loin=40.0, sol_fn=None):
    """Ciel peint, collines lointaines et sol en perspective (herbe, pavés, terre)."""
    hz = m.cy / m.h

    def surface(dx, dy, px, py):
        u, v = (px + 0.5) / m.l, (py + 0.5) / m.h
        if dy < -1e-4:
            t = 1.0 / -dy
            if t < loin:
                X, Z = dx * t, t
                c = sol_fn(X, Z) if sol_fn else None
                if c is None:
                    if sol == "paves":
                        c = mat_sol("dalles", X * 0.8, Z * 0.8, 0.01, 0.01, 21, (128, 120, 108))
                    elif sol == "terre":
                        c = mat_sol("terre", X, Z, 0.01, 0.01, 22, (110, 92, 70))
                    else:
                        n = fbm2(X * 1.5, Z * 1.5, 23)
                        c = mel((34, 62, 34), (70, 100, 52), n)
                        if hachage(int(math.floor(X * 9)), int(math.floor(Z * 9)), 0, 24) > 0.85:
                            c = mul(c, 1.25)
                elif len(c) == 4:
                    return c[:3], Z
                c = m.eclairer(c, X, -1.0, Z, 1.0, (0.0, 1.0, 0.0))
                if brume:
                    c = mel(c, brume, min(1.0, Z / loin) ** 0.8 * 0.85)
                return c, Z
        c = ciel(ciel_nom, u, v, px, py, hz, lune)
        if collines_c:
            for base_v, amp, fr, g, col in collines_c:
                r = collines(u, v, base_v, amp, fr, g, col, brume)
                if r is not None:
                    c = r
        return c, 60.0
    return surface
