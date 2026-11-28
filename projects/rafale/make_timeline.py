"""Génère projects/rafale/timeline.json (style explicatif).

Le montage est écrit en Python pour pouvoir réutiliser les cadrages de cartes et ajuster les plans facilement.
Usage : python3 projects/rafale/make_timeline.py && python3 scripts/build_props.py rafale
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- géographie
PARIS = [2.35, 48.85]
ST_DIZIER = [4.95, 48.64]
ABU_DHABI = [54.37, 24.45]
CAIRO = [31.24, 30.04]
DOHA = [51.53, 25.29]
DELHI = [77.21, 28.61]
ATHENS = [23.73, 37.98]
ZAGREB = [15.98, 45.81]
BELGRADE = [20.46, 44.79]
JAKARTA = [106.85, -6.21]
BENGHAZI = [20.07, 32.12]
GAO = [-0.04, 16.27]
SEOUL = [126.98, 37.57]
SINGAPORE = [103.82, 1.35]
RABAT = [-6.84, 34.02]
BERN = [7.45, 46.95]
BRASILIA = [-47.88, -15.79]
WASHINGTON = [-77.04, 38.9]
MOSCOW = [37.62, 55.75]
BEIJING = [116.4, 39.9]
ISLAMABAD = [73.05, 33.68]
LONDON = [-0.13, 51.5]
BERLIN = [13.4, 52.52]
ROME = [12.5, 41.9]
MADRID = [-3.7, 40.42]
BRUSSELS = [4.35, 50.85]

EU5_OTHERS = ["Royaume-Uni", "Allemagne", "Italie", "Espagne"]
CLIENTS = ["Égypte", "Qatar", "Inde", "Grèce", "Croatie", "Émirats arabes unis", "Indonésie", "Serbie"]
F35_EUROPE = ["Royaume-Uni", "Italie", "Pays-Bas", "Norvège", "Danemark", "Belgique", "Pologne", "Finlande", "Suisse",
              "Allemagne", "Tchéquie", "Roumanie"]
LEG_RAFALE = {"color": "accent", "text": "Rafale"}
LEG_F35 = {"color": "light", "text": "F-35"}


def geo(date: str | None = None, **kw) -> dict:
    v = {"type": "geo", **kw}
    if date:
        v["date"] = date
    return v


def cam(at: float, center, zoom: float) -> dict:
    return {"at": at, "center": center, "zoom": zoom}


def reg(countries, at: float | None = None, color: str | None = None) -> dict:
    r = {"countries": countries if isinstance(countries, list) else [countries]}
    if at is not None:
        r["at"] = at
    if color:
        r["color"] = color
    return r


def lab(pos, text: str, at: float | None = None, accent=False, pulse=False) -> dict:
    d = {"pos": pos, "text": text}
    if at is not None:
        d["at"] = at
    if accent:
        d["accent"] = True
    if pulse:
        d["pulse"] = True
    return d


# ---------------------------------------------------------------- footage
def V(src: str, t_in, dur: float | None = None, motion: str = "drift", **kw) -> dict:
    """Plan vidéo plein écran."""
    v = {"type": "video", "source": src, "in": t_in, "motion": motion, **kw}
    if dur:
        v["dur"] = dur
    return v


def FR(src: str, t_in, dur: float | None = None, caption: str | None = None, date: str | None = None, aspect=None, **kw) -> dict:
    """Plan vidéo encadré sur fond sombre (archives 4:3, vidéos verticales, images d'actualité)."""
    v = {"type": "frame", "inner": {"type": "video", "source": src, "in": t_in, "motion": "static"}, **kw}
    if caption:
        v["caption"] = caption
    if date:
        v["date"] = date
    if aspect:
        v["aspect"] = aspect
    if dur:
        v["dur"] = dur
    return v


def G(dur: float | None = None, **kw) -> dict:
    v = geo(**kw)
    if dur:
        v["dur"] = dur
    return v


def seg(sid: str, vo: str | None = None, shots: list | None = None, visual: dict | None = None, **kw) -> dict:
    s = {"id": sid}
    if vo:
        s["vo"] = vo
    if shots:
        shots = [dict(x) for x in shots]
        # build_props lit les overlays du 1er plan au niveau du segment
        if shots[0].get("overlays"):
            kw["overlays"] = shots[0].pop("overlays") + kw.get("overlays", [])
        s["shots"] = shots
    if visual:
        s["visual"] = visual
    s.update(kw)
    s.setdefault("sourceVolume", 0.0)  # sources = voix off de chaînes YouTube / musiques : on coupe
    return s


def chapter(n: int, title: str, bg: dict | None = None, date: str | None = None) -> dict:
    s = {"id": f"chap{n}", "duration": 3.8, "transition": "dip", "visual": {"type": "chapter", "number": n, "title": title}}
    if bg:
        s["visual"]["bg"] = bg
    if date:
        s["overlays"] = [{"type": "date", "at": 0.6, "dur": 3, "text": date}]
    return s


def stat(value, label, at=0.6, dur=3.2, suffix="", prefix="", position="right") -> dict:
    return {"type": "stat", "at": at, "dur": dur, "value": value, "label": label, "suffix": suffix, "prefix": prefix, "position": position}


def date(text, at=0.5, dur=3.0) -> dict:
    return {"type": "date", "at": at, "dur": dur, "text": text}


def lower(title, subtitle=None, at=0.6, dur=3.5) -> dict:
    d = {"type": "lowerThird", "at": at, "dur": dur, "title": title}
    if subtitle:
        d["subtitle"] = subtitle
    return d


# ================================================================ MONTAGE
from shots import S  # noqa: E402  (points d'entrée choisis au dérush, voir build/derush.md)

chapters = []

# ---------------------------------------------------------------- COLD OPEN
chapters.append({"title": "Abou Dhabi, décembre 2021", "segments": [
    seg("open1",
        "Le 3 décembre 2021, à Abou Dhabi. Emmanuel Macron et le prince héritier Mohammed ben Zayed assistent à la signature "
        "du plus gros contrat d'armement de l'histoire de la France à l'export : quatre-vingts Rafale.",
        shots=[
            G(7.0, projection="globe", date="3 déc. 2021",
              camera=[cam(0, [0, 35], 1.0), cam(4.5, [45, 26], 1.25)],
              regions=[reg("France"), reg("Émirats arabes unis", 3.6)],
              routes=[{"from": PARIS, "to": ABU_DHABI, "at": 2.4, "dur": 2.4}],
              labels=[lab(ABU_DHABI, "Abou Dhabi", 4.6, accent=True, pulse=True), lab(PARIS, "Paris", 1.0)]),
            {**S["open_rafale"], "overlays": [stat(80, "Rafale commandés", suffix="", position="right")]},
        ], transition="fade"),
    seg("open2", "Onze jours plus tard, les Émirats suspendent leurs négociations sur un autre avion : le F-35 américain.",
        shots=[{**S["open_f35"], "overlays": [date("14 déc. 2021")]}, S["open_f35b"]]),
    seg("open3",
        "Pendant des années, on a surnommé le Rafale « l'avion invendable ». Aujourd'hui, l'Inde, l'Égypte, l'Indonésie et les "
        "Émirats se l'arrachent. Mais en Europe, la plupart de nos voisins lui ont préféré l'avion américain.",
        shots=[
            S["open_invendable"],
            G(9.5, date="2015 → 2026",
              camera=[cam(0, [60, 20], 1.5), cam(6.5, [12, 50], 4.2)],
              regions=[reg("France"), reg("Inde", 0.4), reg("Égypte", 0.9), reg("Indonésie", 1.4), reg("Émirats arabes unis", 1.9),
                       reg(["Qatar", "Grèce", "Croatie", "Serbie"], 2.4), reg(F35_EUROPE, 6.6, "light")],
              legend=[LEG_RAFALE, LEG_F35]),
        ]),
    seg("open4", "Alors pourquoi le monde veut-il un avion que l'Europe refuse ?", shots=[S["open_question"]], pad=0.8),
    {"id": "title", "duration": 5.0, "transition": "fade",
     "visual": {"type": "title", "title": "POURQUOI TOUT LE MONDE VEUT LE RAFALE", "subtitle": "(sauf l'Europe)", "bg": S["title_bg"]}},
]})

# ---------------------------------------------------------------- 1. L'avion qui voulait rester français
chapters.append({"title": "L'avion qui voulait rester français", "segments": [
    chapter(1, "L'avion qui voulait rester français", bg=S["chap1_bg"], date="1985"),
    seg("c1a",
        "Pour comprendre le Rafale, il faut remonter en 1985. Cinq pays européens veulent construire ensemble l'avion de combat "
        "du futur : la France, le Royaume-Uni, l'Allemagne, l'Italie et l'Espagne.",
        visual=geo("1985", camera=[cam(0, [10, 35], 1.3), cam(3.0, [5, 47], 4.6)],
                   regions=[reg("France", 6.2, "light"), reg("Royaume-Uni", 7.6, "light"), reg("Allemagne", 8.4, "light"),
                            reg("Italie", 9.1, "light"), reg("Espagne", 9.8, "light")],
                   labels=[lab(PARIS, "Paris", 6.4), lab(LONDON, "Londres", 7.8), lab(BERLIN, "Bonn", 8.6), lab(ROME, "Rome", 9.3),
                           lab(MADRID, "Madrid", 10.0)])),
    seg("c1b",
        "Mais la France pose ses conditions. Elle veut un avion plus léger, capable de se poser sur un porte-avions. Elle veut son "
        "propre moteur. Et elle veut que Dassault dirige le projet.",
        shots=[S["c1b_archive"], S["c1b_carrier"], S["c1b_dassault"]]),
    seg("c1c", "Les partenaires refusent. Paris claque la porte.",
        visual=geo("1985", camera=[cam(0, [5, 47], 4.6)],
                   regions=[reg(EU5_OTHERS, 0, "light"), reg("France", 1.2)],
                   labels=[lab(PARIS, "Paris", 1.4, accent=True, pulse=True)],
                   legend=[{"color": "accent", "text": "Rafale"}, {"color": "light", "text": "Eurofighter"}]), pad=0.8),
    seg("c1d", "Les quatre autres construiront l'Eurofighter Typhoon. La France, elle, construira son avion toute seule.",
        shots=[{"type": "silhouettes", "title": "À la même échelle", "dur": 5.5,
                "items": [{"model": "rafale", "label": "Rafale", "sub": "France", "year": "1986"},
                          {"model": "eurofighter", "label": "Eurofighter", "sub": "4 pays", "year": "1994", "at": 1.2, "color": "#9a9a9e"}]},
               S["c1d_typhoon"]]),
    seg("c1e", "Le 4 juillet 1986, le démonstrateur Rafale A fait son premier vol.",
        shots=[{**S["c1e_rafaleA"], "overlays": [date("4 juillet 1986")]}]),
    seg("c1f",
        "L'idée est ambitieuse : un seul avion pour tout faire. Défendre le ciel, frapper au sol, faire de la reconnaissance, "
        "décoller d'un porte-avions. Et porter l'arme nucléaire française, le missile ASMP-A.",
        shots=[S["c1f_air"], S["c1f_ground"], S["c1f_carrier"], S["c1f_nuke"]]),
    seg("c1g",
        "Dassault appelle ça un avion « omnirôle ». Il doit remplacer à lui seul toute une flotte d'appareils spécialisés.",
        shots=[*S["c1g_fleet"], S["c1g_rafale"]]),
    seg("c1h",
        "Ce choix a un prix. La France paie seule le développement : des dizaines de milliards d'euros. Mais elle obtient "
        "quelque chose de rare : un avion de combat presque entièrement national. Le fuselage est signé Dassault, le moteur Safran, "
        "l'électronique Thales, les missiles MBDA.",
        shots=[S["c1h_a"], S["c1h_b"],
               {**S["c1h_c"], "overlays": [{"type": "kinetic", "at": 0.4, "dur": 4.2, "lines": ["DASSAULT", "SAFRAN", "THALES", "MBDA"]}]}]),
    seg("c1i",
        "Le Rafale entre en service dans la Marine en 2001, puis dans l'Armée de l'air en 2006. Il ne reste plus qu'à le vendre. "
        "Et c'est là que les ennuis commencent.",
        shots=[{**S["c1i_marine"], "overlays": [date("2001 · Marine")]}, {**S["c1i_air"], "overlays": [date("2006 · Armée de l'air")]},
               S["c1i_end"]], pad=0.8),
]})

# ---------------------------------------------------------------- 2. L'invendable
chapters.append({"title": "L'invendable", "segments": [
    chapter(2, "L'invendable", bg=S["chap2_bg"], date="2002 → 2015"),
    seg("c2a",
        "En 2002, la Corée du Sud choisit le F-15 américain. En 2005, Singapour fait de même. En 2007, le Maroc, que Paris croyait "
        "acquis, signe pour des F-16.",
        shots=[
            G(5.0, date="2002", camera=[cam(0, [90, 30], 1.6), cam(2.2, [127, 36], 5.0)],
              regions=[reg("France"), reg("Corée du Sud", 1.6, "light")], labels=[lab(SEOUL, "Corée du Sud · F-15", 2.4)]),
            G(3.6, date="2005", camera=[cam(0, [127, 36], 5.0), cam(2.2, [104, 2], 6.0)],
              regions=[reg("Singapour", 1.8, "light")], labels=[lab(SINGAPORE, "Singapour · F-15", 2.4)]),
            G(4.6, date="2007", camera=[cam(0, [60, 20], 1.6), cam(2.2, [-6, 32], 5.0)],
              regions=[reg("France"), reg("Maroc", 1.8, "light")], labels=[lab(RABAT, "Maroc · F-16", 2.4)]),
            S["c2a_f16"],
        ]),
    seg("c2b", "En 2011, la Suisse préfère le Gripen suédois. En 2013, le Brésil aussi.",
        shots=[
            G(3.2, date="2011", camera=[cam(0, [8, 46.5], 6.0)], regions=[reg("France"), reg("Suisse", 0.8, "light")],
              labels=[lab(BERN, "Suisse · Gripen", 1.2)]),
            G(3.4, date="2013", camera=[cam(0, [-30, 0], 1.6), cam(2.2, [-52, -12], 3.0)],
              regions=[reg("Brésil", 1.6, "light")], labels=[lab(BRASILIA, "Brésil · Gripen", 2.2)]),
            S["c2b_gripen"],
        ]),
    seg("c2c",
        "En France, le Rafale devient une blague. Un avion trop cher, d'un seul pays, face à des concurrents américains qui "
        "arrivent avec tout le poids diplomatique de Washington.",
        shots=[{"type": "silhouettes", "title": "Ceux qui ont gagné", "date": "2002 → 2013", "dur": 6.5,
                "items": [{"model": "rafale", "label": "Rafale", "sub": "0 export"},
                          {"model": "f15", "label": "F-15", "sub": "Corée, Singapour", "at": 0.8, "color": "#9a9a9e"},
                          {"model": "f16", "label": "F-16", "sub": "Maroc", "at": 1.4, "color": "#9a9a9e"},
                          {"model": "gripen", "label": "Gripen", "sub": "Suisse, Brésil", "at": 2.0, "color": "#9a9a9e"}]},
               S["c2c_f15"]]),
    seg("c2d",
        "Le paradoxe, c'est que l'avion fait ses preuves au combat. Le 19 mars 2011, des Rafale sont les premiers avions de la "
        "coalition à frapper en Libye, près de Benghazi.",
        shots=[S["c2d_rafale"],
               G(6.5, date="19 mars 2011", camera=[cam(0, [8, 42], 3.2), cam(2.6, [13, 38], 3.4)],
                 regions=[reg("France"), reg("Libye", 0, "light")],
                 routes=[{"from": ST_DIZIER, "to": BENGHAZI, "at": 1.0, "dur": 3.0}],
                 labels=[lab(ST_DIZIER, "Saint-Dizier", 0.8), lab(BENGHAZI, "Benghazi", 3.8, accent=True, pulse=True)])]),
    seg("c2e",
        "En 2013, au Mali, ils décollent de Saint-Dizier, en Haute-Marne, et frappent à plusieurs milliers de kilomètres.",
        shots=[G(7.0, date="Janvier 2013", camera=[cam(0, [4, 40], 2.6), cam(3.0, [2, 32], 2.4)],
                 regions=[reg("France"), reg("Mali", 0.5, "light")],
                 routes=[{"from": ST_DIZIER, "to": GAO, "at": 1.0, "dur": 3.5}],
                 labels=[lab(ST_DIZIER, "Saint-Dizier", 0.6), lab(GAO, "Gao", 4.4, accent=True, pulse=True)]),
               S["c2e_strike"]]),
    seg("c2f", "Mais un avion efficace ne suffit pas. Pour vendre un avion de combat, il faut vendre une relation entre deux États.",
        shots=[S["c2f_a"], S["c2f_b"]]),
    seg("c2g",
        "En 2012, l'Inde sélectionne le Rafale pour cent vingt-six avions. Une victoire historique. Sauf que les négociations "
        "s'enlisent pendant trois ans, et le contrat géant s'effondre.",
        shots=[G(4.5, date="2012", camera=[cam(0, [60, 30], 2.0), cam(2.2, [79, 22], 3.4)],
                 regions=[reg("France"), reg("Inde", 1.8)], labels=[lab(DELHI, "New Delhi", 2.4, accent=True)]),
               {"type": "iconGrid", "title": "Appel d'offres MMRCA", "icon": "plane", "unit": "avions", "date": "2012 → 2015",
                "groups": [{"value": 126, "label": "Rafale prévus"}], "fillSec": 2.2}]),
    seg("c2h",
        "Début 2015, près de trente ans après son premier vol, le Rafale n'a toujours pas un seul client étranger. "
        "Et puis tout bascule, en quelques mois.",
        shots=[G(6.0, date="Janvier 2015", camera=[cam(0, [20, 25], 1.2)], regions=[reg("France")],
                 legend=[{"color": "accent", "text": "Pays équipés du Rafale : 1"}]),
               S["c2h_end"]], pad=0.9),
]})

# ---------------------------------------------------------------- 3. Le basculement
TICKS = [{"label": y, "at": a} for y, a in [("2015", 0), ("2016", 2), ("2021", 4), ("2022", 6), ("2024", 7), ("2025", 8)]]
chapters.append({"title": "Le basculement", "segments": [
    chapter(3, "Le basculement", bg=S["chap3_bg"], date="2015 → 2026"),
    seg("c3a",
        "Février 2015 : l'Égypte commande vingt-quatre Rafale. Le Caire a une raison précise : deux ans plus tôt, après le coup "
        "d'État militaire, Washington a suspendu une partie de son aide militaire. L'Égypte a compris qu'elle ne pouvait pas "
        "dépendre d'un seul fournisseur.",
        shots=[G(7.5, date="Février 2015", camera=[cam(0, [20, 35], 2.4), cam(2.6, [30, 28], 3.6)],
                 regions=[reg("France"), reg("Égypte", 2.2)],
                 routes=[{"from": PARIS, "to": CAIRO, "at": 0.6, "dur": 2.4}],
                 labels=[lab(CAIRO, "Le Caire · 24 Rafale", 2.8, accent=True, pulse=True)]),
               G(5.5, date="2013", camera=[cam(0, [-20, 32], 1.7)],
                 regions=[reg("Égypte"), reg("États-Unis", 0, "light")],
                 routes=[{"from": WASHINGTON, "to": CAIRO, "at": 0.8, "dur": 2.4, "icon": "none", "color": "#9a9a9e"}],
                 labels=[lab(WASHINGTON, "Aide militaire suspendue", 2.6)]),
               S["c3a_rafale"]]),
    seg("c3b",
        "Mai 2015 : le Qatar signe à son tour. En 2016, l'Inde revient, cette fois pour trente-six avions, de gouvernement à "
        "gouvernement.",
        shots=[{**S["c3b_qatar"], "overlays": [date("Mai 2015")]},
               G(4.2, date="Septembre 2016", camera=[cam(0, [60, 25], 2.6)],
                 regions=[reg(["France", "Égypte", "Qatar"]), reg("Inde", 0.8)],
                 labels=[lab(DELHI, "Inde · 36 Rafale", 1.2, accent=True, pulse=True)]),
               S["c3b_india"]]),
    seg("c3c",
        "En 2021, tout s'accélère. La Grèce, en pleine tension avec la Turquie en Méditerranée orientale, en achète d'abord "
        "dix-huit, puis six de plus. La Croatie en prend douze d'occasion. L'Égypte en recommande trente. Et en décembre, les "
        "Émirats signent pour quatre-vingts.",
        shots=[S["c3c_greece"],
               G(4.0, date="2021", camera=[cam(0, [24, 39], 5.0)],
                 regions=[reg("Grèce", 0.3), reg("Turquie", 0, "light")], labels=[lab(ATHENS, "Grèce · 24", 0.8, accent=True)]),
               S["c3c_croatia"],
               G(5.0, date="2021", camera=[cam(0, [30, 33], 2.6), cam(2.4, [42, 30], 2.4)],
                 regions=[reg(["France", "Égypte", "Qatar", "Inde", "Grèce"]), reg("Croatie", 0.2), reg("Émirats arabes unis", 2.4)],
                 labels=[lab(CAIRO, "Égypte · +30", 0.8), lab(ABU_DHABI, "Émirats · 80", 2.8, accent=True, pulse=True)])]),
    seg("c3d",
        "En 2022, l'Indonésie commande quarante-deux avions. En 2024, la Serbie en commande douze. En 2025, l'Inde commande "
        "vingt-six Rafale Marine pour son porte-avions.",
        shots=[G(9.0, date="2022 → 2025", camera=[cam(0, [100, 0], 2.6), cam(3.6, [20, 44], 5.0), cam(6.8, [75, 18], 3.0)],
                 regions=[reg(["France", "Égypte", "Qatar", "Inde", "Grèce", "Croatie", "Émirats arabes unis"]),
                          reg("Indonésie", 0.6), reg("Serbie", 3.8)],
                 labels=[lab(JAKARTA, "Indonésie · 42", 1.0, accent=True), lab(BELGRADE, "Serbie · 12", 4.2, accent=True),
                         lab(DELHI, "Inde · 26 Rafale Marine", 7.2, accent=True, pulse=True)]),
               S["c3d_vertical"]]),
    seg("c3e",
        "En dix ans, l'avion invendable a trouvé huit clients à l'export. Dassault croule sous les commandes : son carnet dépasse "
        "les deux cents avions, dont la grande majorité pour l'étranger.",
        shots=[G(5.0, date="2026", camera=[cam(0, [45, 25], 1.6)], regions=[reg(["France"] + CLIENTS)],
                 legend=[{"color": "accent", "text": "8 clients à l'export"}]),
               {"type": "iconGrid", "title": "Rafale en commande", "icon": "plane", "unit": "avions", "date": "Juillet 2026",
                "groups": [{"value": 165, "label": "export"}, {"value": 43, "label": "France", "color": "light"}], "fillSec": 2.6},
               ]),
    seg("c3f",
        "Alors qu'est-ce qui a changé ? Pas l'avion, qui est fondamentalement le même. Ce qui a changé, c'est le monde autour de lui.",
        shots=[S["c3f_a"], S["c3f_b"]], pad=0.9),
]})

# ---------------------------------------------------------------- 4. Ce que la France vend vraiment
chapters.append({"title": "Ce que la France vend vraiment", "segments": [
    chapter(4, "Ce que la France vend vraiment", bg=S["chap4_bg"]),
    seg("c4a",
        "Quand un pays achète un avion de combat, il achète un engagement de quarante ans : les pièces détachées, les mises à jour "
        "des logiciels, les munitions, la formation des pilotes. Il se lie au pays vendeur pour une génération.",
        shots=[S["c4a_a"], S["c4a_b"], S["c4a_c"], S["c4a_d"]]),
    seg("c4b", "Et c'est là que le Rafale a un argument que les Américains n'ont pas : l'indépendance.",
        shots=[{**S["c4b"], "overlays": [{"type": "kinetic", "at": 2.4, "dur": 2.6, "lines": ["L'INDÉPENDANCE"]}]}], pad=0.6),
    seg("c4c",
        "Un F-35 reste en partie sous contrôle américain : sa logistique, ses logiciels et ses données de mission passent par "
        "les États-Unis. Le Rafale, lui, contient très peu de composants américains. Washington ne peut donc pas bloquer sa vente, "
        "ni décider de ce qu'un client a le droit d'en faire.",
        shots=[S["c4c_f35"],
               G(7.0, date="F-35 : un réseau centré sur Washington", camera=[cam(0, [-20, 40], 1.9)],
                 regions=[reg("États-Unis", 0, "light"), reg(["Royaume-Uni", "Pays-Bas", "Norvège", "Italie", "Danemark"], 0.4, "light")],
                 routes=[{"from": LONDON, "to": WASHINGTON, "at": 0.8, "dur": 2.0, "icon": "none", "color": "#9a9a9e"},
                         {"from": ROME, "to": WASHINGTON, "at": 1.2, "dur": 2.0, "icon": "none", "color": "#9a9a9e"},
                         {"from": [10.75, 59.91], "to": WASHINGTON, "at": 1.6, "dur": 2.0, "icon": "none", "color": "#9a9a9e"}],
                 labels=[lab(WASHINGTON, "Logiciels · données de mission", 2.4)]),
               S["c4c_rafale"]]),
    seg("c4d",
        "La France a appris cette leçon à ses dépens : en 2018, un seul composant américain dans le missile de croisière SCALP "
        "a suffi aux États-Unis pour bloquer son exportation vers l'Égypte. Depuis, Paris cherche à éliminer ces dépendances.",
        shots=[{**S["c4d_a"], "overlays": [date("2018")]}, S["c4d_b"]]),
    seg("c4e",
        "Les Émirats en ont fait l'expérience inverse. Pour leur vendre le F-35, Washington posait des conditions, notamment "
        "sur la place des technologies chinoises dans le pays. Abou Dhabi a fini par se tourner vers Paris.",
        shots=[S["c4e_uae"],
               G(6.0, date="2021", camera=[cam(0, [20, 35], 1.5), cam(2.6, [45, 32], 2.0)],
                 regions=[reg("Émirats arabes unis"), reg("États-Unis", 0, "light"), reg("Chine", 0.8, "light")],
                 routes=[{"from": PARIS, "to": ABU_DHABI, "at": 2.8, "dur": 2.4}],
                 labels=[lab(ABU_DHABI, "Abou Dhabi", 3.2, accent=True, pulse=True)])]),
    seg("c4f",
        "C'est la troisième voie. Pour un pays qui ne veut dépendre ni de Washington, ni de Moscou, ni de Pékin, la France est "
        "une puissance occidentale qui vend sans exiger d'alignement. Les ONG le lui reprochent d'ailleurs régulièrement, pour "
        "les ventes à l'Égypte et aux Émirats.",
        shots=[G(11.0, date="La troisième voie", camera=[cam(0, [40, 30], 1.15)],
                 regions=[reg("États-Unis", 0.3, "light"), reg("Russie", 1.0, "light"), reg("Chine", 1.7, "light"),
                          reg(["Inde", "Indonésie", "Émirats arabes unis", "Égypte", "Serbie"], 3.2), reg("France", 3.2)],
                 labels=[lab(WASHINGTON, "Washington", 0.5), lab(MOSCOW, "Moscou", 1.2), lab(BEIJING, "Pékin", 1.9),
                         lab(PARIS, "Paris", 3.4, accent=True)],
                 legend=[{"color": "accent", "text": "Clients du Rafale"}, {"color": "light", "text": "Grandes puissances"}]),
               S["c4f_end"]]),
    seg("c4g",
        "L'Inde illustre parfaitement ce calcul. Historiquement, l'essentiel de son armée de l'air est soviétique, puis russe. "
        "Depuis la guerre en Ukraine, ce fournisseur est devenu incertain. Et la France propose ce que l'Inde réclame depuis "
        "toujours : fabriquer chez elle.",
        shots=[G(6.5, date="1960 → 2022", camera=[cam(0, [60, 40], 1.8)],
                 regions=[reg("Inde"), reg("Russie", 0, "light")],
                 routes=[{"from": MOSCOW, "to": DELHI, "at": 0.6, "dur": 2.4, "color": "#9a9a9e"}],
                 labels=[lab(MOSCOW, "MiG · Sukhoï", 1.4), lab(DELHI, "New Delhi", 2.8, accent=True)]),
               S["c4g_india"], S["c4g_b"]]),
    seg("c4h",
        "En mai 2025, pendant les affrontements entre l'Inde et le Pakistan, le Rafale connaît pourtant son test le plus dur. "
        "Le Pakistan affirme en avoir abattu trois avec des chasseurs et des missiles chinois.",
        shots=[G(6.0, date="Mai 2025", camera=[cam(0, [72, 28], 3.0), cam(2.6, [74, 32], 6.0)],
                 regions=[reg("Inde"), reg("Pakistan", 0, "light")],
                 labels=[lab(ISLAMABAD, "Pakistan", 2.8), lab([74.8, 34.08], "Cachemire", 3.2, accent=True, pulse=True)]),
               S["c4h_sindoor"],
               {"type": "silhouettes", "title": "Face à face", "date": "Mai 2025", "dur": 4.0,
                "items": [{"model": "rafale", "label": "Rafale", "sub": "Inde"},
                          {"model": "j10", "label": "J-10C", "sub": "Pakistan (chinois)", "at": 0.8, "color": "#9a9a9e"}]}]),
    seg("c4i",
        "La version la plus souvent admise fait état d'un appareil perdu, et les circonstances restent disputées. Mais selon "
        "l'agence AP, le renseignement français a ensuite accusé la Chine d'avoir mené une campagne pour décourager les acheteurs "
        "du Rafale.",
        shots=[S["c4i_sindoor"], S["c4i_b"]]),
    seg("c4j",
        "Le résultat ? En février 2026, l'Inde donne son feu vert pour négocier cent quatorze Rafale de plus, dont la plupart "
        "seraient fabriqués sur son sol. Si le contrat est signé, ce sera le plus important de l'histoire de l'avion.",
        shots=[{**S["c4j_a"], "overlays": [stat(114, "Rafale en négociation", position="right", dur=3.6)]},
               G(5.0, date="Février 2026", camera=[cam(0, [79, 22], 3.4)], regions=[reg("Inde")],
                 labels=[lab(DELHI, "114 Rafale · contrat non signé", 0.8, accent=True, pulse=True)])]),
    seg("c4k", "Mais alors, si le monde entier se tourne vers Paris, pourquoi pas ses voisins ?",
        shots=[G(5.0, camera=[cam(0, [45, 25], 1.6), cam(3.4, [10, 50], 4.2)], regions=[reg(["France"] + CLIENTS)],
                 date="2026")], pad=0.9),
]})

# ---------------------------------------------------------------- 5. Et l'Europe ?
F35_TICKS_AT = {"Royaume-Uni": 0.2, "Italie": 0.2, "Pays-Bas": 0.2, "Norvège": 0.2, "Danemark": 0.2, "Pologne": 0.2, "Roumanie": 0.2}
chapters.append({"title": "Et l'Europe ?", "segments": [
    chapter(5, "Et l'Europe ?", bg=S["chap5_bg"], date="2018 → 2026"),
    seg("c5a",
        "Belgique, 2018 : F-35. Suisse et Finlande, 2021 : F-35. Allemagne, 2022 : F-35. République tchèque, 2024 : F-35. "
        "Ajoutez le Royaume-Uni, l'Italie, les Pays-Bas, la Norvège, le Danemark, la Pologne, la Roumanie…",
        visual=geo("2018 → 2026", camera=[cam(0, [12, 52], 4.0)],
                   regions=[reg("France"), reg("Belgique", 0.3, "light"), reg(["Suisse", "Finlande"], 2.2, "light"),
                            reg("Allemagne", 4.2, "light"), reg("Tchéquie", 6.0, "light"),
                            reg(["Royaume-Uni", "Italie", "Pays-Bas", "Norvège", "Danemark", "Pologne", "Roumanie"], 8.2, "light")],
                   labels=[lab(BRUSSELS, "2018", 0.5), lab(BERN, "2021", 2.4), lab([24.94, 60.17], "2021", 2.6), lab(BERLIN, "2022", 4.4),
                           lab([14.42, 50.09], "2024", 6.2)],
                   legend=[LEG_RAFALE, LEG_F35])),
    seg("c5b",
        "Pourtant, regardez la carte. La Grèce, la Croatie et la Serbie volent sur Rafale. Le Rafale n'est donc pas refusé par "
        "toute l'Europe. Il l'est par sa plus grande partie, au nord et à l'ouest.",
        shots=[G(7.0, date="2026", camera=[cam(0, [12, 52], 4.0), cam(2.6, [20, 43], 5.2)],
                 regions=[reg("France"), reg(F35_EUROPE, 0, "light"), reg(["Grèce", "Croatie", "Serbie"], 2.4)],
                 labels=[lab(ATHENS, "Grèce", 2.8, accent=True), lab(ZAGREB, "Croatie", 3.1, accent=True),
                         lab(BELGRADE, "Serbie", 3.4, accent=True)],
                 legend=[LEG_RAFALE, LEG_F35]),
               S["c5b_croatia"]]),
    seg("c5c",
        "Pourquoi ? Parce qu'en Europe, acheter un avion de combat, c'est aussi acheter une assurance-vie. Le F-35, c'est un lien "
        "direct avec l'armée américaine, la première puissance militaire du monde, au cœur de l'OTAN. Après l'invasion de "
        "l'Ukraine en 2022, ce lien vaut de l'or pour les pays proches de la Russie.",
        shots=[S["c5c_a"], S["c5c_b"],
               G(6.0, date="Février 2022", camera=[cam(0, [28, 54], 3.4)],
                 regions=[reg("Russie", 0, "light"), reg("Ukraine", 0.4), reg(["Finlande", "Pologne", "Roumanie", "Norvège", "Danemark"], 1.6, "light")],
                 labels=[lab([30.52, 50.45], "Ukraine", 0.8, accent=True, pulse=True)]),
               S["c5c_c"]]),
    seg("c5d",
        "Il y a aussi la question nucléaire. L'Allemagne et la Belgique stockent des bombes nucléaires américaines, dans le cadre "
        "du partage nucléaire de l'OTAN. Pour les emporter, il faut un avion certifié par Washington. Ce sera le F-35.",
        shots=[G(7.0, date="Partage nucléaire de l'OTAN", camera=[cam(0, [8, 50.5], 6.0)],
                 regions=[reg(["Allemagne", "Belgique"], 0.3, "light"), reg("France")],
                 labels=[lab([7.05, 50.17], "Büchel", 1.0, accent=True, pulse=True), lab([5.45, 51.17], "Kleine-Brogel", 1.4, accent=True, pulse=True)]),
               S["c5d_f35"]]),
    seg("c5e",
        "Le F-35 est furtif, c'est un avion de cinquième génération, et une vingtaine de pays l'utilisent. Le Rafale, lui, mise "
        "sur sa polyvalence et sur la guerre électronique.",
        shots=[{"type": "silhouettes", "title": "À la même échelle", "dur": 5.0,
                "items": [{"model": "f35", "label": "F-35", "sub": "5e génération · furtif", "color": "#9a9a9e"},
                          {"model": "rafale", "label": "Rafale", "sub": "4,5e génération · omnirôle", "at": 0.8}]},
               S["c5e_rafale"]]),
    seg("c5f",
        "Enfin, il y a la politique européenne. Acheter français, pour un Allemand ou un Belge, c'est renforcer un concurrent "
        "industriel. Et même le futur avion commun franco-allemand, le SCAF, se déchire entre Dassault et Airbus.",
        shots=[S["c5f_a"], S["c5f_scaf"], S["c5f_scaf2"]]),
    seg("c5g",
        "Sauf que depuis 2025, le doute s'installe. Le retour de Donald Trump fait vaciller la confiance de l'Europe envers son "
        "protecteur. L'Espagne renonce au F-35. Le Portugal hésite. En Suisse, le prix du contrat fait polémique.",
        shots=[S["c5g_f35"],
               G(7.5, date="2025 → 2026", camera=[cam(0, [0, 44], 4.2)],
                 regions=[reg("France"), reg(["Allemagne", "Belgique", "Italie", "Pays-Bas"], 0, "light"),
                          reg("Espagne", 1.0, "#5a5a5f"), reg("Portugal", 2.4, "#5a5a5f"), reg("Suisse", 3.6, "#5a5a5f")],
                 labels=[lab(MADRID, "Espagne · renonce", 1.2, accent=True), lab([-9.14, 38.72], "Portugal · hésite", 2.6, accent=True),
                         lab(BERN, "Suisse · polémique", 3.8, accent=True)])]),
    seg("c5h",
        "Pour la première fois, des capitales européennes se demandent si l'assurance-vie américaine ne cache pas une dépendance.",
        shots=[S["c5h"]], pad=1.0),
]})

# ---------------------------------------------------------------- CONCLUSION
chapters.append({"title": "Conclusion", "segments": [
    seg("end1",
        "Alors, pourquoi tout le monde veut le Rafale ? Pas seulement parce que c'est un bon avion. Parce qu'il est vendu par "
        "un pays qui ne demande pas à ses clients de choisir un camp.",
        shots=[S["end1_a"], S["end1_b"]], transition="dip"),
    seg("end2",
        "Pour l'Inde, l'Égypte ou l'Indonésie, c'est exactement ce qu'il faut : rester libre entre les grandes puissances. "
        "La plupart des pays européens ont fait le choix inverse : ils ont choisi leur camp, et ce camp vole sur F-35.",
        shots=[G(6.0, date="2026", camera=[cam(0, [60, 15], 1.6)], regions=[reg(["France"] + CLIENTS)],
                 legend=[LEG_RAFALE]),
               G(5.5, date="2026", camera=[cam(0, [12, 52], 4.0)], regions=[reg("France"), reg(F35_EUROPE, 0, "light"),
                                                                           reg(["Grèce", "Croatie", "Serbie"])],
                 legend=[LEG_RAFALE, LEG_F35])]),
    seg("end3",
        "La vraie question, c'est donc celle-ci : si l'Europe ne fait plus confiance à l'Amérique, achètera-t-elle enfin "
        "français ? Ou finira-t-elle par construire ensemble l'avion qu'elle n'a pas su faire en 1985 ?",
        shots=[S["end3_a"],
               G(7.0, date="1985", camera=[cam(0, [5, 47], 4.6)],
                 regions=[reg(EU5_OTHERS, 0, "light"), reg("France", 0)],
                 legend=[{"color": "accent", "text": "Rafale"}, {"color": "light", "text": "Eurofighter"}])], pad=2.0),
    seg("end4", "L'histoire du Rafale a commencé par une séparation. Elle n'est peut-être pas encore finie.",
        shots=[S["end4"]], pad=2.5, transition="fade"),
    {"id": "outro", "duration": 5.0, "transition": "fade",
     "visual": {"type": "title", "title": "Abonnez-vous", "subtitle": "Prochain épisode : la Turquie et ses drones", "bg": S["outro_bg"]}},
]})

timeline = {
    "meta": {
        "title": "Pourquoi tout le monde veut le Rafale (sauf l'Europe)",
        "lang": "fr",
        "fps": 30, "width": 1920, "height": 1080,
        "voice": {"engine": "edge", "name": "fr-FR-HenriNeural", "rate": "-4%"},
        "captions": True,
        "grade": "cinematic",
        "style": {"theme": "explainer", "accent": "#C8202F", "text": "#ECECEC", "headingFont": "Inter", "grain": 0.25, "vignette": 0.3},
    },
    "chapters": chapters,
}
music = HERE / "inputs" / "music"
if music.is_dir() and any(music.iterdir()):
    timeline["meta"]["music"] = {"src": "music/" + sorted(p.name for p in music.iterdir())[0], "volume": 0.18}

(HERE / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
print("timeline ->", HERE / "timeline.json", "segments:", sum(len(c["segments"]) for c in chapters))
