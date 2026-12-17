"""Combats au tour par tour, d'après les règles du SRD 5.2.1 (simplifiées pour un héros seul)."""
import random

import bestiaire as B
import equipement as EQ
import heros as H
import progression as PG
import regles as R
import ui
import vue as VU
from ui import Option, m

PHYS = ("contondants", "perforants", "tranchants")
BLOQUANTS = ("endormi", "paralysé", "neutralisé", "étourdi")
RETIRES = ("banni", "renvoyé", "mort", "fui")
REPETES = ("paralysé", "neutralisé", "effrayé", "entravé", "aveuglé", "ralenti", "affaibli")


def d20(avantage=0):
    a, b = random.randint(1, 20), random.randint(1, 20)
    if avantage > 0:
        return max(a, b)
    if avantage < 0:
        return min(a, b)
    return a


class Monstre(object):
    def __init__(self, base, nom):
        self.b, self.nom = base, nom
        self.pv = self.pvmax = base["pv"]
        self.etats = {}
        self.recharge = True
        self.touche = False  # éclair rouge sur l'image quand il est blessé
        self.feu_recu = False
        self.radiant_recu = False
        self.malus_att = 0

    @property
    def actif(self):
        return self.pv > 0 and not any(e in self.etats for e in RETIRES)

    def peut_agir(self):
        return self.actif and not any(e in self.etats for e in BLOQUANTS)

    def le(self):
        if self.b.get("propre"):
            return self.nom
        nom = self.nom[0].lower() + self.nom[1:]
        if nom[0] in "aeéèêiîoôuh":
            return "l'" + nom
        return ("la " if self.b.get("feminin") else "le ") + nom


def creer_monstres(liste, perso=None):
    """« Squelette*2, Goule » → instances numérotées."""
    perso = perso or {}
    out, compte = [], {}
    for nom, nb in liste:
        compte[nom] = compte.get(nom, 0) + nb
    vus = {}
    for nom, nb in liste:
        base = perso.get(nom) or B.chercher(nom)
        for _ in range(nb):
            vus[nom] = vus.get(nom, 0) + 1
            affiche = nom if compte[nom] == 1 else "%s %d" % (nom, vus[nom])
            mo = Monstre(base, affiche)
            mo.espece = nom  # le nom de la liste, pour savoir qui est tombé
            out.append(mo)
    return out


def multiplier(expr, k):
    return H.multiplier_des(expr, k) if k > 1 else expr


class Combat(object):
    def __init__(self, n, p, monstres, lieu, fuite, vue=None, prep=None):
        self.n, self.p, self.lieu, self.fuite = n, p, lieu, fuite
        self.prep = dict(prep or {})  # préparatifs faits avant le combat (exploration)
        self.frappes = [list(x) for x in self.prep.get("frappes", [])]
        self.vue = vue          # image du lieu (vue à la première personne)
        self.blesse = False     # le héros vient d'être touché : l'image rougit
        self.lignes_image = {}  # hauteur de l'image selon la taille de l'écran
        for mo in monstres:
            mo.lutin = next((x for x in (mo.b.get("nom"), mo.b.get("modele"), mo.nom)
                             if x and VU.sprite(x)), None)
        self.P = H.fiche(p)
        self.E = R.valides(p["choix"])
        self.classe = self.E["classe"]
        self.niv = self.P["niveau"]
        self.cb = self.P["combat"]
        self.mods = self.P["mods"]
        self.res = p.setdefault("res", {})
        self.monstres = monstres
        self.journal = []
        self.round = 0
        self.pvt = self.prep.get("pvt", 0)
        self.buffs = {}
        self.conc = None  # (nom du sort, effet)
        self.zones = []
        self.rage = False
        self.temeraire = False
        self.reaction = False
        self.etats = {}
        self.arme = 0
        self.sournoise_faite = False
        self.proie_faite = False
        self.frenesie_faite = False
        self.avantage_cible = {}
        self.sape = {}
        self.choisi = 0
        self.rapide = not ui.OPTIONS.get("effets")
        armes = self.armes()
        self.arme = max(range(len(armes)), key=lambda i: (
            H.moyenne(self.des_arme(armes[i])) + 0.6 * armes[i][1]))
        en_main = EQ.etiquette_arme(p) if H.moderne(p) else None
        if en_main:  # l'arme que le héros a prise en main dans son sac
            self.arme = next((i for i, a in enumerate(armes) if a[0] == en_main), self.arme)
        elif H.moderne(p) and "equipe" in p:
            self.arme = next((i for i, a in enumerate(armes) if a[0] == "Mains nues"),
                             self.arme)

    # ------------------------------------------------------------ journal et affichage
    def dire(self, texte, role="t"):
        self.journal.append((role, texte))
        self.journal = self.journal[-30:]

    def ecran(self, options=None, pos=0, flash=False, titre_menu=None):
        W = ui.largeur_utile()
        cols, rows = ui.taille()
        p = self.p
        haut = [ui.bandeau("COMBAT · " + self.lieu.upper(), "round %d" % max(1, self.round))]
        vie, maxi = p["vie"], max(1, p["pvmax"])
        plein = int(round(W * float(vie) / maxi))
        haut.append(m("r" if vie * 3 <= maxi else "v") + "━" * plein + m("f") + "─" * (W - plein))
        etat = []
        if self.pvt:
            etat.append("+%d PVt" % self.pvt)
        if self.rage:
            etat.append("Rage")
        if self.conc:
            etat.append(self.conc[0])
        for e in self.etats:
            etat.append(e)
        g = m("b") + p["nom"] + m("d") + " · PV " + m("t") + "%d/%d" % (vie, p["pvmax"]) \
            + m("d") + " · CA " + m("t") + "%d" % self.ca()
        d = m("a") + ", ".join(etat) if etat else ""
        if ui.largeur(g) + ui.largeur(d) + 2 <= W:
            haut.append(g + " " * (W - ui.largeur(g) - ui.largeur(d)) + d)
        else:
            haut += [ui.couper(g, W), ui.couper(d, W)] if d else [ui.couper(g, W)]
        haut += self.rangees_image(rows, len(haut))
        haut.append("")
        corps = []
        for mo in self.monstres:
            if mo.pv <= 0 or any(e in mo.etats for e in RETIRES):
                quoi = "vaincu" if mo.pv <= 0 else ("en fuite" if "renvoyé" in mo.etats or
                                                    "fui" in mo.etats else "hors combat")
                corps.append(m("x") + "  ✕ " + ui.remplir(mo.nom, W - 18) + quoi)
                continue
            larg = 12
            k = int(round(larg * float(mo.pv) / mo.pvmax))
            role = "r" if mo.pv * 3 <= mo.pvmax else "a"
            note = ""
            if mo.etats:
                note = " " + m("d") + ",".join(sorted(mo.etats))[:12]
            nom = ui.couper(mo.nom, W - larg - 14)
            corps.append(m("t") + "  " + ui.remplir(nom, W - larg - 12) + m(role) + "━" * k
                         + m("f") + "─" * (larg - k) + m("d") + " %3d" % mo.pv + note)
        corps.append("")
        n_opts = len(options) if options else 0
        place = rows - 1 - len(haut) - len(corps) - (n_opts + 2 if options else 1)
        lignes_j = []
        for role, txt in self.journal:
            lignes_j += ui.envelopper(m(role) + txt, W)
        if place > 0:
            corps += lignes_j[-place:] if lignes_j else []
            corps += [""] * (place - min(place, len(lignes_j)))
        if options:
            corps.append(m("f") + "─" * W if not titre_menu else m("A") + titre_menu)
            for i, (label, tag, actif) in enumerate(options):
                corps.append(ui._rangee("%d  %s" % (i + 1, label), tag, i == pos, flash,
                                        not actif))
        aide = ui.pied(("↑↓", "choisir"), ("→", "valider"), ("i", "sac")) if options else \
            ui.pied(("Entrée", "continuer"))
        return ui._composer(haut, corps, aide)

    def rangees_image(self, rows, occupe):
        """Le lieu et les monstres encore debout, à hauteur constante pendant le combat."""
        if self.vue is None or not VU.actif():
            return []
        if rows not in self.lignes_image:
            reste = 1 + 1 + len(self.monstres) + 1 + 9 + 3  # pied, liste, menu, journal
            self.lignes_image[rows] = VU.place(rows, occupe + reste)
        nb = self.lignes_image[rows]
        if not nb:
            return []
        debout = [(mo.lutin, mo.touche) for mo in self.monstres
                  if mo.lutin and mo.pv > 0 and not any(e in mo.etats for e in RETIRES)]
        focus = 0.55
        haut = VU.fenetre(self.vue.h, nb, focus)
        cadre = (haut, haut + 2 * min(nb, self.vue.h // 2))
        cle = (tuple(debout), self.blesse, cadre)
        if getattr(self, "_compo", (None,))[0] != cle:  # on ne recompose que si ça change
            self._compo = (cle, VU.combat(self.vue, debout, self.blesse, cadre))
        return VU.rangees(self._compo[1], nb, focus=focus)

    def calmer(self):
        """Fin des éclairs : les monstres touchés et l'image rouge redeviennent normaux."""
        self.blesse = False
        for mo in self.monstres:
            mo.touche = False

    def montrer(self, attente=0.35):
        ui.peindre(self.ecran())
        if not self.rapide:
            if ui._attendre(attente * ui.FACTEURS.get(ui.OPTIONS.get("vitesse"), 1.0)):
                ui.vider()
                self.rapide = True
        self.calmer()

    def menu(self, options, titre_menu=None, retour=False, pos0=0):
        """options = [(label, tag, actif)] ; renvoie l'index ou None."""
        pos = pos0 if 0 <= pos0 < len(options) and options[pos0][2] else 0
        if not options[pos][2]:
            pos = next((i for i, o in enumerate(options) if o[2]), 0)
        premier = True
        while True:
            ui.peindre(self.ecran(options, pos, titre_menu=titre_menu))
            if premier:
                self.calmer()
                premier = False
            k = ui.touche()
            if k in ui.HAUT or k in ui.BAS:
                sens = -1 if k in ui.HAUT else 1
                i = pos
                for _ in range(len(options)):
                    i = (i + sens) % len(options)
                    if options[i][2]:
                        break
                pos = i
            elif k in ("i", "I"):
                H.inventaire(self.n, self.p, contexte="combat")
                self.suivre_arme()
                ui.transition(self.ecran(options, pos, titre_menu=titre_menu))
            elif k in ui.VALIDER or k in ui.DROITE or (len(k) == 1 and k.isdigit()):
                if k.isdigit():
                    i = int(k) - 1
                    if not (0 <= i < len(options)) or not options[i][2]:
                        continue
                    pos = i
                if not options[pos][2]:
                    continue
                ui._eclair(self.ecran(options, pos, flash=True, titre_menu=titre_menu))
                return pos
            elif retour and (k in ui.GAUCHE or k in ui.RETOUR):
                return None

    # ------------------------------------------------------------ valeurs du héros
    def ca(self):
        ca = self.P["ca"]
        b = self.buffs
        if b.get("ca_base") and self.P["source_ca"] in ("sans armure",):
            ca = max(ca, b["ca_base"] + self.mods["DEX"])
        if b.get("ca_min"):
            ca = max(ca, b["ca_min"])
        ca += b.get("ca", 0) + b.get("ca_round", 0)
        return ca

    def vivants(self):
        return [mo for mo in self.monstres if mo.actif]

    def car_sort(self):
        mg = self.P["magie"]
        if mg:
            return mg["carac"]
        for _, k, _ in self.P["autres_sorts"]:
            return k
        return "INT"

    def dd_sort(self):
        k = self.car_sort()
        return 8 + self.P["maitrise"] + self.mods[k] + (1 if self.buffs.get("innee") else 0)

    def att_sort(self):
        return self.P["maitrise"] + self.mods[self.car_sort()]

    # ------------------------------------------------------------ dégâts
    def degats_monstre(self, mo, valeur, type_, source="vous"):
        if valeur <= 0 or not mo.actif:
            return 0
        if type_ in mo.b["imm"]:
            self.dire("%s est immunisé (%s)." % (mo.nom, type_), "d")
            return 0
        ignore = "Faveur d'attaque irrésistible" in self.P["dons"] and type_ in PHYS
        if type_ in mo.b["res"] and not ignore:
            valeur //= 2
        if type_ in mo.b["vul"]:
            valeur *= 2
        if "affaibli" in mo.etats:
            pass
        mo.pv = max(0, mo.pv - valeur)
        mo.touche = True
        if type_ in ("feu", "acide"):
            mo.feu_recu = True
        if type_ == "radiants":
            mo.radiant_recu = True
        mo.etats.pop("endormi", None)
        if mo.pv <= 0:
            self.dire("%s s'effondre !" % mo.nom, "v")
            self.benediction_tenebreux()
        return valeur

    def benediction_tenebreux(self):
        if self.classe == "Occultiste" and self.niv >= 3:
            gain = max(1, self.mods["CHA"] + self.niv)
            if gain > self.pvt:
                self.pvt = gain
                self.dire("Bénédiction du ténébreux : %d PV temporaires." % gain, "a")

    def blesser_heros(self, valeur, type_, attaque=None):
        """Applique des dégâts au héros ; renvoie les dégâts réellement subis."""
        if valeur <= 0:
            return 0
        resist = list(self.P["resist"]) + list(self.buffs.get("resist", []))
        if self.rage and type_ in PHYS:
            resist.append(type_)
        if type_ in resist:
            valeur //= 2
        if attaque and not self.reaction:
            if self.classe == "Roublard" and self.niv >= 5:
                valeur //= 2
                self.reaction = True
                self.dire("Esquive instinctive : dégâts divisés par deux.", "a")
            elif self.classe == "Moine" and self.niv >= 3 and type_ in PHYS:
                reduit = random.randint(1, 10) + self.mods["DEX"] + self.niv
                valeur = max(0, valeur - reduit)
                self.reaction = True
                self.dire("Déviation d'assaut : -%d dégâts." % reduit, "a")
        if self.pvt:
            absorbe = min(self.pvt, valeur)
            self.pvt -= absorbe
            valeur -= absorbe
        self.p["vie"] = max(0, self.p["vie"] - valeur)
        if valeur:
            self.blesse = True
        if valeur and self.conc:
            dd = max(10, valeur // 2)
            av = 1 if "Esprit occulte" in self.P["manifestations"] else 0
            if d20(av) + self.P["bonus_sauv"]["CON"] < dd:
                self.dire("Votre concentration se brise : %s prend fin." % self.conc[0], "r")
                self.finir_conc()
        if self.p["vie"] <= 0:
            self.tomber()
        return valeur

    def tomber(self):
        if self.rage and self.niv >= 11:
            dd = 10 + 5 * self.res.get("implacable", 0)
            self.res["implacable"] = self.res.get("implacable", 0) + 1
            if d20() + self.P["bonus_sauv"]["CON"] >= dd:
                self.p["vie"] = 2 * self.niv
                self.dire("Rage implacable : vous restez debout !", "A")
                return
        if self.E["espece"] == "Orc" and not self.p.get("acharne"):
            self.p["vie"], self.p["acharne"] = 1, True
            self.dire("Acharnement : vous restez debout avec 1 PV !", "A")

    def finir_conc(self):
        if not self.conc:
            return
        nom, e = self.conc
        self.conc = None
        self.zones = [z for z in self.zones if z[0] != nom]
        for cle in (e.get("b") or {}):
            self.buffs.pop(cle, None)
        for mo in self.monstres:
            for et in ("maudit", "illuminé", "ralenti", "affaibli", "entravé", "paralysé",
                       "neutralisé", "effrayé", "aveuglé"):
                if mo.etats.get(et) == ("conc", nom):
                    mo.etats.pop(et, None)

    # ------------------------------------------------------------ jets du héros
    def jet_attaque(self, bonus, cible, avantage=0, critique=20):
        av = avantage
        if self.temeraire:
            av += 1
        if cible.etats.get("à terre") or cible.etats.get("entravé") or cible.etats.get(
                "aveuglé") or cible.etats.get("illuminé") or cible.etats.get("paralysé") or \
                cible.etats.get("étourdi") or cible.etats.get("endormi"):
            av += 1
        if self.avantage_cible.pop(cible.nom, False):
            av += 1
        if self.buffs.get("avantage"):
            av += 1
        if self.etats.get("entravé"):
            av -= 1
        de = d20(1 if av > 0 else (-1 if av < 0 else 0))
        bonus += self.buffs.get("att_fixe", 0) + self.prep.get("toucher", 0)
        if self.buffs.get("att"):
            bonus += H.des(self.buffs["att"])
        ca = cible.b["ca"] - (2 if "ralenti" in cible.etats else 0)
        auto_crit = any(cible.etats.get(e) for e in ("paralysé", "endormi"))
        if de >= critique:
            return de, bonus, True, True
        if de == 1:
            return de, bonus, False, False
        touche = de + bonus >= ca
        if not touche and "Faveur de prouesse martiale" in self.P["dons"] and \
                not self.res.get("prouesse_tour"):
            self.res["prouesse_tour"] = True
            self.dire("Faveur de prouesse martiale : le raté devient un coup.", "A")
            touche = True
        return de, bonus, touche, touche and auto_crit

    def jet_sauv_monstre(self, mo, carac, dd):
        av = 0
        if carac == "DEX" and mo.etats.get("entravé"):
            av = -1
        bonus = mo.b["sauv"]
        if mo.etats.get("maudit"):
            bonus -= random.randint(1, 4)
        if carac in ("FOR", "DEX") and any(mo.etats.get(e) for e in ("paralysé", "étourdi")):
            return False
        return d20(av) + bonus >= dd

    # ------------------------------------------------------------ armes
    def armes(self):
        return [a for a in self.P["attaques"]]

    def des_arme(self, a):
        nom, toucher, degats, type_, botte = a
        des = degats.split(" (")[0]
        if "(" in degats and "à 2 mains" in degats and not EQ.bouclier_equipe(self.p):
            des = degats.split("(")[1].split(" à 2")[0]
        if nom == "Mains nues" and self.classe == "Moine":
            des = "1d%d%+d" % (self.cb["arts"], max(self.mods["FOR"], self.mods["DEX"]))
        return des

    def finesse_ou_distance(self, a):
        base = R.arme_de(a[0])
        if not base:
            return False
        ar = R.ARMES[base]
        return ar["genre"] == "dist" or "Finesse" in ar["props"]

    def corps_a_corps(self, a):
        base = R.arme_de(a[0])
        return a[0] == "Mains nues" or (base and R.ARMES[base]["genre"] == "cac")

    def frappe(self, a, cible, variante=None, premier=False):
        """Une attaque d'arme ; renvoie True si elle touche."""
        nom, toucher, degats, type_, botte = a
        bonus = toucher
        if self.buffs.get("sacree"):
            bonus += max(1, self.mods["CHA"])
        critique = self.cb["critique"]
        de, total, touche, crit = self.jet_attaque(bonus, cible, critique=critique)
        if not touche:
            self.dire("Vous ratez %s (%d)." % (cible.le(), de + total), "d")
            if botte == "Écorchure" and botte and self.botte_ok(a):
                mod = max(self.mods["FOR"], self.mods["DEX"]) if self.finesse_ou_distance(a) \
                    else self.mods["FOR"]
                if mod > 0:
                    self.degats_monstre(cible, mod, type_)
                    self.dire("Écorchure : %d dégâts malgré tout." % mod, "t")
            return False
        des = self.des_arme(a)
        mult = 2 if crit else 1
        val = self.rouler(des, mult, a)
        extra = []
        if self.rage and (nom == "Mains nues" or not self.finesse_ou_distance(a)) and \
                self.corps_a_corps(a):
            val += self.cb["degats_rage"]
            if self.niv >= 3 and self.temeraire and not self.frenesie_faite:
                self.frenesie_faite = True
                f = H.des("%dd6" % self.cb["degats_rage"]) * mult
                val += f
                extra.append("frénésie %d" % f)
        if self.buffs.get("arme"):
            val += self.buffs["arme"]
        val += self.prep.get("aiguise", 0)
        total_degats = self.degats_monstre(cible, val, type_)
        # dégâts supplémentaires
        sup = 0
        if self.cb["sournoise"] and not self.sournoise_faite and (
                self.finesse_ou_distance(a)):
            self.sournoise_faite = True
            s = H.des("%dd6" % self.cb["sournoise"]) * 1
            if crit:
                s += H.des("%dd6" % self.cb["sournoise"])
            sup += self.degats_monstre(cible, s, type_)
            extra.append("sournoise %d" % s)
        if self.buffs.get("plus"):
            de_plus = self.buffs["plus"]
            if self.classe == "Rôdeur" and self.niv >= 20 and de_plus == "1d6":
                de_plus = "1d10"
            s = H.des(de_plus) * mult
            sup += self.degats_monstre(cible, s, self.buffs.get("plus_t", type_))
            extra.append("%s %d" % (self.conc[0] if self.conc else "magie", s))
        if self.classe == "Rôdeur" and self.niv >= 3 and not self.proie_faite and \
                cible.pv + val < cible.pvmax:
            self.proie_faite = True
            s = H.des("1d8") * mult
            sup += self.degats_monstre(cible, s, type_)
            extra.append("proie %d" % s)
        if self.classe == "Paladin" and self.niv >= 11 and self.corps_a_corps(a):
            s = H.des("1d8") * mult
            sup += self.degats_monstre(cible, s, "radiants")
            extra.append("radiant %d" % s)
        if self.classe in ("Clerc", "Druide") and self.niv >= 7 and not self.res.get(
                "impact_tour"):
            self.res["impact_tour"] = True
            s = H.des("%dd8" % (2 if self.niv >= 14 else 1)) * mult
            sup += self.degats_monstre(cible, s, "radiants" if self.classe == "Clerc"
                                       else "feu")
            extra.append("impact %d" % s)
        if variante and variante.get("chatiment"):
            nv = variante["chatiment"]
            s = H.des("%dd8" % (1 + nv)) * mult
            if cible.b["type"] in ("mort-vivant", "fiélon"):
                s += H.des("1d8") * mult
            sup += self.degats_monstre(cible, s, "radiants")
            extra.append("châtiment %d" % s)
        if variante and variante.get("enfers"):
            s = H.des("8d10")
            sup += self.degats_monstre(cible, s, "psychiques")
            extra.append("enfers %d" % s)
        for f in self.frappes:  # arme enflammée, eau bénite, bénédiction…
            if f[2] > 0 and cible.pv > 0:
                f[2] -= 1
                s = H.des(f[0]) * mult
                sup += self.degats_monstre(cible, s, f[1])
                extra.append("%s %d" % ({"feu": "flammes", "radiants": "lumière"}.get(
                    f[1], f[1]), s))
        msg = "%s %s : %d %s" % ("COUP CRITIQUE sur" if crit else "Vous touchez",
                                 cible.le(), total_degats + sup, type_)
        if extra:
            msg += " (" + ", ".join(extra) + ")"
        self.dire(msg + ".", "A" if crit else "v")
        # bottes d'arme
        if cible.actif and botte and self.botte_ok(a):
            dd = 8 + self.P["maitrise"] + max(self.mods["FOR"], self.mods["DEX"])
            if botte == "Ouverture":
                self.avantage_cible[cible.nom] = True
            elif botte == "Sape":
                cible.etats["sapé"] = 1
            elif botte == "Renversement" and not self.jet_sauv_monstre(cible, "CON", dd):
                cible.etats["à terre"] = 1
                self.dire("%s tombe à terre." % cible.nom, "a")
        if variante and variante.get("etourdir") and cible.actif:
            if not self.jet_sauv_monstre(cible, "CON", 8 + self.P["maitrise"] + self.mods[
                    "SAG"]):
                cible.etats["étourdi"] = 1
                self.dire("%s est étourdi !" % cible.nom, "a")
            else:
                self.dire("%s résiste à l'étourdissement." % cible.nom, "d")
        return True

    def botte_ok(self, a):
        base = R.arme_de(a[0])
        return bool(base) and base in self.E.get("bottes", [])

    def rouler(self, des, mult, a=None):
        """Dés d'arme (doublés en critique) + modificateur ; style Armes à deux mains."""
        total = 0
        expr = des.replace(" ", "")
        import re
        deux_mains = a is not None and "Armes à deux mains" in self.P["styles"]
        for signe, terme in re.findall(r"([+-]?)([^+-]+)", expr):
            k = -1 if signe == "-" else 1
            if "d" in terme:
                n, f = terme.split("d")
                for _ in range(int(n or 1) * mult):
                    r = random.randint(1, int(f))
                    if deux_mains and r < 3:
                        r = 3
                    total += k * r
            elif terme.isdigit():
                total += k * int(terme)
        return max(1, total)

    # ------------------------------------------------------------ actions du héros
    def choisir_cible(self, titre="CIBLE"):
        vivants = self.vivants()
        if len(vivants) == 1:
            return vivants[0]
        opts = [(mo.nom, "%d PV" % mo.pv, True) for mo in vivants]
        i = self.menu(opts, titre_menu=titre, retour=True)
        return None if i is None else vivants[i]

    def action_attaque(self, variante=None):
        armes = self.armes()
        a = armes[min(self.arme, len(armes) - 1)]
        if len([x for x in armes if x[0] != "Mains nues"]) > 1 or (variante or {}).get(
                "choisir_arme"):
            opts = [(x[0], "%s · %s" % (R.signe(x[1]), self.des_arme(x)) + (
                " · en main" if j == self.arme else ""), True) for j, x in enumerate(armes)]
            i = self.menu(opts, titre_menu="ARME", retour=True, pos0=self.arme)
            if i is None:
                return False
            self.arme = i
            a = armes[i]
            self.prendre_en_main(a[0])
        cible = self.choisir_cible()
        if cible is None:
            return False
        nb = self.cb["attaques"]
        if self.classe == "Occultiste" and "Lame assoiffée" in self.P["manifestations"]:
            nb = 2 + (1 if "Lame dévorante" in self.P["manifestations"] else 0)
        if self.buffs.get("attaques"):
            nb += self.buffs["attaques"]
        if variante and variante.get("temeraire"):
            self.temeraire = True
        for k in range(nb):
            if not cible.actif:
                autres = self.vivants()
                if not autres:
                    break
                cible = autres[0]
            v = variante if k == 0 else (variante if variante and variante.get(
                "etourdir") else None)
            if v and v.get("chatiment") and k > 0:
                v = None
            self.frappe(a, cible, v, premier=(k == 0))
            self.montrer(0.25)
        if self.classe == "Moine":
            mains = [x for x in armes if x[0] == "Mains nues"][0]
            coups = 1
            if variante and variante.get("deluge"):
                coups = 3 if self.niv >= 10 else 2
            for _ in range(coups):
                vivants = self.vivants()
                if not vivants:
                    break
                c = cible if cible.actif else vivants[0]
                self.frappe(mains, c)
                self.montrer(0.25)
        return True

    def sorts_combat(self):
        """[(nom, niveau du sort, effet, source)] utilisables en combat."""
        out = []
        mg = self.P["magie"]
        connus = []
        if mg:
            for s in mg["tours"]:
                connus.append((s, 0, "classe"))
            for s in mg["sorts"] + mg["toujours"]:
                connus.append((s, self.niveau_sort(s), "classe"))
            for s in mg.get("arcanum", []):
                connus.append((s, self.niveau_sort(s), "arcanum"))
        for titre, k, liste in self.P["autres_sorts"]:
            for s in liste:
                connus.append((s, self.niveau_sort(s), "don"))
        vus = set()
        for s, nv, src in connus:
            if s in vus or s not in PG.EFFETS:
                continue
            vus.add(s)
            out.append((s, nv, PG.EFFETS[s], src))
        out.sort(key=lambda x: (x[1], x[0]))
        return out

    def niveau_sort(self, nom):
        if nom in R.SORTS:
            return R.SORTS[nom]["niv"]
        for listes in PG.LISTES_COMPLETES.values():
            for nv, noms in listes.items():
                if nom in noms:
                    return nv
        for tours, sorts in R.LISTES.values():
            if nom in tours:
                return 0
            if nom in sorts:
                return 1
        return 1

    def emplacements_libres(self):
        """{niveau: nombre restant}."""
        mg = self.P["magie"]
        if not mg:
            return {}
        utilises = self.res.setdefault("empl", [])
        out = {}
        for i, nb in enumerate(mg["emplacements"]):
            u = utilises[i] if i < len(utilises) else 0
            if nb - u > 0:
                out[i + 1] = nb - u
        return out

    def depenser(self, niveau):
        u = self.res.setdefault("empl", [])
        while len(u) < niveau:
            u.append(0)
        u[niveau - 1] += 1

    def emplacement_pour(self, nv):
        libres = self.emplacements_libres()
        for k in sorted(libres):
            if k >= nv:
                return k
        return None

    def action_sort(self):
        sorts = self.sorts_combat()
        if not sorts:
            return None
        opts = []
        gratuit = {}
        for s, nv, e, src in sorts:
            tag = "tour" if nv == 0 else "niv %d" % nv
            ok = True
            if nv > 0:
                if src == "arcanum":
                    ok = s not in self.res.get("arcanum", [])
                    tag = "arcanum"
                elif s == "marque du chasseur" and self.res.get("ennemi", 0) < self.cb["ennemi"]:
                    gratuit[s] = True
                    tag = "gratuit"
                elif s == "châtiment divin":
                    ok = False
                elif src == "don" and not self.res.get("don_" + s):
                    gratuit[s] = True
                    tag = "gratuit"
                else:
                    ok = self.emplacement_pour(nv) is not None
            if e["m"] == "chat":
                ok = False
            if e.get("reac"):
                tag += " · réaction"
                ok = ok and not self.reaction
            opts.append((s, tag, ok))
        libres = self.emplacements_libres()
        titre = "SORTS · " + (" ".join("%d:%d" % (k, v) for k, v in sorted(libres.items()))
                              if libres else "plus d'emplacement")
        i = self.menu(opts, titre_menu=titre, retour=True)
        if i is None:
            return None
        s, nv, e, src = sorts[i]
        empl = 0
        if nv > 0:
            if src == "arcanum":
                self.res.setdefault("arcanum", []).append(s)
                empl = nv
            elif gratuit.get(s):
                if s == "marque du chasseur":
                    self.res["ennemi"] = self.res.get("ennemi", 0) + 1
                else:
                    self.res["don_" + s] = True
                empl = nv
            else:
                empl = self.emplacement_pour(nv)
                self.depenser(empl)
        return self.lancer(s, nv, e, empl)

    def lancer(self, s, nv, e, empl):
        """Applique un sort ; renvoie 'action', 'reaction' ou None (annulé)."""
        mode = e["m"]
        sup = max(0, empl - nv) if nv else 0
        cmod = self.mods[self.car_sort()]

        def des_sort(base):
            expr = base
            if nv == 0 and e.get("r") != "faisceaux":
                expr = multiplier(base, self.cb["tour_mult"])
            if sup and e.get("p"):
                expr += "+" + "+".join([e["p"]] * sup)
            return expr

        def bonus_degats():
            b = 0
            if nv == 0 and ((self.classe in ("Clerc", "Druide") and self.niv >= 7) or (
                    s == "décharge occulte" and "Décharge déchirante" in
                    self.P["manifestations"])):
                b += max(0, cmod)
            if self.classe == "Magicien" and self.niv >= 10 and s in PG.EVOCATIONS:
                b += max(0, self.mods["INT"])
            if self.classe == "Ensorceleur" and self.niv >= 6 and e.get("t") == "feu":
                b += max(0, self.mods["CHA"])
            return b

        nom_aff = s[0].upper() + s[1:]
        if mode == "fuite":
            if self.fuite:
                self.dire("%s : vous vous échappez !" % nom_aff, "A")
                return "fuite"
            self.dire("Impossible de fuir ici : le sort se dissipe.", "r")
            return "action"
        if mode in ("soin", "pvt"):
            if mode == "soin":
                base = e["d"]
                val = H.des(des_sort(base), maxi=self.classe == "Clerc" and self.niv >= 17)
                if base.isdigit() and int(base) >= 700:
                    val = self.p["pvmax"]
                else:
                    val += max(0, cmod)
                if self.classe == "Clerc" and self.niv >= 3 and nv > 0:
                    val += 2 + empl
                avant = self.p["vie"]
                self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + val)
                self.dire("%s : vous récupérez %d PV." % (nom_aff, self.p["vie"] - avant), "v")
            else:
                val = H.des(des_sort(e["d"]))
                self.pvt = max(self.pvt, val)
                self.dire("%s : %d PV temporaires." % (nom_aff, val), "v")
            return "bonus" if s in ("mot de guérison", "mot de guérison de groupe") else "action"
        if mode == "buff":
            b = dict(e["b"])
            if b.get("pvt_tour"):
                b["pvt_tour"] = max(1, cmod)
            if b.get("arme"):
                b["arme"] = 1 if empl < 4 else (2 if empl < 6 else 3)
                b["att_fixe"] = b["arme"]
            if b.get("images"):
                self.buffs["images"] = 3
                self.dire("%s : trois doubles vous entourent." % nom_aff, "a")
                return "action"
            if e.get("reac"):
                self.buffs.update(b)
                self.reaction = True
                self.dire("%s : +5 à la CA jusqu'à votre prochain tour." % nom_aff, "a")
                return "reaction"
            if s in ("marque du chasseur", "maléfice", "bénédiction", "bouclier de la foi",
                     "hâte", "flou", "peau de pierre", "invisibilité suprême", "héroïsme",
                     "arme magique", "bouclier de feu", "peau d'écorce"):
                self.finir_conc()
                self.conc = (nom_aff, e)
            self.buffs.update(b)
            self.dire("%s fait effet." % nom_aff, "a")
            return "bonus" if s in ("marque du chasseur", "maléfice", "bouclier de la foi",
                                    "faveur divine") else "action"
        if mode == "zone":
            self.finir_conc()
            self.conc = (nom_aff, e)
            self.zones.append((nom_aff, e, des_sort(e["d"]), bonus_degats()))
            self.dire("%s : l'effet durera tout le combat (concentration)." % nom_aff, "a")
            self.appliquer_zone(self.zones[-1])
            return "action"
        if mode == "etat":
            cibles = self.vivants()
            if not cibles:
                return "action"
            if s in ("sommeil", "motif hypnotique", "nuage nauséabond", "terreur",
                     "lueurs féeriques", "enchevêtrement", "confusion", "toile d'araignée",
                     "couleurs dansantes", "imprécation"):
                visees = cibles
            else:
                c = self.choisir_cible("CIBLE DU SORT")
                if c is None:
                    return None
                visees = [c]
            conc = s not in ("injonction", "mot de pouvoir étourdissant", "mot de pouvoir "
                             "mortel", "parole divine", "mauvais œil", "sommeil")
            if conc:
                self.finir_conc()
                self.conc = (nom_aff, e)
            for c in visees:
                if e.get("ty") and c.b["type"] not in e["ty"]:
                    self.dire("%s n'a aucun effet sur %s." % (nom_aff, c.nom), "d")
                    continue
                if e.get("pv_max"):
                    if c.pv <= e["pv_max"]:
                        if e["e"] == "mort":
                            c.pv = 0
                            self.dire("%s : %s meurt sur le coup." % (nom_aff, c.nom), "A")
                        else:
                            c.etats[e["e"]] = 1
                            self.dire("%s : %s est %s." % (nom_aff, c.nom, e["e"]), "A")
                    else:
                        self.dire("%s est trop puissant pour %s." % (c.nom, nom_aff), "d")
                    continue
                if self.jet_sauv_monstre(c, e["c"], self.dd_sort()):
                    self.dire("%s résiste à %s." % (c.nom, nom_aff), "d")
                else:
                    c.etats[e["e"]] = ("conc", nom_aff) if conc else 1
                    self.dire("%s : %s est %s." % (nom_aff, c.nom, e["e"]), "A")
            return "action"
        # sorts de dégâts
        if mode == "chat":
            return None
        bonus_d = bonus_degats()
        if mode == "auto":
            nb = e["r"] + sup
            cibles = self.vivants()
            total = 0
            for k in range(nb):
                vivants = self.vivants()
                if not vivants:
                    break
                c = vivants[k % len(vivants)] if len(vivants) > 1 else vivants[0]
                v = H.des(e["d"]) + (bonus_d if k == 0 else 0)
                total += self.degats_monstre(c, v, e["t"])
            self.dire("%s : %d projectiles, %d dégâts de %s." % (nom_aff, nb, total, e["t"]),
                      "v")
            return "action"
        if mode == "att":
            nb = 1
            if e.get("r") == "faisceaux":
                nb = self.cb["tour_mult"]
            elif e.get("r"):
                nb = e["r"] + sup
            c = self.choisir_cible("CIBLE DU SORT")
            if c is None:
                return None
            for k in range(nb):
                if not c.actif:
                    vivants = self.vivants()
                    if not vivants:
                        break
                    c = vivants[0]
                av = 1 if self.buffs.get("innee") else 0
                de, total, touche, crit = self.jet_attaque(self.att_sort(), c, avantage=av)
                if touche:
                    expr = des_sort(e["d"]) if e.get("r") not in ("faisceaux",) else e["d"]
                    v = H.des(expr) * 1 + (H.des(expr) - 0 if crit else 0) + bonus_d
                    reel = self.degats_monstre(c, v, e["t"])
                    self.dire("%s touche %s : %d %s." % (nom_aff, c.le(), reel, e["t"]),
                              "A" if crit else "v")
                    if e.get("vol"):
                        soin = reel // 2
                        self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + soin)
                        self.dire("Vous absorbez %d PV." % soin, "v")
                    if s == "décharge occulte" and "Décharge répulsive" in \
                            self.P["manifestations"]:
                        pass
                else:
                    self.dire("%s rate %s (%d)." % (nom_aff, c.le(), de + total), "d")
                    if nv == 0 and self.classe == "Magicien" and self.niv >= 3:
                        v = H.des(des_sort(e["d"])) // 2
                        self.degats_monstre(c, v, e["t"])
                        self.dire("Sort mineur appuyé : %d dégâts quand même." % v, "t")
                self.montrer(0.2)
            return "action"
        if mode == "sauv":
            zone = s not in ("flamme sacrée", "moquerie cruelle", "aspersion acide",
                             "blessure", "épine mentale", "désintégration", "doigt de mort",
                             "contamination", "murmures dissonants", "représailles infernales",
                             "flétrissement")
            if zone:
                visees = self.vivants()
            else:
                c = self.choisir_cible("CIBLE DU SORT")
                if c is None:
                    return None
                visees = [c]
            jet = H.des(des_sort(e["d"])) + bonus_d
            for c in visees:
                reussi = self.jet_sauv_monstre(c, e["c"], self.dd_sort())
                v = jet
                if reussi:
                    if e.get("h"):
                        v = jet // 2
                    elif nv == 0 and self.classe == "Magicien" and self.niv >= 3:
                        v = jet // 2
                    else:
                        v = 0
                reel = self.degats_monstre(c, v, e["t"]) if v else 0
                self.dire("%s · %s : %s, %d %s." % (nom_aff, c.nom, "résiste" if reussi
                                                     else "touché", reel, e["t"]),
                          "t" if reussi else "v")
            return "action"
        return "action"

    def appliquer_zone(self, z):
        nom, e, expr, bonus = z
        vivants = self.vivants()
        if not vivants:
            return
        if e.get("att"):
            c = vivants[0]
            de, total, touche, crit = self.jet_attaque(self.att_sort(), c)
            if touche:
                v = H.des(expr) + (H.des(expr) if crit else 0) + bonus
                self.dire("%s frappe %s : %d %s." % (nom, c.le(), self.degats_monstre(
                    c, v, e["t"]), e["t"]), "v")
            else:
                self.dire("%s manque %s." % (nom, c.le()), "d")
            return
        jet = H.des(expr) + bonus
        for c in vivants:
            if e.get("c"):
                reussi = self.jet_sauv_monstre(c, e["c"], self.dd_sort())
                v = (jet // 2 if e.get("h") else 0) if reussi else jet
            else:
                v = jet
            if v:
                self.degats_monstre(c, v, e["t"])
        self.dire("%s frappe vos ennemis (%d %s)." % (nom, jet, e["t"]), "v")

    def aptitudes(self):
        """[(label, tag, actif, clé, coût)] — coût : 'bonus', 'action' ou 'libre'."""
        c, n, res, cb = self.classe, self.niv, self.res, self.cb
        out = []
        if c == "Barbare" and not self.rage:
            reste = cb["rage"] - res.get("rage", 0)
            out.append(("Entrer en Rage", "%d restante%s" % (reste, "s" if reste > 1 else ""),
                        reste > 0, "rage", "bonus"))
        if c == "Guerrier":
            reste = cb["souffle"] - res.get("souffle", 0)
            out.append(("Second souffle", "1d10+%d PV" % n, reste > 0 and
                        self.p["vie"] < self.p["pvmax"], "souffle", "bonus"))
            if cb["fougue"]:
                reste = cb["fougue"] - res.get("fougue", 0)
                out.append(("Fougue", "une action de plus", reste > 0, "fougue", "libre"))
        if c == "Paladin":
            reste = cb["imposition"] - res.get("imposition", 0)
            out.append(("Imposition des mains", "%d PV en réserve" % reste, reste > 0 and
                        self.p["vie"] < self.p["pvmax"], "imposition", "bonus"))
            if n >= 3:
                reste = cb["conduits"] - res.get("conduit", 0)
                out.append(("Arme sacrée", "conduit divin", reste > 0 and not
                            self.buffs.get("sacree"), "sacree", "action"))
        if c == "Clerc" and n >= 2:
            reste = cb["conduits"] - res.get("conduit", 0)
            morts = [mo for mo in self.vivants() if mo.b["type"] == "mort-vivant"]
            out.append(("Renvoi des morts-vivants", "conduit divin", reste > 0 and bool(morts),
                        "renvoi", "action"))
            des = "%dd8" % (1 if n < 7 else 2 if n < 13 else 3 if n < 18 else 4)
            out.append(("Étincelle divine", des + " radiants", reste > 0, "etincelle",
                        "action"))
            if n >= 3:
                out.append(("Survivance", "%d PV" % (5 * n), reste > 0 and self.p["vie"] <
                            self.p["pvmax"], "survivance", "action"))
        if c == "Druide" and n >= 2:
            reste = cb["formes"] - res.get("formes", 0)
            out.append(("Forme sauvage", "%d PV temporaires" % n, reste > 0, "forme", "bonus"))
            if n >= 3:
                d = 2 if n < 10 else 3 if n < 14 else 4
                out.append(("Aval de la terre", "%dd6 à tous" % d, reste > 0, "aval", "action"))
        if c == "Ensorceleur" and not self.buffs.get("innee"):
            reste = cb["sorcellerie"] - res.get("sorcellerie", 0)
            out.append(("Sorcellerie innée", "sorts renforcés", reste > 0, "innee", "bonus"))
        if c == "Moine" and n >= 6:
            reste = max(1, self.mods["SAG"]) - res.get("plenitude", 0)
            out.append(("Plénitude physique", "1d%d+%d PV" % (cb["arts"], max(0, self.mods[
                "SAG"])), reste > 0 and self.p["vie"] < self.p["pvmax"], "plenitude", "bonus"))
        if c == "Rôdeur" and n >= 10:
            reste = max(1, self.mods["SAG"]) - res.get("infatigable", 0)
            out.append(("Infatigable", "PV temporaires", reste > 0, "infatigable", "action"))
        return out

    def utiliser(self, cle):
        res, n, cb = self.res, self.niv, self.cb
        if cle == "rage":
            res["rage"] = res.get("rage", 0) + 1
            self.rage = True
            self.dire("Vous entrez en Rage ! +%d aux dégâts, résistance aux coups." % cb[
                "degats_rage"], "A")
        elif cle == "souffle":
            res["souffle"] = res.get("souffle", 0) + 1
            gain = random.randint(1, 10) + n
            avant = self.p["vie"]
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + gain)
            self.dire("Second souffle : +%d PV." % (self.p["vie"] - avant), "v")
        elif cle == "fougue":
            res["fougue"] = res.get("fougue", 0) + 1
            self.dire("Fougue ! Vous gagnez une action.", "A")
        elif cle == "imposition":
            reste = cb["imposition"] - res.get("imposition", 0)
            besoin = min(reste, self.p["pvmax"] - self.p["vie"])
            res["imposition"] = res.get("imposition", 0) + besoin
            self.p["vie"] += besoin
            self.dire("Imposition des mains : +%d PV." % besoin, "v")
        elif cle == "sacree":
            res["conduit"] = res.get("conduit", 0) + 1
            self.buffs["sacree"] = True
            self.dire("Arme sacrée : votre arme rayonne (+%d pour toucher)." % max(
                1, self.mods["CHA"]), "A")
        elif cle == "renvoi":
            res["conduit"] = res.get("conduit", 0) + 1
            for mo in [x for x in self.vivants() if x.b["type"] == "mort-vivant"]:
                if self.jet_sauv_monstre(mo, "SAG", self.dd_sort()):
                    self.dire("%s résiste au renvoi." % mo.nom, "d")
                else:
                    if n >= 5:
                        v = H.des("%dd8" % max(1, self.mods["SAG"]))
                        self.degats_monstre(mo, v, "radiants")
                    if mo.actif:
                        mo.etats["renvoyé"] = 1
                        self.dire("%s fuit, terrifié par votre foi." % mo.nom, "A")
        elif cle == "etincelle":
            res["conduit"] = res.get("conduit", 0) + 1
            c = self.choisir_cible("CIBLE")
            if c is None:
                res["conduit"] -= 1
                return False
            d = "%dd8" % (1 if n < 7 else 2 if n < 13 else 3 if n < 18 else 4)
            v = H.des(d) + max(0, self.mods["SAG"])
            if self.jet_sauv_monstre(c, "CON", self.dd_sort()):
                v //= 2
            self.dire("Étincelle divine : %d radiants sur %s." % (
                self.degats_monstre(c, v, "radiants"), c.nom), "v")
        elif cle == "survivance":
            res["conduit"] = res.get("conduit", 0) + 1
            avant = self.p["vie"]
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + 5 * n)
            self.dire("Survivance : +%d PV." % (self.p["vie"] - avant), "v")
        elif cle == "forme":
            res["formes"] = res.get("formes", 0) + 1
            self.pvt = max(self.pvt, n)
            self.dire("Forme sauvage : %d PV temporaires." % n, "a")
        elif cle == "aval":
            res["formes"] = res.get("formes", 0) + 1
            d = "%dd6" % (2 if n < 10 else 3 if n < 14 else 4)
            v = H.des(d)
            for mo in self.vivants():
                vv = v // 2 if self.jet_sauv_monstre(mo, "CON", self.dd_sort()) else v
                self.degats_monstre(mo, vv, "nécrotiques")
            soin = H.des(d)
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + soin)
            self.dire("Aval de la terre : %d nécrotiques aux ennemis, +%d PV." % (v, soin), "v")
        elif cle == "innee":
            res["sorcellerie"] = res.get("sorcellerie", 0) + 1
            self.buffs["innee"] = True
            self.dire("Sorcellerie innée : DD des sorts +1, avantage aux attaques de sort.", "A")
        elif cle == "plenitude":
            res["plenitude"] = res.get("plenitude", 0) + 1
            gain = random.randint(1, self.cb["arts"]) + max(0, self.mods["SAG"])
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + gain)
            self.dire("Plénitude physique : +%d PV." % gain, "v")
        elif cle == "infatigable":
            res["infatigable"] = res.get("infatigable", 0) + 1
            g = random.randint(1, 8) + max(0, self.mods["SAG"])
            self.pvt = max(self.pvt, g)
            self.dire("Infatigable : %d PV temporaires." % g, "a")
        return True

    def variantes(self):
        """Attaques spéciales : [(label, tag, actif, variante)]."""
        c, n, res = self.classe, self.niv, self.res
        out = []
        if c == "Barbare" and n >= 2:
            out.append(("Attaque téméraire", "avantage, mais exposé", True, {"temeraire": 1}))
        if c == "Paladin" and n >= 2:
            libres = self.emplacements_libres()
            gratuit = not res.get("chatiment_gratuit")
            if libres or gratuit:
                nv = 1 if gratuit else min(libres)
                out.append(("Attaque + châtiment divin", "gratuit" if gratuit else
                            "emplacement niv %d" % nv, True, {"chatiment": nv,
                                                               "gratuit": gratuit}))
        if c == "Moine" and n >= 2:
            reste = self.cb["credo"] - res.get("credo", 0)
            out.append(("Déluge de coups", "1 crédo · %d restants" % reste, reste > 0,
                        {"deluge": 1, "credo": 1}))
            if n >= 5:
                out.append(("Frappe étourdissante", "1 crédo", reste > 0,
                            {"etourdir": 1, "credo": 1}))
        if c == "Occultiste" and n >= 14 and not res.get("enfers"):
            out.append(("Attaque + traversée des enfers", "8d10 psychiques", True,
                        {"enfers": 1}))
        return out

    # ------------------------------------------------------------ tour du héros
    def tour_heros(self):
        """Renvoie 'fuite' si le héros s'échappe, sinon None."""
        self.sournoise_faite = self.proie_faite = self.frenesie_faite = False
        self.res.pop("impact_tour", None)
        self.res.pop("prouesse_tour", None)
        self.temeraire = False
        self.buffs.pop("ca_round", None)
        self.reaction = False
        if self.etats.pop("paralysé", None):
            self.dire("Vous êtes paralysé et perdez votre tour.", "r")
            self.montrer(0.6)
            return None
        self.etats.pop("entravé", None)
        if self.buffs.get("pvt_tour"):
            self.pvt = max(self.pvt, self.buffs["pvt_tour"])
        if self.classe == "Guerrier" and self.niv >= 18 and 0 < self.p["vie"] <= self.p[
                "pvmax"] // 2:
            g = 5 + self.mods["CON"]
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + g)
            self.dire("Survivant : +%d PV." % g, "v")
        for z in list(self.zones):
            self.appliquer_zone(z)
        if not self.vivants():
            return None
        actions, bonus = 1, True
        while actions > 0 and self.vivants() and self.p["vie"] > 0:
            opts, quoi = [], []
            armes = self.armes()
            a = armes[min(self.arme, len(armes) - 1)]
            nb = self.cb["attaques"] + self.buffs.get("attaques", 0)
            opts.append(("Attaquer · %s" % a[0], "%s%s" % (R.signe(a[1]), " ×%d" % nb if nb > 1
                                                           else ""), True))
            quoi.append(("attaque", None))
            for label, tag, ok, v in self.variantes():
                opts.append((label, tag, ok))
                quoi.append(("variante", v))
            sorts = self.sorts_combat()
            if sorts:
                libres = self.emplacements_libres()
                lancable = any(nv == 0 or (e["m"] != "chat" and (
                    self.emplacement_pour(nv) is not None or src == "don" or
                    s == "marque du chasseur")) for s, nv, e, src in sorts)
                nb = sum(libres.values())
                tag = ("%d emplacement%s" % (nb, "s" if nb > 1 else "")) if self.P["magie"] \
                    else "%d sort%s" % (len(sorts), "s" if len(sorts) > 1 else "")
                opts.append(("Lancer un sort", tag, lancable))
                quoi.append(("sort", None))
            for label, tag, ok, cle, cout in self.aptitudes():
                actif = ok and (cout != "bonus" or bonus)
                opts.append((label, tag + (" · bonus" if cout == "bonus" else ""), actif))
                quoi.append(("aptitude", (cle, cout)))
            pots = H.potions(self.p)
            if pots:
                opts.append(("Boire une potion", "action bonus · %d" % sum(
                    R.nom_objet(o)[1] for o in pots), bonus and self.p["vie"] < self.p["pvmax"]))
                quoi.append(("potion", None))
            lancables = EQ.lancables(self.p) if H.moderne(self.p) else []
            if lancables:
                opts.append(("Lancer un objet", "action · %d" % len(lancables), True))
                quoi.append(("lancer", None))
            if self.fuite:
                b = max(self.P["bonus_comp"]["Athlétisme"], self.P["bonus_comp"]["Acrobaties"])
                opts.append(("Fuir", "%s" % R.signe(b), True))
                quoi.append(("fuir", None))
            i = self.menu(opts, titre_menu="VOTRE TOUR" + (" · action bonus utilisée"
                                                           if not bonus else ""),
                          pos0=self.choisi)
            self.choisi = i
            genre, val = quoi[i]
            if genre == "attaque":
                if self.action_attaque():
                    actions -= 1
            elif genre == "variante":
                v = val
                if v.get("credo"):
                    self.res["credo"] = self.res.get("credo", 0) + v["credo"]
                if v.get("chatiment"):
                    if v.get("gratuit"):
                        self.res["chatiment_gratuit"] = True
                    else:
                        self.depenser(v["chatiment"])
                if v.get("enfers"):
                    self.res["enfers"] = True
                if self.action_attaque(v):
                    actions -= 1
                else:
                    if v.get("credo"):
                        self.res["credo"] -= v["credo"]
            elif genre == "sort":
                r = self.action_sort()
                if r == "fuite":
                    return "fuite"
                if r == "action":
                    actions -= 1
                elif r == "bonus":
                    if bonus:
                        bonus = False
                    else:
                        actions -= 1
            elif genre == "aptitude":
                cle, cout = val
                if self.utiliser(cle):
                    if cle == "fougue":
                        actions += 1
                    elif cout == "bonus":
                        bonus = False
                    elif cout == "action":
                        actions -= 1
            elif genre == "potion":
                pots = H.potions(self.p)
                nom = pots[0]
                if len(pots) > 1:
                    j = self.menu([(o, H.soin_objet(o), True) for o in pots],
                                  titre_menu="POTION", retour=True)
                    if j is None:
                        continue
                    nom = pots[j]
                gain = H.boire(self.p, nom)
                self.dire("Vous buvez %s : +%d PV." % (R.nom_objet(nom)[0].lower(), gain), "v")
                bonus = False
            elif genre == "lancer":
                if self.lancer_objet():
                    actions -= 1
            elif genre == "fuir":
                b = max(self.P["bonus_comp"]["Athlétisme"], self.P["bonus_comp"]["Acrobaties"])
                dd = 10 + max(mo.b["init"] for mo in self.vivants()) + len(self.vivants())
                if self.classe == "Roublard" and self.niv >= 2:
                    dd -= 5
                jet = d20() + b
                if jet >= dd:
                    self.dire("Vous parvenez à fuir (%d) !" % jet, "A")
                    self.montrer(0.6)
                    return "fuite"
                self.dire("Vous ne parvenez pas à fuir (%d contre %d)." % (jet, dd), "r")
                actions -= 1
            self.montrer(0.3)
        return None

    # ------------------------------------------------------------ tour des monstres
    def tour_monstre(self, mo):
        if not mo.actif:
            return
        if mo.b["regen"] and mo.pv < mo.pvmax:
            bloque = (mo.b["nom"] == "Troll" and mo.feu_recu) or (
                "Vampire" in mo.b["nom"] and mo.radiant_recu)
            if not bloque:
                mo.pv = min(mo.pvmax, mo.pv + mo.b["regen"])
        mo.feu_recu = mo.radiant_recu = False
        if mo.etats.get("étourdi"):
            mo.etats.pop("étourdi")
            self.dire("%s est étourdi et ne fait rien." % mo.nom, "d")
            return
        if mo.etats.get("à terre"):
            mo.etats.pop("à terre")
            self.dire("%s se relève." % mo.nom, "d")
            return
        if not mo.peut_agir():
            self.fin_tour_monstre(mo)
            return
        sp = mo.b["sp"]
        if sp and not mo.recharge and random.randint(1, 6) >= sp["rech"]:
            mo.recharge = True
        if sp and mo.recharge and (random.random() < 0.6 or not mo.b["attaques"]):
            mo.recharge = False
            self.special(mo, sp)
        else:
            atts = mo.b["attaques"]
            nb = mo.b["nb"]
            if "ralenti" in mo.etats:
                nb = 1
            for k in range(nb):
                if self.p["vie"] <= 0:
                    break
                att = atts[k % len(atts)] if nb >= len(atts) else random.choice(atts)
                self.attaque_monstre(mo, att)
        self.fin_tour_monstre(mo)

    def fin_tour_monstre(self, mo):
        for e in list(mo.etats):
            if e in REPETES and mo.etats.get(e) not in (None,):
                car = {"paralysé": "SAG", "neutralisé": "SAG", "effrayé": "SAG",
                       "entravé": "FOR", "aveuglé": "CON", "ralenti": "SAG",
                       "affaibli": "CON"}[e]
                if self.jet_sauv_monstre(mo, car, self.dd_sort()):
                    mo.etats.pop(e)
                    self.dire("%s n'est plus %s." % (mo.nom, e), "d")

    def special(self, mo, sp):
        carac = sp["carac"]
        bonus = self.P["bonus_sauv"][carac]
        av = 1 if (carac == "DEX" and self.classe == "Barbare" and self.niv >= 2) else 0
        jet = d20(av) + bonus
        reussi = jet >= sp["dd"]
        if sp["des"] == "0":
            if reussi:
                self.dire("%s : %s. Vous résistez (%d)." % (mo.nom, sp["nom"], jet), "d")
            else:
                self.etats["entravé"] = 1
                self.dire("%s : %s ! Vous êtes entravé (%d)." % (mo.nom, sp["nom"], jet), "r")
            return
        v = H.des(sp["des"])
        evasion = carac == "DEX" and ((self.classe == "Roublard" and self.niv >= 7) or (
            self.classe == "Moine" and self.niv >= 7))
        if reussi:
            v = 0 if (evasion or not sp["moitie"]) else v // 2
        elif evasion:
            v //= 2
        reel = self.blesser_heros(v, sp["type"])
        self.dire("%s : %s ! %s, %d %s." % (mo.nom, sp["nom"], "sauvegarde réussie" if reussi
                                            else "sauvegarde ratée", reel, sp["type"]),
                  "r" if reel else "d")
        self.montrer(0.4)

    def attaque_monstre(self, mo, a):
        av = 0
        if self.temeraire or self.etats.get("entravé") or self.etats.get("paralysé"):
            av += 1
        if any(mo.etats.get(e) for e in ("effrayé", "aveuglé", "entravé", "à terre")):
            av -= 1
        if mo.etats.get("sapé"):
            av -= 1
            mo.etats.pop("sapé", None)
        if self.buffs.get("flou"):
            av -= 1
        if self.classe == "Roublard" and self.niv >= 18:
            av = min(av, 0)
        de = d20(1 if av > 0 else (-1 if av < 0 else 0))
        bonus = a["bonus"]
        if mo.etats.get("maudit"):
            bonus -= random.randint(1, 4)
        if self.buffs.get("images"):
            seuil = {3: 6, 2: 8, 1: 11}[self.buffs["images"]]
            if random.randint(1, 20) >= seuil:
                self.buffs["images"] -= 1
                self.dire("%s frappe un double illusoire, qui disparaît." % mo.nom, "a")
                if not self.buffs["images"]:
                    self.buffs.pop("images")
                return
        crit = de == 20 or (self.etats.get("paralysé") and not a["dist"] and de != 1)
        if de == 1 or (de + bonus < self.ca() and de != 20):
            self.dire("%s vous rate (%s : %d)." % (mo.nom, a["nom"].lower(), de + bonus), "d")
            return
        mult = 2 if crit else 1
        v = H.des(H.multiplier_des(a["des"], mult) if mult > 1 else a["des"])
        if "affaibli" in mo.etats:
            v //= 2
        reel = self.blesser_heros(v, a["type"], attaque=True)
        extra = ""
        if a.get("plus") and self.p["vie"] > 0:
            dp, tp = a["plus"]
            v2 = H.des(H.multiplier_des(dp, mult) if mult > 1 and "d" in dp else dp)
            r2 = self.blesser_heros(v2, tp)
            reel += r2
            extra = " + %s" % tp
        self.dire("%s%s vous touche (%s) : %d dégât%s%s." % (
            "COUP CRITIQUE ! " if crit else "", mo.nom, a["nom"].lower(), reel,
            "s" if reel > 1 else "", extra), "r")
        if a.get("etat") and self.p["vie"] > 0:
            etat, car, dd = a["etat"]
            if d20() + self.P["bonus_sauv"][car] < dd:
                self.etats[etat] = 1
                self.dire("Vous êtes %s !" % etat, "r")
        if self.buffs.get("riposte") and not a["dist"]:
            v = H.des(self.buffs["riposte"])
            self.degats_monstre(mo, v, "feu")
            self.dire("Votre bouclier de feu brûle %s (%d)." % (mo.le(), v), "a")
        if self.classe == "Barbare" and self.niv >= 10 and self.rage and not a["dist"] and \
                mo.actif and self.p["vie"] > 0 and not self.reaction:
            self.reaction = True
            armes = self.armes()
            self.frappe(armes[min(self.arme, len(armes) - 1)], mo)
        self.montrer(0.35)

    # ------------------------------------------------------------ déroulement
    def initiative(self):
        av = 1 if self.cb["init_avantage"] else 0
        jet = d20(av) + self.P["init"] + self.prep.get("init", 0)
        meilleur = max(d20() + mo.b["init"] for mo in self.monstres)
        if self.prep.get("repere"):
            meilleur += 3
        return jet, meilleur

    def jouer(self):
        noms = ", ".join(sorted(set(mo.b["nom"] for mo in self.monstres)))
        self.dire("Combat ! Face à vous : %s." % noms, "A")
        if self.classe == "Moine" and self.niv >= 2 and not self.res.get("metabolisme") and \
                self.p["vie"] < self.p["pvmax"]:
            self.res["metabolisme"] = True
            self.res.pop("credo", None)
            g = random.randint(1, self.cb["arts"]) + self.niv
            self.p["vie"] = min(self.p["pvmax"], self.p["vie"] + g)
            self.dire("Métabolisme surnaturel : +%d PV et tout votre crédo." % g, "v")
        prets = self.preparatifs()
        if prets:
            self.dire("Préparé : " + prets + ".", "v")
        jet, adverse = self.initiative()
        surprise = self.prep.get("surprise")
        heros_premier = jet >= adverse or surprise
        if surprise:
            self.dire("Embuscade ! Les ennemis, surpris, ne réagissent pas ce round.", "A")
        else:
            self.dire("Initiative : %d contre %d — %s." % (
                jet, adverse, "vous agissez en premier" if heros_premier else
                "l'ennemi agit en premier"), "t")
        ordre = ("heros", "monstres") if heros_premier else ("monstres", "heros")
        ui.transition(self.ecran())
        self.round = 0
        while True:
            self.round += 1
            for acteur in ordre:
                if acteur == "heros":
                    tours = 2 if (self.classe == "Roublard" and self.niv >= 17 and
                                  self.round == 1) else 1
                    for k in range(tours):
                        if k:
                            self.dire("Réflexes de voleur : un second tour !", "A")
                        if self.tour_heros() == "fuite":
                            return "fuite"
                        if not self.vivants():
                            return self.victoire()
                else:
                    if surprise and self.round == 1:
                        continue
                    for mo in self.monstres:
                        if self.p["vie"] <= 0:
                            break
                        self.tour_monstre(mo)
                    if self.p["vie"] <= 0:
                        self.dire("Vous vous effondrez…", "r")
                        self.montrer(0.8)
                        return "defaite"
                    if not self.vivants():
                        return self.victoire()

    def preparatifs(self):
        x = self.prep
        morceaux = []
        if x.get("init"):
            morceaux.append("initiative +%d" % x["init"])
        if x.get("toucher"):
            morceaux.append("toucher +%d" % x["toucher"])
        if x.get("pvt"):
            morceaux.append("%d PV temporaires" % x["pvt"])
        if x.get("aiguise"):
            morceaux.append("lame affûtée")
        for de, t, nb in self.frappes:
            morceaux.append("%s %s ×%d" % (de, t, nb))
        return ", ".join(morceaux)

    def suivre_arme(self):
        """Après le sac : l'arme prise en main devient l'arme proposée en premier."""
        if not H.moderne(self.p):
            return
        voulue = EQ.etiquette_arme(self.p) or "Mains nues"
        self.arme = next((i for i, a in enumerate(self.armes()) if a[0] == voulue), self.arme)

    def prendre_en_main(self, etiquette):
        """L'arme choisie en combat devient l'arme en main du héros."""
        eq = EQ.equipement(self.p)
        if etiquette == "Mains nues" or etiquette == "Ongle-croc":
            eq["arme"] = None
            return
        for o in self.p["sac"]:
            base = R.nom_objet(o)[0]
            if R.arme_de(base) and R.etiquette_arme(base) == etiquette:
                if not (EQ.deux_mains(base) and eq["bouclier"]):  # le bouclier reste au bras
                    eq["arme"] = base
                return

    def lancer_objet(self):
        """Lancer une jarre explosive, une fiole d'huile ou de l'eau bénite."""
        objets = EQ.lancables(self.p)
        opts = [(nom, EQ.LANCER[nom][0], True) for nom in objets]
        i = self.menu(opts, titre_menu="LANCER", retour=True)
        if i is None:
            return False
        nom = objets[i]
        if nom == "Jarre explosive":
            H.retirer_objet(self.p, nom)
            self.dire("Vous lancez la jarre explosive. BOUM.", "A")
            for mo in list(self.vivants()):
                v = H.des("3d6")
                if self.jet_sauv_monstre(mo, "DEX", 13):
                    v //= 2
                v = self.degats_monstre(mo, v, "feu")
                if v:
                    self.dire("%s : %d dégâts de feu." % (mo.nom, v), "v")
            return True
        cible = self.choisir_cible()
        if cible is None:
            return False
        H.retirer_objet(self.p, nom)
        de, total, touche, crit = self.jet_attaque(self.mods["DEX"] + self.P["maitrise"],
                                                   cible)
        if not touche:
            self.dire("Votre fiole rate %s et se brise par terre (%d)." % (cible.le(),
                                                                         de + total), "d")
            return True
        mult = 2 if crit else 1
        if nom == "Fiole d'huile":
            v = self.degats_monstre(cible, H.des("2d4") * mult, "feu")
            self.dire("L'huile enflammée éclabousse %s : %d dégâts de feu." % (cible.le(), v),
                      "v")
        elif cible.b["type"] in ("mort-vivant", "fiélon"):
            v = self.degats_monstre(cible, H.des("2d8") * mult, "radiants")
            self.dire("L'eau bénite grésille sur %s : %d dégâts radiants." % (cible.le(), v),
                      "v")
        else:
            self.dire("L'eau bénite mouille %s. C'est tout. Il a l'air vexé." % cible.le(), "d")
        return True

    def victoire(self):
        self.dire("Victoire !", "A")
        self.pvt = 0
        ui.peindre(self.ecran())
        ui.vider()
        while ui.touche() not in ui.VALIDER + ui.DROITE + ui.RETOUR + ui.GAUCHE:
            pass
        return "victoire"


DERNIER = []  # les monstres du dernier combat (pour savoir lesquels sont tombés)


def combattre(n, p, liste, lieu, fuite=False, perso=None, vue=None, prep=None):
    """liste = [(nom, nombre)] ; renvoie 'victoire', 'fuite' ou 'defaite'."""
    monstres = creer_monstres(liste, perso)
    DERNIER[:] = monstres
    c = Combat(n, p, monstres, lieu, fuite, vue, prep)
    issue = c.jouer()
    p["vie"] = max(0, min(p["vie"], p["pvmax"]))
    return issue
