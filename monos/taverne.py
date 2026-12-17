# -*- coding: utf-8 -*-
"""La taverne du Refuge, entre deux aventures : rumeurs (qui préparent la prochaine
aventure), bavardages avec Brunehilde, dés avec Pépin ; et le trajet jusqu'à l'aventure."""
import random

import aventures as AV
import exploration as EX
import heros as H
import succes as SU
import ui
import vue as VU
from ui import Option, m

RUMEURS = {
    "01-tombe-rois-serpents": "« La tombe des Rois-Serpents ? Mon cousin y est entré. Il dit que "
                              "les statues crachent du poison quand on les ouvre à la main, et "
                              "qu'il vaut mieux les casser de loin. Il dit aussi qu'il a vu un "
                              "basilic. Il dit beaucoup de choses, mon cousin. »",
    "02-tertre-gilliard": "« Sous le tertre de Gilliard, les gobelins se battent entre eux pour "
                          "les restes. Et l'elfe qui traîne avec eux, méfiez-vous : il vendrait "
                          "sa propre mère, et il l'a déjà fait deux fois. »",
    "03-crypte-mecanique": "« Sous Fontvive, la crypte du gnome est pleine de mécanismes. Ceux qui "
                           "tendent l'oreille avant d'ouvrir une porte entendent les engrenages. "
                           "Les autres entendent le bruit de leurs os. »",
    "04-source-volee": "« À Moulinbas, les malades deviennent enragés. Le vieux Mazmul est "
                       "descendu dans le puits et n'est jamais remonté. Mais la nuit, on "
                       "entend quelqu'un tousser, tout au fond. »",
    "05-grotte-bernacles": "« La grotte aux bernacles crache de la vapeur. Des petits êtres "
                           "couverts de coquillages y vivent. Ils sont moins méchants qu'ils en "
                           "ont l'air, mais ils mordent quand même. »",
    "06-grotte-chantante": "« Les hommes-lézards de la Grotte chantante ont peur de quelque chose, "
                           "tout au fond. Quelque chose qui chante. À leur place, j'aurais peur "
                           "aussi. »",
}
QUI = ["un vieux trappeur édenté", "une marchande de navets", "Durgar, réveillé pour une fois,",
       "une prêtresse qui boit en cachette", "un ancien aventurier à qui il manque une oreille",
       "un garde en permission"]

BAVARDAGES = [
    "« Le secret de ma soupe ? Je ne la goûte jamais. Comme ça, je ne sais pas ce qu'il y a "
    "dedans, et je ne peux pas mentir aux clients. »",
    "« Mâchefer ? Il a l'air terrible, mais il pleure à chaque mariage. Même ceux des autres. "
    "Surtout ceux des autres. »",
    "« Un aventurier m'a payée avec une couronne maudite, une fois. Elle chantait la nuit. Je "
    "l'ai revendue à un barde. Ils s'entendent très bien. »",
    "« Pépin me doit trois tournées depuis l'an dernier. Il dit qu'il a investi. Dans quoi, "
    "personne ne sait. »",
    "« La Tour a bougé, la semaine dernière. D'un pouce. Personne ne me croit, mais j'ai "
    "repeint le volet, et maintenant il touche le mur. »",
    "« Règle numéro un du Refuge : on ne nourrit pas le chat. Règle numéro deux : on ne dit "
    "pas au chat qu'il y a une règle numéro un. »",
    "« Ysolde vient tous les soirs, boit une tisane et regarde la Tour. Un jour, elle y "
    "retournera. Ce jour-là, je fermerai l'auberge pour boire en son honneur. »",
    "« Les gobelins, c'est comme les cafards : quand vous en voyez un, il y en a vingt. Quand "
    "vous n'en voyez aucun, il y en a quarante. »",
    "« Un conseil gratuit : quand un coffre est posé au milieu d'un couloir, il y a une raison. "
    "Et la raison, en général, a des dents. »",
    "« On m'a demandé si ma louche était magique. J'ai fait une démonstration. Le client a "
    "dormi deux jours. Elle n'est pas magique, mais elle est convaincante. »",
    "« Ce qui distingue un vieil aventurier d'un jeune ? Le vieux fouille avant de se battre. "
    "Le jeune se bat avant de fouiller. Après, il ne fouille plus grand-chose. »",
    "« Le nain qui dort dans sa soupe, c'est Durgar. Il a terrassé un dragon il y a trente ans. "
    "Depuis, il se repose. »",
    "« Les bardes ont tous une chanson sur moi. Dans aucune, je ne gagne la bagarre. Ce sont "
    "des menteurs : je gagne toujours. »",
    "« Ici, on a un chat, un fantôme dans la cave et un nain qui dort. Le plus calme des "
    "trois, c'est le fantôme. »",
]
ROUTE = [
    "La route est longue. Vous comptez les cailloux pour passer le temps. Vous arrêtez à "
    "quatre cent douze.",
    "Vous croisez un marchand de navets qui vous souhaite bonne chance d'une façon qui laisse "
    "penser que vous en aurez besoin.",
    "Il pleut. Puis il ne pleut plus. Puis il repleut. Le ciel n'arrive pas à se décider.",
    "Un corbeau vous suit pendant une heure. Vous décidez que c'est un bon présage. Le "
    "corbeau, lui, a l'air de penser à son dîner.",
    "Vous révisez votre plan : entrer, trouver le problème, le régler, ressortir. Un plan "
    "simple. Les plans simples ne survivent jamais.",
    "Des enfants vous montrent du doigt : « Un aventurier ! » L'un d'eux vous lance une pomme "
    "pour vous encourager. Elle est pourrie, mais l'intention y est.",
]


def _po(p):
    return "%d po" % p.get("po", 0)


def menu(n, p):
    defaut = 0
    while True:
        rumeurs = [a for a in AV.catalogue() if a["niveau"] <= H.niveau_de(p) and
                   not p.get("faites", {}).get(a["id"], {}).get("fois") and
                   a["id"] not in p.get("rumeurs", [])]
        opts = [
            Option("Écouter les rumeurs", "tournée 1 po", apercu=(
                "RUMEURS", m("t") + "Offrir une tournée délie les langues. Une rumeur sur une "
                "aventure que vous n'avez pas encore faite vous y donnera un avantage : +3 à "
                "l'initiative au premier combat, et de l'expérience au départ."),
                actif=bool(rumeurs) and p.get("po", 0) >= 1),
            Option("Bavarder avec Brunehilde", "gratuit", apercu=(
                "BRUNEHILDE", m("t") + "La patronne a toujours une histoire, un conseil ou un "
                "ragot. Rarement les trois en même temps.")),
            Option("Jouer aux dés avec Pépin", "mise 1 à 10 po", apercu=(
                "DÉS", m("t") + "Deux dés chacun, le plus haut total gagne, les doubles battent "
                "tout. Pépin triche, évidemment. Vous aussi, si vous l'osez."),
                actif=p.get("po", 0) >= 1),
            Option("Quitter la taverne"),
        ]
        i = ui.choisir("TAVERNE DU REFUGE", opts, defaut=defaut, droite=_po(p),
                       intro=m("d") + "Le feu crépite, les chopes tintent. Durgar dort dans sa "
                       "soupe.")
        if i is None or i == 3:
            return
        defaut = i
        if i == 0:
            rumeur(n, p, rumeurs)
        elif i == 1:
            bavarder(n, p)
        else:
            des_pepin(n, p)
        H.sauver(n, p)
        SU.annoncer(p)


def rumeur(n, p, rumeurs):
    adv = random.choice(rumeurs)
    p["po"] -= 1
    p.setdefault("rumeurs", []).append(adv["id"])
    SU.compter(p, "rumeurs")
    texte = RUMEURS.get(adv["id"]) or "« %s »" % adv["meta"].get("resume", "")
    qui = random.choice(QUI)
    ui.annonce("RUMEUR", m("d") + "Vous offrez une tournée. %s se penche vers vous :" %
               (qui[0].upper() + qui[1:]) + "\n\n" + m("t") + texte + "\n\n" + m("v") +
               "Rumeur notée pour « %s » : vous partirez mieux préparé." % adv["titre"],
               droite=_po(p))


def bavarder(n, p):
    k = p.get("bavardage", 0)
    p["bavardage"] = k + 1
    SU.compter(p, "bavardages")
    ui.annonce("BRUNEHILDE", m("t") + BAVARDAGES[k % len(BAVARDAGES)])


def _des():
    return random.randint(1, 6), random.randint(1, 6)


def _valeur(d):
    return (1, d[0]) if d[0] == d[1] else (0, d[0] + d[1])


def _montrer(d):
    return "[%d] [%d]" % d + (" double !" if d[0] == d[1] else " = %d" % (d[0] + d[1]))


def des_pepin(n, p):
    mises = [x for x in (1, 5, 10) if p.get("po", 0) >= x]
    opts = [Option("%d po" % x) for x in mises] + [Option("Ne pas jouer")]
    i = ui.choisir("MISE", opts, droite=_po(p), intro=m("t") + "« Une petite partie, l'ami ? "
                   "Je suis très mauvais, je te préviens. »")
    if i is None or i >= len(mises):
        return
    mise = mises[i]
    opts = [Option("Jouer honnêtement", apercu=("HONNÊTE", m("t") + "Que les dés décident. "
                                                 "Et Pépin, un peu.")),
            Option("Surveiller ses mains", "Perception", apercu=(
                "SURVEILLER", m("t") + "S'il triche et que vous le voyez, il perd la partie.")),
            Option("Tricher vous aussi", "Escamotage", apercu=(
                "TRICHER", m("t") + "Relancer discrètement un dé. Si Pépin vous voit, vous "
                "perdez la mise, et un peu de dignité."))]
    if H.possede(p, "Dé pipé"):
        opts.append(Option("Jouer avec votre dé pipé", "dé pipé", apercu=(
            "DÉ PIPÉ", m("t") + "Il tombe toujours sur six. Reste à savoir si Pépin "
            "reconnaîtra son propre dé.")))
    j = ui.choisir("COMMENT JOUER ?", opts, droite="mise %d po" % mise)
    if j is None:
        return
    if j == 3:
        if random.random() < 0.5:
            H.retirer_objet(p, "Dé pipé")
            p["po"] -= mise
            ui.annonce("DÉS", m("t") + "Pépin regarde votre dé, puis vous, puis votre dé. "
                       "« C'est MON dé ! » Il le reprend, l'embrasse, et garde votre mise. "
                       "« Les voleurs de tricheurs, c'est le pire. »" + "\n\n" + m("r") +
                       "-%d po · dé pipé perdu" % mise, droite=_po(p))
        else:
            p["po"] += mise
            SU.debloquer(p, "main_leste")
            ui.annonce("DÉS", m("t") + "Six et six. Pépin fronce les sourcils, compte ses "
                       "propres dés, en trouve un de moins, et vous paie avec un sourire "
                       "très crispé." + "\n\n" + m("v") + "+%d po" % mise, droite=_po(p))
        H.sauver(n, p)
        return
    pepin_triche = random.random() < 0.35
    moi, lui = _des(), _des()
    if pepin_triche:
        lui = (lui[0], min(6, lui[1] + 2))
    lignes = []
    if j == 1:
        if pepin_triche and EX._jet(p, "Perception", 12):
            p["po"] += mise
            ui.annonce("DÉS", m("t") + "Vous le voyez glisser un dé de sa manche. « Pépin ? » "
                       "Il sourit de toutes ses dents et vous paie sans discuter. « La "
                       "partie était truquée, tu as raison. Elle l'est toujours. »" + "\n\n" +
                       m("v") + "+%d po" % mise, droite=_po(p))
            return
        if not pepin_triche:
            lignes.append(m("d") + "Vous surveillez ses mains : rien à signaler, cette fois.")
    elif j == 2:
        if EX._jet(p, "Escamotage", 13):
            moi = max(moi, _des(), key=_valeur)
            lignes.append(m("d") + "Un dé glisse discrètement sous votre paume…")
            SU.debloquer(p, "main_leste")
        else:
            p["po"] -= mise
            ui.annonce("DÉS", m("t") + "Votre dé de rechange tombe de votre manche et roule "
                       "jusqu'aux pieds de Pépin. Il le ramasse, l'examine et l'empoche. « Joli. "
                       "Je le garde, avec ta mise. Pour les frais de formation. »" + "\n\n" +
                       m("r") + "-%d po" % mise, droite=_po(p))
            return
    lignes.append(m("t") + "Vous : " + _montrer(moi))
    lignes.append(m("t") + "Pépin : " + _montrer(lui))
    if _valeur(moi) > _valeur(lui):
        p["po"] += mise
        lignes.append("")
        lignes.append(m("v") + "Gagné ! +%d po. " % mise + m("d") + random.choice([
            "Pépin applaudit, beau joueur. Trop beau joueur.",
            "« La chance du débutant », marmonne Pépin.",
            "Durgar se réveille, crie « BRAVO » et se rendort."]))
    elif _valeur(moi) < _valeur(lui):
        p["po"] -= mise
        SU.compter(p, "des_perdus")
        lignes.append("")
        lignes.append(m("r") + "Perdu ! -%d po. " % mise + m("d") + random.choice([
            "Pépin ramasse vos pièces avec une tendresse suspecte.",
            "« Ce n'est que de l'or », dit Pépin, qui en a désormais plus que vous.",
            "Quelque part, Brunehilde soupire."]))
    else:
        lignes.append("")
        lignes.append(m("a") + "Égalité. Chacun garde sa mise, et ses soupçons.")
    H.sauver(n, p)
    ui.annonce("DÉS", "\n".join(lignes), droite=_po(p))


def depart(n, p, adv):
    """Le trajet jusqu'à l'aventure : l'effet des rumeurs, et parfois un imprévu."""
    st = p.get("aventure")
    if not st:
        return
    lignes = [m("t") + random.choice(ROUTE)]
    lumiere = EX.allumer(p, st)
    if lumiere:
        lignes.append(m("a") + lumiere)
    if adv["id"] in p.get("rumeurs", []):
        p["rumeurs"].remove(adv["id"])
        prep = st.setdefault("prep", {})
        prep["init"] = max(prep.get("init", 0), 3)
        v = EX._xp(adv, 10)
        st["xp"] = st.get("xp", 0) + v
        lignes.append(m("v") + "Grâce à la rumeur entendue au Refuge, vous savez à quoi vous "
                      "attendre : +3 à l'initiative au premier combat, +%d XP." % v)
    ui.annonce("EN ROUTE", "\n\n".join(lignes), droite=ui.couper(adv["titre"], 28))
    if random.random() < 0.25:
        image = VU.decor("_prologue", "Route du Refuge")
        ident = EX.tirer_evenement(p, st, "route")
        EX.evenement(n, p, adv, st, "En chemin", image, ident)
    H.sauver(n, p)
