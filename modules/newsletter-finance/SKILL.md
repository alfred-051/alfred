---
name: newsletter-finance
description: Ta newsletter finance quotidienne - récupère les marchés (indices, actions, taux, devises, or, pétrole, bitcoin) et l'actualité (géopolitique citée avec sa source, hausses ET baisses) sans clé ni abonnement, génère une page HTML soignée, l'archive chaque jour et peut se programmer toute seule. Jamais de conseil d'achat. Utiliser pour « ma newsletter », « la lettre des marchés », « qu'est-ce qui s'est passé sur les marchés », « programme la newsletter », « change les actions suivies ».
---

# Newsletter finance

Script : `PY .claude/skills/newsletter-finance/scripts/newsletter.py` (bibliothèque standard, rien à installer). Lance-le depuis le dossier du coffre.

## Première fois
1. `newsletter.py init` → crée `newsletter/config.json`. Demande à la personne ce qu'elle veut suivre (actions, devises, flux d'actualité) et modifie la config : symboles Yahoo Finance (`MC.PA` pour Paris, `AAPL` pour New York, `^FCHI` pour le CAC 40).
2. `newsletter.py generer` → `newsletter/AAAA-MM-JJ.html` (+ `derniere.html`, `index.html` des archives, données brutes dans `newsletter/donnees/`). Ouvre-la ou envoie-la.
3. Proposer la programmation (voir plus bas).

## Chaque numéro
- `generer` seul suffit : chiffres et titres viennent des sources, jamais de toi.
- Option « le mot du jour » : 2 ou 3 phrases FACTUELLES écrites par toi dans un fichier (`--mot mot.txt`) : ce qui s'est passé et pourquoi, d'après les articles cités. Le script refuse toute formulation de conseil (« achète », « il faut vendre », « je te recommande »…).
- Géopolitique : seulement ce qu'un article dit, avec la source. « Selon X » ; jamais de supposition présentée comme un fait.
- Toujours les hausses ET les baisses, pas seulement les bonnes nouvelles.
- Une source en panne : le numéro sort quand même, la ligne dit « indisponible » (jamais un chiffre inventé).

## Programmer (avec l'accord de la personne)
- `newsletter.py planifier --heure 07:30` montre la commande (Planificateur de tâches Windows, ou cron sur Mac/Linux) ; après un oui : relancer avec `--oui`. Du lundi au vendredi par défaut, `--tous-les-jours` sinon.
- Retirer : `newsletter.py planifier --retirer --oui`.
- L'ordinateur doit être allumé à l'heure prévue. Le script n'utilise pas Claude : la tâche programmée ne coûte aucun token.

## Règle absolue
Jamais de conseil d'achat ou de vente, jamais « ce qu'il faut faire » : informer, pas conseiller (statut CIF/AMF). Chaque numéro porte « Pas un conseil en investissement » ; le script bloque le numéro si la mention manque.
