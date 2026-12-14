---
name: studio-video
description: Studio de vidéos courtes verticales (TikTok, Reels, Shorts, 1080x1920) - du sujet à la publication - choisir un sujet qui peut exploser, écrire des hooks et un script, monter (motion design, 3D), sonoriser, vérifier avant de publier, publier un Reel par l'API Meta, puis analyser ses vidéos (médiane du compte, vidéos à 3x la médiane, rétention seconde par seconde). Utiliser pour « fais une vidéo », « trouve un sujet », « des hooks », « un script », « monte », « publie », « analyse mon compte », « analyse ce compte », « ma rétention », « connecte Instagram ».
---

# Studio vidéo

Pour des vidéos courtes qui font des VUES puis des ABONNÉS. Tout ce qui suit vient d'essais mesurés et d'études ; ajoute ce que TU apprends dans la section « Mes règles » en bas (avec la preuve).
Dossier de travail : demande où ranger les vidéos la première fois (par défaut `10-projets/videos/`), une vidéo = un sous-dossier `video-NN/`.

## Les 10 règles qui ne bougent pas
1. **Le sujet fait les vues, le hook les garde.** Un sujet que tout le public VIT bat un conseil de niche (souvent x10 et plus).
2. **Image 0 en pleine action + premier mot tout de suite.** L'activité du cerveau dans les premières secondes prédit les vues mieux que les avis (Tong et al. 2020, PNAS). Une grande part de la valeur d'une vidéo se joue dans les 3 premières secondes.
3. **Curiosité d'abord** : le hook pose une question dont on VEUT la réponse ; l'info passe pendant l'attente (Gruber et al. 2014).
4. **Surprise toutes les quelques secondes** : la dopamine réagit à l'écart avec l'attendu (Schultz 1997). Un plan nouveau toutes les 1 à 2 s (Bunzeck & Düzel 2006).
5. **Une histoire, pas une liste** (Stephens et al. 2010) ; une idée = une phrase = une image.
6. **Émotion forte et activante** (waouh, injustice, « on t'a menti ») : c'est ce qui fait partager (Berger & Milkman 2012). Jamais triste ou plat.
7. **Un vrai pic + une fin sèche** : couper 0,3 à 0,5 s après le dernier mot ; la dernière image rejoint la première (boucle). On retient le pic et la fin (Kahneman et al. 1993).
8. **Une raison de partager ou de commenter** dans chaque vidéo : sans partage, la vidéo plafonne.
9. **Zéro chiffre non vérifié** : une source officielle par chiffre, notée dans le script.
10. **Finance ou santé : on montre, on ne conseille jamais** (« pas un conseil » à l'écran, jamais « achète ça »).

Mythes à éviter : « 8 secondes d'attention » (faux) ; « on retient mieux ce qui n'est pas fini » (non confirmé : une boucle ouverte fait rester, pas mieux retenir).

## 0. Les stats d'abord (avant chaque nouvelle vidéo)
- Relève les dernières vidéos : vues, temps moyen regardé, % en entier, partages, enregistrements, commentaires, abonnés gagnés. Avec l'API Meta : `PY .claude/skills/studio-video/scripts/meta_connexion.py stats`.
- **Rétention seconde par seconde** : l'API ne la donne pas. Demande les captures de la courbe (TikTok Studio > vidéo > rétention ; Instagram > Reel > Vue d'ensemble), puis `PY .claude/skills/studio-video/scripts/grille_retention.py creer --duree 30 --sortie video-NN/retention.csv`, remplis le % restant à chaque seconde avec ce que tu lis, et `PY .claude/skills/studio-video/scripts/grille_retention.py analyser video-NN/retention.csv`. Relie chaque chute à ce qu'il y a à cette seconde (plan, texte, son).
- Diagnostic : départ à 0:01 = image 0 ou premiers mots ; bonne rétention mais vues bloquées = pas de partage ; vues sans abonnés = promesse ou profil. Change UNE variable à la fois, juge sur 3 vidéos.

## 1. Le sujet (tu proposes, la personne valide en une ligne)
- Partir de ce que le public VIT ou VEUT cette semaine (un besoin, pas une leçon). Le rêve doit être GRAND (liberté, réussite), puis on le retourne vers ce qui marche vraiment, sans jamais promettre.
- 3 tests : porte large (parle à quelqu'un hors de la niche), partage (« à qui je l'envoie ? »), nouveauté (« j'apprends quelque chose ? »).
- Familles qui marchent : nom connu + chiffre + paradoxe ; comparaison choc (« c'est X heures de ta vie ») ; mythe connu cassé avant 2 s ; sujet du moment + morale ; concept + métaphore.
- Preuve avant de proposer : les vidéos à 3x la médiane chez soi et chez les comptes de référence (`PY .claude/skills/studio-video/scripts/analyser_compte.py <lien>`). Propose UN sujet fort + 2 de secours, avec leur preuve.

## 2. Les hooks
- Au moins 10 hooks de types variés : question, croyance cassée (« Faux. »), ciblage (« tu as 16 ans ? »), le pote, chiffre choc, muet (texte + bruitage), danger ou secret pour TOI.
- Frappe dans les 3 premiers mots, parle à « toi », tension puis preuve, pas de jargon, pas de titre écrit en haut dans les 2 premières secondes (ça fait pub).
- Note sur 10 (clarté, curiosité, chiffre, « toi », vitesse) ; garde ≥ 8.

## 3. Le script (30 à 60 s)
- Structure : hook → « la plupart des gens pensent… » → retournement → mini-histoire (« imagine quelqu'un qui… », deux personnages au même départ dont les chemins divergent marche très bien) → nuance honnête → phrase-choc finale sur la scène du début.
- Une boucle ouverte avant 3 s ; une relance toutes les 5 à 10 s (« Pourquoi ? », « Mais le plus fou… »).
- Fin : une question qui fait commenter (tout le monde peut répondre) ou une raison de partager. Pas de vente dans la vidéo si le but est l'audience.
- Écris `video-NN/script.txt` avec la source de chaque chiffre.
- **Juste du premier coup** : UNE proposition complète, vérifiée (chiffres, durée, hook), validée, puis on produit. Un script réécrit après la voix ou le montage = une vidéo perdue.

## 4. Voix ou pas
- Décidé vidéo par vidéo. Avec voix : ton factuel, la voix n'est jamais le premier son (0 à 0,6 s : un vrai son lié à l'image), pas de soupirs, chiffres écrits en lettres pour la synthèse vocale. Retranscris la voix pour vérifier chaque chiffre.
- **Voix de synthèse (ElevenLabs ou autre) : le texte part D'UN SEUL BLOC**, un paragraphe, jamais une phrase par ligne. Mesuré en vrai : en un bloc, aucune pause longue et ~24 % de silence, presque rien à retoucher ; phrase par phrase, 18 pauses de plus de 0,6 s et 35-38 % de silence, qu'on finit par couper (27 % de la durée) → voix hachée.
- Texte brut, **jamais de balises d'émotion** ([excited], [softly]…) : elles rendent une voix méconnaissable. UNE génération par vidéo, après validation du script ; une erreur = couper ce passage, pas tout régénérer. Annonce le coût avant toute génération en plus.
- **Mesure avant de monter** : `PY .claude/skills/studio-video/scripts/mesurer_voix.py voix.mp3` (pauses de plus de 0,6 s, part de silence, verdict). Plus de 3 pauses longues : ne monte pas, régénère en un bloc. Retouche minimale : pas d'`atempo` au-dessus de 1,03, pas de `silenceremove` agressif.
- Sans voix : le texte à l'écran porte l'histoire (1 à 3 mots clés à la fois), une info nouvelle toutes les 1,5 à 2 s (chiffre qui monte, objet qui apparaît, compteurs qui divergent). Le montage se cale sur la musique choisie AVANT (relever ses temps forts).

## 5. Le montage (détail : `.claude/skills/studio-video/references/montage.md`)
- **Le mouvement d'abord** : une vidéo « belle mais plate » ne tient pas. La caméra n'est jamais immobile : travelling avant dès l'image 0, contrastes d'échelle (très gros plan → grand dézoom qui révèle tout le lieu), un nouveau lieu ou une réaction de visage par idée, un plan toutes les 1 à 2 s. Varie les mouvements (avancer, reculer, travelling, macro, dézoom), pas toujours le même.
- Motion design (Remotion ou autre). Une couleur qui brille, le reste sobre.
- **3D : dans Remotion (`@remotion/three`), plus image par image dans Blender.** Une scène 3D écrite en code se rend en minutes (5 s en ~20 s contre ~20 min en Blender), donc on peut bouger la caméra autant que le motion design. Style dessin animé stylisé (couleurs franches, matières toon, personnages expressifs), pas réaliste. Blender ne sert plus qu'à préparer les personnages, exportés une fois en GLB. Recette et pièges : `references/3d-remotion.md`.
- **Le réalisme vient des couches, pas du modèle** : un modèle gris devient beau avec 5 couches, dans chaque scène 3D : (1) matières avec rugosité et brillance propres, (2) UNE source de lumière visible dans l'image (lampe, écran, fenêtre), chaude, plus une contre-lumière froide, (3) un léger brouillard pour « voir » la lumière, (4) un sol qui reflète un peu, (5) halo (bloom), grain et vignette en post-traitement. Format qui marche : avant/après en écran coupé en 0,5 s, puis les couches numérotées toutes les ~2 s avec une barre de progression, « attends l'étape 5 », fin qui revient à l'image 0.
- **Une image par idée (image-métaphore)** : chaque mot fort est illustré par UN objet au moment où il est dit (une feuille qui grandit sur « long terme », un lance-pierre qui se tend sur « anticipation »), une nouvelle image toutes les 1 à 1,5 s, et un fil conducteur visuel tout du long (un point de lumière qui se pose sur chaque objet). Caméra qui glisse d'un objet à l'autre avec flou de mouvement plutôt que des coupes sèches. Le style fil de fer blanc sur noir est le plus rapide à produire.
- **Les 6 principes d'animation, à chaque animation** : (1) chevauchement : les parties ne s'arrêtent pas ensemble ; (2) anticipation : un petit mouvement inverse avant le vrai ; (3) décalage : les éléments d'un groupe partent à 2-4 images d'écart ; (4) flou de mouvement sur ce qui va vite ; (5) composition : une seule chose à regarder ; (6) easing : jamais linéaire (ease-in pour partir, ease-out pour arriver, courbe en S pour un trajet, rebond pour se poser).
- Jamais d'écran vide, rien d'immobile plus de 3 s, pas de sous-titres en continu, pas de bouton « abonne-toi » à la fin.
- **Zones sûres 1080x1920** : rien d'important dans les 250 px du haut, les 480 px du bas, les 150 px de droite ; marge gauche 60 px. Zone utile ≈ x 60-930, y 250-1440.
- Toujours une planche d'images clés vérifiée AVANT le rendu final.
- Après publication, garde seulement la version finale, la version téléphone et les textes ; les images 3D, essais et sons de travail vont à la corbeille (un dossier vidéo passe vite de plusieurs Go à quelques centaines de Mo).

## 6. Le son
- Vrais sons seulement (pas de synthèse), peu nombreux (5 à 8 pour 25 s), sur les gestes qui comptent, le même son pour la même action. Jamais une rafale de bruitages « démo ».
- Musique : celle de la bibliothèque de l'appli (TikTok/Instagram) quand c'est possible ; sinon une musique libre de droits vérifiée.
- Un seul gros impact (drop) sur la plus grosse transformation de l'image, de petits whooshes sur les mouvements de caméra, l'ambiance suit ce qui apparaît (de la pluie à l'image = un bruit de pluie).
- Volume final -13 à -15 LUFS, crête -1,5 dBTP.

## 7. Prédire avant de publier, étape par étape
Une vidéo est un entonnoir : écris la prédiction (% encore là) et le point faible de chaque étape, corrige la PREMIÈRE étape faible.
| Étape | Question |
|---|---|
| 0-1 s | envie de voir la suite, sans aucun malaise ? |
| 1-3 s | la tension est-elle posée et personnelle (« toi ») ? |
| 3-5 s | une 1re récompense ou surprise arrive-t-elle ? |
| 5-15 s | une surprise toutes les 3 à 5 s ? |
| 15 s-fin | le pic arrive-t-il, la fin est-elle sèche ? |
| CTA | combien de spectateurs le voient vraiment ? |
Après publication, compare chaque étape à la courbe réelle (`grille_retention.py`) et corrige la grille.

## 8. Publier
- Écris `video-NN/legende.txt` (la légende seule : phrase du hook + mots cherchés) et `video-NN/a-publier.txt` (commentaire épinglé avec une question + les sources, mention « contenu généré par IA » si c'est le cas).
- Instagram par l'API : `PY .claude/skills/studio-video/scripts/meta_connexion.py guide` puis `configurer` (une seule fois). Publier est public et définitif : montre la vidéo et la légende, attends un OUI explicite, puis `PY .claude/skills/studio-video/scripts/meta_connexion.py publier video.mp4 --legende video-NN/legende.txt --confirmer` (essaie d'abord sans `--confirmer` : rien n'est publié).
- TikTok : la personne publie elle-même ; donne-lui la vidéo, la légende et l'idée de son.
- Le jeton Meta vit dans `~/.alfred/meta.env`, hors du coffre ; ne l'affiche jamais, ne le copie nulle part.

## 9. Apprendre d'un compte
1. `PY .claude/skills/studio-video/scripts/analyser_compte.py <lien du compte> --max 60` : vues de chaque vidéo, médiane, vidéos ≥ 3x la médiane (le vrai signal). YouTube marche avec yt-dlp ; TikTok/Instagram parfois (sinon, relever les vues à la main dans un CSV et `--csv fichier.csv`).
2. Étudie les gagnantes ET une ratée image par image : sujet, 3 premières secondes, durée des plans, mouvement, texte, son, fin, CTA, commentaires.
3. Range l'analyse dans `30-ressources/analyses-comptes/analyse-<compte>-AAAA-MM-JJ.txt` et ajoute le compte à ta liste (modèle : `.claude/skills/studio-video/references/comptes-references.md`).
4. Ce qu'on reprend : la STRUCTURE seulement, jamais le contenu.

## Mes règles (apprises en vrai, à compléter)
- (vide au départ : ajoute « règle + preuve + date » quand une vidéo t'apprend quelque chose)
