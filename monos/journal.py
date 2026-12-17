# -*- coding: utf-8 -*-
"""Le journal de quête (touche j) : objectifs, récit de l'aventure, indices, personnages
croisés, chronique des aventures passées et carnet de route du héros."""
import ui
from ui import m

SIGNES = {"lieu": ("▸", "d"), "combat": ("✦", "r"), "objet": ("·", "A"), "imprevu": ("✦", "a"),
          "recit": ("·", "t"), "indice": ("·", "v"), "objectif": ("✓", "v")}
CARNET = [("aventures", "aventure terminée", "aventures terminées"),
          ("victoires", "combat gagné", "combats gagnés"),
          ("lieux", "lieu exploré", "lieux explorés"),
          ("fouilles", "fouille", "fouilles"),
          ("trouvailles", "trouvaille", "trouvailles"),
          ("indices", "indice", "indices"),
          ("imprevus", "imprévu", "imprévus"),
          ("critiques", "réussite critique", "réussites critiques"),
          ("fumbles", "échec critique", "échecs critiques")]


# ----------------------------------------------------------------------------- écrire
def noter(st, genre, texte):
    """Ajoute une ligne au récit de l'aventure en cours (sans doublon immédiat)."""
    if st is None:
        return
    j = st.setdefault("journal", [])
    if j and j[-1] == [genre, texte]:
        return
    j.append([genre, texte])
    del j[:-80]


def indice(st, texte):
    if st is None:
        return False
    liste = st.setdefault("indices", [])
    if texte in liste:
        return False
    liste.append(texte)
    return True


def objectif(st, cle, texte):
    obj = st.setdefault("objectifs", [])
    if any(o[0] == cle for o in obj):
        return False
    obj.append([cle, texte, False])
    return True


def accomplir(st, cle):
    for o in st.setdefault("objectifs", []):
        if o[0] == cle and not o[2]:
            o[2] = True
            noter(st, "objectif", o[1])
            return o[1]
    return None


def pnj(p, nom, texte):
    d = p.setdefault("pnj", {})
    nouveau = nom not in d
    d[nom] = texte
    return nouveau


def chroniquer(p, adv, st, issue, date):
    """Garde la trace d'une aventure terminée."""
    faits = [o[1] for o in st.get("objectifs", []) if o[2]]
    p.setdefault("chronique", []).append({
        "titre": adv["titre"], "issue": issue, "date": date,
        "lieux": len(st.get("visites", [])), "objectifs": faits[:6]})
    del p["chronique"][:-30]


# ----------------------------------------------------------------------------- lire
def _section(lignes, titre):
    if lignes:
        lignes.append("")
    lignes.append(m("A") + titre)


def texte(p):
    import aventures as AV
    st = p.get("aventure")
    adv = AV.par_id(st["id"]) if st else None
    L = []
    if p.get("quete"):
        L.append(m("A") + "VOTRE BUT")
        L.append(m("t") + p["quete"])
        L.append("")
    c = p.get("contrat")
    ct = AV.par_id(c["id"]) if c else None
    if ct:
        import contrats as CT
        L.append(m("A") + "CONTRAT EN COURS")
        L.append(m("t") + ct["titre"] + m("d") + " · prime %d po" % c.get("prime", 0))
        L.append(m("d") + "Commanditaire : " + m("t") + CT.contrat(ct)["commanditaire"])
        L.append("")
    if adv:
        L.append(m("A") + adv["titre"].upper())
        lieu = st.get("lieu_courant")
        if lieu:
            L.append(m("d") + "Vous êtes ici : " + m("t") + lieu)
        _section(L, "OBJECTIFS")
        obj = st.get("objectifs", [])
        if not obj:
            L.append(m("t") + "▸ " + adv["meta"].get("objectif", "Mener à bien « %s »." %
                                                     adv["titre"]))
        for cle, t, fait in [o for o in obj if not o[2]] + [o for o in obj if o[2]]:
            L.append((m("d") + "✓ " if fait else m("t") + "▸ ") + t)
        if st.get("indices"):
            _section(L, "INDICES")
            for t in st["indices"]:
                L.append(m("v") + "· " + m("t") + t)
        recit = st.get("journal", [])
        if recit:
            _section(L, "RÉCIT (du plus récent au plus ancien)")
            for genre, t in reversed(recit[-25:]):
                signe, role = SIGNES.get(genre, ("·", "t"))
                if genre == "objectif":
                    t = "Objectif accompli : " + t
                L.append(m(role) + signe + " " + m("t" if genre != "lieu" else "d") + t)
    else:
        L.append(m("A") + "AU REFUGE")
        L.append(m("t") + "Aucune aventure en cours. Le tableau des contrats vous attend.")
    if p.get("pnj"):
        _section(L, "PERSONNAGES")
        for nom, t in p["pnj"].items():
            L.append(m("a") + nom + m("d") + " · " + m("t") + t)
    if p.get("chronique"):
        _section(L, "CHRONIQUE")
        noms = {"victoire": ("réussie", "v"), "echec": ("échouée", "r"),
                "fuite": ("abandonnée", "d")}
        for c in reversed(p["chronique"][-12:]):
            mot, role = noms.get(c["issue"], (c["issue"], "t"))
            L.append(m("t") + c["titre"] + m(role) + " · " + mot + m("d") + " · " + c["date"])
            for o in c.get("objectifs", [])[:3]:
                L.append(m("d") + "  ✓ " + o)
    cpt = p.get("compteurs", {})
    morceaux = []
    for cle, un, plusieurs in CARNET:
        if cpt.get(cle):
            morceaux.append("%d %s" % (cpt[cle], un if cpt[cle] == 1 else plusieurs))
    if morceaux:
        _section(L, "CARNET DE ROUTE")
        L.append(m("t") + ", ".join(morceaux) + ".")
    return "\n".join(L)


def ouvrir(n, p):
    import succes as SU
    t = SU.titre(p)
    ui.lire("JOURNAL", texte(p), droite=ui.couper(p["nom"] + (" « %s »" % t if t else ""), 30))
