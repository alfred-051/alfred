---
name: tri-inbox
description: Classer les notes de 00-inbox dans les bons dossiers du coffre, après validation de l'utilisateur. Utiliser pour /tri-inbox, "trier l'inbox" ou "classer les captures".
---

# Tri de l'inbox

Économie de tokens : ne lis jamais le coffre entier. Lis seulement les INDEX et les notes de l'inbox.

1. Lis `10-projets/INDEX.md`, `20-domaines/INDEX.md` et `30-ressources/INDEX.md` pour connaître les destinations possibles.
2. Liste les fichiers de `00-inbox/`. S'il est vide, dis-le et arrête.
3. Lis chaque note de l'inbox (elles sont courtes) et propose :
   - une destination : `10-projets/<projet>/`, `20-domaines/`, `30-ressources/`, ou `90-archives/` si l'idée est obsolète ;
   - une raison en une phrase ;
   - si la destination n'existe pas encore, signale-le.
4. Présente toutes les propositions sous forme de tableau (note, destination, raison). Demande une validation globale ou note par note. N'applique rien sans accord explicite.
5. Après validation, pour chaque note :
   - déplace le fichier avec `mv` vers la destination validée. Ne supprime jamais rien ;
   - mets à jour `maj` dans son frontmatter ;
   - ajoute une ligne à l'INDEX du dossier : `- [[nom-de-la-note]] — résumé en une phrase`. Pour un projet, la ligne va dans `10-projets/INDEX.md`.
6. Termine par un résumé : N notes déplacées, N restantes dans l'inbox.

Si tu remarques un doublon ou une note mal rangée, propose-le sans le faire.
