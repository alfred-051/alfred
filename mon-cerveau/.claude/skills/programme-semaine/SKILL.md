---
name: programme-semaine
description: Écrire le programme de la semaine suivante (jour par jour, 3 priorités, révisions avant les contrôles, un créneau pour tester un truc) dans 50-programmes, en .txt lisible sur téléphone. Utiliser pour /programme-semaine, "fais mon programme", "organise ma semaine".
---

# Programme de la semaine

1. Semaine visée : la semaine ISO suivante si on est samedi ou dimanche, sinon la semaine en cours (`date +%G-W%V`). Fichier : `50-programmes/AAAA-Wxx-programme.txt`. S'il existe, demande avant de l'écraser.
2. Lis seulement : la section « Qui je suis » de CLAUDE.md (habitudes), le dernier bilan de 40-journal/ (ses 3 priorités), et la Prochaine action des README de 10-projets/ en statut actif.
3. Demande en une question : « Cette semaine, des contrôles, rendez-vous ou dates limites ? »
4. Écris le programme :
   - en haut : « Mes 3 priorités de la semaine » ;
   - jour par jour : activités fixes, puis 1 à 3 tâches concrètes (jamais floues) ;
   - révisions : J-3 comprendre, J-2 se tester, J-1 revoir ses erreurs ;
   - au plus 2 h de travail perso par jour en semaine ; 1 créneau « tester un truc nouveau » ; du temps libre le week-end ;
   - une case [ ] devant chaque tâche ; le dimanche : « Bilan + programme (30 min) » ;
   - en bas, **Actif / Passif** : deux colonnes par domaine (cours, projets, sport…) : ACTIF = ce qui demande son temps et sa tête, PASSIF = ce qui avance sans lui (Claude, Alfred, tâches planifiées). Le but : voir où part son temps et ce qu'on peut encore confier ;
   - s'il travaille avec Claude sur un projet, propose un bloc **« Lancer puis réviser »** : 5 min pour lancer Claude avec un message tout prêt (« Je révise 30 minutes. Fais … Ne publie rien. Garde tes questions pour la fin. »), 30 min de travail téléphone loin, 10 min pour valider ce que Claude a fait.
5. Si le connecteur Google Agenda est disponible, propose d'y mettre les contrôles et rendez-vous avec un rappel 30 min avant (seulement après accord).
6. Page Alfred en ligne (`alfred/alfred-url.txt`) : écris aussi le document `programmes/actuel` {titre, texte, maj} (voir `alfred/synchro.md`) : il s'affiche sur l'accueil de la page.
7. Réponds avec le chemin du fichier et les 3 priorités.
