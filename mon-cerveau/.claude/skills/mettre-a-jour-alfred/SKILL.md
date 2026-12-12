---
name: mettre-a-jour-alfred
description: Met Alfred à jour avec la dernière version publiée sur GitHub (skills, scripts, page Alfred) sans toucher aux notes, aux réglages ni aux données de la page. Utiliser pour /mettre-a-jour-alfred ou « mets Alfred à la dernière version ».
---

# Mettre à jour Alfred (le programme, pas le contenu)

1. Lis `alfred/VERSION` (absent = 1.0.0).
2. Dis d'où vient la mise à jour (https://github.com/alfred-051/alfred/archive/refs/heads/main.zip) et attends un « oui ». Télécharge le zip dans un dossier temporaire NEUF, hors de mon-cerveau, et dézippe-le là. Ne lance aucun script venant du zip.
3. Compare avec `mon-cerveau/alfred/VERSION` du zip. Même version : « Tu es à jour », stop.
4. Montre les nouveautés (CHANGELOG.md) et les fichiers qui vont changer. Attends son « oui ».
5. Sauvegarde les fichiers concernés dans `90-archives/maj-alfred-AAAA-MM-JJ/`. Si la personne a modifié un skill, demande avant de l'écraser.
6. Copie SEULEMENT : `.claude/skills/` (sans toucher aux modules installés, listés dans `.claude/alfred/etat.json`), `.claude/hooks/`, `.claude/graphify/*.py`, `.claude/alfred/alfred.py`, `.claude/alfred/catalogue.json`, `alfred/alfred-artefact.html`, `alfred/synchro.md`, `alfred/pilote-auto.md`, `alfred/VERSION`.
   Jamais : `.claude/alfred/etat.json`, `CLAUDE.md`, `.claude/settings.json`, les notes (00 à 90), `alfred/alfred-url.txt`, `alfred/alfred-data.js`.
7. Si `alfred/alfred-url.txt` existe : si l'ancienne page `alfred/mon-alfred.html` avait ses réglages dans son code (version 1.0.0, bloc CONFIG), recopie-les d'abord dans le document `config/page` (format dans `installer-alfred`) avec `etape: 7`. Puis copie le nouveau modèle sur `alfred/mon-alfred.html` et republie à la même adresse (`url`) avec les capacités de `installer-alfred` étape 1. La base (projets, habitudes) est conservée.
8. Si aucune mise à jour automatique n'existe, propose-la en suivant `alfred/pilote-auto.md`. Dis en 3 lignes ce qui est nouveau.
9. Les modules (studio vidéo, newsletter…) se mettent à jour à part : `PY .claude/alfred/alfred.py mettre-a-jour` (montre, puis `--oui` après accord).
