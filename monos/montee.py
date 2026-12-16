"""Montée de niveau : PV, caractéristiques, aptitudes, compétences et sorts."""
import random

import heros as H
import progression as PG
import regles as R
import ui
from ui import Groupe, Option, m

SAVANTES = ["Arcanes", "Histoire", "Investigation", "Médecine", "Nature", "Religion"]


def description_sort(nom):
    if nom in R.SORTS:
        return R.SORTS[nom]["desc"]
    return PG.description_sort(nom)


def niveau_sort(nom):
    if nom in R.SORTS:
        return R.SORTS[nom]["niv"]
    for listes in PG.LISTES_COMPLETES.values():
        for nv, noms in listes.items():
            if nom in noms:
                return nv
    return 1


def liste_classe(classe, nv):
    """Sorts de la classe pour un niveau de sort donné (0 = sorts mineurs)."""
    if nv <= 1 and classe in R.LISTES:
        return list(R.LISTES[classe][nv])
    return list(PG.LISTES_COMPLETES.get(classe, {}).get(nv, []))


def connus(P):
    out = set()
    mg = P["magie"]
    if mg:
        out.update(mg["tours"] + mg["sorts"] + mg["toujours"] + mg["grimoire"] + mg["arcanum"])
    for _, _, liste in P["autres_sorts"]:
        out.update(liste)
    return out


# ------------------------------------------------------------------ écran d'annonce

def ecran_titre(p, N, gains):
    W = ui.largeur_utile()
    import aventures as AV
    haut = ui.entete("MONTÉE DE NIVEAU", droite=p["nom"])
    corps = ["", m("A") + ui.centrer("✦  N I V E A U  ✦", W), ""]
    for l in AV.gros_nombre(N):
        corps.append(m("A") + ui.centrer(l, W))
    corps += ["", m("d") + ui.centrer("%s · %s" % (p["nom"], p["classe"]), W), ""]
    for g in gains:
        corps += ui.envelopper(g, W)
    return ui._composer(haut, corps, ui.pied(("Entrée", "continuer")))


def annoncer(p, N, gains):
    lignes = ecran_titre(p, N, gains)
    if ui.OPTIONS.get("effets"):
        ui.fondu(lignes)
    else:
        ui.transition(lignes)
    ui.vider()
    while ui.touche() not in ui.VALIDER + ui.DROITE + ui.RETOUR + ui.GAUCHE:
        pass


# ------------------------------------------------------------------ étapes

def etape_pv(p, N, rec, P):
    de = P["de_vie"]
    moy = de // 2 + 1
    con = P["mods"]["CON"] + (1 if p.get("espece") == "Nain" else 0)
    opts = [
        Option("Prendre la moyenne", "+%d PV" % max(1, moy + con), apercu=(
            "MOYENNE", m("t") + "Vous gagnez %d + %d (Constitution) PV, sans risque." % (
                moy, con)), cle="moy"),
        Option("Lancer le dé", "1d%d %s" % (de, R.signe(con)), apercu=(
            "AU HASARD", m("t") + "Lancez 1d%d et ajoutez %d. Peut faire mieux… ou moins "
                                  "bien que la moyenne." % (de, con)), cle="de"),
    ]
    i = ui.choisir("NIVEAU %d · POINTS DE VIE" % N, opts, defaut=0,
                   intro=m("d") + "Votre dé de vie est un d%d." % de)
    if i is None:
        return False
    if opts[i].cle == "moy":
        rec["pv"] = moy
    else:
        rec["pv"] = random.randint(1, de)
        ui.annonce("DÉ DE VIE", m("A") + "Vous obtenez %d sur 1d%d" % (rec["pv"], de) + m(
            "t") + " : +%d PV." % max(1, rec["pv"] + con))
    return True


def _choisir_carac(titre, P, plafond, exclus=(), autorisees=None):
    opts = []
    for k in R.CARAC:
        v = P["car"][k]
        ok = v < plafond and k not in exclus and (autorisees is None or k in autorisees)
        opts.append(Option(R.NOMS_CARAC[k], "%d → %d" % (v, v + 1) if ok else "%d" % v,
                           actif=ok, cle=k, apercu=(R.NOMS_CARAC[k].upper(),
                                                    m("t") + R.DESC_CARAC.get(k, ""))))
    i = ui.choisir(titre, opts)
    return None if i is None else opts[i].cle


def etape_don(p, N, rec, P):
    while True:
        rec.pop("asi", None)
        rec.pop("dons", None)
        opts = []
        if N == 19:
            for nom, caracs, desc in PG.FAVEURS:
                if nom == "Faveur de mémoire magique" and not P["magie"]:
                    continue
                opts.append(Option(nom, "+1 " + ("/".join(caracs) if caracs else "au choix"),
                                   apercu=(nom.upper(), m("t") + desc + "\n" + m(
                                       "d") + "Et +1 à une caractéristique (maximum 30)."),
                                   cle=nom))
            opts.append(Option("Amélioration de caractéristique", "+2 ou +1/+1", cle="asi",
                               apercu=("AMÉLIORATION", m("t") + "+2 à une caractéristique, "
                                                                "ou +1 à deux (maximum 20).")))
        else:
            opts.append(Option("Amélioration de caractéristique", "+2 ou +1/+1", cle="asi",
                               apercu=("AMÉLIORATION", m("t") + "+2 à une caractéristique, "
                                                                "ou +1 à deux (maximum 20).")))
            if P["car"]["FOR"] >= 13 or P["car"]["DEX"] >= 13:
                opts.append(Option("Empoigneur", "+1 FOR ou DEX", cle="Empoigneur", apercu=(
                    "EMPOIGNEUR", m("t") + "+1 en Force ou en Dextérité (max 20), et vous "
                                           "excellez à agripper.")))
        i = ui.choisir("NIVEAU %d · DON" % N, opts, intro=m("d") + (
            "Le niveau 19 offre une faveur épique." if N == 19 else
            "Ce niveau offre un don : souvent, une amélioration de caractéristique."))
        if i is None:
            return False
        cle = opts[i].cle
        if cle == "asi":
            mode = ui.choisir("AMÉLIORATION", [
                Option("+2 à une caractéristique", cle="2", apercu=(
                    "+2", m("t") + "Toute l'amélioration sur une seule valeur.")),
                Option("+1 à deux caractéristiques", cle="11", apercu=(
                    "+1 / +1", m("t") + "Deux valeurs progressent d'un point."))])
            if mode is None:
                continue
            if mode == 0:
                k = _choisir_carac("+2 : QUELLE CARACTÉRISTIQUE ?", P, 19)
                if k is None:
                    continue
                rec["asi"] = {k: 2}
            else:
                k1 = _choisir_carac("+1 : PREMIÈRE CARACTÉRISTIQUE", P, 20)
                if k1 is None:
                    continue
                k2 = _choisir_carac("+1 : SECONDE CARACTÉRISTIQUE", P, 20, exclus=(k1,))
                if k2 is None:
                    continue
                rec["asi"] = {k1: 1, k2: 1}
            return True
        if cle == "Empoigneur":
            k = _choisir_carac("EMPOIGNEUR : +1", P, 20, autorisees=("FOR", "DEX"))
            if k is None:
                continue
            rec["asi"] = {k: 1}
            rec["dons"] = ["Empoigneur"]
            return True
        caracs = dict((n, c) for n, c, _ in PG.FAVEURS)[cle]
        k = _choisir_carac("FAVEUR : +1", P, 30, autorisees=caracs)
        if k is None:
            continue
        rec["asi"] = {k: 1}
        rec["dons"] = [cle]
        return True


def etape_style(p, N, rec, P):
    deja = set(P["styles"])
    opts = [Option(nom, apercu=(nom.upper(), m("t") + desc), actif=nom not in deja, cle=nom)
            for nom, desc in R.STYLES.items()]
    i = ui.choisir("NIVEAU %d · STYLE DE COMBAT" % N, opts)
    if i is None:
        return False
    rec["styles"] = [opts[i].cle]
    return True


def _cocher(titre, quota, noms, intro, deja=None, choisis=None, desc=None, tags=None):
    desc = desc or (lambda n: R.DESC_COMP.get(n, ""))
    opts = [Option(nom, (tags or {}).get(nom, ""), apercu=(nom.upper(), m("t") + desc(nom)),
                   cle=nom) for nom in noms]
    g = Groupe(titre, quota, opts, deja=deja, choisis=choisis)
    ok = ui.cocher(titre, [g], intro=intro)
    return list(g.choisis) if ok else None


def etape_comps(p, N, rec, P):
    classe = p["classe"]
    if classe == "Barbare":
        noms, quota, titre = R.CLASSES["Barbare"]["comps"], 1, "SAVOIR PRIMAL"
    else:
        noms, quota, titre = [c for c, _, _ in R.COMPETENCES], 3, "MAÎTRISES SUPPLÉMENTAIRES"
    deja = dict((c, "déjà maîtrisée") for c in P["comps"])
    r = _cocher("NIVEAU %d · %s" % (N, titre), quota, noms, m("d") + "Choisissez %d "
                "compétence%s à maîtriser." % (quota, "s" if quota > 1 else ""), deja=deja,
                choisis=rec.get("comps"))
    if r is None:
        return False
    rec["comps"] = r
    return True


def quota_expertise(classe, N):
    if classe == "Barde" and N in (2, 9):
        return 2
    if classe == "Roublard" and N == 6:
        return 2
    if classe == "Rôdeur" and N == 9:
        return 2
    if classe == "Rôdeur" and N == 2:
        return 1
    if classe == "Magicien" and N == 2:
        return 1
    return 0


def etape_expertise(p, N, rec, P):
    q = quota_expertise(p["classe"], N)
    comps = list(P["comps"]) + list(rec.get("comps", []))
    if p["classe"] == "Magicien":
        comps = [c for c in comps if c in SAVANTES]
    deja = dict((c, "déjà experte") for c in P["expertise"])
    noms = [c for c, _, _ in R.COMPETENCES if c in comps]
    if not [c for c in noms if c not in deja]:
        rec["expertise"] = []
        return True
    r = _cocher("NIVEAU %d · EXPERTISE" % N, q, noms, m("d") + "Votre bonus de maîtrise est "
                "doublé dans %s." % ("ces compétences" if q > 1 else "cette compétence"),
                deja=deja, choisis=rec.get("expertise"))
    if r is None:
        return False
    rec["expertise"] = r
    return True


def listes_permises(p, N):
    classe = p["classe"]
    listes = [classe]
    if classe == "Barde" and N >= 10:
        listes += ["Clerc", "Druide", "Magicien"]
    return listes


def etape_tours(p, N, rec, P):
    q = PG.nb_tours(p["classe"], N) - PG.nb_tours(p["classe"], N - 1)
    noms = []
    for cl in listes_permises(p, N):
        for s in liste_classe(cl, 0):
            if s not in noms:
                noms.append(s)
    noms.sort(key=R.cle_tri)
    deja = dict((s, "déjà connu") for s in connus(P))
    r = _cocher("NIVEAU %d · SORTS MINEURS" % N, q, noms, m("d") + "Choisissez %d nouveau%s "
                "sort%s mineur%s." % (q, "x" if q > 1 else "", "s" if q > 1 else "",
                                      "s" if q > 1 else ""), deja=deja,
                choisis=rec.get("tours"), desc=description_sort)
    if r is None:
        return False
    rec["tours"] = r
    return True


def sorts_possibles(p, N, listes):
    maxi = PG.niveau_sort_max(p["classe"], N)
    noms, tags = [], {}
    for cl in listes:
        for nv in range(1, maxi + 1):
            for s in liste_classe(cl, nv):
                if s not in noms:
                    noms.append(s)
                    tags[s] = "niv %d" % nv
    noms.sort(key=lambda s: (niveau_sort(s), R.cle_tri(s)))
    return noms, tags


def etape_sorts(p, N, rec, P):
    classe = p["classe"]
    q = PG.nb_prepares(classe, N) - PG.nb_prepares(classe, N - 1)
    if classe == "Magicien":
        q = max(q, 2)
    noms, tags = sorts_possibles(p, N, listes_permises(p, N))
    deja = dict((s, "déjà préparé") for s in connus(P))
    libres = [s for s in noms if s not in deja]
    q = min(q, len(libres))
    if q <= 0:
        return True
    cle = "grimoire" if classe == "Magicien" else "sorts"
    intro = ("Ajoutez %d sort%s à votre grimoire ; ils sont préparés." if classe == "Magicien"
             else "Préparez %d sort%s de plus.") % (q, "s" if q > 1 else "")
    r = _cocher("NIVEAU %d · SORTS" % N, q, noms, m("d") + intro, deja=deja,
                choisis=rec.get(cle), desc=description_sort, tags=tags)
    if r is None:
        return False
    rec[cle] = r
    return True


def etape_decouvertes(p, N, rec, P):
    noms, tags = sorts_possibles(p, N, ["Clerc", "Druide", "Magicien"])
    deja = dict((s, "déjà connu") for s in connus(P) | set(rec.get("sorts", [])))
    r = _cocher("NIVEAU %d · DÉCOUVERTES MAGIQUES" % N, 2, noms, m(
        "d") + "Deux sorts de Clerc, de Druide ou de Magicien, toujours préparés.", deja=deja,
        choisis=rec.get("decouvertes"), desc=description_sort, tags=tags)
    if r is None:
        return False
    rec["decouvertes"] = r
    return True


def etape_manifestations(p, N, rec, P):
    q = PG.nb_manifestations(N) - PG.nb_manifestations(N - 1)
    connues = set(P["manifestations"])
    noms, tags, desc = [], {}, {}
    for nom, niv, cond, d in PG.MANIFESTATIONS_TOUTES:
        if niv > N:
            continue
        if cond == "tour" and "décharge occulte" not in connus(P):
            continue
        if cond and cond != "tour" and cond not in connues:
            continue
        noms.append(nom)
        tags[nom] = "niv %d+" % niv if niv > 1 else ""
        desc[nom] = d
    deja = dict((x, "déjà acquise") for x in connues)
    r = _cocher("NIVEAU %d · MANIFESTATIONS" % N, q, noms, m("d") + "Choisissez %d "
                "manifestation%s occulte%s." % (q, "s" if q > 1 else "", "s" if q > 1 else ""),
                deja=deja, choisis=rec.get("manifestations"), desc=lambda n: desc.get(n, ""),
                tags=tags)
    if r is None:
        return False
    rec["manifestations"] = r
    return True


def etape_arcanum(p, N, rec, P):
    nv = {11: 6, 13: 7, 15: 8, 17: 9}[N]
    noms = liste_classe("Occultiste", nv)
    opts = [Option(s, "niv %d" % nv, apercu=(s.upper(), m("t") + description_sort(s)), cle=s)
            for s in noms]
    i = ui.choisir("NIVEAU %d · ARCANUM MYSTIQUE" % N, opts, intro=m(
        "d") + "Un sort du %de niveau, lançable une fois par repos long." % nv)
    if i is None:
        return False
    rec["arcanum"] = [opts[i].cle]
    return True


def etapes(p, N, P):
    classe = p["classe"]
    out = [etape_pv]
    if N in PG.ASI.get(classe, []) or N == 19:
        out.append(etape_don)
    if (classe in ("Paladin", "Rôdeur") and N == 2) or (classe == "Guerrier" and N == 7):
        out.append(etape_style)
    if (classe == "Barbare" and N == 3) or (classe == "Barde" and N == 3):
        out.append(etape_comps)
    if quota_expertise(classe, N):
        out.append(etape_expertise)
    if PG.nb_tours(classe, N) > PG.nb_tours(classe, N - 1):
        out.append(etape_tours)
    if PG.nb_prepares(classe, N) > PG.nb_prepares(classe, N - 1) or classe == "Magicien":
        out.append(etape_sorts)
    if classe == "Barde" and N == 6:
        out.append(etape_decouvertes)
    if classe == "Occultiste" and PG.nb_manifestations(N) > PG.nb_manifestations(N - 1):
        out.append(etape_manifestations)
    if classe == "Occultiste" and N in (11, 13, 15, 17):
        out.append(etape_arcanum)
    return out


def gains(p, N, P):
    classe = p["classe"]
    out = []
    if PG.maitrise(N) > PG.maitrise(N - 1):
        out.append(m("v") + "▸ " + m("t") + "Bonus de maîtrise : +%d" % PG.maitrise(N))
    if N == 3:
        sc = PG.SOUS_CLASSES[classe]
        out.append(m("A") + "▸ Sous-classe : " + sc[0] + m("d") + " — " + sc[1])
    for nom, desc in PG.APTITUDES.get(classe, {}).get(N, []):
        out.append(m("a") + "▸ " + m("b") + nom + m("d") + " — " + desc)
    if N >= 3:
        for nom, desc in PG.SOUS_CLASSES[classe][2].get(N, []):
            out.append(m("a") + "▸ " + m("b") + nom + m("d") + " — " + desc)
    avant, apres = PG.emplacements(classe, N - 1), PG.emplacements(classe, N)
    if apres != avant:
        out.append(m("a") + "▸ " + m("t") + "Emplacements : " + " · ".join(
            "%d×niv %d" % (k, i + 1) for i, k in enumerate(apres) if k))
    if PG.multiplicateur_tour(N) > PG.multiplicateur_tour(N - 1):
        out.append(m("a") + "▸ " + m("t") + "Vos sorts mineurs gagnent en puissance.")
    if classe == "Roublard" and PG.sournoise(N) > PG.sournoise(N - 1):
        out.append(m("a") + "▸ " + m("t") + "Attaque sournoise : %dd6" % PG.sournoise(N))
    if classe == "Moine" and PG.arts_martiaux(N) > PG.arts_martiaux(N - 1):
        out.append(m("a") + "▸ " + m("t") + "Arts martiaux : 1d%d" % PG.arts_martiaux(N))
    if classe == "Barbare" and PG.RAGES[N - 1] > PG.RAGES[N - 2]:
        out.append(m("a") + "▸ " + m("t") + "Rages : %d par repos long" % PG.RAGES[N - 1])
    return out


def recap(p, N, rec, P_apres):
    lignes = [m("A") + "NIVEAU %d" % N]
    lignes.append(m("d") + "PV max " + m("b") + "%d" % P_apres["pv"] + m("d") + "   CA " + m(
        "b") + "%d" % P_apres["ca"] + m("d") + "   Maîtrise " + m("b") + "+%d" % P_apres[
        "maitrise"])
    for k, v in (rec.get("asi") or {}).items():
        lignes.append(m("v") + "▸ %s +%d (%d)" % (R.NOMS_CARAC[k], v, P_apres["car"][k]))
    for cle, titre in (("dons", "Don"), ("styles", "Style"), ("comps", "Compétences"),
                       ("expertise", "Expertise"), ("tours", "Sorts mineurs"),
                       ("sorts", "Sorts"), ("grimoire", "Grimoire"),
                       ("decouvertes", "Découvertes"), ("manifestations", "Manifestations"),
                       ("arcanum", "Arcanum")):
        if rec.get(cle):
            lignes.append(m("v") + "▸ " + m("d") + titre + " : " + m("t") + ", ".join(rec[cle]))
    return "\n".join(lignes)


def monter(n, p):
    """Fait passer le héros au niveau suivant (choix guidés)."""
    if not H.moderne(p) or p.get("niveau", 1) >= PG.NIVEAU_MAX:
        return False
    N = p.get("niveau", 1) + 1
    P = H.fiche(p)
    annoncer(p, N, gains(p, N, P))
    rec = {"niveau": N}
    liste = etapes(p, N, P)
    i = 0
    while True:
        while i < len(liste):
            ok = liste[i](p, N, rec, P)
            i = i + 1 if ok else max(0, i - 1)
        if rec.get("decouvertes"):
            rec["sorts"] = list(rec.get("sorts", [])) + [
                s for s in rec["decouvertes"] if s not in rec.get("sorts", [])]
        essai = dict(p)
        essai["prog"] = list(p.get("prog", [])) + [rec]
        essai["niveau"] = N
        P2 = H.fiche(essai)
        opts = [Option("Valider le niveau %d" % N, apercu=("NIVEAU %d" % N, recap(p, N, rec,
                                                                                    P2))),
                Option("Revoir mes choix", apercu=("REVOIR", m("t") + "Reprenez les étapes "
                                                                      "de ce niveau."))]
        k = ui.choisir("NIVEAU %d · RÉCAPITULATIF" % N, opts, retour=False)
        if k == 0:
            break
        i = 0
    rec.pop("decouvertes", None)
    p.setdefault("prog", []).append(rec)
    p["niveau"] = N
    H.rafraichir(p)
    H.sauver(n, p)
    return True
