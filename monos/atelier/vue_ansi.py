# -*- coding: utf-8 -*-
"""Conversion des images en caractères ▀ colorés (256 couleurs ou 24 bits)."""
CUBE = (0, 95, 135, 175, 215, 255)
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def niveau(v):
    if v < 48:
        return 0
    if v < 115:
        return 1
    return min(5, int((v - 35) // 40))


def vers_256(r, g, b):
    ir, ig, ib = niveau(r), niveau(g), niveau(b)
    cr, cg, cb = CUBE[ir], CUBE[ig], CUBE[ib]
    dc = 2 * (r - cr) ** 2 + 4 * (g - cg) ** 2 + 3 * (b - cb) ** 2
    k = max(0, min(23, int(round(((r + g + b) / 3.0 - 8) / 10.0))))
    v = 8 + 10 * k
    dg = 2 * (r - v) ** 2 + 4 * (g - v) ** 2 + 3 * (b - v) ** 2
    return 232 + k if dg < dc else 16 + 36 * ir + 6 * ig + ib


def valeur_256(n):
    if n >= 232:
        v = 8 + 10 * (n - 232)
        return (v, v, v)
    n -= 16
    return (CUBE[n // 36], CUBE[(n // 6) % 6], CUBE[n % 6])


def quantifier(img, methode="aucune", force=22):
    h, l = len(img), len(img[0])
    out = [[0] * l for _ in range(h)]
    if methode == "fs":
        err = [[list(map(float, c)) for c in ligne] for ligne in img]
        for y in range(h):
            for x in range(l):
                r, g, b = [max(0.0, min(255.0, v)) for v in err[y][x]]
                n = vers_256(r, g, b)
                out[y][x] = n
                q = valeur_256(n)
                e = (r - q[0], g - q[1], b - q[2])
                for dx, dy, k in ((1, 0, 7), (-1, 1, 3), (0, 1, 5), (1, 1, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < l and yy < h:
                        for i in range(3):
                            err[yy][xx][i] += e[i] * k / 16.0 * 0.75
        return out
    for y in range(h):
        for x in range(l):
            r, g, b = img[y][x]
            if methode == "bayer":
                o = ((BAYER[y % 4][x % 4] + 0.5) / 16.0 - 0.5) * force
                r, g, b = r + o, g + o, b + o
            out[y][x] = vers_256(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
    return out


def lignes(img, mode="24", methode="aucune"):
    """img : lignes de (r, g, b). mode '24' (16 millions) ou '256'."""
    if mode == "256":
        q = quantifier(img, methode)
        code = lambda y, x: q[y][x]
        sgr = lambda fond, c: "\x1b[%d;5;%dm" % (48 if fond else 38, c)
    else:
        code = lambda y, x: img[y][x]
        sgr = lambda fond, c: "\x1b[%d;2;%d;%d;%dm" % ((48 if fond else 38,) + tuple(c))
    h, l = len(img), len(img[0])
    res = []
    for y in range(0, h, 2):
        s, fg, bg = [], None, None
        for x in range(l):
            haut = code(y, x)
            bas = code(y + 1, x) if y + 1 < h else haut
            if haut == bas:
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append(" ")
            else:
                if fg != haut:
                    s.append(sgr(False, haut))
                    fg = haut
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append("▀")
        s.append("\x1b[0m")
        res.append("".join(s))
    return res


# ---------------------------------------------------------------- 256 couleurs, version soignée
def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lab(r, g, b):
    R, G, B = _lin(r), _lin(g), _lin(b)
    X = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    Z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    f = lambda t: t ** (1 / 3.0) if t > 0.008856 else 7.787 * t + 16 / 116.0
    fx, fy, fz = f(X), f(Y), f(Z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


PALETTE_LAB = [(n, lab(*valeur_256(n))) for n in range(16, 256)]


def vers_256_lab(r, g, b, chroma=1.0):
    L, A, B = lab(r, g, b)
    A, B = A * chroma, B * chroma
    meilleur, dmin = 16, 1e18
    for n, (l2, a2, b2) in PALETTE_LAB:
        d = (L - l2) ** 2 * 1.0 + (A - a2) ** 2 + (B - b2) ** 2
        if d < dmin:
            meilleur, dmin = n, d
    return meilleur


def quantifier_lab(img, chroma=1.25, tramage=0.0):
    h, l = len(img), len(img[0])
    out = [[0] * l for _ in range(h)]
    for y in range(h):
        for x in range(l):
            r, g, b = img[y][x]
            if tramage:
                o = ((BAYER[y % 4][x % 4] + 0.5) / 16.0 - 0.5) * tramage
                r, g, b = r + o, g + o, b + o
            out[y][x] = vers_256_lab(max(0, min(255, r)), max(0, min(255, g)),
                                     max(0, min(255, b)), chroma)
    return out


def lignes_indices(q):
    """Comme lignes(), à partir d'indices 256 déjà calculés."""
    h, l = len(q), len(q[0])
    res = []
    for y in range(0, h, 2):
        s, fg, bg = [], None, None
        for x in range(l):
            haut = q[y][x]
            bas = q[y + 1][x] if y + 1 < h else haut
            if haut == bas:
                if bg != bas:
                    s.append("\x1b[48;5;%dm" % bas)
                    bg = bas
                s.append(" ")
            else:
                if fg != haut:
                    s.append("\x1b[38;5;%dm" % haut)
                    fg = haut
                if bg != bas:
                    s.append("\x1b[48;5;%dm" % bas)
                    bg = bas
                s.append("▀")
        s.append("\x1b[0m")
        res.append("".join(s))
    return res
