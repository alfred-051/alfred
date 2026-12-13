---
name: newsletter-finance
description: Ta newsletter finance quotidienne - récupère les marchés (indices, actions, taux, devises, or, pétrole, bitcoin) et l'actualité (géopolitique citée avec sa source, hausses ET baisses) sans clé ni abonnement, te l'envoie par mail chaque matin à l'heure que tu choisis (le HTML, c'est la mise en page du mail), l'archive et se programme toute seule. Jamais de conseil d'achat. Utiliser pour « ma newsletter », « la lettre des marchés », « qu'est-ce qui s'est passé sur les marchés », « programme la newsletter », « envoie-la-moi par mail », « change l'heure », « change les actions suivies ».
---

# Newsletter finance

Script : `PY .claude/skills/newsletter-finance/scripts/newsletter.py` (bibliothèque standard, rien à installer). Lance-le depuis le dossier du coffre.

## Première fois (en un seul message)
Demande d'un coup : son adresse mail, l'heure d'envoi (ex. 7 h 30), en semaine ou tous les jours, et ce qu'il veut suivre (actions, devises, actus ; sinon la liste par défaut). Puis :
1. `newsletter.py init` → `newsletter/config.json`, modifié selon ses choix : symboles Yahoo Finance (`MC.PA` pour Paris, `AAPL` pour New York, `^FCHI` pour le CAC 40).
2. `newsletter.py generer` → premier numéro `newsletter/AAAA-MM-JJ.html` (+ `derniere.html`, `index.html` des archives, `newsletter/donnees/`). Ouvre-le : c'est exactement ce qu'il recevra par mail.
3. **Le mail.** Le mot de passe ne passe JAMAIS par toi. Dis-lui d'ouvrir un terminal dans le dossier du coffre et de taper lui-même : `PY .claude/skills/newsletter-finance/scripts/newsletter.py mail-configurer`. Le script trouve le serveur de sa boîte, explique comment créer un « mot de passe d'application » (Gmail : validation en 2 étapes puis https://myaccount.google.com/apppasswords) et le range hors du coffre (`~/.alfred/newsletter-mail.env`). S'il te donne un mot de passe dans le chat, dis-lui de ne pas l'écrire ici et ne le note nulle part.
4. `newsletter.py mail-tester` → un mail d'essai. Reçu (regarder aussi les spams) : passe à la programmation.

## Chaque numéro
- `generer` seul suffit : chiffres et titres viennent des sources, jamais de toi.
- Option « le mot du jour » : 2 ou 3 phrases FACTUELLES écrites par toi dans un fichier (`--mot mot.txt`) : ce qui s'est passé et pourquoi, d'après les articles cités. Le script refuse toute formulation de conseil (« achète », « il faut vendre », « je te recommande »…).
- Géopolitique : seulement ce qu'un article dit, avec la source. « Selon X » ; jamais de supposition présentée comme un fait.
- Toujours les hausses ET les baisses, pas seulement les bonnes nouvelles.
- Une source en panne : le numéro sort quand même, la ligne dit « indisponible » (jamais un chiffre inventé).

## Programmer (avec l'accord de la personne)
- `newsletter.py planifier --heure 07:30 --envoyer` montre la commande (Planificateur de tâches Windows, ou cron sur Mac/Linux) ; après un oui : relancer avec `--oui`. Du lundi au vendredi par défaut, `--tous-les-jours` sinon. Sans `--envoyer` : le numéro est seulement rangé dans `newsletter/`.
- Changer l'heure : relancer `planifier` avec la nouvelle heure (la tâche est remplacée).
- Retirer : `newsletter.py planifier --retirer --oui`.
- L'ordinateur doit être allumé à l'heure prévue. Le script n'utilise pas Claude : la tâche programmée ne coûte aucun token.

## Règle absolue
Jamais de conseil d'achat ou de vente, jamais « ce qu'il faut faire » : informer, pas conseiller (statut CIF/AMF). Chaque numéro porte « Pas un conseil en investissement » ; le script bloque le numéro si la mention manque.
