"""Génère timeline.json pour « Theranos » à partir de narration.json (voix déjà générée) + choix de plans.

Chaque plan est désigné par (source, instant « mm:ss » situé DANS le plan voulu, mouvement). Le script retrouve les limites
du plan dans build/sources/<id>.shots.json et répartit la durée de la phrase entre les plans sans jamais déborder sur le
plan suivant de la source. python3 projects/theranos/make_timeline.py
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parent
NARR = json.loads((P / "narration.json").read_text())
VO = json.loads((P / "build" / "vo.json").read_text())
IDX = json.loads((P / "build" / "sources_index.json").read_text())
PAD = 0.35
MAXSHOT = 6.5
_cuts = {}
WARN = []
USED = {}


def t(x):
    if isinstance(x, (int, float)):
        return float(x)
    m, s = x.split(":")
    return int(m) * 60 + float(s)


def cuts(src):
    if src not in _cuts:
        c = json.loads((P / "build" / "sources" / f"{src}.shots.json").read_text())
        _cuts[src] = sorted(set([0.0] + [float(x) for x in c] + [float(IDX[src]["duration"])]))
    return _cuts[src]


def span(src, mid):
    """[a, b) du plan de la source qui contient l'instant mid."""
    c, m = cuts(src), t(mid)
    a = max(x for x in c if x <= m)
    b = min([x for x in c if x > m] or [IDX[src]["duration"]])
    return a, b


ARCH = {"grade": "archive"}


def S(src, mid, motion="drift", **kw):
    return {"src": src, "mid": mid, "motion": motion, **kw}


def free_start(src, a, b, start):
    """Premier instant >= start, dans [a, b), qui n'est pas déjà utilisé."""
    moved = True
    while moved:
        moved = False
        for (ua, ub) in USED.get(src, []):
            if ua - 0.05 <= start < ub:
                start, moved = ub + 0.05, True
    return start


def mark(src, a, d):
    USED.setdefault(src, []).append((a, a + d))


def fill(shots, need, sid):
    """Transforme les plans demandés en visuels avec in/dur qui tiennent dans leur plan source, sans réutiliser un passage."""
    plan = []  # (shot, start, avail)
    for s in shots:
        a, b = span(s["src"], s["mid"])
        start = max(a + 0.12, min(t(s["mid"]) - 1.0, b - 1.2))
        start = free_start(s["src"], a, b, start)
        avail = b - 0.12 - start
        if avail < 0.8:
            continue  # plan déjà consommé : on l'abandonne
        plan.append([s, start, avail, 0.0])
        mark(s["src"], start, avail)  # réservation provisoire (évite les doublons dans le même segment)
    if not plan:
        raise SystemExit(f"{sid}: aucun plan disponible")
    left = need

    def spread():
        nonlocal left
        for _ in range(5):
            open_ = [p for p in plan if p[3] < min(p[2], MAXSHOT) - 1e-6]
            if not open_ or left <= 1e-6:
                break
            share = left / len(open_)
            for p in open_:
                add = min(share, min(p[2], MAXSHOT) - p[3])
                p[3] += add
                left -= add

    spread()
    # pas assez de matière : on prolonge avec les plans suivants de la même source (son propre montage)
    tries = 0
    while left > 0.3 and tries < 4:
        tries += 1
        last = plan[-1]
        src = last[0]["src"]
        c = cuts(src)
        nxt = [x for x in c if x > last[1] + last[2] + 0.05]
        if len(nxt) < 2:
            break
        a, b = nxt[0], nxt[1]
        start = free_start(src, a, b, a + 0.12)
        if b - 0.12 - start < 0.8:
            last = [dict(last[0], mid=b + 0.01), b, 0, 0]  # sauter ce plan
            plan.append([dict(last[0]), b + 0.12, 0.0, 0.0]); plan.pop()
            continue
        plan.append([dict(last[0], motion="drift"), start, b - 0.12 - start, 0.0])
        mark(src, start, b - 0.12 - start)
        spread()
    if left > 0.05:
        WARN.append(f"{sid}: manque {left:.1f}s de plans (le dernier plan déborde de son plan source)")
        plan[-1][3] += left
    # remplacer les réservations provisoires par les durées réelles
    for p in plan:
        lst = USED[p[0]["src"]]
        lst.remove((p[1], p[1] + p[2]))
        lst.append((p[1], p[1] + p[3]))
    out = []
    for s, start, _, d in plan:
        if d < 0.05:
            continue
        v = {"type": "video", "source": s["src"], "in": round(start, 2), "motion": s["motion"], "dur": round(d, 2)}
        for k in ("grade", "fit", "letterbox", "overlays"):
            if k in s:
                v[k] = s[k]
        out.append(v)
    return out


def vo_seg(sid, shots, overlays=None, **kw):
    shots = shots + EXTRA.get(sid, [])
    text = next(s["vo"] for c in NARR["chapters"] for s in c["segments"] if s["id"] == sid)
    need = VO[sid]["duration"] + kw.get("pad", PAD)
    vis = fill(shots, need, sid)
    seg = {"id": sid, "vo": text, "shots": vis, "sourceVolume": 0.1}
    # chaque incrustation va sur le plan à l'écran à son instant (et assez long pour l'afficher)
    starts, acc = [], 0.0
    for v in vis:
        starts.append(acc)
        acc += v["dur"]
    for o in overlays or []:
        k = max(i for i in range(len(vis)) if starts[i] <= o["at"] + 1e-6)
        while k < len(vis) - 1 and vis[k]["dur"] - (o["at"] - starts[k]) < min(o["dur"], 2.2):
            k += 1  # plan trop court : on décale sur le suivant
        if vis[k]["dur"] - max(0.2, o["at"] - starts[k]) < min(o["dur"], 2.2):
            k = max(range(len(vis)), key=lambda i: vis[i]["dur"])  # sinon : le plan le plus long
        o = dict(o, at=max(0.2, o["at"] - starts[k]) if starts[k] <= o["at"] else 0.2)
        if vis[k]["dur"] - o["at"] < 2.2:
            o["at"] = 0.2
        o["dur"] = round(min(o["dur"], vis[k]["dur"] - o["at"] - 0.1), 2)
        vis[k].setdefault("overlays", []).append(o)
    seg.update(kw)
    return seg


def bite(src, a, b, sub, visual=None, overlays=None, **kw):
    mark(src, a, b - a)
    if visual and visual["source"] != src:
        mark(visual["source"], t(visual["in"]), b - a)
    s = {"bite": {"source": src, "in": a, "out": b, "volume": 1.0, "subtitle": sub}}
    if visual:
        s["visual"] = visual
    if overlays:
        s["overlays"] = overlays
    s.update(kw)
    return s


def V(src, at, motion="zoom-in", **kw):
    return {"type": "video", "source": src, "in": at, "motion": motion, **kw}


def title_card(**kw):
    mark(kw["bg"]["source"], t(kw["bg"]["in"]), 5)
    return {"duration": 5, "transition": "fade", "visual": {"type": "title", **kw}}


def chapter(n, title, bg):
    mark(bg["source"], t(bg["in"]), 3.6)
    return {"duration": 3.6, "transition": "dip", "visual": {"type": "chapter", "number": n, "title": title, "bg": bg}}


def date(text, at=0.5, dur=2.8):
    return {"type": "date", "at": at, "dur": dur, "text": text}


def lt(title, sub, at=0.5, dur=3.5):
    return {"type": "lowerThird", "at": at, "dur": dur, "title": title, "subtitle": sub}


def stat(value, label, prefix="", suffix="", decimals=0, position="center", at=0.4, dur=3.4):
    return {"type": "stat", "at": at, "dur": dur, "value": value, "prefix": prefix, "suffix": suffix, "label": label,
            "decimals": decimals, "position": position}


N1, AD, ND, VE, CN, SW, PF = "nightline_1", "abc_dropout", "nightline_depo", "verge_edison", "cnn_lab", "sentencing_wsj", "prison_fox26"
# plans supplémentaires quand les plans choisis sont trop courts (montage très rapide des reportages ABC)
EXTRA = {
    "n01": [S(AD, "05:01", "zoom-in")],
    "n03": [S(VE, "02:21", "zoom-in"), S(VE, "02:22", "drift"), S(VE, "02:23.5", "zoom-in"), S(CN, "00:10", "zoom-in"), S("cbs_2014", "00:15", "drift")],
    "n05": [S(ND, "00:36", "zoom-in")],
    "n09": [S(AD, "07:07", "pan-right")],
    "n11": [S(ND, "00:36.5", "zoom-in"), S(N1, "01:55", "drift"), S(N1, "01:57", "zoom-in")],
    "n12": [S(AD, "01:15", "drift"), S(AD, "01:26", "zoom-in")],
    "n14": [S(AD, "06:08", "zoom-in"), S(N1, "03:40.5", "drift")],
    "n15": [S(N1, "07:03", "zoom-in")],
    "n16": [S(AD, "08:21.8", "drift")],
    "n17": [S(N1, "06:34", "pan-left")],
    "n18": [S(AD, "08:35", "zoom-in"), S(N1, "05:43.8", "drift")],
    "n19": [S(VE, "01:17", "zoom-in"), S(VE, "01:02", "drift")],
    "n21": [S(N1, "02:57", "drift"), S(CN, "02:13", "zoom-in"), S(ND, "00:00.8", "drift")],
    "n22": [S("cbs_2014", "01:16", "drift"), S("cbs_2014", "01:54", "zoom-in"), S("cbs_2014", "00:33", "drift")],
    "n23": [S("cbs_2014", "00:15", "zoom-in")],
    "n24": [S(CN, "00:10", "zoom-in")],
    "n25": [S(AD, "08:21", "drift"), S(CN, "01:03", "zoom-in")],
    "n26": [S(VE, "01:21.5", "zoom-in")],
    "n27": [S(N1, "10:13", "zoom-in"), S(CN, "01:04.5", "drift")],
    "n28": [S(VE, "01:02.5", "drift"), S(CN, "01:28", "zoom-in")],
    "n29": [S(N1, "05:05.5", "drift"), S(AD, "08:21.5", "zoom-in"), S(N1, "05:20", "drift")],
    "n30": [S(N1, "08:56", "zoom-in", **ARCH), S(N1, "10:03", "drift")],
    "n31": [S(ND, "01:47", "zoom-in", **ARCH), S(ND, "02:04", "drift", **ARCH), S(ND, "01:55", "zoom-in", **ARCH)],
    "n32": [S(N1, "05:05", "zoom-in"), S(N1, "05:10", "drift")],
    "n33": [S(AD, "00:10", "zoom-in"), S(AD, "00:13", "drift")],
    "n34": [S(N1, "07:24.5", "drift"), S(N1, "09:49", "zoom-in", **ARCH)],
    "n35": [S(AD, "01:40", "zoom-in")],
    "n37": [S(VE, "03:52.5", "zoom-in")],
    "n40": [S(CN, "04:29", "zoom-in"), S(ND, "00:12", "drift")],
    "n41": [S(N1, "05:43.5", "drift"), S(N1, "05:37.5", "pan-right")],
    "n42": [S(AD, "00:32.8", "zoom-in"), S(AD, "05:02", "drift"), S(ND, "00:09", "zoom-in", **ARCH)],
    "n43": [S(N1, "09:45", "zoom-in"), S(AD, "01:40.5", "drift"), S("carreyrou_cnbc", "00:20", "zoom-in")],
    "n44": [S(ND, "02:45", "drift")],
    "n45": [S("verdict_gma", "00:36", "drift", **ARCH)],
    "n46": [S(SW, "00:23", "zoom-in"), S(SW, "00:35", "drift")],
    "n47": [S(SW, "01:20", "drift"), S(SW, "00:08", "zoom-in")],
    "n48": [S(PF, "00:41", "drift", **ARCH)],
    "n49": [S(PF, "01:19", "zoom-in", **ARCH), S(SW, "02:02", "drift")],
    "n50": [S(ND, "01:02.5", "zoom-in"), S(N1, "07:54.5", "drift")],
    "n51": [S(N1, "05:30", "zoom-in")],
}

cold = [
    bite("tedmed_2014", 419.0, 433.0,
         "Nous avons rendu possible des analyses de laboratoire complètes, à partir d'un minuscule échantillon, "
         "quelques gouttes de sang prélevées au bout du doigt.",
         visual=V("tedmed_crop", 419.0, "zoom-in", **ARCH),
         overlays=[date("TEDMED · 2014", 0.4, 3), lt("Elizabeth Holmes", "Fondatrice et PDG de Theranos", 4.0, 4)]),
    vo_seg("n01", [S(ND, "00:24.5", "drift"), S(AD, "00:32", "zoom-in"), S(ND, "01:42", "pan-left")], transition="fade"),
    vo_seg("n02", [S(VE, "01:10", "zoom-in"), S(ND, "01:02", "drift"), S(N1, "07:54", "zoom-in")]),
    vo_seg("n03", [S(VE, "00:15", "zoom-in"), S(VE, "00:16", "zoom-in"), S(VE, "00:17.5", "zoom-in")],
           overlays=[stat(9, "valorisation de Theranos (2014)", suffix=" Md$", at=0.3, dur=2.4)]),
    vo_seg("n04", [S(N1, "00:06", "zoom-in", **ARCH), S(ND, "00:05", "drift", **ARCH)]),
    bite("nightline_depo", 34.4, 40.1, "Je ne sais pas précisément. Je ne suis pas sûre. Je ne sais pas exactement. Je ne sais vraiment pas.",
         visual=V("nightline_depo", 34.4, "zoom-in", **ARCH), overlays=[date("2017 · DÉPOSITION SOUS SERMENT", 0.3, 3)]),
    vo_seg("n05", [S(ND, "00:41", "drift"), S(AD, "07:00", "zoom-in")]),
    {"duration": 5, "transition": "fade", "visual": {"type": "title", "title": "Theranos",
                                                      "subtitle": "La goutte de sang qui valait 9 milliards",
                                                      "bg": V(N1, "04:53", "drift")}},
]

ch1 = [
    chapter(1, "La prodige", V(AD, "04:19", "drift")),
    vo_seg("n06", [S(AD, "04:07", "drift"), S(AD, "04:19", "zoom-in"), S(N1, "01:45", "drift", **ARCH)],
           overlays=[date("2003 · STANFORD", 0.5, 2.6)]),
    vo_seg("n07", [S(AD, "07:46", "zoom-in"), S(AD, "05:08", "drift"), S(VE, "00:00.5", "zoom-in")]),
    vo_seg("n08", [S(AD, "04:31", "pan-right"), S(AD, "04:54", "drift"), S(AD, "04:43", "zoom-in")]),
    vo_seg("n09", [S(AD, "06:03", "pan-left"), S(AD, "07:16", "drift", **ARCH), S(N1, "01:37", "zoom-in")]),
    vo_seg("n10", [S(AD, "01:19", "zoom-in"), S(N1, "01:26", "drift"), S(N1, "01:17", "pan-right")]),
    vo_seg("n11", [S(N1, "02:03", "drift"), S(AD, "00:36", "zoom-in"), S(ND, "00:26", "zoom-in")]),
    vo_seg("n12", [S(ND, "00:23", "drift"), S(CN, "03:05", "zoom-in")]),
    bite("carreyrou_cnbc", 431.9, 441.6,
         "Est-ce le pull noir ? La voix grave ? Le côté Steve Jobs ? Ce sont des esprits brillants, et ils se sont tous fait avoir.",
         visual=V("carreyrou_cnbc", 431.9, "zoom-in"), overlays=[lt("Jim Cramer", "CNBC, face à John Carreyrou (2018)", 0.4, 3.4)]),
    vo_seg("n13", [S(ND, "00:15", "drift"), S(N1, "07:24", "zoom-in")]),
    vo_seg("n14", [S(N1, "03:40", "drift"), S(ND, "00:52", "zoom-in"), S(ND, "00:56", "drift")]),
    vo_seg("n15", [S(N1, "07:29", "drift"), S(N1, "07:17", "zoom-in")]),
    vo_seg("n16", [S(N1, "08:29", "zoom-in"), S(VE, "00:31", "drift")]),
]

ch2 = [
    chapter(2, "La licorne", V(N1, "05:43", "drift")),
    vo_seg("n17", [S(N1, "05:43", "drift"), S(N1, "05:37", "pan-right"), S(N1, "03:35", "drift")],
           overlays=[date("2013 · ARIZONA", 0.5, 2.6)]),
    vo_seg("n18", [S(N1, "05:39", "drift"), S(CN, "01:12", "drift"), S(CN, "01:14", "zoom-in")]),
    bite("theranos_ad", 3.0, 12.5, "Qu'est-ce qui ne va pas avec la médecine moderne ? Les gens ne savent même pas qu'ils ont un droit humain fondamental…",
         visual=V("theranos_ad", 3.0, "drift"), overlays=[lt("Publicité Theranos", "vers 2014", 0.4, 3)]),
    vo_seg("n19", [S(N1, "02:22", "zoom-in"), S(VE, "01:14", "drift"), S(VE, "00:13", "zoom-in")]),
    vo_seg("n20", [S(ND, "00:29", "drift"), S(N1, "04:26", "zoom-in")],
           overlays=[stat(700, "levés auprès des investisseurs", prefix="+ ", suffix=" M$", at=3.0, dur=3.4)]),
    vo_seg("n21", [S(ND, "00:00.5", "drift"), S(N1, "04:04", "zoom-in"), S(ND, "00:25.5", "drift")]),
    vo_seg("n22", [S(N1, "00:30", "zoom-in"), S(N1, "04:06", "drift"), S(VE, "02:21", "zoom-in")]),
    vo_seg("n23", [S(N1, "03:49", "zoom-in"), S(N1, "03:56", "drift")],
           overlays=[date("JUIN 2014", 0.4, 2.4)]),
    vo_seg("n24", [S(SW, "00:47", "drift"), S(SW, "00:53", "zoom-in"), S(N1, "04:16", "drift"), S(SW, "00:57", "drift")]),
    vo_seg("n25", [S(N1, "04:58", "drift"), S(AD, "08:27", "zoom-in")]),
]

ch3 = [
    chapter(3, "Le mensonge", V(N1, "08:29", "drift")),
    vo_seg("n26", [S(VE, "00:31.5", "zoom-in"), S(VE, "01:21", "drift"), S(VE, "02:15", "zoom-in"), S(CN, "00:43", "drift")],
           overlays=[stat(12, "analyses faites par l'Edison, sur plus de 200 proposées", prefix="≈ ", at=0.4, dur=3.2)]),
    vo_seg("n27", [S(VE, "02:18", "drift"), S(N1, "08:15", "drift"), S(N1, "08:17", "zoom-in")]),
    vo_seg("n28", [S(N1, "10:16", "zoom-in"), S(N1, "06:19", "drift"), S(N1, "05:56", "zoom-in")]),
    vo_seg("n29", [S(N1, "05:16", "drift"), S(N1, "05:23", "zoom-in")],
           overlays=[lt("Erika Cheung", "Ancienne employée du laboratoire Theranos", 0.6, 3.2)]),
    bite("cheung_ted", 475.0, 494.9,
         "Dans le labo, on voit beaucoup de variabilité, le taux de précision ne semble pas bon. Je ne me sens pas à l'aise de tester des patients. "
         "Et on m'a répondu : tu ne sais pas de quoi tu parles. Fais ce pour quoi je te paie, et traite les échantillons des patients.",
         visual=V("cheung_ted", 475.0, "zoom-in"), overlays=[date("ERIKA CHEUNG · TED", 0.3, 2.6)]),
    vo_seg("n30", [S(N1, "08:46", "drift"), S(N1, "07:36", "zoom-in", **ARCH)],
           overlays=[lt("Tyler Shultz", "Ancien employé, petit-fils de George Shultz", 0.5, 3.6)]),
    bite("shultz_cbs", 106.0, 126.1,
         "Elle savait qu'elle mentait, parce qu'elle a construit toute une toile de mensonges dont elle n'aurait pas eu besoin si elle y croyait. "
         "Par exemple, elle disait à des investisseurs que le chiffre d'affaires était de 100 millions de dollars. En réalité, c'était 100 000.",
         visual=V("shultz_cbs", 106.0, "zoom-in")),
    vo_seg("n31", [S(ND, "01:57", "drift"), S(N1, "03:15", "zoom-in")],
           overlays=[lt("Ramesh « Sunny » Balwani", "Président et numéro deux de Theranos", 0.5, 3.6)]),
    vo_seg("n32", [S(N1, "05:28", "drift"), S(N1, "05:32", "zoom-in")]),
    vo_seg("n33", [S(AD, "00:08", "zoom-in"), S(AD, "00:05", "drift"), S(AD, "00:01", "drift")]),
    vo_seg("n34", [S(N1, "07:03", "zoom-in"), S(N1, "09:56", "drift", **ARCH)]),
]

ch4 = [
    chapter(4, "La chute", V(N1, "10:46", "drift")),
    vo_seg("n35", [S(N1, "09:42", "drift"), S(ND, "02:10", "zoom-in")]),
    vo_seg("n36", [S(N1, "09:15", "zoom-in"), S(VE, "03:52", "drift")]),
    vo_seg("n37", [S(N1, "10:46", "zoom-in")], overlays=[date("15 OCTOBRE 2015", 0.4, 2.8)]),
    bite("carreyrou_cnbc", 116.7, 128.3,
         "Au lieu d'avouer à ses investisseurs où elle en était vraiment, elle a menti. Et les mensonges sont devenus si gros, "
         "par rapport à la réalité, que c'est devenu une fraude massive.",
         visual=V("carreyrou_cnbc", 116.7, "zoom-in"), overlays=[lt("John Carreyrou", "Journaliste, The Wall Street Journal", 0.4, 3.6)]),
    vo_seg("n38", [S(N1, "11:04", "drift"), S(CN, "03:15.5", "zoom-in")]),
    bite("cramer_2015", 97.6, 106.0,
         "Voilà ce qui arrive quand on veut changer les choses. D'abord, on vous prend pour un fou. Puis on vous combat. Et soudain, vous changez le monde.",
         visual=V("cramer_2015", 97.6, "zoom-in", **ARCH), overlays=[date("CNBC · OCTOBRE 2015", 0.3, 2.8)]),
    vo_seg("n39", [S(CN, "02:27", "drift"), S(CN, "04:28", "zoom-in"), S(CN, "04:38", "drift")]),
    vo_seg("n40", [S(ND, "02:50", "drift"), S(ND, "00:47", "zoom-in")], overlays=[date("JUILLET 2016", 0.4, 2.6)]),
    bite("walgreens_cnbc", 0.0, 12.4,
         "Grosse perte pour Theranos : Walgreens coupe les ponts avec la société de tests sanguins, alors que les régulateurs envisagent des sanctions.",
         visual=V("walgreens_cnbc", 0.0, "drift", **ARCH)),
    vo_seg("n41", [S(N1, "05:51", "drift"), S(N1, "06:34", "pan-left")]),
    vo_seg("n42", [S(N1, "04:06.5", "zoom-in")],
           overlays=[stat(0, "fortune estimée en 2016, contre 4,5 Md$ en 2014", suffix=" $", at=0.3, dur=3.2)]),
    vo_seg("n43", [S(ND, "02:12", "drift"), S(N1, "09:44", "zoom-in")]),
    bite("nightline_depo", 85.1, 100.1,
         "« Theranos propose actuellement plus de 200 analyses, et bientôt plus de 1 000, sans seringue. » Cette affirmation était-elle exacte ? "
         "— En la relisant maintenant, je ne pense pas.",
         visual=V("nightline_depo", 85.1, "zoom-in", **ARCH)),
    vo_seg("n44", [S(ND, "02:41", "drift", **ARCH), S(ND, "02:33", "zoom-in")], overlays=[date("MARS 2018", 0.4, 2.4)]),
]

concl = [
    chapter(5, "Le verdict", V(VE, "03:20", "drift")),
    vo_seg("n45", [S(VE, "03:20", "drift"), S(VE, "03:23", "zoom-in"), S(SW, "00:06", "drift")],
           overlays=[date("JANVIER 2022 · SAN JOSE", 0.4, 2.8)]),
    vo_seg("n46", [S(VE, "03:26", "zoom-in"), S(SW, "00:20", "drift")]),
    vo_seg("n47", [S(SW, "01:14", "drift"), S(SW, "00:10", "zoom-in")],
           overlays=[date("NOVEMBRE 2022", 0.4, 2.4)]),
    bite("sentencing_wsj", 1.4, 5.4, "Elizabeth Holmes a été condamnée aujourd'hui à onze ans et trois mois de prison.",
         visual=V(SW, 13.0, "drift")),
    vo_seg("n48", [S(PF, "00:47", "zoom-in", **ARCH), S(PF, "02:03", "drift", **ARCH)], overlays=[date("MAI 2023 · BRYAN, TEXAS", 0.4, 2.6)]),
    vo_seg("n49", [S(PF, "01:59.8", "drift", **ARCH), S(PF, "02:01", "zoom-in", **ARCH)]),
    vo_seg("n50", [S(N1, "08:05", "zoom-in"), S(VE, "01:51", "drift"), S(VE, "00:06", "zoom-in")]),
    vo_seg("n51", [S(N1, "05:31", "drift"), S(N1, "10:11", "zoom-in"), S("carreyrou_cnbc", "05:00", "drift")], pad=1.4),
    {"duration": 2.4, "transition": "fade", "visual": V(VE, "00:01.3", "static", letterbox=True)},
]

timeline = dict(NARR)
timeline["chapters"] = [
    {"title": "Cold open", "segments": cold},
    {"title": "La prodige", "segments": ch1},
    {"title": "La licorne", "segments": ch2},
    {"title": "Le mensonge", "segments": ch3},
    {"title": "La chute", "segments": ch4},
    {"title": "Le verdict", "segments": concl},
]
(P / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n")
print("timeline -> timeline.json")
for w in WARN:
    print("  WARN", w)
