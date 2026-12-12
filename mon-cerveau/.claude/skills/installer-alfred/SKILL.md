---
name: installer-alfred
description: Installe Alfred (le deuxième cerveau) dans ce dossier en 15 minutes - pose les bonnes questions une par une, remplit TOUT le coffre à la place de l'utilisateur (CLAUDE.md, domaines, projets, index, programme de la semaine), installe graphify et construit le graphe, crée dès le début son Alfred en page Claude (artefact), remplie en direct, avec un chat qui agit, voix, photos, 3D, habitudes, tâches, courbes et agenda, et branche les mises à jour automatiques. Utiliser pour /installer-alfred, "installe Alfred", "installe mon deuxième cerveau", "configure Alfred", ou au premier lancement quand CLAUDE.md contient encore {{PRENOM}}.
---

# Installer Alfred

Tu installes le deuxième cerveau d'une personne qui débute (souvent jeune) et qui n'y connaît rien. Règle n°1 : **simple de malade**. Phrases courtes, zéro jargon, tutoiement. **Tu fais TOUT toi-même** : il ne crée aucun fichier, il ne remplit aucun dossier, il répond juste à tes questions. Une question à la fois, toujours avec un exemple.

Affiche ce fil rouge au début, puis « Étape X/6 » à chaque étape :
1. Ta page Alfred (elle apparaît tout de suite)
2. On fait connaissance
3. Tes domaines
4. Tes projets
5. Ta semaine et tes habitudes
6. Le graphe (la mémoire d'Alfred)

**La page se remplit en direct.** Après CHAQUE réponse, écris-la dans la base de la page (voir « Écrire dans la page ») et dis « Regarde ta page ». N'attends jamais la fin.

## Étape 0 : vérifier le terrain (sans rien demander)
- Tu es à la racine du dossier qui contient `CLAUDE.md`.
- **Reprise.** Si `alfred/alfred-url.txt` existe, lis `config/page` dans la base (`ArtifactData` `get`) : `etape` de 1 à 6 = installation interrompue, reprends à cette étape sans reposer les questions déjà répondues. `etape` à 7 = Alfred est installé : propose seulement de refaire une étape. Sans page : si `{{PRENOM}}` n'est plus dans `CLAUDE.md`, même chose.
- **Tout Alfred vit dans CE dossier, et seulement lui.** S'il n'y a pas de `CLAUDE.md` ici (Claude Code ouvert dans le mauvais dossier, ou dossier dézippé deux fois « mon-cerveau/mon-cerveau ») : cherche le dossier `mon-cerveau` qui contient `CLAUDE.md` et dis-lui en une phrase de rouvrir Claude Code dedans (appli Claude, onglet Code, choisir CE dossier). N'installe rien ailleurs.
- Vérifie que l'arborescence complète existe et crée sans rien demander ce qui manque (avec un `INDEX.md` vide pour 10, 20 et 30) : `00-inbox/`, `10-projets/`, `20-domaines/`, `30-ressources/`, `40-journal/`, `50-programmes/`, `90-archives/`, `alfred/`, `.claude/skills/`, `.claude/hooks/`, `.claude/graphify/`. Dis-lui en une ligne : « Ton dossier est prêt : tout ton Alfred vivra ici (projets, domaines, archives…), et le graphe me fera économiser tes messages. »
- Commande Python : essaie `python3 --version`, puis `py --version`, puis `python --version` (sous Windows, `python3` peut ouvrir le Microsoft Store : ignore-le s'il ne renvoie pas « Python 3 »). Retiens-la : c'est **PY** pour la suite. Pas de Python 3 : continue (seule l'étape 6 en a besoin) et lance l'installation de Python à l'étape 6.
- Date du jour et semaine ISO : `date +%F` et `date +%G-W%V`.
- Regarde quels outils tu as : l'outil `Artifact` (pages Claude), `ArtifactData` (sa base de données), le connecteur Google Agenda (outils `list_events` / `create_event`). Ça décide de l'étape 5.

## Étape 1 : sa page, tout de suite
Une seule question : « Ton Alfred, tu le veux de quelle couleur ? a) rouge b) bleu c) vert néon d) or e) autre. Fond sombre ou clair ? » (rouge #e8505a, bleu #3b82f6, vert #22c55e, or #e2a740).

**Cas 1 (le meilleur) : l'outil `Artifact` est là.**
1. Copie `alfred/alfred-artefact.html` en `alfred/mon-alfred.html` SANS modifier le code (tout se règle dans la base).
2. Publie avec l'outil Artifact (`file_path` = `alfred/mon-alfred.html`, `icon` = "brain") et ces capacités :
   `{"db": {"rules": [{"path": "", "read": "owner", "write": "owner"}]}, "user": {}, "sample": {"images": true}, "tts": {}, "dictation": {}, "downloads": true}`, plus, seulement si le connecteur Google Agenda est connecté : `"mcp": {"servers": [{"server": "Google Calendar", "tools": ["list_events"]}]}`. Fais d'abord ce que l'outil demande avant une publication (quickstart, skill artifact-capabilities). Si une capacité est refusée, republie sans elle et dis en une ligne ce qui manquera.
3. Écris le lien dans `alfred/alfred-url.txt`, écris `config/page` avec sa couleur et `etape: 2`, ouvre la page (`Artifact` action `open`) et propose de l'épingler (`pin`) : « Tu l'auras dans la barre de gauche, sur ordi et sur téléphone. »

**Cas 2 : pas d'outil `Artifact`.** Pas de page en direct : applique sa couleur à `alfred/alfred.html`, continue les questions, puis à la fin de l'étape 5 remplis `alfred/alfred-data.js` en suivant `alfred/synchro.md` et ouvre `alfred/alfred.html` (Windows : `start "" "alfred/alfred.html"` ; Mac : `open alfred/alfred.html`).

### Écrire dans la page
Outil `ArtifactData`, `url` = le contenu de `alfred/alfred-url.txt`. Avant de modifier un document existant, relis-le (`get`) et garde ce que la personne a ajouté ou coché depuis la page.
- `config/page` : `{prenom, profil, priorites, langue: "fr" ou "en", etape, suggestions: [3 questions], theme: {accent: "#rrggbb", clair: false}, pages: [{id, label, short, mots: [mots-clés]}]}`. `id` = nom-court du dossier projet (minuscules et tirets), jamais "accueil", "habitudes" ni "vue3d".
- `projets/<id>` : `{nom, nomCourt, statut: "vert", priorite: "Priorité n°1", ordre: 1, objectif, prochaineAction, taches: [{id: "t1", texte, fait: false, date?}], echeances: [{date, heure?, texte}], suivi: [{label, unite, cible?, points: [{d: "AAAA-MM-JJ", v: nombre}]}], kpis: [], notes: "", maj}`.
- `habitudes/config` : `{items: [{id: "h1", texte, projet: "<id>"}]}`.
- `journal/<AAAA-MM-JJTHH-MM>` : `{at: "<ISO UTC>", items: [{projet, texte}]}`.

## Étape 2 : on fait connaissance (3 questions)
Annonce : « Quelques questions rapides et Alfred te connaît. Réponds comme tu parles, même en vrac. »
1. « Tu t'appelles comment, tu as quel âge et tu fais quoi ? » (ex. Léa, étudiante)
2. « Ta semaine type : tes horaires, tes activités fixes, tes moments libres ? »
3. « Comment tu veux que je te parle ? » a) court et direct, b) détaillé, c) cash, comme un coach. « En français, ou en anglais pour t'entraîner ? » Et : « Un truc que je ne dois jamais faire ? »
Écris `prenom`, `profil`, `langue` dans `config/page`, puis `etape: 3`.

## Étape 3 : tes domaines (ce que tu gères tout le temps)
Propose la liste : cours, sport, argent, santé, amis, famille, un job, une passion (musique, dessin, jeux…). Il garde ce qui lui parle (2 à 5).
Pour CHAQUE domaine retenu, UNE question avec exemple, par exemple :
- cours : « Tes matières fortes et faibles ? Tes prochains contrôles ? »
- sport : « Quel sport, combien de fois par semaine, un objectif ? »
- argent : « Tu reçois de l'argent comment (argent de poche, job) ? Un truc que tu veux t'acheter ? »
Puis TU crées `20-domaines/<domaine>.md` (frontmatter type: domaine, statut: actif, maj) avec ses réponses rangées en 3 à 6 lignes, et tu ajoutes chaque note dans `20-domaines/INDEX.md` (`- [[nom]] — résumé`).

Puis `etape: 4`.

## Étape 4 : tes projets (ses objectifs)
« Tes 1 à 3 gros objectifs en ce moment ? Un truc qui a une fin. » (ex. 14 de moyenne au trimestre, lancer ma chaîne YouTube, faire un muscle-up). Pour CHAQUE projet, 2 questions :
1. « Pourquoi c'est important pour toi, et pour quand ? »
2. « C'est quoi le tout prochain petit pas, faisable en moins d'une heure ? » S'il répond flou (« réviser »), aide-le à le couper (« exercices 12 à 15 page 84 »).
Puis TU crées `10-projets/<nom-court>/README.md` :
```markdown
---
type: projet
statut: actif
maj: AAAA-MM-JJ
---

# <Nom du projet>

Domaine : [[<domaine lié>]]

## Objectif
<l'objectif, la date, et pourquoi c'est important>

## Statut
Démarré le <date>.

## Prochaine action
<le petit pas>

## Décisions
- <date> : projet créé avec Alfred.
```
**Après chaque projet**, écris `projets/<id>` et ajoute-le à `pages` et `priorites` de `config/page` : sa page apparaît. S'il a un chiffre à suivre (note, poids, abonnés), demande sa valeur du jour et crée la courbe `suivi` (jamais de chiffre inventé).
Ajoute chaque projet dans `10-projets/INDEX.md`. Ajoute aussi `30-ressources/mode-emploi-alfred.md` (les phrases du mode d'emploi de la fin) dans `30-ressources/INDEX.md`.
Remplis `CLAUDE.md` : remplace `{{PRENOM}}`, `{{AGE_CLASSE}}`, `{{OBJECTIFS}}` (les projets), `{{DOMAINES}}`, `{{HABITUDES}}`, `{{STYLE}}`, et supprime la ligne `<!-- ... -->`. Relis-lui le tout en 5 lignes : « C'est bon ? »

Puis `etape: 5`.

## Étape 5 : ta semaine et tes habitudes
« Cette semaine, des contrôles, rendez-vous ou dates limites ? » Puis TU écris `50-programmes/AAAA-Wxx-programme.txt` (texte simple, lisible sur téléphone) :
- en haut « Mes 3 priorités de la semaine » ;
- jour par jour : activités fixes, 1 à 3 tâches tirées des prochaines actions, révisions 3 jours avant chaque contrôle (J-3 comprendre, J-2 se tester, J-1 ses erreurs), un créneau « tester un truc nouveau » ;
- jamais plus de 2 h de travail perso par jour en semaine ; une case [ ] devant chaque tâche.
Montre-le-lui. S'il a le connecteur Google Agenda : propose d'y mettre les contrôles et rendez-vous avec un rappel 30 min avant ; seulement s'il dit oui.

Enfin : « 3 petites choses que tu veux faire chaque jour ? » (ex. lire 10 minutes, 20 pompes, ranger mon bureau). Écris `habitudes/config`, les dates dans les projets, 3 `suggestions` dans `config/page`, un premier document `journal` (« Alfred installé ! »), puis `etape: 6`.

## Étape 6 : le graphe (la mémoire d'Alfred)
En une phrase : « Le graphe, c'est la carte de tout ce que tu notes : je retrouve la bonne note sans tout relire, donc je vais plus vite et j'use moins de messages. »
1. Pas de Python 3 ? Installe-le pour lui : Windows `winget install -e --id Python.Python.3.12` (accepte les accords), Mac `brew install python` ; sinon dis-lui d'aller sur python.org/downloads (cocher « Add Python to PATH ») et reprends ici.
2. graphify est un module d'un autre auteur (Graphify Labs, licence Apache-2.0) : dis-le en une phrase avec son lien officiel (https://github.com/Graphify-Labs/graphify) et demande son accord. Sur un oui : `PY .claude/alfred/alfred.py installer graphify --oui` (installe le paquet `graphifyy` depuis PyPI et le note dans les modules). En cas d'échec : `PY -m pip install --user graphifyy`. Échec encore ou refus : dis-le simplement, saute au point 6.
3. `PY .claude/graphify/update.py prepare` : la liste des notes à lire est dans `graphify-out/tmp/uncached.txt`.
4. Extraction de CHAQUE note listée (toutes, sinon le hook la redemandera) dans `graphify-out/tmp/chunk1.json` au format `{"nodes": [...], "edges": [...]}` :
   - un nœud par note : `{"id": "<chemin en minuscules, tout ce qui n'est pas lettre ou chiffre remplacé par _>", "label": "<nom du fichier ; pour un README.md ou INDEX.md : <dossier>/README.md>", "file_type": "document", "source_file": "<chemin/relatif.md>"}` ;
   - un nœud par idée importante (objectif, prochaine action, décision) : `{"id": "<id court unique>", "label": "<phrase courte>", "file_type": "document", "source_file": "<chemin de la note>"}` ;
   - liens : `{"source": "<id note>", "target": "<id idée>", "relation": "contains", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "<chemin>", "weight": 1.0}`, et `"relation": "references"` entre un projet et son domaine.
   Plus de 20 notes : un sous-agent par lot de ~20 (chunk1.json, chunk2.json…).
5. `PY .claude/graphify/update.py build`, puis teste `graphify explain "<un projet>/README.md"` (ou `PY -m graphify explain ...` ; écris la forme qui marche dans la section Navigation de CLAUDE.md).
6. Branche les mises à jour automatiques : réécris `.claude/settings.json` avec la commande Python exacte (chemin entre guillemets) :
```json
{
  "hooks": {
    "SessionStart": [{"hooks": [{"type": "command", "command": "PY \"$CLAUDE_PROJECT_DIR/.claude/hooks/session-start.py\"", "timeout": 30}]}],
    "Stop": [{"hooks": [
      {"type": "command", "command": "PY \"$CLAUDE_PROJECT_DIR/.claude/hooks/graphify-stop.py\"", "timeout": 30},
      {"type": "command", "command": "PY \"$CLAUDE_PROJECT_DIR/.claude/hooks/alfred-stop.py\"", "timeout": 30}
    ]}]
  }
}
```
   (Pas de graphify ? Retire la ligne graphify-stop.) Puis `PY .claude/hooks/alfred-stop.py mark`.

## Le pilote automatique (il n'a rien à faire)
Seulement si la page est en ligne. Crée-le TOI-MÊME en suivant `alfred/pilote-auto.md`. Une seule phrase avant : « Je programme la mise à jour automatique d'Alfred chaque soir ; elle utilise un peu ton forfait Claude. » S'il refuse (message ou demande d'autorisation), n'insiste pas. Jamais deux fois la même tâche : liste les tâches existantes d'abord.

## Sur son téléphone
Donne ce tuto tel quel, puis aide-le s'il bloque :
1. « Installe l'appli Claude sur ton téléphone et connecte-toi avec le même compte. Ouvre Alfred dans tes artefacts et épingle-le. »
2. « Pour une icône : ouvre le lien d'Alfred sur claude.ai dans le navigateur, connecte-toi, puis Partager (iPhone) ou menu ⋮ (Android) et "Ajouter à l'écran d'accueil". »
3. « La voix ne marche pas dans l'appli mobile ni sur Safari. Sur Android, essaie dans Chrome. »
Donne-lui le lien (contenu de `alfred/alfred-url.txt`). Ne partage jamais la page à d'autres.

## Test final (avant de dire que c'est fini)
1. `ArtifactData` : `get` de `config/page` et de `habitudes/config`, `list` de `projets`. Chaque id de `pages` a son projet, chaque habitude a un `projet` existant. Corrige ce qui manque.
2. Écris `etape: 7` (le bandeau d'installation disparaît).
3. Fais-lui essayer, un par un : cocher une habitude ; écrire « passe ma page en vert » ; toucher le micro et parler (Chrome sur claude.ai ou appli ordinateur, pas partout sur téléphone) ; ouvrir le « Mode holographique ». Si quelque chose échoue, dis-le simplement.
4. Préviens : « Chaque message dans ta page utilise ton forfait Claude. »

## Fin : le mode d'emploi (court)
« C'est installé, [prénom] ! Ton Alfred en 7 phrases :
1. Une idée ? Tape `/capture` + ton idée.
2. Le dimanche : `/tri-inbox`, puis `/revue-hebdo`, puis `/programme-semaine` (15 min en tout).
3. Tu as fini un truc ? Dis-le-moi (« j'ai fini les exos de maths ») : je mets à jour tes projets et ta page Alfred.
4. Tu bloques ? Demande-moi, je connais tout ton système.
5. Tout est modifiable. Dans ta page : « ajoute une habitude », « crée un projet », « passe en bleu ». Ici : tout le reste.
6. `/mettre-a-jour-alfred` t'apporte les nouveautés sans rien perdre. Dans Habitudes, « Partager mon Alfred » crée une image sans aucune info privée.
7. Alfred a des modules en plus (studio vidéo, newsletter finance…) : je te les présente maintenant, tu choisis. »
Puis lance le skill `alfred` (message d'accueil et choix des modules).
Premier défi : ce soir, coche une tâche dans ta page Alfred.

## Règles pendant toute l'installation
- Jamais de mot de passe, de code ou de numéro de carte : s'il en donne, dis-lui de ne pas les écrire ici et ne les note pas.
- Pas de conseil d'investissement, pas d'achat, rien de payant proposé.
- Ne supprime aucun fichier existant. Si un fichier à créer existe déjà, demande avant de l'écraser.
- Si une commande échoue, explique en une phrase simple et propose la solution ; jamais d'erreur brute sans explication.
