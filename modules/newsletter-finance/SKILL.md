---
name: newsletter-finance
description: Ta newsletter finance quotidienne - récupère les marchés (indices, actions, taux, devises, or, pétrole, bitcoin) et l'actualité (géopolitique citée avec sa source, hausses ET baisses) sans clé ni abonnement, te l'envoie par mail chaque matin à l'heure que tu choisis (le HTML, c'est la mise en page du mail), l'archive et se programme toute seule. Jamais de conseil d'achat. Utiliser pour « ma newsletter », « la lettre des marchés », « qu'est-ce qui s'est passé sur les marchés », « programme la newsletter », « envoie-la-moi par mail », « change l'heure », « change les actions suivies ».
---

# Newsletter finance

Script : `PY .claude/skills/newsletter-finance/scripts/newsletter.py` (bibliothèque standard, rien à installer). Lance-le depuis le dossier du coffre.

## Première fois : d'abord l'exemple, ensuite ses envies
1. **L'exemple, tout de suite, sans rien demander** : `newsletter.py init` puis `newsletter.py generer` → un vrai numéro du jour avec les réglages de base, ceux de la newsletter d'Alfred (`newsletter/AAAA-MM-JJ.html`, + `derniere.html`, `index.html` des archives, `newsletter/donnees/`). Ouvre-le (Windows : `start "" newsletter/derniere.html` ; Mac : `open newsletter/derniere.html`) et dis : « Voilà à quoi ressemble la newsletter, avec les réglages de base. C'est exactement ce que tu recevras par mail. »
2. **Tout se change, en un seul message.** Montre ce qu'il peut modifier, avec les réglages actuels entre parenthèses, et demande tout d'un coup :
   - son adresse mail, l'heure d'envoi (ex. 7 h 30), en semaine ou tous les jours ;
   - le titre (« Ma lettre des marchés ») ;
   - les indices suivis (CAC 40, Euro Stoxx 50, DAX, S&P 500, Nasdaq, Nikkei 225) ;
   - les actions suivies (LVMH, TotalEnergies, Airbus, Apple, Microsoft, Nvidia) : il peut en ajouter, en retirer, n'importe quelle action cotée ;
   - matières premières et crypto (Brent, or, bitcoin), devises (dollar, livre, yen, franc suisse), le taux à 10 ans ;
   - les sources d'actus (Le Monde, France 24, BBC, CNBC) et combien d'actus par thème (4) ;
   - le look : clair (fond blanc, titres bleus, par défaut) ou sombre (bleu nuit et or), ses propres couleurs (`"theme": {"accent": "#e11d48"}` dans la config), l'ordre des parties, une partie en moins ;
   - un « mot du jour » de 2 ou 3 phrases factuelles écrites par Claude : seulement quand il demande le numéro ici (ça utilise des tokens) ; le numéro programmé n'utilise pas Claude, donc il n'en a pas.
   « Rien n'est figé : tu pourras tout rechanger plus tard, dis-le-moi. »
3. Applique ses envies : `newsletter/config.json` (symboles Yahoo Finance : `MC.PA` pour Paris, `AAPL` pour New York, `^FCHI` pour le CAC 40 ; vérifie chaque nouveau symbole en régénérant), et le look dans `.claude/skills/newsletter-finance/modele.html` (garde la mention « Pas un conseil en investissement »). Régénère et rouvre : « Voilà ta version. »
4. **Le mail.** Le mot de passe ne passe JAMAIS par toi. Dis-lui d'ouvrir un terminal dans le dossier du coffre et de taper lui-même : `PY .claude/skills/newsletter-finance/scripts/newsletter.py mail-configurer`. Le script trouve le serveur de sa boîte, explique comment créer un « mot de passe d'application » (Gmail : validation en 2 étapes puis https://myaccount.google.com/apppasswords) et le range hors du coffre (`~/.alfred/newsletter-mail.env`). S'il te donne un mot de passe dans le chat, dis-lui de ne pas l'écrire ici et ne le note nulle part.
5. `newsletter.py mail-tester` → un mail d'essai. Reçu (regarder aussi les spams) : programme-la à son heure (voir plus bas).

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
