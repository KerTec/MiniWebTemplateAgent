# -*- coding: utf-8 -*-
"""Calcule les images des lieux et des monstres et écrit les fichiers .vue du jeu.

  python3 fabriquer_vues.py                    tout
  python3 fabriquer_vues.py 01-tombe-rois-serpents [Lieu…]
  python3 fabriquer_vues.py monstres [Nom…]
Avec Pillow installé, une planche d'aperçu est aussi écrite dans /tmp/vues/.
"""
import multiprocessing
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

import fichiers as F  # noqa: E402
import recettes as RC  # noqa: E402


def _rendre(tache):
    adv, lieu = tache
    t = time.time()
    img = RC.RECETTES[adv][lieu]()
    F.ecrire(F.chemin_decor(adv, lieu), img)
    return adv, lieu, img, time.time() - t


def planche(nom, resultats, colonnes=3, echelle=5):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    if not resultats:
        return None
    l, h = len(resultats[0][1][0]), len(resultats[0][1])
    lw, lh = l * echelle, h * echelle
    rangs = (len(resultats) + colonnes - 1) // colonnes
    out = Image.new("RGB", (colonnes * (lw + 12) + 12, rangs * (lh + 34) + 12), (24, 24, 28))
    d = ImageDraw.Draw(out)
    try:
        police = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except OSError:
        police = None
    for k, (titre, img) in enumerate(resultats):
        im = Image.new("RGB", (l, h))
        im.putdata([c for ligne in img for c in ligne])
        im = im.resize((lw, lh), Image.NEAREST)
        x, y = 12 + (k % colonnes) * (lw + 12), 12 + (k // colonnes) * (lh + 34)
        d.text((x, y), titre, fill=(225, 225, 225), font=police)
        out.paste(im, (x, y + 20))
    os.makedirs("/tmp/vues", exist_ok=True)
    chemin = "/tmp/vues/%s.png" % nom
    out.save(chemin)
    return chemin


def decors(adv, lieux=None):
    taches = [(adv, l) for l in RC.RECETTES[adv] if not lieux or l in lieux]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_rendre, taches)
    lent = sorted(res, key=lambda r: -r[3])[:3]
    print("%s : %d images (%s)" % (adv, len(res), ", ".join("%s %.1fs" % (r[1], r[3])
                                                           for r in lent)))
    return planche(adv if not lieux else "essai", [(r[1], r[2]) for r in res])


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "monstres":
        import monstres as MO
        print(planche("monstres", MO.fabriquer(args[1:]), colonnes=4, echelle=5) or "ok")
    elif args:
        print(decors(args[0], args[1:]))
    else:
        for adv in RC.RECETTES:
            print(decors(adv))
        import monstres as MO
        print(planche("monstres", MO.fabriquer(), colonnes=4, echelle=6) or "ok")
