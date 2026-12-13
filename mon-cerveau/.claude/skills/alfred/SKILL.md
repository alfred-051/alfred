---
name: alfred
description: Le catalogue des modules d'Alfred - montre le message d'accueil, présente chaque module (ce qu'il fait, ce qu'il installe, son coût en tokens, ses prérequis, sa licence, son auteur), installe ou retire un module à la fois après accord, et dit ce qui est installé. Utiliser pour « catalogue », « modules », « installe <module> », « retire <module> », « qu'est-ce qui est installé », « mets mes modules à jour », ou quand le démarrage signale que l'accueil n'a pas encore été montré.
---

# Alfred : les modules à la carte

Outil : `PY .claude/alfred/alfred.py <commande>` (PY = la commande Python qui marche ici : `python`, `py` ou `python3`). Lance-le depuis le dossier du coffre. Bibliothèque standard seulement.

| Commande | Effet |
|---|---|
| `accueil` | message d'accueil + liste des modules à cocher |
| `catalogue` | tous les modules, installés ou non |
| `infos <id>` | ce qu'il fait, installe, coûte, prérequis, licence, auteur, source |
| `installer <id>` | montre le plan (code 3) ; avec `--oui` installe |
| `retirer <id>` | montre le plan (code 3) ; avec `--oui` retire |
| `etat` | modules installés, versions, coût au repos |
| `mettre-a-jour [<id>]` | nouvelles versions ; avec `--oui` les installe |

## Premier lancement (le démarrage dit « accueil Alfred à montrer »)
Si l'installation vient de présenter les installations en plus (réponse dans `alfred/installation-reponses.md`), ne remontre pas l'accueil : installe ce qui a été choisi, puis `accueil --fait`.
1. Lance `accueil` et recopie le texte tel quel (pas de résumé : c'est le mode d'emploi).
2. La personne coche ce qu'elle veut. Pour chaque module choisi, UN À LA FOIS : `infos <id>`, résume en 2 lignes (ce qu'il fait, coût, prérequis manquants), demande « je l'installe ? ».
3. Sur un oui : `installer <id> --oui`. Dis le premier pas affiché.
4. Quand elle a fini de choisir (même rien) : `accueil --fait`.

## Règles
- Jamais `--oui` sans un oui explicite de la personne pour CE module et CETTE action.
- Module externe (autre auteur) : dis-le clairement, donne son lien officiel ; Alfred ne copie jamais son code, il l'installe depuis sa source.
- Prérequis manquant : donne la commande affichée, ne l'installe que si elle le demande.
- Une erreur : explique-la en une phrase simple et propose la solution.
- Retirer ne perd rien : les fichiers modifiés vont dans `90-archives/modules-retires/`.
