# -*- coding: utf-8 -*-
"""Sculpture des monstres en volume, puis rendu en pixel art.

Chaque créature est faite de formes simples (sphères, ellipsoïdes, cônes arrondis, boîtes)
fondues entre elles comme de la pâte à modeler (« distance signée » + union douce). On lance
un rayon par sous-pixel, on éclaire avec la torche (lumière chaude en haut à gauche, contre-jour
froid, occlusion dans les creux), puis on ramène le résultat à de vrais pixels : bords nets,
dégradés en paliers, contour sombre de la couleur voisine.
"""
import math

import numpy as np


def _n(v):
    v = np.asarray(v, dtype=float)
    return v / max(1e-9, np.linalg.norm(v))


def rot(lacet=0.0, tangage=0.0, roulis=0.0):
    """Matrice de rotation (degrés) : lacet autour de Y, tangage autour de X, roulis autour de Z."""
    a, b, c = math.radians(lacet), math.radians(tangage), math.radians(roulis)
    ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return ry @ rx @ rz


# ----------------------------------------------------------------------------- distances
def _longueur(v):
    return np.sqrt(np.sum(v * v, axis=-1))


def d_sphere(p, c, r):
    return _longueur(p - c) - r


def d_ellipsoide(p, c, r, R=None):
    q = p - c
    if R is not None:
        q = q @ R
    q0 = q / r
    k0 = _longueur(q0)
    k1 = _longueur(q0 / r)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def d_cone_rond(p, a, b, r1, r2):
    """Cône arrondi (capsule à rayons différents) de a (rayon r1) à b (rayon r2)."""
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = p - a
    y = pa @ ba
    z = y - l2
    w = pa * l2 - np.outer(y, ba)
    x2 = np.sum(w * w, axis=-1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = math.copysign(1.0, rr) * rr * rr * x2
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d1 = np.sqrt(x2 + z2) * il2 - r2
    d2 = np.sqrt(x2 + y2) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))


def d_boite(p, c, b, R=None, arrondi=0.0):
    q = p - c
    if R is not None:
        q = q @ R
    q = np.abs(q) - (np.asarray(b) - arrondi)
    dehors = _longueur(np.maximum(q, 0.0))
    dedans = np.minimum(np.max(q, axis=-1), 0.0)
    return dehors + dedans - arrondi


def d_tore(p, c, R_, r, Rm=None):
    q = p - c
    if Rm is not None:
        q = q @ Rm
    xz = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - R_
    return np.sqrt(xz * xz + q[:, 1] ** 2) - r


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


# ----------------------------------------------------------------------------- créature
class Matiere(object):
    def __init__(self, couleur, brillance=0.0, emissif=False, rugosite=0.0, motif=None):
        self.c = np.array(couleur, dtype=float)
        self.brillance = brillance
        self.emissif = emissif
        self.rugosite = rugosite
        self.motif = motif  # motif(points, normales) -> facteur de couleur (N,)


class Creature(object):
    def __init__(self):
        self.formes = []    # (fonction distance, matière, douceur)
        self.mats = {}
        self.marques = []   # (point 3D, couleur, taille en pixels) : yeux, dents…
        self.trous = []

    def matiere(self, nom, couleur, **kw):
        self.mats[nom] = Matiere(couleur, **kw)

    def _ajout(self, f, mat, k):
        self.formes.append((f, mat, k))

    def sphere(self, c, r, mat, k=0.0):
        c = np.array(c, float)
        self._ajout(lambda p: d_sphere(p, c, r), mat, k)

    def ellipsoide(self, c, r, mat, k=0.0, R=None):
        c, r = np.array(c, float), np.array(r, float)
        self._ajout(lambda p: d_ellipsoide(p, c, r, R), mat, k)

    def membre(self, a, b, r1, r2, mat, k=0.0):
        a, b = np.array(a, float), np.array(b, float)
        self._ajout(lambda p: d_cone_rond(p, a, b, r1, r2), mat, k)

    def boite(self, c, b, mat, k=0.0, R=None, arrondi=0.0):
        c = np.array(c, float)
        self._ajout(lambda p: d_boite(p, c, b, R, arrondi), mat, k)

    def tore(self, c, R_, r, mat, k=0.0, Rm=None):
        c = np.array(c, float)
        self._ajout(lambda p: d_tore(p, c, R_, r, Rm), mat, k)

    def creux(self, f):
        """Creuse le volume (orbites, bouche) : f est une fonction distance."""
        self.trous.append(f)

    def trou_sphere(self, c, r):
        c = np.array(c, float)
        self.creux(lambda p: d_sphere(p, c, r))

    def marque(self, p, couleur, taille=1):
        self.marques.append((np.array(p, float), tuple(couleur), taille))

    def chaine(self, points, rayons, mat, k=0.0):
        """Suite de membres (queue, cou, tentacule)."""
        for i in range(len(points) - 1):
            self.membre(points[i], points[i + 1], rayons[i], rayons[i + 1], mat, k)

    # -- distance de tout le corps, et matière la plus proche
    def distance(self, p, avec_mat=False):
        d = None
        brut = []
        for f, mat, k in self.formes:
            di = f(p)
            brut.append(di)
            d = di if d is None else smin(d, di, k)
        for f in self.trous:
            d = np.maximum(d, -f(p))
        if not avec_mat:
            return d
        idx = np.argmin(np.stack(brut, axis=0), axis=0)
        return d, idx


# ----------------------------------------------------------------------------- rendu
LUM_CLE = _n((-0.55, 0.65, -0.55))    # torche : en haut à gauche, devant
LUM_APPOINT = _n((0.8, 0.1, -0.3))    # reflet froid à droite
COUL_CLE = np.array((1.0, 0.86, 0.66))
COUL_APPOINT = np.array((0.28, 0.32, 0.48))
COUL_AMBIANTE = np.array((0.22, 0.2, 0.22))


def rendre(cr, haut_px, larg_px=None, vue=(25.0, 10.0), cadre=None, ss=4, paliers=5,
           contour=True, lumiere=1.25, couleurs=14, saturation=1.25, style="tons"):
    """Rend la créature en image de haut_px pixels de haut.

    vue = (lacet, tangage) en degrés ; cadre = (xmin, xmax, ymin, ymax) dans l'espace vu, sinon
    calculé. Renvoie (img, alpha) : lignes de (r, g, b) et lignes d'alpha 0/255."""
    R = rot(vue[0], vue[1])
    # cadrage : on échantillonne grossièrement pour trouver l'enveloppe
    if cadre is None:
        g = np.linspace(-3, 3, 121)
        X, Y = np.meshgrid(g, g)
        cadre = _enveloppe(cr, R, X.ravel(), Y.ravel())
    xmin, xmax, ymin, ymax = cadre
    h_monde = ymax - ymin
    px = h_monde / haut_px
    if larg_px is None:
        larg_px = int(math.ceil((xmax - xmin) / px)) + 2
    cx = (xmin + xmax) / 2.0
    xs = cx + (np.arange(larg_px * ss) + 0.5 - larg_px * ss / 2.0) * px / ss
    ys = ymax - (np.arange(haut_px * ss) + 0.5) * px / ss
    X, Y = np.meshgrid(xs, ys)
    o = np.stack([X.ravel(), Y.ravel(), np.full(X.size, -6.0)], axis=1)
    dvue = np.array([0.0, 0.0, 1.0])
    t, touche, P = _marcher(cr, R, o, dvue)
    n = len(o)
    couleur = np.zeros((n, 3))
    prof = np.full(n, 1e9)
    if touche.any():
        Pt = P[touche]
        Q = Pt @ R  # dans l'espace de la créature
        d, idx = cr.distance(Q, avec_mat=True)
        nrm_c = _normales(cr, Q, px * 0.25)
        nrm = nrm_c @ R.T  # dans l'espace vu
        ao = _occlusion(cr, Q, nrm_c, px)
        base_mat = np.zeros((len(Pt), 3))
        coul = np.zeros((len(Pt), 3))
        inten = np.zeros(len(Pt))
        for i, (f, mat_nom, k) in enumerate(cr.formes):
            sel = idx == i
            if not sel.any():
                continue
            mat = cr.mats[mat_nom]
            base = np.tile(mat.c, (sel.sum(), 1))
            if mat.motif is not None:
                base = base * mat.motif(Q[sel], nrm_c[sel])[:, None]
            if mat.emissif:
                coul[sel] = base
                inten[sel] = 0.7
                continue
            nn = nrm[sel]
            cle = np.clip(nn @ LUM_CLE, 0, 1)
            # demi-lambert adouci : volume lisible même dans l'ombre
            cle = 0.15 + 0.85 * cle
            app = np.clip(nn @ LUM_APPOINT, 0, 1)
            vers_oeil = -dvue
            bord = (1.0 - np.clip(nn @ vers_oeil, 0, 1)) ** 3
            lum = (COUL_AMBIANTE[None, :] * ao[sel][:, None] +
                   COUL_CLE[None, :] * (cle * (0.45 + 0.55 * ao[sel]))[:, None] * lumiere +
                   COUL_APPOINT[None, :] * app[:, None] + 0.25 * bord[:, None])
            c = base / 255.0 * lum
            spec = 0.0
            if mat.brillance:
                hv = _n(LUM_CLE + vers_oeil)
                spec = np.clip(nn @ hv, 0, 1) ** (12 + 40 * mat.brillance) * mat.brillance
                c = c + spec[:, None] * COUL_CLE[None, :]
            coul[sel] = np.clip(c, 0, 1.2) * 255.0
            # intensité pour le rendu en trois tons (ombre, base, lumière)
            inten[sel] = (0.55 * cle * (0.5 + 0.5 * ao[sel]) + 0.25 * ao[sel] + 0.2 * app +
                          (spec if np.ndim(spec) else 0.0) + 0.1 * bord) * lumiere
            base_mat[sel] = base
        if style == "tons":
            # trois tons francs par matière, comme un sprite dessiné à la main
            ombre = base_mat * np.array([0.5, 0.48, 0.62])
            lumi = np.minimum(base_mat * np.array([1.28, 1.24, 1.08]) + 18, 255)
            ton = np.where(inten[:, None] < 0.46, ombre,
                           np.where(inten[:, None] < 0.86, base_mat, lumi))
            emis = np.array([cr.mats[cr.formes[i][1]].emissif for i in idx])
            coul = np.where(emis[:, None], coul, ton)
        couleur[touche] = coul
        prof[touche] = t[touche]
    # retour aux pixels : couverture, couleur du centre (net), profondeur minimale
    H, L = haut_px, larg_px
    tc = touche.reshape(H, ss, L, ss)
    couv = tc.mean(axis=(1, 3))
    cc = couleur.reshape(H, ss, L, ss, 3)
    nb = np.maximum(tc.sum(axis=(1, 3)), 1)[..., None]
    moy = (cc * tc[..., None]).sum(axis=(1, 3)) / nb
    # couleur du sous-pixel le plus central qui touche : pas de flou entre deux matières
    centre = cc[:, ss // 2, :, ss // 2, :]
    touche_c = tc[:, ss // 2, :, ss // 2]
    net = np.where(touche_c[..., None], centre * 0.7 + moy * 0.3, moy)
    pr = prof.reshape(H, ss, L, ss).min(axis=(1, 3))
    alpha = couv >= 0.45
    if style == "tons":
        net = np.where(touche_c[..., None], centre, moy)
        paliers, couleurs, saturation = 0, 0, 1.0
    if saturation != 1.0:
        gris = net.mean(axis=-1, keepdims=True)
        net = gris + (net - gris) * saturation
    img = _paliers(net, paliers) if paliers else net
    img = np.clip(img, 0, 255)
    if couleurs:
        img = _reduire_palette(img, alpha, couleurs)
    _marques(cr, R, img, alpha, pr, cadre, px, L)
    if contour:
        img, alpha = _contour(img, alpha, pr, px * 2.2)
    out = [[tuple(int(v) for v in img[y, x]) for x in range(L)] for y in range(H)]
    al = [[255 if alpha[y, x] else 0 for x in range(L)] for y in range(H)]
    return out, al


def _enveloppe(cr, R, xs, ys):
    o = np.stack([xs, ys, np.full(xs.size, -6.0)], axis=1)
    t, touche, P = _marcher(cr, R, o, np.array([0.0, 0.0, 1.0]), pas=96)
    if not touche.any():
        return (-1, 1, -1, 1)
    X, Y = xs[touche], ys[touche]
    m = 0.06
    return (X.min() - m, X.max() + m, Y.min() - m, Y.max() + m)


def _marcher(cr, R, o, d, pas=110):
    n = len(o)
    t = np.zeros(n)
    touche = np.zeros(n, dtype=bool)
    actif = np.ones(n, dtype=bool)
    P = o.copy()
    for _ in range(pas):
        if not actif.any():
            break
        idx = np.nonzero(actif)[0]
        p = o[idx] + t[idx, None] * d[None, :]
        dist = cr.distance(p @ R)
        t[idx] += dist * 0.9
        ok = dist < 0.0015
        touche[idx[ok]] = True
        fin = ok | (t[idx] > 12.0)
        actif[idx[fin]] = False
        P[idx] = p
    P = o + t[:, None] * d[None, :]
    return t, touche, P


def _normales(cr, Q, e):
    ex = np.array([e, 0, 0])
    ey = np.array([0, e, 0])
    ez = np.array([0, 0, e])
    n = np.stack([cr.distance(Q + ex) - cr.distance(Q - ex),
                  cr.distance(Q + ey) - cr.distance(Q - ey),
                  cr.distance(Q + ez) - cr.distance(Q - ez)], axis=1)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def _occlusion(cr, Q, n, px):
    occ = np.zeros(len(Q))
    poids = 1.0
    for i in range(1, 6):
        h = px * 0.6 * i
        d = cr.distance(Q + n * h)
        occ += (h - d) * poids / px
        poids *= 0.7
    return np.clip(1.0 - 0.35 * occ, 0.25, 1.0)


def _paliers(img, k):
    """Ramène chaque couleur à des paliers de luminosité (rendu « pixel art ») ; les ombres
    tirent vers le violet, les lumières vers le jaune, comme le font les pixel artistes."""
    lum = img.mean(axis=-1, keepdims=True) + 1e-6
    teinte = img / lum
    lq = np.round(lum / 255.0 * k) / k * 255.0
    lq = np.maximum(lq, lum * 0.55)
    out = teinte * lq
    t = (lq / 255.0)
    froid = np.array([0.92, 0.9, 1.12])
    chaud = np.array([1.08, 1.04, 0.9])
    facteur = froid + (chaud - froid) * np.clip(t * 1.6, 0, 1)
    return out * facteur


def _marques(cr, R, img, alpha, pr, cadre, px, L):
    xmin, xmax, ymin, ymax = cadre
    cx = (xmin + xmax) / 2.0
    H = img.shape[0]
    for p, coul, taille in cr.marques:
        q = p @ R.T
        x = int(math.floor((q[0] - cx) / px + L / 2.0))
        y = int(math.floor((ymax - q[1]) / px))
        if 0 <= y < H and 0 <= x < L and alpha[y, x]:
            # visible seulement si rien ne le cache (profondeur proche de la surface)
            if q[2] + 6.0 <= pr[y, x] + px * 2.5:
                img[y, x] = coul
                if taille > 1 and x + 1 < L and alpha[y, x + 1]:
                    img[y, x + 1] = coul


def _contour(img, alpha, pr, seuil=0.12):
    H, L = alpha.shape
    pad = np.zeros((H + 2, L + 2), dtype=bool)
    pad[1:-1, 1:-1] = alpha
    out_alpha = alpha.copy()
    out = img.copy()
    voisins = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for y in range(H):
        for x in range(L):
            if alpha[y, x]:
                # ligne intérieure : un membre devant le corps (saut de profondeur)
                for dy, dx in voisins:
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < L and alpha[yy, xx] and \
                            pr[y, x] - pr[yy, xx] > seuil:
                        out[y, x] = img[y, x] * 0.55
                        break
                continue
            cols = [img[y + dy, x + dx] for dy, dx in voisins
                    if 0 <= y + dy < H and 0 <= x + dx < L and alpha[y + dy, x + dx]]
            if cols:
                c = np.mean(cols, axis=0)
                out[y, x] = c * 0.28
                out_alpha[y, x] = True
    return out, out_alpha


def _reduire_palette(img, alpha, k, iterations=12):
    """k-moyennes sur les pixels opaques : une palette restreinte, comme un vrai sprite."""
    pts = img[alpha]
    if len(pts) <= k:
        return img
    rng = np.random.RandomState(3)
    # initialisation étalée sur la luminosité
    ordre = np.argsort(pts.mean(axis=1))
    centres = pts[ordre[np.linspace(0, len(pts) - 1, k).astype(int)]].copy()
    for _ in range(iterations):
        d = ((pts[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        lab = d.argmin(axis=1)
        for j in range(k):
            sel = lab == j
            if sel.any():
                centres[j] = pts[sel].mean(axis=0)
    d = ((pts[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
    out = img.copy()
    out[alpha] = centres[d.argmin(axis=1)]
    return out
