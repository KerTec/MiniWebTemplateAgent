# -*- coding: utf-8 -*-
"""Les contrats du tableau du Refuge : l'affiche, le commanditaire, la prime, et ce qu'en dit
Ysolde, la vieille elfe qui tient les comptes (avant le départ, au retour, après un échec)."""

CONTRATS = {
    "01-tombe-rois-serpents": dict(
        commanditaire="Maître Aldebert Fouinard, antiquaire à Valgris",
        prime=50,
        affiche="TOMBE ANCIENNE MISE AU JOUR. On recherche aventuriers prudents, curieux et, "
                "de préférence, vivants.",
        briefing=[
            "Ysolde déplie l'affiche et la lisse du plat de la main. Son œil de verre fait un "
            "tour complet, puis s'arrête sur vous.",
            "« Le mois dernier, un glissement de terrain a ouvert une colline, à deux jours "
            "d'ici. Dedans : une tombe. Pas une tombe de paysan. Une tombe des hommes-serpents, "
            "un peuple qui régnait ici bien avant les humains, et qui a disparu sans laisser "
            "d'adresse. »",
            "« C'est Maître Aldebert Fouinard, un antiquaire de Valgris, qui a posé l'affiche. "
            "Il veut savoir ce qu'il y a là-dedans : des relevés, des inscriptions, tout ce qui "
            "a l'air ancien et pas trop maudit. Le trésor que tu trouveras, c'est pour toi. Lui, "
            "il paie pour savoir. »",
            "« Les hommes-serpents aimaient les pièges, les énigmes et les gardiens qui ne "
            "meurent jamais tout à fait. Regarde où tu mets les pieds, réfléchis avant de tirer "
            "un levier, et ne te bats que si tu n'as pas le choix. »",
            "« La prime : 50 pièces d'or. Fouinard les a laissées chez moi, sous clé. Rapporte "
            "le trésor du roi, ou au moins sa couronne, et elles sont à toi. »",
        ],
        merci="« Le trésor des Rois-Serpents ! » Ysolde fait rouler une pièce ancienne entre "
              "ses doigts. « Fouinard va pleurer de joie. Ou de jalousie, avec lui on ne sait "
              "jamais. Voilà tes 50 pièces. Et ne porte jamais cette couronne. Jamais. »",
        echec="« Rentrer en vie, c'est déjà une victoire. T'inquiète : la tombe ne va nulle "
              "part, et l'affiche reste au tableau. Les serpents ont attendu mille ans, ils "
              "attendront bien une semaine de plus. »",
    ),
    "02-tertre-gilliard": dict(
        commanditaire="Le vieux Tooley, au nom de son village",
        prime=40,
        affiche="ÇA COGNE SOUS LE TERTRE. Le village de Tooley cherche quelqu'un de courageux "
                "pour aller voir. Paiement en pièces (et en bière).",
        briefing=[
            "« Ah, Tooley. » Ysolde sourit, ce qui fait bouger toutes ses cicatrices à la fois. "
            "« Un vieux bonhomme qui a passé sa vie à se plaindre du temps qu'il fait. Cette "
            "fois, c'est plus sérieux. »",
            "« Près de son village, il y a un tertre : une colline funéraire coiffée d'un chêne "
            "noir. On y a enterré Gilliard Loup-de-Clan, un chef barbare qui parlait aux mauvais "
            "esprits. Son propre clan l'a tué, puis l'a enterré avec ses fidèles, pour être sûr. "
            "Depuis trois nuits, ça cogne sous la colline. »",
            "« Le village a raclé ses fonds de tiroir : 40 pièces d'or, déposées ici avec une "
            "lettre pleine de fautes. Et on raconte que Gilliard a emporté une épée magique dans "
            "sa tombe. Ça, ce n'est pas dans la prime, mais personne ne viendra te la "
            "réclamer. »",
            "« Des gobelins rôdent dans le coin, à ce qu'on dit. Méfie-toi aussi des esprits de "
            "loup : Gilliard les aimait beaucoup. Et eux aussi, ils l'aimaient. »",
        ],
        merci="« Le tertre ne cogne plus ? » Ysolde compte 40 pièces, en retire trois en cuivre "
              "peint et les remplace par des vraies, de sa poche. « Tooley a fait de son "
              "mieux. Ce sont les intentions qui comptent, mais l'or aussi. »",
        echec="« Les morts, ça cogne fort, hein ? T'inquiète. Le tertre sera encore là demain, "
              "et Tooley aussi : il est bien trop têtu pour mourir. »",
    ),
    "03-crypte-mecanique": dict(
        commanditaire="Le bourgmestre de Fontvive",
        prime=25,
        affiche="FONTAINE EN PANNE À FONTVIVE. La ville paie bien qui réparera sa fontaine "
                "musicale. Sens de la mécanique apprécié. NE PAS BOIRE L'EAU.",
        briefing=[
            "« Fontvive. Jolie petite ville, à une demi-journée de marche. Sa fierté, c'est une "
            "fontaine musicale qui joue un air différent à chaque heure. Enfin, qui jouait. »",
            "« Depuis une semaine, elle joue faux et crache une eau verte qui ronge la pierre. "
            "Un chien a bu dedans. Le chien va bien. Il a juste beaucoup moins de poils. »",
            "« La fontaine a été bâtie par un gnome, Tictac Rouagefin, enterré dessous avec ses "
            "inventions. Un gnome enterré avec ses inventions, tu sais ce que ça veut dire ? Des "
            "pièges. Partout. Et qui marchent encore. »",
            "« Le bourgmestre promet 50 pièces d'or, qu'il te remettra sur place. Le Refuge "
            "ajoute une prime de 25 pièces, que je te paierai ici : une fontaine qui chante "
            "attire les voyageurs, et les voyageurs boivent chez Brunehilde. Tout le monde y "
            "gagne. »",
        ],
        merci="« La fontaine chante de nouveau ? » Ysolde ferme son œil valide et fredonne. "
              "« Ça s'entend jusqu'ici, si on tend bien l'oreille. Ou alors c'est Fernand, dans "
              "la cave. Tiens, tes 25 pièces. »",
        echec="« Les gnomes, ça ne pardonne pas. T'inquiète : la fontaine crachera encore "
              "demain, et après-demain aussi. Elle n'est pas pressée. Le bourgmestre, si. »",
    ),
    "04-source-volee": dict(
        commanditaire="Les familles des malades de Moulinbas",
        prime=60,
        affiche="MOULINBAS : MALADIE INCONNUE. On cherche quelqu'un qui n'a peur ni des "
                "puits, ni des fièvres, ni des mages disparus.",
        briefing=[
            "Pour une fois, Ysolde ne sourit pas. « Moulinbas. Un village de meuniers, au bord "
            "de la rivière. Depuis une semaine, ceux qui boivent l'eau du puits tombent malades : "
            "la peau pèle, la mémoire s'en va, et puis viennent les colères. Les pires sont "
            "enchaînés dans une grange. »",
            "« Un vieux mage vivait là-bas, Mazmul. Il faisait des travaux sous la source, des "
            "choses qu'on ne fait pas sans permission. Une nuit, il y a eu un éclair au fond du "
            "puits. Depuis, plus de Mazmul. »",
            "« Ce sont les familles des malades qui ont réuni la prime : 60 pièces, en petite "
            "monnaie, déposées ici par une fillette qui a marché deux jours. Le bourgmestre te "
            "paiera sans doute en plus, s'il lui reste quelque chose. »",
            "« Et ne bois pas l'eau. Je sais, ça paraît évident. Tu n'imagines pas le nombre de "
            "héros qui ont soif au mauvais moment. »",
        ],
        merci="« L'eau est redevenue claire ? » Ysolde pose les 60 pièces devant vous, puis un "
              "petit dessin d'enfant : un bonhomme avec une épée, à côté d'un puits. « La "
              "fillette l'a laissé pour toi. Elle a dit que tu le mériterais. Elle avait "
              "raison. »",
        echec="« Le puits n'a pas voulu de toi ? T'inquiète. Repose-toi et retournes-y. Mais pas trop "
              "tard : à Moulinbas, ils oublient un peu plus chaque jour. »",
    ),
    "05-grotte-bernacles": dict(
        commanditaire="Le temple d'Ulérish, par l'acolyte Avraréen",
        prime=40,
        affiche="ESCORTE DEMANDÉE. Le temple d'Ulérish cherche une escorte pour un coffre "
                "sacré. Voyage tranquille, acolytes charmants, familier béni.",
        briefing=[
            "« Une escorte. Le contrat le plus facile du tableau. » L'œil de verre d'Ysolde se "
            "met à tourner très vite. « C'est toujours ce qu'on dit, juste avant que ça tourne "
            "mal. »",
            "« Le temple d'Ulérish envoie un coffre à son sanctuaire de la côte. Dedans, une "
            "amulette sacrée. Deux acolytes l'accompagnent, Avraréen et Bingood, avec leur "
            "familier : le Houdouk, une petite bête glabre et aveugle, aux ailes ridicules. On "
            "dit qu'il est béni. Il sent surtout le chien mouillé. »",
            "« Ton travail : que le coffre arrive entier, et les acolytes aussi. Le temple "
            "paie 40 pièces, déposées chez moi, et ses prêtres sont généreux quand ils sont "
            "contents. Quand ils ne le sont pas, ils prient très fort contre toi. »",
            "« La route longe des collines volcaniques, avec des grottes qui crachent de la "
            "vapeur. La nuit, dors d'un œil. Moi, au moins, j'ai le choix de l'œil. »",
        ],
        merci="« L'amulette est au temple ? » Ysolde hoche la tête. « Un prêtre est passé ce "
              "matin. Il a laissé tes 40 pièces et un sermon de trois heures. J'ai gardé le "
              "sermon pour moi, tu me remercieras plus tard. »",
        echec="« Un coffre pillé, ça arrive aux meilleurs. T'inquiète : le temple d'Ulérish "
              "pardonne. C'est même son métier. »",
    ),
    "06-grotte-chantante": dict(
        commanditaire="La guilde des marchands de Valgris",
        prime=90,
        affiche="BRIGANDS SUR LA ROUTE DE L'EST. Des hommes-lézards pillent les caravanes "
                "depuis une grotte. Forte prime pour qui les délogera.",
        briefing=[
            "« Des hommes-lézards. Des brigands, qui pillent les caravanes sur la route de "
            "l'Est depuis une grotte à flanc de colline. La guilde des marchands en a assez de "
            "payer ses épices deux fois : une fois au fournisseur, une fois aux lézards. »",
            "« La guilde a déposé 90 pièces d'or chez moi. C'est beaucoup, pour des lézards. "
            "Trop, peut-être. Les villageois du coin te paieront aussi à leur façon, s'ils "
            "voient les routes redevenir sûres. »",
            "« Et il y a autre chose. Les villageois parlent d'un chant, la nuit, qui monte du "
            "fond de la grotte. Un chant très beau, qui donne envie d'y aller. Si tu l'entends, "
            "bouche-toi les oreilles. Avec de la cire, de la mie de pain, n'importe quoi. Pas "
            "avec tes doigts : tu en auras besoin pour te battre. »",
        ],
        merci="« Les routes sont sûres ? » Ysolde pousse vers vous un petit sac qui tinte : 90 "
              "pièces. « La guilde est ravie. Elle a déjà augmenté le prix des épices, pour "
              "fêter ça. »",
        echec="« Le chant a été plus fort que toi ? T'inquiète, il a piégé plus coriace. "
              "Reviens quand tu "
              "auras de la cire dans les oreilles : l'affiche sera encore là. »",
    ),
}

REPRISE = ("« Tu connais déjà l'endroit, je sais. Ce que tu as fait là-bas reste fait : les portes "
           "ouvertes, les monstres tués, les coffres vidés. Ce qui reste à faire t'attend, et "
           "ceux que tu n'as pas achevés aussi. »")

DEJA = ("« Celui-là, tu l'as déjà rempli. Plus de prime : le commanditaire n'a payé qu'une "
        "fois. Mais si tu veux y retourner pour le plaisir, ou pour ce qui traîne encore au "
        "fond, l'affiche est à toi. »")


def contrat(adv):
    """Le contrat d'une aventure (même sans texte écrit : on en fait un d'après son
    résumé)."""
    c = CONTRATS.get(adv["id"])
    if c:
        return c
    resume = adv["meta"].get("resume", "")
    return dict(commanditaire="Un commanditaire discret", prime=30 * adv["niveau"],
                affiche=adv["titre"].upper() + ". " + resume.split(". ")[0] + ".",
                briefing=["Ysolde parcourt l'affiche de son œil valide. « " + resume + " »",
                          "« La prime est de %d pièces d'or. Elles t'attendent ici. »" % (
                              30 * adv["niveau"])],
                merci="« Bien joué. » Ysolde compte les pièces de la prime et vous les tend.",
                echec="« T'inquiète. L'affiche reste au tableau. »")


def prime(adv, p):
    """La prime encore due pour ce contrat (0 s'il a déjà été rempli une fois)."""
    if p.get("faites", {}).get(adv["id"], {}).get("fois"):
        return 0
    return contrat(adv)["prime"]
