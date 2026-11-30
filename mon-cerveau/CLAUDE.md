# Mon deuxième cerveau (Alfred)

<!-- Ce fichier est rempli par le skill installer-alfred. Tant que {{PRENOM}} est là, Alfred n'est pas installé. -->

## Qui je suis
Prénom : {{PRENOM}}
Âge et classe : {{AGE_CLASSE}}
Mes objectifs : {{OBJECTIFS}}
Mes domaines : {{DOMAINES}}
Mes habitudes (horaires, trajets, sport, moments libres) : {{HABITUDES}}

## Comment travailler avec moi
{{STYLE}}
Réponses en français, directes et concises. Tu proposes, je décide.
Avant toute action irréversible (supprimer, envoyer, publier, acheter) : demande-moi.
Tu n'inventes jamais un fait ou un chiffre : vérifié, estimé ou « je ne sais pas ».

## Navigation (économie de tokens)
1. Consulte d'abord le graphe : `graphify explain "<note>"` (voisins d'une note) ou `graphify path "<A>" "<B>"` (lien entre deux notes). Graphe dans graphify-out/.
2. Sinon, les fichiers INDEX.md de chaque dossier.
3. N'ouvre que les notes utiles, jamais un dossier entier.
4. Si une info manque : cherche d'abord dans le coffre, puis demande-moi.

## Carte du coffre
| Dossier | Contenu |
|---|---|
| 00-inbox/ | Captures brutes, non triées (/capture, puis /tri-inbox) |
| 10-projets/ | Un dossier par projet, avec un README.md (objectif, statut, prochaine action, décisions) |
| 20-domaines/ | Ce que je gère toujours (cours, sport, argent…) |
| 30-ressources/ | Fiches, notes de lecture, références |
| 40-journal/ | Un bilan par semaine : AAAA-Wxx.md (/revue-hebdo) |
| 50-programmes/ | Le programme de chaque semaine : AAAA-Wxx-programme.txt (/programme-semaine) |
| 90-archives/ | Projets terminés (on ne supprime jamais, on archive) |
| alfred/ | Mon Alfred : page Claude (lien dans alfred/alfred-url.txt) ou alfred/alfred.html ; mise à jour : alfred/synchro.md |

## Conventions
Noms de fichiers : minuscules-avec-tirets.md. Liens entre notes : [[nom-de-la-note]].
Chaque note commence par :
  ---
  type: projet | domaine | ressource | journal
  statut: actif | en-pause | termine
  maj: AAAA-MM-JJ
  ---
Ce que je dois lire moi-même (programmes, fiches) : en .txt, simple et clair.
Chaque décision que je prends va dans le README du projet, au moment où je la prends.

## Routines
- /capture : ranger une idée dans l'inbox.
- /mettre-a-jour-alfred : recevoir la dernière version sans perdre ses notes.
- /tri-inbox : classer l'inbox (dimanche).
- /revue-hebdo : bilan de la semaine (dimanche).
- /programme-semaine : programme de la semaine suivante (dimanche).
- Le tableau Alfred et le graphe se mettent à jour tout seuls (hooks) quand une note change.

## À ne jamais faire
Supprimer une note (déplacer vers 90-archives/). Charger tout le coffre. Stocker des mots de passe, codes ou numéros de carte.
