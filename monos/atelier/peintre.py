# -*- coding: utf-8 -*-
"""Peintre hors ligne des vues à la première personne (pixel art) de La Tour de Cendre.

Les images sont calculées ici, une fois pour toutes (perspective, textures, lumière des
torches, sur-échantillonnage), puis enregistrées en petits fichiers que le jeu n'a plus qu'à
afficher : rien de lourd à calculer sur l'iPhone.
"""
import math
import struct
import zlib

L, H = 55, 28


# ----------------------------------------------------------------------------- bruit
def hachage(x, y, z=0, g=0):
    n = (x * 374761393 + y * 668265263 + z * 2246822519 + g * 3266489917) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def lisse(t):
    return t * t * (3 - 2 * t)


def bruit2(x, y, g=0):
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = lisse(x - xi), lisse(y - yi)
    a, b = hachage(xi, yi, 0, g), hachage(xi + 1, yi, 0, g)
    c, d = hachage(xi, yi + 1, 0, g), hachage(xi + 1, yi + 1, 0, g)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def bruit3(x, y, z, g=0):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = lisse(x - xi), lisse(y - yi), lisse(z - zi)
    def plan(zz):
        a, b = hachage(xi, yi, zz, g), hachage(xi + 1, yi, zz, g)
        c, d = hachage(xi, yi + 1, zz, g), hachage(xi + 1, yi + 1, zz, g)
        return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy
    p0, p1 = plan(zi), plan(zi + 1)
    return p0 + (p1 - p0) * fz


def fbm2(x, y, g=0, octaves=3):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        s += bruit2(x, y, g + 31 * o) * amp
        tot += amp
        amp *= 0.5
        x, y = x * 2.03, y * 2.03
    return s / tot


def fbm3(x, y, z, g=0, octaves=3):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        s += bruit3(x, y, z, g + 31 * o) * amp
        tot += amp
        amp *= 0.5
        x, y, z = x * 2.03, y * 2.03, z * 2.03
    return s / tot


# ----------------------------------------------------------------------------- couleurs
def mel(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def mul(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def hexa(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


# ----------------------------------------------------------------------------- monde
class Lumiere(object):
    def __init__(self, x, y, z, couleur, puissance=1.0, portee=1.5):
        self.x, self.y, self.z = x, y, z
        self.c = couleur
        self.p = puissance
        self.r2 = portee * portee


class Monde(object):
    """Une image : caméra à l'origine, regard vers +Z, Y vers le haut."""

    def __init__(self, l=L, h=H, horizon=0.5, focale=None, ss=3, exposition=1.0):
        self.l, self.h, self.ss = l, h, ss
        self.exposition = exposition
        self.cx = l / 2.0
        self.cy = h * horizon
        self.f = focale or l / 2.0
        self.lumieres = []
        self.ambiance = (0.025, 0.025, 0.03)
        self.px = [[(0.0, 0.0, 0.0)] * l for _ in range(h)]
        self.zb = [[1e9] * l for _ in range(h)]
        self.eclats = []

    def lumiere(self, x, y, z, couleur, puissance=1.0, portee=1.5):
        self.lumieres.append(Lumiere(x, y, z, couleur, puissance, portee))

    def eclairage(self, X, Y, Z, n=None):
        r, g, b = self.ambiance
        for li in self.lumieres:
            lx, ly, lz = li.x - X, li.y - Y, li.z - Z
            d2 = lx * lx + ly * ly + lz * lz
            k = li.p / (1.0 + d2 / li.r2)
            if n is not None:
                d = math.sqrt(d2) or 1e-6
                k *= 0.25 + 0.75 * max(0.0, (n[0] * lx + n[1] * ly + n[2] * lz) / d)
            r += li.c[0] * k
            g += li.c[1] * k
            b += li.c[2] * k
        return (r, g, b)

    def eclairer(self, albedo, X, Y, Z, facteur=1.0, n=None):
        lr, lg, lb = self.eclairage(X, Y, Z, n)
        return (albedo[0] * lr * facteur, albedo[1] * lg * facteur, albedo[2] * lb * facteur)

    # -- passe de décor : surface(dx, dy, ps) -> (couleur finale, z)
    def decor(self, surface):
        ss = self.ss
        for py in range(self.h):
            for px in range(self.l):
                r = g = b = 0.0
                zmin = 1e9
                for sy in range(ss):
                    for sx in range(ss):
                        dx = (px + (sx + 0.5) / ss - self.cx) / self.f
                        dy = (self.cy - (py + (sy + 0.5) / ss)) / self.f
                        c, z = surface(dx, dy, px, py)
                        r += c[0]
                        g += c[1]
                        b += c[2]
                        zmin = min(zmin, z)
                n = ss * ss
                self.px[py][px] = (r / n, g / n, b / n)
                self.zb[py][px] = zmin

    # -- passe 2D (extérieurs) : peint(u, v, px, py) -> couleur, u et v dans [0, 1]
    def peinture(self, peint, z=50.0):
        ss = self.ss
        for py in range(self.h):
            for px in range(self.l):
                r = g = b = 0.0
                for sy in range(ss):
                    for sx in range(ss):
                        u = (px + (sx + 0.5) / ss) / self.l
                        v = (py + (sy + 0.5) / ss) / self.h
                        c = peint(u, v, px, py)
                        r += c[0]
                        g += c[1]
                        b += c[2]
                n = ss * ss
                self.px[py][px] = (r / n, g / n, b / n)
                self.zb[py][px] = z

    # -- projection
    def ecran(self, X, Y, Z):
        return self.cx + X / Z * self.f, self.cy - Y / Z * self.f

    def sprite(self, X, Ybas, Z, larg, haut, motif, emissif=False, eclat=None, contour=0.0,
               normale=(0.0, 0.0, -1.0)):
        """Panneau face caméra, pied en (X, Ybas, Z). motif(u, v) -> couleur, (r, g, b, alpha)
        ou None (transparent). contour : assombrit le décor tout autour (lisibilité)."""
        x0, y0 = self.ecran(X - larg / 2.0, Ybas + haut, Z)
        x1, y1 = self.ecran(X + larg / 2.0, Ybas, Z)
        ss = self.ss
        couverts = set()
        for py in range(max(0, int(math.floor(y0))), min(self.h, int(math.ceil(y1)))):
            for px in range(max(0, int(math.floor(x0))), min(self.l, int(math.ceil(x1)))):
                if Z >= self.zb[py][px] + 0.02:
                    continue
                r = g = b = 0.0
                alpha = 0.0
                for sy in range(ss):
                    for sx in range(ss):
                        u = (px + (sx + 0.5) / ss - x0) / (x1 - x0)
                        v = (py + (sy + 0.5) / ss - y0) / (y1 - y0)
                        if not (0 <= u < 1 and 0 <= v < 1):
                            continue
                        c = motif(u, v)
                        if c is None:
                            continue
                        a = c[3] if len(c) > 3 else 1.0
                        if not emissif:
                            c = self.eclairer(c, X + (u - 0.5) * larg, Ybas + (1 - v) * haut, Z,
                                              n=normale)
                        r += c[0] * a
                        g += c[1] * a
                        b += c[2] * a
                        alpha += a
                if alpha:
                    t = alpha / float(ss * ss)
                    c = (r / alpha, g / alpha, b / alpha)
                    self.px[py][px] = mel(self.px[py][px], c, t)
                    if t > 0.5:
                        self.zb[py][px] = Z
                        couverts.add((px, py))
        if contour:
            for (px, py) in couverts:
                for qx, qy in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
                    if (qx, qy) not in couverts and 0 <= qx < self.l and 0 <= qy < self.h and (
                            self.zb[qy][qx] > Z + 0.05):
                        self.px[qy][qx] = mul(self.px[qy][qx], 1 - contour)
        if eclat:
            cx, cy = self.ecran(X, Ybas + haut / 2.0, Z)
            self.eclats.append((cx, cy) + tuple(eclat))

    def lueurs(self):
        """Halos lumineux (flammes, cristaux, lune) ajoutés en fin de peinture."""
        for (cx, cy, couleur, rayon) in self.eclats:
            for py in range(max(0, int(cy - rayon - 1)), min(self.h, int(cy + rayon + 2))):
                for px in range(max(0, int(cx - rayon - 1)), min(self.l, int(cx + rayon + 2))):
                    d = math.hypot(px + 0.5 - cx, (py + 0.5 - cy))
                    if d < rayon:
                        k = (1 - d / rayon) ** 2
                        self.px[py][px] = add(self.px[py][px], mul(couleur, k))

    def finir(self):
        self.lueurs()
        img = []
        e = self.exposition
        for ligne in self.px:
            img.append([tuple(ton(v * e) for v in c) for c in ligne])
        return img


def ton(v):
    """Compresse les hautes lumières (évite les aplats brûlés près des torches)."""
    x = (max(0.0, v) / 255.0) ** 0.84  # éclaircit les ombres (écran de téléphone)
    if x > 0.72:
        x = 0.72 + 0.28 * (1 - math.exp(-(x - 0.72) / 0.28))
    return int(round(min(1.0, x) * 255))


# ----------------------------------------------------------------------------- géométrie
def boite(dx, dy, a, sol, plafond, fond):
    """Couloir rectangulaire : murs en X = ±a, sol en Y = -sol, plafond en Y = +plafond."""
    t, s = 1e9, None
    if dx:
        tw = a / abs(dx)
        if tw < t:
            t, s = tw, "mur"
    if dy < 0:
        tf = sol / -dy
        if tf < t:
            t, s = tf, "sol"
    elif dy > 0:
        tc = plafond / dy
        if tc < t:
            t, s = tc, "plafond"
    if t > fond:
        t, s = fond, "fond"
    return s, dx * t, dy * t, t


def tunnel(dx, dy, a, b, yc, sol, bosses, g, fond):
    """Tunnel de roche à section elliptique (centre Y = yc), sol plat en Y = -sol."""
    A = dx * dx / (a * a) + dy * dy / (b * b)
    B = -2.0 * dy * yc / (b * b)
    C = yc * yc / (b * b) - 1.0
    t = (-B + math.sqrt(max(0.0, B * B - 4 * A * C))) / (2 * A)
    X, Y = dx * t, dy * t
    n = fbm3(X * 1.7, Y * 1.7, t * 0.8, g, 3)
    t *= 1 + bosses * (n - 0.5) * 2
    s = "roche"
    if dy < 0:
        tf = sol / -dy
        if tf < t:
            t, s = tf, "sol"
    if t > fond:
        t, s = fond, "fond"
    return s, dx * t, dy * t, t


def normer(x, y, z):
    d = math.sqrt(x * x + y * y + z * z) or 1e-9
    return (x / d, y / d, z / d)


def bosselage(n, X, Y, Z, g, freq=2.0, force=0.5):
    """Normale perturbée par le relief d'un bruit (roche bosselée) ; renvoie aussi le bruit."""
    e = 0.05
    f0 = fbm3(X * freq, Y * freq, Z * freq, g, 2)
    gx = (fbm3((X + e) * freq, Y * freq, Z * freq, g, 2) - f0) / e
    gy = (fbm3(X * freq, (Y + e) * freq, Z * freq, g, 2) - f0) / e
    gz = (fbm3(X * freq, Y * freq, (Z + e) * freq, g, 2) - f0) / e
    return normer(n[0] - force * gx, n[1] - force * gy, n[2] - force * gz), f0


def galerie(dx, dy, a, sol, plaf, fond, g, rugosite=0.3):
    """Galerie de roche : sol plat, parois et voûte irrégulières (bruit le long de Z)."""
    t, s = 1e9, None
    if dx:
        tw = a / abs(dx)
        for _ in range(4):
            aa = a * (1 + rugosite * (fbm2(tw * 0.8, dy * tw * 1.4, g) - 0.5) * 2)
            tw = aa / abs(dx)
        if tw < t:
            t, s = tw, "mur"
    if dy < 0:
        tf = sol / -dy
        if tf < t:
            t, s = tf, "sol"
    elif dy > 0:
        tc = plaf / dy
        for _ in range(4):
            hh = plaf * (1 + rugosite * 0.8 * (fbm2(dx * tc * 1.3, tc * 0.9, g + 50) - 0.5) * 2)
            tc = hh / dy
        if tc < t:
            t, s = tc, "plafond"
    if t > fond:
        t, s = fond, "fond"
    return s, dx * t, dy * t, t


# ----------------------------------------------------------------------------- matières
def briques(u, v, pu, pv, base, joint, lb=0.55, hb=0.25, g=0, ecart=0.32):
    r = math.floor(v / hb)
    uu = u / lb + 0.5 * (r & 1)
    c = math.floor(uu)
    var = 1 - ecart / 2 + ecart * hachage(c, r, 0, g)
    coul = mul(base, var)
    fu, fv = (uu - c) * lb, (v / hb - r) * hb
    if hb / pv >= 2.0 and fv < pv * 0.9:
        return joint
    if lb / pu >= 2.0 and fu < pu * 0.9:
        return joint
    if hb / pv < 2.0:
        coul = mel(coul, joint, 0.35)
    elif lb / pu < 2.0:
        coul = mel(coul, joint, 0.18)
    grain = 0.92 + 0.16 * hachage(int(math.floor(u * 14)), int(math.floor(v * 14)), 0, g + 7)
    return mul(coul, grain)


def roche(X, Y, Z, base, g=0, contraste=0.5):
    n = fbm3(X * 2.1, Y * 2.1, Z * 2.1, g, 3)
    k = 1 - contraste / 2 + contraste * n
    fissure = bruit3(X * 5.0, Y * 5.0, Z * 5.0, g + 3)
    if abs(fissure - 0.5) < 0.035:
        k *= 0.55
    return mul(base, k)


def planches(u, v, pu, base, sombre, larg=0.17, g=0):
    i = math.floor(u / larg)
    fu = u / larg - i
    var = 0.85 + 0.3 * hachage(i, 0, 0, g)
    if larg / pu >= 2.0 and fu < 0.12:
        return sombre
    veine = 0.9 + 0.2 * bruit2(u * 3, v * 22, g + i)
    return mul(base, var * veine)


# ----------------------------------------------------------------------------- motifs
def motif_carte(lignes, palette):
    """Sprite dessiné à la main : une chaîne par ligne, '.' = transparent."""
    h, l = len(lignes), max(len(x) for x in lignes)
    def motif(u, v):
        ch = lignes[int(v * h)]
        x = int(u * l)
        if x >= len(ch) or ch[x] == ".":
            return None
        return palette[ch[x]]
    return motif


def flamme(u, v):
    # goutte de feu : large en bas, pointue en haut
    x = (u - 0.5) * 2
    w = 0.95 * math.sin(min(1.0, v * 1.25) * math.pi * 0.62 + 0.12)
    if abs(x) > w or v < 0.05:
        return None
    coeur = 1 - abs(x) / max(w, 1e-3)
    if v > 0.55 and coeur > 0.45:
        return (255, 245, 190)
    if coeur > 0.35:
        return (255, 190, 70)
    return (230, 95, 25)


def torche_support(u, v):
    if 0.38 < u < 0.62:
        return (60, 45, 35) if v > 0.25 else (90, 60, 35)
    if v < 0.25 and 0.2 < u < 0.8:
        return (70, 70, 75)
    return None


# ----------------------------------------------------------------------------- objets 3D
# Chaque fonction inter_*(dx, dy) renvoie (t, normale, X, Y, Z, info) ou None : le rayon
# (dx, dy, 1) partant de l'œil touche-t-il l'objet, et où ?

def inter_boite(dx, dy, b):
    x0, x1, y0, y1, z0, z1 = b
    tmin, tmax, face = 0.0, 1e9, None
    for d, a0, a1, nom in ((dx, x0, x1, "x"), (dy, y0, y1, "y"), (1.0, z0, z1, "z")):
        if abs(d) < 1e-9:
            if not (a0 <= 0 <= a1):
                return None
            continue
        t0, t1 = a0 / d, a1 / d
        if t0 > t1:
            t0, t1 = t1, t0
        if t0 > tmin:
            tmin, face = t0, nom
        tmax = min(tmax, t1)
        if tmin > tmax:
            return None
    if face is None:
        return None
    X, Y, Z = dx * tmin, dy * tmin, tmin
    n = {"x": (-1.0 if dx > 0 else 1.0, 0.0, 0.0), "y": (0.0, -1.0 if dy > 0 else 1.0, 0.0),
         "z": (0.0, 0.0, -1.0)}[face]
    # coordonnées locales 0..1 sur la face touchée
    u = (X - x0) / (x1 - x0) if face != "x" else (Z - z0) / (z1 - z0)
    v = (y1 - Y) / (y1 - y0) if face != "y" else (Z - z0) / (z1 - z0)
    return tmin, n, X, Y, Z, (face, u, v)


def inter_cylindre(dx, dy, cx, cz, r, y0, y1, profil=None):
    """Cylindre vertical (axe Y) ; profil(v) multiplie le rayon (v = 0 en bas, 1 en haut)."""
    rmax = r * (max(profil(k / 8.0) for k in range(9)) if profil else 1.0)
    A = dx * dx + 1.0
    B = dx * cx + cz
    C = cx * cx + cz * cz - rmax * rmax
    disc = B * B - A * C
    if disc < 0:
        return None
    s = math.sqrt(disc)
    meilleur = None
    for t in ((B - s) / A, (B + s) / A):
        if t <= 0:
            continue
        Y = dy * t
        if y0 <= Y <= y1:
            if profil:
                # affine : on cherche le rayon réel à cette hauteur (2 itérations)
                for _ in range(3):
                    v = (dy * t - y0) / (y1 - y0)
                    rr = r * profil(max(0.0, min(1.0, v)))
                    C2 = cx * cx + cz * cz - rr * rr
                    d2 = B * B - A * C2
                    if d2 < 0:
                        t = None
                        break
                    t = (B - math.sqrt(d2)) / A
                    if t <= 0:
                        t = None
                        break
                if t is None:
                    continue
                Y = dy * t
                if not y0 <= Y <= y1:
                    continue
            X, Z = dx * t, t
            n = normer(X - cx, 0.0, Z - cz)
            ang = math.atan2(X - cx, -(Z - cz))
            meilleur = (t, n, X, Y, Z, ("cote", 0.5 + ang / math.pi, (y1 - Y) / (y1 - y0)))
            break
    if dy < 0:  # dessus (vu d'au-dessus)
        t = y1 / dy
        if t > 0 and (meilleur is None or t < meilleur[0]):
            X, Z = dx * t, t
            rr = r * (profil(1.0) if profil else 1.0)
            if (X - cx) ** 2 + (Z - cz) ** 2 <= rr * rr:
                meilleur = (t, (0.0, 1.0, 0.0), X, y1, Z, ("dessus", (X - cx) / rr, (Z - cz) / rr))
    return meilleur


def inter_ellipsoide(dx, dy, cx, cy, cz, rx, ry, rz, ymin=-1e9):
    ax, ay, az = dx / rx, dy / ry, 1.0 / rz
    ox, oy, oz = -cx / rx, -cy / ry, -cz / rz
    A = ax * ax + ay * ay + az * az
    B = 2 * (ax * ox + ay * oy + az * oz)
    C = ox * ox + oy * oy + oz * oz - 1
    disc = B * B - 4 * A * C
    if disc < 0:
        return None
    s = math.sqrt(disc)
    for t in ((-B - s) / (2 * A), (-B + s) / (2 * A)):
        if t <= 0:
            continue
        X, Y, Z = dx * t, dy * t, t
        if Y < ymin:
            continue
        n = normer((X - cx) / (rx * rx), (Y - cy) / (ry * ry), (Z - cz) / (rz * rz))
        return t, n, X, Y, Z, ("sphere", (X - cx) / rx, (Y - cy) / ry)
    return None


def inter_cone(dx, dy, cx, cz, r, y0, h):
    """Cône vertical, base de rayon r en y0, pointe en y0 + h."""
    ya = y0 + h
    k = r / h
    A = dx * dx + 1 - k * k * dy * dy
    B = -2 * dx * cx - 2 * cz + 2 * k * k * ya * dy
    C = cx * cx + cz * cz - k * k * ya * ya
    if abs(A) < 1e-9:
        return None
    disc = B * B - 4 * A * C
    if disc < 0:
        return None
    s = math.sqrt(disc)
    for t in sorted(((-B - s) / (2 * A), (-B + s) / (2 * A))):
        if t <= 0:
            continue
        X, Y, Z = dx * t, dy * t, t
        if y0 <= Y <= ya:
            n = normer(X - cx, k * k * (ya - Y), Z - cz)
            return t, n, X, Y, Z, ("cone", math.atan2(X - cx, -(Z - cz)), (ya - Y) / h)
    return None


def _monde_objet(self, bb, inter, matiere, emissif=False, contour=0.0):
    """Dessine un objet 3D : bb = (x0, x1, y0, y1, z0, z1) l'enveloppe, pour le cadrage.
    matiere(info, X, Y, Z, n) -> couleur (albédo, ou finale si emissif) ou None."""
    x0w, x1w, y0w, y1w, z0w, z1w = bb
    pts = [self.ecran(x, y, max(z, 0.08)) for x in (x0w, x1w) for y in (y0w, y1w)
           for z in (z0w, z1w)]
    px0 = max(0, int(math.floor(min(p[0] for p in pts))))
    px1 = min(self.l, int(math.ceil(max(p[0] for p in pts))) + 1)
    py0 = max(0, int(math.floor(min(p[1] for p in pts))))
    py1 = min(self.h, int(math.ceil(max(p[1] for p in pts))) + 1)
    ss = self.ss
    couverts = set()
    for py in range(py0, py1):
        for px in range(px0, px1):
            r = g = b = 0.0
            n = 0
            tmin = 1e9
            for sy in range(ss):
                for sx in range(ss):
                    dx = (px + (sx + 0.5) / ss - self.cx) / self.f
                    dy = (self.cy - (py + (sy + 0.5) / ss)) / self.f
                    h = inter(dx, dy)
                    if h is None:
                        continue
                    t, nrm, X, Y, Z, info = h
                    if t >= self.zb[py][px] + 0.03:
                        continue
                    c = matiere(info, X, Y, Z, nrm)
                    if c is None:
                        continue
                    if not emissif:
                        c = self.eclairer(c, X, Y, Z, 1.0, nrm)
                    r += c[0]
                    g += c[1]
                    b += c[2]
                    n += 1
                    tmin = min(tmin, t)
            if n:
                t_cov = n / float(ss * ss)
                self.px[py][px] = mel(self.px[py][px], (r / n, g / n, b / n), t_cov)
                if t_cov > 0.45:
                    self.zb[py][px] = tmin
                    couverts.add((px, py))
    if contour:
        for (px, py) in couverts:
            for qx, qy in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
                if (qx, qy) not in couverts and 0 <= qx < self.l and 0 <= qy < self.h:
                    self.px[qy][qx] = mul(self.px[qy][qx], 1 - contour)
    return couverts


Monde.objet = _monde_objet
