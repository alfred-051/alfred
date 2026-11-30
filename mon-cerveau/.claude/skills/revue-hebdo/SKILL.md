---
name: revue-hebdo
description: Écrire la note hebdomadaire du journal (fait, bloqué, 3 priorités) dans 40-journal à partir de la semaine précédente, des captures et des projets actifs. Utiliser pour /revue-hebdo, "bilan de la semaine" ou "priorités de la semaine".
---

# Revue hebdomadaire

Le journal est uniquement hebdomadaire : une note par semaine, `40-journal/AAAA-Wxx.md`.

1. Date du jour : `date +%F`. Semaine ISO : `date +%G-W%V`. Fichier de sortie : `40-journal/AAAA-Wxx.md`. S'il existe déjà, demande avant de l'écraser.
2. Programme : lis 50-programmes/AAAA-Wxx-programme.txt de la semaine (cases cochées = fait). Journal : lis la note de la semaine précédente (la plus récente de `40-journal/`) et ne garde que ses 3 priorités, pour dire ce qui a été fait ou non. Liste aussi les captures de `00-inbox/` datées de la semaine (noms seulement).
3. Projets : lis `10-projets/INDEX.md`, puis le README des projets dont `statut: actif`. Ne lis que les sections Statut, Prochaine action et Décisions.
4. Écris le bilan :

```markdown
---
type: journal
statut: termine
maj: AAAA-MM-JJ
---

# Revue semaine AAAA-Wxx

## Fait
- ...

## Bloqué
- ...

## 3 priorités
1. ...
2. ...
3. ...
```

   Si une section n'a rien, écris « Rien de noté ». Les priorités viennent des prochaines actions des projets actifs et des points bloqués.
5. Ne modifie ni les notes sources ni les README. Réponds avec le chemin du bilan et les trois priorités.
