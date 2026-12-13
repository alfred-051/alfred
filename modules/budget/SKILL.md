---
name: budget
description: Le budget dans la page Alfred - des enveloppes virtuelles sur un seul compte (par défaut Sécurité, Projet, Plaisir), chaque dépense notée avec sa raison qui choisit l'enveloppe, l'argent reçu réparti tout seul selon ta règle, un tableau Date / motif / Reçu / Dépensé, et une vérification avec ton vrai compte. Jamais de conseil financier. Utiliser pour « active le budget », « j'ai dépensé », « j'ai reçu », « mon budget », « change mes enveloppes », « bilan du mois ».
---

# Budget

Le budget vit dans la page Alfred (onglet **Budget**), dans sa base de données. Rien dans le coffre, rien de bancaire : pas de numéro de compte, pas d'identifiant, pas de mot de passe, jamais. On note à la main, comme un carnet.

Outils de la page : `ArtifactData` (avec l'`url` de `alfred/alfred-url.txt`) ou, selon l'appli, `db_get` / `db_write` / `db_list` du serveur `claude-artifacts` (avec le `slug`). Pas de page en ligne (pas de `alfred/alfred-url.txt`) : dis-le en une phrase, le budget a besoin de la page.

## Activer (en un seul message)
1. Montre le réglage de base et demande d'un coup ce qu'il veut changer :
   - **les enveloppes** : Sécurité (imprévus), Projet (formations, logiciels, livres), Plaisir (sorties, envies, cadeaux). Il peut en renommer, en ajouter (8 au plus) ou en retirer ;
   - **la règle quand il reçoit de l'argent** : d'abord remettre Sécurité à 50 €, puis 50 % Plaisir et 50 % Projet. Tout se change (pas de plancher, 30/70, trois parts…) ;
   - **les raisons de dépense**, chacune liée à une enveloppe (Sortie / resto → Plaisir, Formation → Projet, Imprévu → Sécurité…) ;
   - **ce qu'il a aujourd'hui** dans chaque enveloppe (ou le total, que tu répartis avec sa règle).
   « Rien n'est figé : tu pourras tout rechanger. »
2. Écris `config/page` (relis-le d'abord et garde tout le reste) avec `budget` :
   `true` pour le réglage de base, ou `{enveloppes: [{id, nom, note}], raisons: [["Sortie / resto", "plaisir"], …], plancher: {env: "securite", montant: 50} ou null, repartition: [{env: "plaisir", part: 50}, {env: "projet", part: 50}]}`. Les `id` : minuscules, chiffres, tirets.
3. Ce qu'il a déjà : un document `budget_ops/<AAAA-MM-JJ>-depart-<id>` par enveloppe, `{env, montant, texte: "Point de départ", date: "AAAA-MM-JJ", at: "<ISO>"}`. Jamais de chiffre inventé : rien de donné, rien d'écrit.
4. Ouvre la page : l'onglet Budget est apparu. « Note une dépense dans la page, ou dis-moi simplement "j'ai dépensé 12 € au ciné". »

## Noter
- Dans la page : « J'ai dépensé » (montant + raison) ou « J'ai reçu » (montant + d'où). Le chat de la page a les outils `noter_depense` et `noter_rentree`.
- Ici, dans Claude Code : écris un document `budget_ops/<AAAA-MM-JJ>-<court>-<env>` `{env, montant (négatif pour une dépense), texte, date, at}`. Pour de l'argent reçu, applique sa règle : d'abord le plancher, puis les parts (une ligne par enveloppe, même `texte` et même `at`, la page les regroupe en un seul mouvement).
- Montant ou raison flous : demande, n'invente pas.

## Bilan du mois (« bilan du mois », « où passe mon argent »)
Lis `budget_ops` : total reçu, total dépensé, dépenses par raison et par enveloppe, enveloppe qui baisse le plus. 5 lignes factuelles, sans jugement. S'il le demande, propose une règle différente, sans jamais pousser à dépenser, épargner ou investir d'une façon précise.

## Changer les enveloppes ou la règle
Réécris `config/page.budget`. Les anciens mouvements restent ; une enveloppe retirée n'est plus affichée, mais ses mouvements ne sont pas effacés (si elle avait un solde, demande d'abord où le déplacer).

## Retirer
`budget: false` dans `config/page` : l'onglet disparaît, les mouvements restent dans la base (on ne supprime rien).

## Règles
- Jamais de conseil financier ni d'investissement, jamais de produit, banque ou appli à ouvrir.
- Jamais de donnée bancaire (IBAN, numéro de carte, identifiants) : s'il en donne, dis-lui de ne pas l'écrire ici et ne la note nulle part.
- On ne supprime jamais un mouvement : une erreur se corrige par un mouvement inverse avec la raison « Correction ».
