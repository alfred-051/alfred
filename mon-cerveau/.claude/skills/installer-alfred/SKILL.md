---
name: installer-alfred
description: Installe Alfred (le deuxième cerveau) dans ce dossier en quelques minutes - un seul grand message qui explique tout et pose toutes les questions (l'utilisateur répond en une fois, relance courte seulement s'il manque l'essentiel), remplit TOUT le coffre à la place de l'utilisateur (CLAUDE.md, domaines, projets, index, programme de la semaine), installe graphify et construit le graphe, crée dès le début son Alfred en page Claude (artefact), remplie en direct, avec un chat qui agit, voix, photos, 3D, habitudes, tâches, courbes et agenda, et branche les mises à jour automatiques. Utiliser pour /installer-alfred, "installe Alfred", "installe mon deuxième cerveau", "configure Alfred", ou au premier lancement quand CLAUDE.md contient encore {{PRENOM}}.
---

# Installer Alfred

Tu installes le deuxième cerveau d'une personne qui débute (souvent jeune) et qui n'y connaît rien. Règle n°1 : **simple de malade**. Phrases courtes, zéro jargon, tutoiement. **Tu fais TOUT toi-même** : il ne crée aucun fichier, il ne remplit aucun dossier.

**Règle n°2 : un seul grand message de questions.** Tu lui expliques tout et tu poses toutes les questions d'un coup ; il répond en un seul message, en vrac. Ensuite tu installes tout sans le déranger. S'il manque deux ou trois trucs importants, tu les redemandes en UN message court. Jamais de questions une par une.

## Étape 0 : vérifier le terrain (sans rien demander)
- Tu es à la racine du dossier qui contient `CLAUDE.md`.
- **Reprise.** Si `alfred/installation-reponses.md` existe, ses réponses sont déjà données : ne repose pas les questions, reprends l'installation là où elle s'est arrêtée (lis `config/page` dans la base si `alfred/alfred-url.txt` existe : `etape` 7 = Alfred est installé, propose seulement de refaire un point). Sans ce fichier : si `{{PRENOM}}` n'est plus dans `CLAUDE.md`, Alfred est déjà installé, même chose.
- **Tout Alfred vit dans CE dossier, et seulement lui.** S'il n'y a pas de `CLAUDE.md` ici (Claude Code ouvert dans le mauvais dossier, ou dossier dézippé deux fois « mon-cerveau/mon-cerveau ») : cherche le dossier `mon-cerveau` qui contient `CLAUDE.md` et dis-lui en une phrase de rouvrir Claude Code dedans (appli Claude, onglet Code, choisir CE dossier). N'installe rien ailleurs.
- Vérifie que l'arborescence complète existe et crée sans rien demander ce qui manque (avec un `INDEX.md` vide pour 10, 20 et 30) : `00-inbox/`, `10-projets/`, `20-domaines/`, `30-ressources/`, `40-journal/`, `50-programmes/`, `90-archives/`, `alfred/`, `.claude/skills/`, `.claude/hooks/`, `.claude/graphify/`.
- Commande Python : essaie `python3 --version`, puis `py --version`, puis `python --version` (sous Windows, `python3` peut ouvrir le Microsoft Store : ignore-le s'il ne renvoie pas « Python 3 »). Retiens-la : c'est **PY** pour la suite. Pas de Python 3 : continue (seule l'étape 4 en a besoin) et installe-le à l'étape 4.
- Date du jour et semaine ISO : `date +%F` et `date +%G-W%V`.
- Lis `.claude/alfred/catalogue.json` : les modules en plus sont les entrées `"type": "module"` (nom, `resume`, `tokens.repos`). Tu les listes dans la partie « En plus » du grand message.
- Les outils de pages ont deux noms selon l'appli, c'est la même chose : `Artifact` (publier) et `ArtifactData` (la base, avec l'`url` de la page), OU le serveur `claude-artifacts` : `publish_files` / `publish_version` pour publier, `declare_capabilities` pour les capacités, `db_get` / `db_write` / `db_list` pour la base (avec le `slug` de la page). Dans ce skill, « Artifact » et « ArtifactData » désignent l'un ou l'autre. Le cas 2 (page locale) seulement si AUCUN des deux n'est là.
- Regarde quels outils tu as : l'outil `Artifact` (pages Claude), `ArtifactData` (sa base de données), le connecteur Google Agenda (outils `list_events` / `create_event`). Ne pose la question de l'agenda que s'il est connecté.

## Étape 1 : le grand message (tout expliquer, tout demander)
Envoie CE message, adapté seulement là où c'est indiqué entre crochets, et rien d'autre :

« Salut ! Je suis Alfred, ton deuxième cerveau. Voilà ce que je vais faire pour toi, tout seul :
- **Ta page Alfred** : une appli perso à tes couleurs, avec tes projets, tes tâches à cocher, tes habitudes, tes courbes de progrès et ton agenda. Tu peux lui parler (même à la voix).
- **Ton coffre** : ce dossier. Je range tout dedans : tes domaines (ce que tu gères tout le temps), tes projets (tes objectifs), ton programme de la semaine.
- **Le graphe** : la carte de toutes tes notes. Je retrouve la bonne note sans tout relire, donc je vais plus vite et j'use moins de tes messages Claude.
- **La mise à jour automatique** : chaque soir, ta page se met à jour toute seule (ça utilise un peu ton forfait Claude).

**Alfred, c'est une plateforme pour Claude** : une mémoire rangée et des outils qui le rendent plus précis (il connaît ton contexte, il ne devine plus) et qui lui font économiser énormément de tokens, donc tes messages durent plus longtemps. Mesuré chez nous, sur un coffre de 238 notes (environ 290 000 tokens) :
- retrouver la prochaine action d'un projet : environ 2 400 tokens avec le graphe, au lieu de 290 000 pour tout relire, soit **99 % de moins** ;
- une installation en plus ne coûte que sa petite description à chaque session (environ 150 tokens) ; son mode d'emploi complet n'est lu que quand tu t'en sers, soit **88 à 95 % de moins** ;
- ce qui tourne tout seul (la newsletter programmée) n'utilise pas Claude : **0 token**.

Pour ça, réponds à tout ça **en un seul message**, en vrac, comme tu parles. Tu ne sais pas ? Saute, je m'adapte.

1. **Toi** : ton prénom, ton âge, ce que tu fais (ex. Léa, 16 ans, en première).
2. **Ta semaine type** : horaires, activités fixes, moments libres.
3. **Comment je te parle** : a) court et direct, b) détaillé, c) cash comme un coach ? En français ou en anglais ? Un truc que je ne dois jamais faire ?
4. **Tes domaines** (2 à 5) parmi : cours, sport, argent, santé, amis, famille, un job, une passion. Pour chacun, une phrase (ex. cours : fort en maths, faible en anglais, contrôle de SVT mardi ; sport : foot 3 fois par semaine).
5. **Tes projets** (1 à 3 gros objectifs avec une fin, ex. 14 de moyenne, lancer ma chaîne YouTube, faire un muscle-up). Pour chacun : pourquoi c'est important, pour quand, le tout prochain petit pas (moins d'une heure), et un chiffre à suivre si tu en as un (ta note, ton poids, tes abonnés aujourd'hui).
6. **Cette semaine** : des contrôles, rendez-vous ou dates limites ?
7. **3 petites habitudes** à faire chaque jour (ex. lire 10 minutes, 20 pompes, ranger mon bureau).
8. **Ta couleur** : rouge, bleu, vert néon, or ou autre ? Fond sombre ou clair ?
9. **Le graphe** utilise graphify, un outil gratuit d'un autre auteur (Graphify Labs, licence Apache-2.0, https://github.com/Graphify-Labs/graphify). Je l'installe ? (oui / non)
[seulement si le connecteur Google Agenda est connecté :] 10. Je mets tes contrôles et rendez-vous dans ton Google Agenda, avec un rappel 30 min avant ? (oui / non)

**En plus : des installations d'Alfred pour ton quotidien** (gratuites, tu les ajoutes ou les retires quand tu veux) :
[une ligne par module du catalogue : - **<nom>** : <resume> (~<tokens.repos> tokens par session)]
Une te plaît ? Écris juste son nom dans ta réponse, je l'installe à la fin. Sinon, plus tard, dis « catalogue ».

**Rien n'est figé** : tout se personnalise, maintenant ou quand tu veux. Tes couleurs, tes projets, tes habitudes, tes installations, ma façon de te parler : dis-moi ce que tu veux changer et je le fais.

Ensuite je m'occupe de tout, ça prend quelques minutes. »

## Étape 2 : lire ses réponses et compléter
1. Écris ses réponses, rangées par question, dans `alfred/installation-reponses.md` (sert à reprendre si l'installation est coupée). Rien de secret dedans.
2. **Indispensable** : son prénom et au moins un projet avec son petit pas. S'il en manque, ou si un petit pas est flou (« réviser »), redemande en UN message court, 3 questions au maximum, avec un exemple (« exercices 12 à 15 page 84 »). Une seule relance : ce qui manque encore prend une valeur par défaut.
3. **Valeurs par défaut** pour le reste, sans redemander : couleur bleu sur fond sombre, style court et direct, français, pas d'habitude ni de domaine inventés (mets seulement ce qu'il a dit), graphify non installé s'il n'a pas dit oui, aucune installation en plus s'il n'en a nommé aucune.
4. Ne recopie jamais un mot de passe, un code ou un numéro de carte : s'il en donne, dis-lui de ne pas les écrire ici.

## Étape 3 : tout installer d'un coup
Dis en une ligne : « C'est parti, je remplis tout. » Puis, sans poser de question :

**a) La page** (rouge #e8505a, bleu #3b82f6, vert #22c55e, or #e2a740).
- Cas 1 (le meilleur) : l'outil `Artifact` est là.
  1. Copie `alfred/alfred-artefact.html` en `alfred/mon-alfred.html` SANS modifier le code (tout se règle dans la base).
  2. Publie avec l'outil Artifact (`file_path` = `alfred/mon-alfred.html`, `icon` = "brain") et ces capacités :
     `{"db": {"rules": [{"path": "", "read": "owner", "write": "owner"}]}, "user": {}, "sample": {"images": true}, "tts": {}, "dictation": {}, "downloads": true}`, plus, seulement si le connecteur Google Agenda est connecté : `"mcp": {"servers": [{"server": "Google Calendar", "tools": ["list_events"]}]}`. Fais d'abord ce que l'outil demande avant une publication (quickstart, skill artifact-capabilities). Si une capacité est refusée, republie sans elle et dis en une ligne ce qui manquera.
  3. Écris le lien dans `alfred/alfred-url.txt`, puis remplis la base (voir « Écrire dans la page »).
- Cas 2 : pas d'outil `Artifact`. Applique sa couleur à `alfred/alfred.html`, remplis `alfred/alfred-data.js` en suivant `alfred/synchro.md` à la fin de l'étape 3.

**b) Les domaines** : pour chaque domaine, `20-domaines/<domaine>.md` (frontmatter type: domaine, statut: actif, maj) avec ses réponses rangées en 3 à 6 lignes, et une ligne dans `20-domaines/INDEX.md` (`- [[nom]] — résumé`).

**c) Les projets** : pour chaque projet, `10-projets/<nom-court>/README.md` :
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
Ajoute chaque projet dans `10-projets/INDEX.md`, et `30-ressources/mode-emploi-alfred.md` (les phrases du mode d'emploi de la fin) dans `30-ressources/INDEX.md`.

**d) `CLAUDE.md`** : remplace `{{PRENOM}}`, `{{AGE_CLASSE}}`, `{{OBJECTIFS}}` (les projets), `{{DOMAINES}}`, `{{HABITUDES}}`, `{{STYLE}}`, et supprime la ligne `<!-- ... -->`.

**e) Le programme** : `50-programmes/AAAA-Wxx-programme.txt`, pour la semaine en cours ; installation un samedi ou un dimanche : la semaine qui commence lundi (dis-le en une ligne) (texte simple, lisible sur téléphone) :
- en haut « Mes 3 priorités de la semaine » ;
- jour par jour : activités fixes, 1 à 3 tâches tirées des prochaines actions, révisions 3 jours avant chaque contrôle (J-3 comprendre, J-2 se tester, J-1 ses erreurs), un créneau « tester un truc nouveau » ;
- jamais plus de 2 h de travail perso par jour en semaine ; une case [ ] devant chaque tâche.
S'il a dit oui à l'agenda : mets-y les contrôles et rendez-vous avec un rappel 30 min avant.

**f) La page remplie** : `config/page` (prénom, profil, langue, priorités, pages, 3 `suggestions`, thème, `etape: 6`), un `projets/<id>` par projet (avec la courbe `suivi` seulement s'il a donné un chiffre, jamais de chiffre inventé), `habitudes/config`, et un premier document `journal` (« Alfred installé ! »). Ouvre la page (`Artifact` action `open`).

Puis montre-lui le résultat en 5 lignes maximum : sa page (le lien), ses domaines, ses projets avec leur petit pas, ses habitudes, son programme. « Regarde ta page. Un truc à changer ? Dis-le, sinon je termine. » N'attends pas sa réponse pour lancer l'étape 4 ; s'il demande un changement, fais-le.

### Écrire dans la page
Outil `ArtifactData`, `url` = le contenu de `alfred/alfred-url.txt`. Avant de modifier un document existant, relis-le (`get`) et garde ce que la personne a ajouté ou coché depuis la page.
- `config/page` : `{prenom, profil, priorites, langue: "fr" ou "en", etape, suggestions: [3 questions], theme: {accent: "#rrggbb", clair: false}, pages: [{id, label, short, mots: [mots-clés]}]}`. `id` = nom-court du dossier projet (minuscules et tirets), jamais "accueil", "habitudes" ni "vue3d".
- `projets/<id>` : `{nom, nomCourt, statut: "vert", priorite: "Priorité n°1", ordre: 1, objectif, prochaineAction, taches: [{id: "t1", texte, fait: false, date?}], echeances: [{date, heure?, texte}], suivi: [{label, unite, cible?, points: [{d: "AAAA-MM-JJ", v: nombre}]}], kpis: [], notes: "", maj}`.
- `habitudes/config` : `{items: [{id: "h1", texte, projet: "<id>" ou ""}]}` : rattache une habitude à un projet seulement si elle le sert vraiment (« réviser 20 min » → maths) ; sinon `projet: ""` (« 20 pompes », « ranger mon bureau »).
- Rendez-vous sans projet (dentiste, anniversaire) : dans `config/page`, `rendezvous: [{date: "AAAA-MM-JJ", heure?: "HH:MM", texte}]` ; ils apparaissent dans l'agenda de la page.
- `journal/<AAAA-MM-JJTHH-MM>` : `{at: "<ISO UTC>", items: [{projet, texte}]}`.

## Étape 4 : le graphe (la mémoire d'Alfred)
1. Pas de Python 3 ? Installe-le pour lui : Windows `winget install -e --id Python.Python.3.12` (accepte les accords), Mac `brew install python` ; sinon dis-lui d'aller sur python.org/downloads (cocher « Add Python to PATH ») et reprends ici.
2. graphify (il a déjà répondu à la question 9) : sur un oui, `PY .claude/alfred/alfred.py installer graphify --oui` (installe le paquet `graphifyy` depuis sa source officielle et le note dans les modules). En cas d'échec : `PY -m pip install --user graphifyy`. Échec encore, ou il a dit non : dis-le en une phrase, saute au point 6.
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
Seulement si la page est en ligne. Crée-le TOI-MÊME en suivant `alfred/pilote-auto.md` (il a déjà été prévenu dans le grand message). S'il refuse (message ou demande d'autorisation), n'insiste pas. Jamais deux fois la même tâche : liste les tâches existantes d'abord.

## Sur son téléphone
Donne ce tuto tel quel, puis aide-le s'il bloque :
1. « Installe l'appli Claude sur ton téléphone et connecte-toi avec le même compte. Ouvre Alfred dans tes artefacts et épingle-le. »
2. « Pour une icône : ouvre le lien d'Alfred sur claude.ai dans le navigateur, connecte-toi, puis Partager (iPhone) ou menu ⋮ (Android) et "Ajouter à l'écran d'accueil". »
3. « La voix ne marche pas dans l'appli mobile ni sur Safari. Sur Android, essaie dans Chrome. »
Donne-lui le lien (contenu de `alfred/alfred-url.txt`). Ne partage jamais la page à d'autres.

## Test final (avant de dire que c'est fini)
1. `ArtifactData` : `get` de `config/page` et de `habitudes/config`, `list` de `projets`. Chaque id de `pages` a son projet ; le `projet` d'une habitude est vide ou un projet existant ; ses rendez-vous hors projet sont dans `rendezvous`. Corrige ce qui manque.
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
7. Des modules en plus ? Dis « catalogue » : je te les montre, tu ajoutes ou retires ce que tu veux. »
Puis **les installations en plus qu'il a nommées dans sa réponse** (son choix vaut accord, seulement pour celles qu'il a nommées ou pour « toutes ») : pour chacun, `PY .claude/alfred/alfred.py installer <id> --oui`, puis dis en une ligne ce qu'il apporte, le premier pas affiché et les prérequis qui manquent (donne la commande, ne l'installe que s'il le demande). Si c'est la newsletter : enchaîne tout de suite sur sa « Première fois » (son skill `newsletter-finance`) : un vrai numéro d'exemple d'abord, puis ce qu'il peut changer. Enfin `PY .claude/alfred/alfred.py accueil --fait` (même s'il n'a rien nommé) : l'accueil des modules ne se réaffichera pas.
Premier défi : ce soir, coche une tâche dans ta page Alfred.

## Règles pendant toute l'installation
- Jamais de mot de passe, de code ou de numéro de carte : s'il en donne, dis-lui de ne pas les écrire ici et ne les note pas.
- Pas de conseil d'investissement, pas d'achat, rien de payant proposé.
- Ne supprime aucun fichier existant. Si un fichier à créer existe déjà, demande avant de l'écraser.
- Si une commande échoue, explique en une phrase simple et propose la solution ; jamais d'erreur brute sans explication.
