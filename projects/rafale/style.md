# Style visuel visé : « explicatif géopolitique »

Référence fournie : `D:\MONEY PRINTER\videos_telechargees\China's military buildup is so much bigger than we realise.mp4`
(33 min, 4K, 24 i/s). Analysée sur planches contact à 0:00, 2:00, 5:00, 10:00, 15:00 et 25:00.

## Ce que fait la référence
| élément | description | part estimée de l'écran |
|---|---|---|
| **Cartes vectorielles** | fond anthracite `#1E1E1E` avec un grain léger ; pays gris foncé ; le pays du sujet en **rouge `#C8202F`** ; villes en étiquettes rectangulaires (police mono, majuscules) ; zooms monde → région → ville ; trajectoires en pointillés avec icônes animées (navires, avions) ; globe 3D qui tourne | ~35 % |
| **Graphiques sur fond sombre** | silhouettes d'avions blanches côte à côte avec leurs dimensions et dates ; grilles d'icônes (« 5,5 M soldats ») ; frise d'années sous un globe ; fiches matériel (vignette + silhouette + étiquette rouge) | ~20 % |
| **Présentateur face caméra** | plan moyen, intérieur sombre, carte au mur | ~20 % |
| **Archives et vidéos amateurs** | vidéos verticales sur bande noire, archives couleur encadrées sur fond sombre, filigrane de la source conservé | ~25 % |
| **Typographie** | mono, petites capitales, tampon de date en haut à gauche (`│ JULY 1993`), étiquettes rouges pleines pour les noms d'appareils | partout |

Rythme : un plan change toutes les 4 à 8 secondes, et les cartes évoluent en continu plutôt que de couper.

## Écart avec `docu-studio` aujourd'hui
`docu-studio` est construit pour l'inverse : au moins 75 % d'images d'archives, avec le motion en accent.
Pour ce style, il faut :
1. **Abaisser le seuil de footage** de `build_props.py` (viser environ 30 à 40 % d'archives) ou en faire une option `meta.style = "explainer"`.
2. **Ajouter des composants Remotion** (le plus gros du travail) :
   - `vectorMap` : carte du monde en GeoJSON (Natural Earth, domaine public), pays colorés, caméra animée (zoom et pan entre deux cadrages), étiquettes de villes, trajectoires en pointillés avec icônes ;
   - `globe` : globe orthographique qui tourne, pays surlignés ;
   - `silhouettes` : 2 à 4 silhouettes d'avions en SVG avec cotes, dates et étiquettes ;
   - `iconGrid` : grille d'icônes qui se remplit (« 1 icône = 10 avions ») ;
   - `card` : fiche matériel (vignette vidéo + silhouette + étiquette) ;
   - `frame` : archive ou vidéo verticale encadrée sur fond sombre, au lieu du plein écran ;
   - un thème `dark-explainer` : fond, grain, police mono, tampon de date.
3. **Présentateur** : à filmer par toi (webcam ou téléphone, lumière douce, fond sombre). Sans présentateur, ces plans
   sont remplacés par des cartes et des archives. Le style marche dans les deux cas.

## Application au film Rafale
- Couleurs : fond anthracite, **France et clients du Rafale en rouge**, pays du F-35 en gris clair, étiquettes mono.
- Cold open : globe qui tourne jusqu'à Abou Dhabi, tampon `│ 3 DÉC 2021`, puis les archives de la signature dans un cadre.
- Chapitre 1 : carte de l'Europe en 1985, cinq pays, la France qui se détache en rouge ; silhouettes Rafale vs Eurofighter.
- Chapitre 2 : frise 2002 → 2013 avec, à chaque échec, la silhouette du concurrent gagnant (F-15, F-16, Gripen).
- Chapitre 3 : carte du monde qui s'allume en rouge pays par pays, avec un compteur d'avions et une `iconGrid` du carnet de commandes.
- Chapitre 4 : schéma F-35 / Rafale (flèches de dépendance vers les États-Unis) ; carte Inde-Pakistan ; fiche Rafale vs J-10C.
- Chapitre 5 : carte de l'Europe, pays F-35 en gris clair, Grèce, Croatie et Serbie en rouge.
- Conclusion : retour sur la carte de 1985.
