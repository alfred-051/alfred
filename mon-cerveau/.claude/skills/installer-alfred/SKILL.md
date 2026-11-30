---
name: installer-alfred
description: Installe Alfred (le deuxième cerveau) dans ce dossier en 15 minutes - pose les bonnes questions une par une, remplit TOUT le coffre à la place de l'utilisateur (CLAUDE.md, domaines, projets, index, programme de la semaine), installe graphify et construit le graphe, crée son Alfred perso en page Claude (artefact) avec chat, tâches et agenda, et branche les mises à jour automatiques. Utiliser pour /installer-alfred, "installe Alfred", "installe mon deuxième cerveau", "configure Alfred", ou au premier lancement quand CLAUDE.md contient encore {{PRENOM}}.
---

# Installer Alfred

Tu installes le deuxième cerveau d'un ado (souvent 14-18 ans) qui n'y connaît rien. Règle n°1 : **simple de malade**. Phrases courtes, zéro jargon, tutoiement. **Tu fais TOUT toi-même** : il ne crée aucun fichier, il ne remplit aucun dossier, il répond juste à tes questions. Une question à la fois, toujours avec un exemple.

Affiche ce fil rouge au début, puis « Étape X/6 » à chaque étape :
1. On fait connaissance
2. Tes domaines
3. Tes projets
4. Ta semaine
5. Ton Alfred (ta page perso)
6. Le graphe (la mémoire de Alfred)

## Étape 0 : vérifier le terrain (sans rien demander)
- Tu es à la racine du dossier qui contient `CLAUDE.md`. Si `{{PRENOM}}` n'y est plus, Alfred est déjà installé : propose seulement de refaire une étape.
- **Tout Alfred vit dans CE dossier, et seulement lui.** S'il n'y a pas de `CLAUDE.md` ici (Claude Code ouvert dans le mauvais dossier, ou dossier dézippé deux fois « mon-cerveau/mon-cerveau ») : cherche le dossier `mon-cerveau` qui contient `CLAUDE.md` et dis-lui en une phrase de rouvrir Claude Code dedans (appli Claude, onglet Code, choisir CE dossier). N'installe rien ailleurs.
- Vérifie que l'arborescence complète existe et crée sans rien demander ce qui manque (avec un `INDEX.md` vide pour 10, 20 et 30) : `00-inbox/`, `10-projets/`, `20-domaines/`, `30-ressources/`, `40-journal/`, `50-programmes/`, `90-archives/`, `alfred/`, `.claude/skills/`, `.claude/hooks/`, `.claude/graphify/`. Dis-lui en une ligne : « Ton dossier est prêt : tout ton Alfred vivra ici (projets, domaines, archives…), et le graphe me fera économiser tes messages. »
- Commande Python : essaie `python3 --version`, puis `py --version`, puis `python --version` (sous Windows, `python3` peut ouvrir le Microsoft Store : ignore-le s'il ne renvoie pas « Python 3 »). Retiens-la : c'est **PY** pour la suite. Pas de Python 3 : continue (seule l'étape 6 en a besoin) et lance l'installation de Python à l'étape 6.
- Date du jour et semaine ISO : `date +%F` et `date +%G-W%V`.
- Regarde quels outils tu as : l'outil `Artifact` (pages Claude), `ArtifactData` (sa base de données), le connecteur Google Agenda (outils `list_events` / `create_event`). Ça décide de l'étape 5.

## Étape 1 : on fait connaissance (3 questions)
Annonce : « Quelques questions rapides et Alfred te connaît. Réponds comme tu parles, même en vrac. »
1. « Tu t'appelles comment, tu as quel âge et tu es en quelle classe ? » (ex. Léa, 15 ans, seconde)
2. « Ta semaine type : à quelle heure tu finis les cours, tes activités fixes, tes moments libres ? » (ex. cours jusqu'à 17h sauf mercredi midi, foot mardi et jeudi 18h)
3. « Comment tu veux que je te parle ? » a) court et direct, b) détaillé avec des explications, c) cash, comme un coach. Et : « Un truc que je ne dois jamais faire ? »

## Étape 2 : tes domaines (ce que tu gères tout le temps)
Propose la liste : cours, sport, argent, santé, amis, famille, un job, une passion (musique, dessin, jeux…). Il garde ce qui lui parle (2 à 5).
Pour CHAQUE domaine retenu, UNE question avec exemple, par exemple :
- cours : « Tes matières fortes et faibles ? Tes prochains contrôles ? »
- sport : « Quel sport, combien de fois par semaine, un objectif ? »
- argent : « Tu reçois de l'argent comment (argent de poche, job) ? Un truc que tu veux t'acheter ? »
Puis TU crées `20-domaines/<domaine>.md` (frontmatter type: domaine, statut: actif, maj) avec ses réponses rangées en 3 à 6 lignes, et tu ajoutes chaque note dans `20-domaines/INDEX.md` (`- [[nom]] — résumé`).

## Étape 3 : tes projets (ses objectifs)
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
Ajoute chaque projet dans `10-projets/INDEX.md`. Ajoute aussi `30-ressources/mode-emploi-alfred.md` (les 4 phrases du mode d'emploi de la fin) dans `30-ressources/INDEX.md`.
Remplis `CLAUDE.md` : remplace `{{PRENOM}}`, `{{AGE_CLASSE}}`, `{{OBJECTIFS}}` (les projets), `{{DOMAINES}}`, `{{HABITUDES}}`, `{{STYLE}}`, et supprime la ligne `<!-- ... -->`. Relis-lui le tout en 5 lignes : « C'est bon ? »

## Étape 4 : ta semaine
« Cette semaine, des contrôles, rendez-vous ou dates limites ? » Puis TU écris `50-programmes/AAAA-Wxx-programme.txt` (texte simple, lisible sur téléphone) :
- en haut « Mes 3 priorités de la semaine » ;
- jour par jour : activités fixes, 1 à 3 tâches tirées des prochaines actions, révisions 3 jours avant chaque contrôle (J-3 comprendre, J-2 se tester, J-1 ses erreurs), un créneau « tester un truc nouveau » ;
- jamais plus de 2 h de travail perso par jour en semaine ; une case [ ] devant chaque tâche.
Montre-le-lui. S'il a le connecteur Google Agenda : propose d'y mettre les contrôles et rendez-vous avec un rappel 30 min avant ; seulement s'il dit oui.

## Étape 5 : ton Alfred (ta page perso)
**D'abord, son style (une question, avec exemples).** « Ton Alfred, tu le veux comment ? Choisis ou décris : a) noir et rouge ; b) bleu nuit et or ; c) noir et vert néon, façon hacker ; d) blanc et minimal ; e) autre (tes couleurs, ton ambiance : gamer, sobre, futuriste…). » Retiens 1 couleur de fond, 1 couleur principale, 1 couleur claire de texte. Tu les appliqueras au point 1 ci-dessous.

**Cas 1 (le meilleur) : l'outil `Artifact` est là.** Tu crées son Alfred, le même que celui d'Armand : accueil, chat « Parler à Alfred », une page par projet, tâches à cocher, agenda.
1. Copie `alfred/alfred-artefact.html` en `alfred/mon-alfred.html` et remplis le bloc entre `/*Alfred_CONFIG*/` et `/*FIN_CONFIG*/` :
   - `prenom`, `profil` (1 phrase : âge, classe, ce qu'il veut), `priorites` (ses projets dans l'ordre) ;
   - `pages` : un objet par projet `{id: "<nom-court du dossier>", label: "<Nom>", short: "<1 mot>", mots: ["<mots-clés>"]}` ;
   - `suggestions` : 3 questions qu'il poserait à Alfred (ex. « Qu'est-ce que je fais ce soir ? »).
   - remplace aussi `<title>Alfred</title>` par `<title>Alfred de <prénom></title>` (c'est le nom de la page dans Claude).
   - applique son style dans le bloc `:root{…}` en haut du fichier : `--bg` (fond), `--s1`/`--s2`/`--s3` (fond un peu plus clair, par paliers), `--red` et `--red-hi` (sa couleur principale, foncée puis vive), `--red-soft` (la même à 20 % d'opacité), `--fg` (texte), `--muted`/`--dim` (texte gris), `--line`/`--line2` (bordures discrètes). Garde un bon contraste (texte bien lisible). Le style « blanc et minimal » : fond clair et texte foncé.
2. Publie-le avec l'outil Artifact (`file_path` = `alfred/mon-alfred.html`, `icon` = "brain") et ces capacités :
   `{"db": {}, "user": {}, "sample": {}}`, plus, seulement si le connecteur Google Agenda est connecté : `"mcp": {"servers": [{"server": "Google Calendar", "tools": ["list_events"]}]}`. Si une capacité est refusée, republie sans elle.
3. Remplis sa base avec `ArtifactData` (un seul `batch`) :
   - collection `projets`, un document par projet (id = l'`id` de la page) : `{nom, nomCourt, statut: "vert", priorite: "Priorité n°1" (2, 3…), ordre: 1 (2, 3…), objectif, prochaineAction, taches: [{id: "t1", texte, fait: false, date?}], echeances: [{date, heure?, texte}], suivi: [], kpis: [], notes: "", maj}` ;
   - collection `journal`, un document (id = date-heure, ex. 2026-11-21T18-00) : `{at: "<ISO UTC>", items: [{projet: "<id>", texte: "Alfred installé !"}]}`.
4. Écris le lien dans `alfred/alfred-url.txt`, ouvre-le (`Artifact` action `open`) et propose de l'épingler (`pin`) : « Épingle-le, tu l'auras dans la barre de gauche de Claude, sur ordi ET sur téléphone. »
5. Explique en 2 phrases : « Tu peux lui parler, cocher tes tâches et voir ton agenda. Quand tu me dis ce que tu as fait ici, je mets ta page à jour. »

**Cas 2 : pas d'outil `Artifact`.** Applique son style aux couleurs de `alfred/alfred.html`, remplis `alfred/alfred-data.js` en suivant `alfred/synchro.md` et ouvre `alfred/alfred.html` (Windows : `start "" "alfred/alfred.html"` ; Mac : `open alfred/alfred.html`). « Mets cette page en favori. »

## Étape 6 : le graphe (la mémoire de Alfred)
En une phrase : « Le graphe, c'est la carte de tout ce que tu notes : je retrouve la bonne note sans tout relire, donc je vais plus vite et j'use moins de messages. »
1. Pas de Python 3 ? Installe-le pour lui : Windows `winget install -e --id Python.Python.3.12` (accepte les accords), Mac `brew install python` ; sinon dis-lui d'aller sur python.org/downloads (cocher « Add Python to PATH ») et reprends ici.
2. `PY -m pip install --upgrade graphifyy` (deux « y », c'est normal). En cas d'échec : `--user`. Échec encore : dis-le simplement, saute au point 6.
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

## Fin : le mode d'emploi (court)
« C'est installé, [prénom] ! Ton Alfred en 4 phrases :
1. Une idée ? Tape `/capture` + ton idée.
2. Le dimanche : `/tri-inbox`, puis `/revue-hebdo`, puis `/programme-semaine` (15 min en tout).
3. Tu as fini un truc ? Dis-le-moi (« j'ai fini les exos de maths ») : je mets à jour tes projets et ta page Alfred.
4. Tu bloques ? Demande-moi, je connais tout ton système.
5. Tout est modifiable : ce que je viens d'installer, c'est une base. Dis-moi ce que tu veux changer (un domaine, tes horaires, les couleurs de ton Alfred, un skill) et je le fais.
Premier défi : ce soir, coche une tâche dans ta page Alfred. »

## Règles pendant toute l'installation
- Jamais de mot de passe, de code ou de numéro de carte : s'il en donne, dis-lui de ne pas les écrire ici et ne les note pas.
- Il est mineur : pas de conseil d'investissement, pas d'achat, rien de payant proposé.
- Ne supprime aucun fichier existant. Si un fichier à créer existe déjà, demande avant de l'écraser.
- Si une commande échoue, explique en une phrase simple et propose la solution ; jamais d'erreur brute sans explication.
