# Alfred — ton deuxième cerveau dans Claude Code

> Un dossier prêt à l'emploi qui transforme Claude Code en assistant perso : il range tes idées, suit tes projets, prépare ta semaine et fait ton bilan du dimanche.
> Gratuit · par [CashClair](https://www.instagram.com/cashclair1000) · installé en quelques minutes.

![Tableau de bord](docs/tableau-de-bord.png)

## Ce que tu obtiens
- **Un coffre organisé** : inbox, projets, domaines (cours, sport, argent…), ressources, journal, programmes, archives.
- **6 commandes** : `/capture` (ranger une idée), `/tri-inbox` (tout classer), `/programme-semaine` (planifier), `/revue-hebdo` (bilan), `/mettre-a-jour-alfred`, et l'installation guidée.
- **Ta page perso**, remplie en direct pendant l'installation, aux couleurs que tu choisis : tâches, habitudes et progression, courbes de suivi, agenda, mode holographique 3D.
- **Mise à jour automatique** chaque soir (utilise un peu ton forfait Claude) et **guide téléphone**.
- **Un chat qui agit** : écris ou parle (« ajoute une habitude », « passe en bleu »), envoie une photo. Chaque message utilise ton forfait Claude ; la voix ne marche pas sur tous les appareils.
- **Un graphe de tes notes** (graphify) : Claude retrouve la bonne note sans tout relire, donc il use moins de messages.

## Les modules à la carte (nouveau en 2.0)
Alfred est maintenant une plateforme : la base (le coffre et ta page) est installée, le reste **tu le choisis**, un module à la fois, et tu peux le retirer.
Au premier lancement, Alfred te montre un message d'accueil : comment t'en servir, comment il économise tes tokens, et la liste des modules à cocher. Pour chaque module, il te dit ce qu'il fait, ce qu'il installe, ce qu'il coûte, ce qu'il lui faut, sa licence et son auteur.

| Module | Ce qu'il fait | Coût au repos* |
|---|---|---|
| Le coffre + le tableau de bord | ta base (toujours là) | inclus |
| **Studio vidéo** | TikTok/Reels/Shorts du sujet à la publication, analyse de comptes (vidéos à 3x la médiane), rétention seconde par seconde, 3D dessin animé dans Remotion, voix mesurée avant le montage, connexion à l'API Instagram | ~140 tokens |
| **Newsletter finance** | ta lettre des marchés dans ta boîte mail chaque matin à l'heure choisie (indices, actions, taux, devises, actus), archivée, sans clé | ~150 tokens |
| **Budget** | ton argent en enveloppes (Sécurité, Projet, Plaisir) dans ta page : dépenses avec leur raison, argent reçu réparti tout seul, aucune banque connectée | ~120 tokens |
| **graphify** (autre auteur) | le graphe de tes notes, installé depuis [sa source officielle](https://github.com/Graphify-Labs/graphify) | 0 |

\* Un module inactif ne coûte que sa description (lue à chaque session). Son contenu n'est chargé que quand tu t'en sers.

Pourquoi ça économise : mesuré sur notre propre coffre (238 notes, environ 290 000 tokens), retrouver la prochaine action d'un projet coûte environ 2 400 tokens avec le graphe au lieu de 290 000 pour tout relire (99 % de moins) ; un module au repos ne coûte que sa description (environ 150 tokens), son mode d'emploi n'est lu qu'à l'usage (88 à 95 % de moins) ; la newsletter programmée tourne sans Claude (0 token).

Les modules d'autres auteurs ne sont jamais copiés ici : Alfred donne leur lien officiel et les installe depuis leur source, seulement avec ton accord.

Dans Claude Code, dis simplement « catalogue », « installe studio-video » ou « retire newsletter-finance ». L'outil derrière : `python .claude/alfred/alfred.py catalogue | infos | installer | retirer | etat | mettre-a-jour`.

## Il te faut
- Un ordinateur.
- **Claude Code** (inclus dans l'abonnement Claude, payant). Claude est réservé aux **18 ans et plus** (conditions d'Anthropic).

## Installation (3 étapes)
1. **Télécharge** : bouton vert **Code** > **Download ZIP**, puis dézippe. Garde seulement le dossier `mon-cerveau` (par exemple dans Documents).
   Si tu connais git : `git clone https://github.com/alfred-051/alfred.git`
2. **Ouvre Claude Code dans ce dossier** : appli Claude > onglet **Code** > choisis le dossier `mon-cerveau` lui-même.
3. **Écris** : `installe Alfred` et réponds à son message de questions, en une seule fois (quelques minutes).

## Sécurité
- Rien n'est installé sans ton accord, un module à la fois ; chaque module est vérifié avant d'être copié, et retirer un module range tes fichiers modifiés dans `90-archives/` au lieu de les effacer.
- Les clés (API Instagram…) sont rangées hors de ton coffre, dans `~/.alfred/`, et jamais affichées.
- Tout reste sur ton ordinateur, dans ce dossier.
- Ne mets jamais de mot de passe, de code ou de numéro de carte dans tes notes.
- Le code est entièrement lisible ici : rien n'est caché.

## Pour contribuer
- Tests : `python -m pytest tests` (plateforme, scripts des modules, essai d'installation complet).
- Avant toute publication : `python outils/verifier_donnees_perso.py` bloque s'il trouve un jeton, un chemin perso, un e-mail, des stats chiffrées ou un terme de ta liste privée (`~/.alfred/donnees-perso.txt`, hors du dépôt).
- Un module = un dossier `modules/<id>/` (`module.json`, `SKILL.md`, scripts) + une entrée dans `mon-cerveau/.claude/alfred/catalogue.json`.

## Aller plus loin
Tu veux qu'on l'installe et qu'on le règle ensemble sur ta vie ? Écris **« KIT »** en message privé à **CashClair** sur TikTok ou Instagram.

---
Partage de méthode, pas un conseil personnalisé. Licence MIT : tu peux l'utiliser et le modifier librement.
