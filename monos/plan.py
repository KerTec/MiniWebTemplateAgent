# -*- coding: utf-8 -*-
"""La carte du donjon (touche c) : le plan des lieux visités, qui se dessine au fur et à
mesure. Les lieux sont des cases numérotées dans l'ordre de visite ; « [ ?] » marque une
sortie aperçue mais pas encore explorée.

La disposition est calculée une fois pour toute l'aventure (les cases ne bougent pas quand
on découvre de nouveaux lieux) ; une aventure peut aussi la fixer à la main :
    plan: Route du Refuge=1,4; Porte du Refuge=1,3; …
"""
import ui
from ui import m

PX, PY = 6, 2  # une case : « [12] » + deux colonnes de couloir ; une ligne + une de couloir
_CACHE = {}


# ----------------------------------------------------------------------------- graphe
def graphe(adv):
    """(lieux dans l'ordre du fichier, voisins de chaque lieu)."""
    cle = ("g", adv["id"])
    if cle in _CACHE:
        return _CACHE[cle]
    lieu_de = {i: (sc["lieu"] or adv["lieu"]) for i, sc in adv["scenes"].items()}
    ordre = []
    for i in adv["ordre"]:
        if lieu_de[i] not in ordre:
            ordre.append(lieu_de[i])
    voisins = dict((l, []) for l in ordre)
    for i, sc in adv["scenes"].items():
        a = lieu_de[i]
        cibles = [c for ch in sc["choix"] for c in ch["cibles"]]
        for cmd, val in sc["effets"]:
            if cmd == "combat":
                cibles += [val["victoire"]] + ([val["fuite"]] if val["fuite"] else [])
            elif cmd == "si":
                cibles.append(val[1])
        for t in cibles:
            b = lieu_de.get(t)
            if b and b != a and b not in voisins[a]:
                voisins[a].append(b)
                voisins[b].append(a)
    for l in voisins:
        voisins[l].sort(key=ordre.index)
    _CACHE[cle] = (ordre, voisins)
    return _CACHE[cle]


def _manuel(adv):
    pos = {}
    for morceau in adv["meta"].get("plan", "").split(";"):
        nom, _, xy = morceau.partition("=")
        try:
            x, y = [int(v) for v in xy.split(",")]
        except ValueError:
            continue
        pos[nom.strip()] = (x, y)
    return pos


def disposition(adv):
    """Position (x, y) de chaque lieu sur la grille, stable pour toute l'aventure."""
    cle = ("d", adv["id"])
    if cle in _CACHE:
        return _CACHE[cle]
    ordre, voisins = graphe(adv)
    pos = dict((l, xy) for l, xy in _manuel(adv).items() if l in voisins)
    occ = dict((xy, l) for l, xy in pos.items())
    debut = adv["scenes"][adv["debut"]]["lieu"] or adv["lieu"] if adv["debut"] in \
        adv["scenes"] else ordre[0]
    if debut not in pos:
        c = (0, 0)
        while c in occ:
            c = (c[0] + 1, c[1])
        pos[debut], occ[c] = c, debut
    file = [debut] + [l for l in ordre if l in pos and l != debut]
    restants = [l for l in ordre if l not in pos]
    while True:
        while file:
            u = file.pop(0)
            for v in voisins[u]:
                if v in pos:
                    continue
                c = _case(pos, occ, u, v, voisins)
                pos[v], occ[c] = c, v
                file.append(v)
        restants = [l for l in restants if l not in pos]
        if not restants:
            break
        # un lieu isolé (rare) : sous le reste du plan
        bas = max(y for x, y in occ) + 2
        c = (min(x for x, y in occ), bas)
        pos[restants[0]], occ[c] = c, restants[0]
        file.append(restants[0])
    _CACHE[cle] = pos
    return pos


PREF = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]


def _case(pos, occ, u, v, voisins):
    ux, uy = pos[u]
    meilleur, score = None, None
    for r in (1, 2, 3):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if max(abs(dx), abs(dy)) != r:
                    continue
                c = (ux + dx, uy + dy)
                if c in occ:
                    continue
                s = (25.0 if dx == 0 or dy == 0 else 17.0) if r == 1 else -6.0 * r
                for w in voisins[v]:
                    if w in pos and w != u:
                        d = max(abs(c[0] - pos[w][0]), abs(c[1] - pos[w][1]))
                        s += (14.0 if c[0] == pos[w][0] or c[1] == pos[w][1] else 9.0) \
                            if d == 1 else -2.0 * d
                for (qx, qy), q in occ.items():
                    if q != u and q not in voisins[v] and max(abs(qx - c[0]),
                                                              abs(qy - c[1])) == 1:
                        s -= 3.0
                if r == 1:
                    s -= 0.1 * PREF.index((dx, dy))
                if score is None or s > score:
                    meilleur, score = c, s
        if meilleur is not None and score > 0:
            break
    return meilleur


# ----------------------------------------------------------------------------- dessin
def _toile(larg, haut):
    return [[(" ", "t") for _ in range(larg)] for _ in range(haut)]


def _poser(toile, x, y, texte, role):
    for k, ch in enumerate(texte):
        if 0 <= y < len(toile) and 0 <= x + k < len(toile[0]):
            toile[y][x + k] = (ch, role)


def _lignes(toile, marge):
    out = []
    for rang in toile:
        s, role = " " * marge, None
        for ch, r in rang:
            if r != role:
                s += m(r)
                role = r
            s += ch
        out.append(s.rstrip())
    return out


def dessiner(pos, voisins, visites, connus, ici, choisi, larg_max, haut_max):
    """Les lignes de la carte, recadrée autour du lieu choisi si elle est trop grande."""
    aff = visites + connus
    num = dict((l, k + 1) for k, l in enumerate(visites))
    xs = [pos[l][0] for l in aff]
    ys = [pos[l][1] for l in aff]
    ncx = max(1, min(max(xs) - min(xs) + 1, (larg_max + 2) // PX))
    ncy = max(1, min(max(ys) - min(ys) + 1, (haut_max + 1) // PY))
    sx, sy = pos[choisi]
    x0 = max(min(xs), min(sx - ncx // 2, max(xs) - ncx + 1))
    y0 = max(min(ys), min(sy - ncy // 2, max(ys) - ncy + 1))
    largeur, hauteur = ncx * PX - 2, ncy * PY - 1
    toile = _toile(largeur, hauteur)

    def dedans(l):
        x, y = pos[l]
        return x0 <= x < x0 + ncx and y0 <= y < y0 + ncy

    def coin(l):
        return (pos[l][0] - x0) * PX, (pos[l][1] - y0) * PY
    montres = set(aff)
    for a in visites:  # couloirs entre lieux voisins sur la grille
        for b in voisins.get(a, []):
            if b not in montres or not dedans(a) or not dedans(b):
                continue
            (ax, ay), (bx, by) = pos[a], pos[b]
            dx, dy = bx - ax, by - ay
            if max(abs(dx), abs(dy)) != 1:
                continue
            cx, cy = coin(a)
            if dy == 0:
                _poser(toile, min(cx, cx + dx * PX) + 4, cy, "──", "f")
            elif dx == 0:
                _poser(toile, cx + 1, min(cy, cy + dy * PY) + 1, "│", "f")
            else:
                gx = min(cx, cx + dx * PX)
                gy = min(cy, cy + dy * PY) + 1
                descend = (dx > 0) == (dy > 0)
                _poser(toile, gx + (4 if descend else 5), gy, "\\" if descend else "/", "f")
    for l in aff:
        if not dedans(l):
            continue
        cx, cy = coin(l)
        if l in num:
            texte = "[%2d]" % num[l]
            role = "S" if l == choisi else ("A" if l == ici else "t")
        else:
            texte, role = "[ ?]", "S" if l == choisi else "d"
        _poser(toile, cx, cy, texte, role)
    return _lignes(toile, max(0, (larg_max - largeur) // 2))


# ----------------------------------------------------------------------------- écran
def etat(adv, st):
    ordre, voisins = graphe(adv)
    pos = disposition(adv)
    ici = st.get("lieu_courant")
    visites = [l for l in st.get("visites", []) if l in pos]
    if ici in pos and ici not in visites:
        visites.append(ici)
    connus = [l for l in ordre if l not in visites and any(l in voisins[v] for v in visites)]
    return ordre, voisins, pos, visites, connus, ici


def ouvrir(n, p):
    import aventures as AV
    st = p.get("aventure")
    adv = AV.par_id(st["id"]) if st else None
    if not adv:
        ui.annonce("CARTE", m("t") + "Aucune aventure en cours : pas de donjon à cartographier.")
        return
    ordre, voisins, pos, visites, connus, ici = etat(adv, st)
    if not visites:
        ui.annonce("CARTE", m("t") + "Vous n'avez encore rien exploré.")
        return
    aff = visites + connus
    num = dict((l, k + 1) for k, l in enumerate(visites))
    k = aff.index(ici) if ici in aff else 0
    premier = True
    while True:
        W = ui.largeur_utile()
        rows = ui.taille()[1]
        haut = ui.entete("CARTE · " + ui.couper(adv["titre"].upper(), 30),
                         droite="%d / %d lieux" % (len(visites), len(ordre)))
        info = infos(aff[k], num, voisins, ici, W)
        leg = legende(visites, aff[k], W)
        place = rows - len(haut) - 1 - len(info) - 1 - len(leg) - 1
        if place < 5:
            leg = []
            place = rows - len(haut) - 1 - len(info) - 1
        carte = dessiner(pos, voisins, visites, connus, ici, aff[k], W, max(1, place))
        corps = carte + [""] + leg + ([""] if leg else []) + info
        lignes = ui._composer(haut, corps, ui.pied(("↑↓", "parcourir"), ("←", "retour")))
        if premier:
            ui.transition(lignes)
            premier = False
        else:
            ui.peindre(lignes)
        t = ui.touche()
        if t in ui.HAUT:
            k = (k - 1) % len(aff)
        elif t in ui.BAS:
            k = (k + 1) % len(aff)
        else:
            return


def legende(visites, choisi, W):
    """Les lieux visités, numérotés, sur deux colonnes."""
    col = (W - 1) // 2
    cases = []
    for i, l in enumerate(visites):
        texte = ui.couper("%2d %s" % (i + 1, l), col - 1)
        cases.append((m("S") if l == choisi else m("t")) + texte + m("t") +
                     " " * (col - ui.largeur(texte)))
    moitie = (len(cases) + 1) // 2
    return [cases[i] + (cases[i + moitie] if i + moitie < len(cases) else "")
            for i in range(moitie)]


def infos(lieu, num, voisins, ici, W):
    if lieu in num:
        lignes = [m("A") + "[%d] " % num[lieu] + lieu]
        lignes.append(m("v") + "Vous êtes ici." if lieu == ici else m("d") + "Déjà visité.")
    else:
        lignes = [m("d") + "[ ?] " + m("t") + "Lieu inexploré"]
        lignes.append(m("d") + "Une sortie aperçue, mais vous n'y êtes pas encore allé.")
    sorties = []
    inconnues = 0
    for v in voisins.get(lieu, []):
        if v in num:
            sorties.append("[%d] %s" % (num[v], v))
        else:
            inconnues += 1
    if lieu not in num:
        texte = "Accessible depuis : " + ", ".join(sorties)
    else:
        texte = "Sorties : " + (", ".join(sorties) if sorties else "aucune connue")
        if inconnues:
            texte += " ; %d inexplorée%s" % (inconnues, "s" if inconnues > 1 else "")
    lignes += ui.envelopper(m("t") + texte, W)[:2]
    return lignes
