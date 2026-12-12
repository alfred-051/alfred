# Montage : la technique (à lire seulement quand on monte)

## Remotion (motion design en code)
- Un projet Remotion, une composition par vidéo (`src/videoNN/`), les médias dans `public/videoNN/`.
- Briques utiles à se faire une fois : titre cinétique (mots qui montent avec un léger flou), compteur à rouleaux, puces, balayage, flash, coup de zoom, finition film (grain + vignette, TOUJOURS en dernier).
- Caler tout sur les temps des mots (voix retranscrite en `mots.json`) ou sur les temps forts de la musique : un titre entre sur le mot, un flash ponctue le mot fort.
- Vérifier : `npx tsc --noEmit -p .` ; planche : `npx remotion still <Comp> out.png --frame=N --scale=0.4` sur 10 à 16 moments, assemblées en une image, et la REGARDER (textes qui se chevauchent, titre trop long qui passe à la ligne).
- Rendu : `npx remotion render <Comp> out.mp4 --concurrency=2`, une version à la fois.
- Pièges vus : carte titre fixe en ouverture (fait fuir), écran vide entre deux idées, texte trop long sur une ligne.

## 3D Blender (quand elle sert l'histoire)
- En ligne de commande : `blender -b -P script.py -- --mode X`. Décor construit par script, personnages chargés APRÈS le décor, une seule timeline (caméra et poses par image).
- Réaliste plutôt que des cubes : HDRI, matériaux PBR, objets détaillés. Des personnages fixes (toujours les mêmes) deviennent la marque ; le lieu peut changer à chaque vidéo.
- Toujours des images test et une planche avant le rendu complet ; noter le temps par image pour prévoir le rendu (souvent 5 à 10 s par image sur une carte graphique grand public). Lancer le rendu complet en tâche de fond. Une mise en veille de l'ordinateur fige le rendu : prévoir une reprise.
- Images → vidéo : `ffmpeg -framerate 30 -start_number N -i f_%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p sortie.mp4`.
- Supprimer les dossiers d'images une fois la vidéo publiée (ils pèsent des Go).
- Modèles 3D d'autres auteurs : vérifier la licence (CC-BY = crédit obligatoire en légende).

## Son
- Bibliothèque de vrais sons libres (CC0) ; ranger les sources et licences dans un `SOURCES.csv`.
- Voix (si voix) : couper les silences (`silenceremove`), égaliseur + compresseur, `atempo` 1,05 à 1,12, `loudnorm` -15.
- ffmpeg : mettre `-ss`/`-to` AVANT `-i` pour couper sans décalage ; jamais de `afade` à st=0.
- Musique libre mixée dans le fichier : `volume` 0,3 à 0,4 sous la voix, sidechain léger, fondus 0,3 à 0,5 s ; sans voix, musique bien présente.
- Sortie : `alimiter`, -13 à -15 LUFS intégrés (`ebur128` pour mesurer), crête -1,5 dBTP.

## Assemblage et export
- Coller un hook et un corps : réencoder les deux pareil (h264 crf 17, 30 i/s, audio 48 kHz stéréo), puis `concat=n=2:v=1:a=1`, aac 192k, `-movflags +faststart`.
- Vérifier : durée = dernier mot + 0,3 à 0,5 s ; retranscription finale (chaque chiffre dit est le bon).
- Fichier > 30 Mo : faire aussi une copie légère (crf 26) pour le téléphone.
