# Mettre à jour Alfred

Quand : le hook Stop le demande (une note a changé), ou quand l'utilisateur dit « mets à jour Alfred ».
Lis seulement : les README.md des projets de 10-projets/ (Objectif, Statut, Prochaine action), le dernier programme de 50-programmes/, le dernier bilan de 40-journal/.

## Cas 1 : Alfred en page Claude (le lien est dans alfred/alfred-url.txt)
(Les outils de pages ont deux noms selon l'appli, c'est la même chose : `Artifact` (publier) et `ArtifactData` (la base, avec l'`url` de la page), OU le serveur `claude-artifacts` : `publish_files` / `publish_version` pour publier, `declare_capabilities` pour les capacités, `db_get` / `db_write` / `db_list` pour la base (avec le `slug` de la page). Dans ce skill, « Artifact » et « ArtifactData » désignent l'un ou l'autre.)
Outil `ArtifactData`, avec ce lien comme `url` :
1. `list` de la collection `projets` (note les `version`). Ne jamais écraser une tâche cochée ou ajoutée depuis la page.
2. Pour chaque projet touché : `update` avec `if_version`, seulement les champs qui changent :
   `statut` (vert, orange, rouge), `objectif`, `prochaineAction`, `taches` (liste complète [{id, texte, fait, date?}] : garde les id et l'état `fait`, nouvel id pour une nouvelle tâche), `echeances` [{date AAAA-MM-JJ, heure?, texte}], `suivi` (séries [{label, unite, cible?, points [{d, v}]}] : AJOUTE un point daté, n'efface jamais), `kpis`, `notes`, `maj`.
   Nouveau projet : crée le document ET ajoute `{id, label, short, mots}` à `pages` dans le document `config/page` (rien à republier).
   La page peut elle-même créer des projets, tâches, habitudes et chiffres : s'il manque une note pour un projet créé dans la page, crée-la dans 10-projets/.
   Habitudes : document `habitudes/config` {items:[{id, texte, projet}]}. Ne modifie pas `habitudes_log`.
3. **Idées notées dans la page** : `list` de la collection `idees`. Pour chaque idée avec `range: false` : crée une note `00-inbox/<AAAA-MM-JJ>-<3-mots>.md` (en-tête habituel, `type: ressource`, `statut: actif`, ses mots tels quels), puis `update` de l'idée avec `range: true`. Ne supprime jamais une idée.
4. **Programme de la semaine** : si le dernier fichier de 50-programmes/ a changé, `set` du document `programmes/actuel` {titre: "Programme de la semaine du <date>", texte: <le texte, 4 000 signes au plus>, maj}. La page l'affiche sur l'accueil.
5. `set` d'un document dans `journal` : id = date-heure (ex. 2026-11-21T19-00), `at` (ISO UTC), `items` [{projet, texte}] : une ligne courte par nouveauté.

## Cas 2 : Alfred en page locale (alfred/alfred.html)
Réécris `alfred/alfred-data.js` en gardant `window.Alfred = { ... };` (JSON valide après le =) :
`prenom`, `maj`, `priorites` (3), `depuis` (nouveautés en haut, 8 max), `projets` [{id, nom, statut, objectif, prochaineAction, taches, suivi}], `echeances`, `programme` {semaine, texte}.

## Ensuite
Lance `python .claude/hooks/alfred-stop.py mark` (avec la commande Python de cet ordinateur) et dis-le en une ligne.

## Règles
- Zéro invention : chaque chiffre vient d'une note ou de l'utilisateur.
- Pas de mot de passe, de code ni de numéro de carte.
