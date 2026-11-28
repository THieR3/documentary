"""Plans vidéo choisis au dérush (planches contact dans build/sources/). Clé -> plan ('video' ou 'frame').

Sources : archive.org (miroirs de vidéos YouTube, vidéos de collectivités américaines, archives VHS « Command Vision »).
Chaque passage est crédité à l'écran avec le champ `credit` de sources.json.
Écartée volontairement : `sindoor_2025` (images entièrement générées par IA, trompeuses comme « images d'actualité »).
"""


def v(src, t_in, motion="drift", **kw):
    return {"type": "video", "source": src, "in": t_in, "motion": motion, **kw}


def fr(src, t_in, caption=None, date=None, aspect=None, **kw):
    d = {"type": "frame", "inner": {"type": "video", "source": src, "in": t_in, "motion": "static"}, **kw}
    if caption:
        d["caption"] = caption
    if date:
        d["date"] = date
    if aspect:
        d["aspect"] = aspect
    return d


def arch(src, t_in, caption, **kw):
    """Archive vidéo 4:3 des années 1990, encadrée."""
    d = fr(src, t_in, caption=caption, **kw)
    d["inner"]["grade"] = "archive"
    return d


class Shots(dict):
    MISSING: list[str] = []

    def __missing__(self, key):
        self.MISSING.append(key)
        raise KeyError(f"plan non dérushé : {key}")


S = Shots({
    # ---------------- cold open
    "open_rafale": v("qatar_2015", "01:38", "zoom-in"),                 # patrouille de Rafale au décollage
    "open_f35": v("f35_finland_a", "01:35.5"),                          # F-35 en vol
    "open_f35b": v("f35_finland_a", "02:17.3", "pan-left", dur=3.6),
    "open_invendable": v("rafale_m_reix", "02:05", "zoom-in"),
    "open_question": v("rafale_m_reix", "03:46", "zoom-out", letterbox=True),
    "title_bg": v("rafale_m_reix", "00:08"),
    # ---------------- 1. L'avion qui voulait rester français
    "chap1_bg": v("dc_wings_b", "02:41", grade="archive"),
    "c1b_archive": arch("dc_wings_b", "01:53", "Prototype du Rafale, années 1990"),
    "c1b_carrier": fr("cdg_vertical", "00:17", caption="Rafale Marine, porte-avions Charles-de-Gaulle", aspect=0.5625),
    "c1b_dassault": v("dassault_history", "07:21", "zoom-in"),
    "c1d_typhoon": arch("dc_wings_b", "03:38", "Prototype de l'Eurofighter, années 1990"),
    "c1e_rafaleA": arch("dc_wings_b", "03:23", "Prototype du Rafale en démonstration"),
    "c1f_air": v("qatar_2015", "01:01"),                                # leurres
    "c1f_ground": v("qatar_2015", "00:48"),                             # largage
    "c1f_carrier": v("rafale_m_reix", "08:56", "pan-right"),            # pont du porte-avions
    "c1f_nuke": v("uae_talks_2015", "02:26.3", "zoom-in"),                # armement sous le Rafale
    "c1g_fleet": [
        v("dassault_history", "02:11", "zoom-in", dur=1.3),             # Étendard IV
        v("dassault_history", "02:31", "pan-left", dur=1.3),            # Mirage IV
        v("dassault_history", "03:21", "zoom-in", dur=1.3),             # Mirage F1
        v("dassault_history", "05:11", "pan-right", dur=1.3),           # Jaguar
        v("dassault_history", "05:31", "zoom-in", dur=1.3),             # Super-Étendard
        v("dassault_history", "06:20", "pan-left", dur=1.3),            # Mirage 2000
    ],
    "c1g_rafale": v("dassault_history", "07:25", "zoom-out"),
    "c1h_a": v("qatar_2015", "00:42", "zoom-in"),                       # Rafale armé, de face
    "c1h_b": v("uae_talks_2015", "02:12.3", "static"),                  # radar dans le nez
    "c1h_c": v("uae_talks_2015", "02:43", "static"),                    # postcombustion
    "c1i_marine": v("rafale_m_sem", "03:21"),
    "c1i_air": v("qatar_2015", "01:23"),
    "c1i_end": v("rafale_m_reix", "02:35"),
    # ---------------- 2. L'invendable
    "chap2_bg": v("f15_legend", "00:17"),
    "c2a_f16": v("f16_block70", "00:08"),
    "c2b_gripen": v("gripen_e", "00:47.5", "pan-left"),
    "c2c_f15": v("f15_legend", "00:02.5"),
    "c2d_rafale": v("uae_talks_2015", "02:57.3", "static"),             # décollage de nuit
    "c2e_strike": v("qatar_2015", "00:32.5", "static"),                 # image de nacelle de ciblage
    "c2f_a": v("rafale_m_sem", "00:57"),
    "c2f_b": v("rafale_m_sem", "05:37"),
    "c2h_end": v("rafale_m_reix", "00:19", "zoom-in"),
    # ---------------- 3. Le basculement
    "chap3_bg": v("rafale_m_reix", "01:16"),
    "c3a_rafale": v("rafale_m_reix", "03:54"),
    "c3b_qatar": fr("qatar_2015", "00:13.8", caption="Signature du contrat, Doha"),
    "c3b_india": v("scaf_galibellum", "00:49.3", "static"),
    "c3c_greece": {**v("greece_2020", "01:33.7", "zoom-in", dur=4.5), "overlays": [{"type": "lowerThird", "at": 0.4, "dur": 3.6, "title": "Kyriakos Mitsotakis", "subtitle": "Premier ministre grec"}]},
    "c3c_croatia": v("rafale_m_sem", "02:48"),
    "c3d_vertical": fr("rafale_m_vertical", "00:43", caption="Rafale Marine", aspect=0.5625),
    "c3f_a": v("qatar_2015", "01:09.3", "static"),
    "c3f_b": v("rafale_m_reix", "01:31"),
    # ---------------- 4. Ce que la France vend vraiment
    "chap4_bg": v("rafale_m_sem", "04:41"),
    "c4a_a": v("uae_talks_2015", "02:06.3"),                            # mécaniciens
    "c4a_b": v("qatar_2015", "01:16.3"),                                # salle de briefing
    "c4a_c": v("uae_talks_2015", "02:36.3", "static"),                  # munition
    "c4a_d": v("uae_talks_2015", "01:36.3"),                           # pilote
    "c4b": v("rafale_m_reix", "04:40", "zoom-in"),
    "c4c_f35": v("f35_luke", "00:51", "pan-right"),
    "c4c_rafale": v("rafale_m_sem", "03:45"),
    "c4d_a": v("rafale_m_sem", "01:13"),
    "c4d_b": v("uae_talks_2015", "02:18.3", "static"),               # préparation de nuit
    "c4e_uae": fr("uae_talks_2015", "00:10.0", caption="Salon aéronautique de Dubaï, novembre 2015", dur=4.8),
    "c4f_end": v("rafale_m_reix", "05:07"),
    "c4g_india": v("scaf_galibellum", "00:41.3", "zoom-in"),            # chaîne d'assemblage, Rafale indien
    "c4g_b": v("rafale_m_sem", "02:01"),
    "c4h_sindoor": v("uae_talks_2015", "02:54.3", "static"),
    "c4i_sindoor": v("rafale_m_sem", "04:57"),
    "c4i_b": v("rafale_m_sem", "07:13"),
    "c4j_a": v("rafale_m_reix", "06:13"),
    # ---------------- 5. Et l'Europe ?
    "chap5_bg": v("f35_finland_a", "02:13.5"),
    "c5b_croatia": v("rafale_m_sem", "06:01"),
    "c5c_a": v("f35_finland_a", "02:42.3", dur=3.6),
    "c5c_b": v("f35_finland_a", "02:57.3", dur=2.6),
    "c5c_c": v("f35_finland_a", "03:32.5", dur=5.0),
    "c5d_f35": v("f35_luke", "02:05.5", "static"),
    "c5e_rafale": v("rafale_m_reix", "06:34"),
    "c5f_a": v("typhoon", "01:26.3"),
    "c5f_scaf": v("scaf_galibellum", "01:11.3"),                        # maquette du SCAF au salon
    "c5f_scaf2": v("scaf_galibellum", "01:40.3"),
    "c5g_f35": v("f35_finland_a", "00:43.5", "pan-right"),              # chaîne d'assemblage du F-35
    "c5h": v("f35_luke", "00:21", "zoom-in"),
    # ---------------- conclusion
    "end1_a": v("rafale_m_reix", "03:13"),
    "end1_b": v("rafale_m_reix", "01:43"),
    "end3_a": arch("dc_wings_b", "02:36", "Prototype du Rafale, années 1990"),
    "end4": v("rafale_m_reix", "07:47", "zoom-out", letterbox=True),
    "outro_bg": v("rafale_m_reix", "08:57"),
})
