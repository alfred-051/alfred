---
name: capture
description: Ranger une idée dans 00-inbox du second cerveau, sous forme de note datée. Utiliser pour /capture, "capture cette idée", "note cette idée" ou "ranger une idée".
---

# Capture

Argument : l'idée, en texte libre. Si l'argument est absent, demande-la avant de continuer.

1. Déduis un titre court de l'idée. Le slug est en minuscules, sans accents, avec des tirets (ex. `idee-app-sport`).
2. Nom du fichier : `00-inbox/AAAA-MM-JJ-<slug>.md`, avec la date du jour (fuseau Europe/Paris). Si le nom existe déjà, ajoute `-2`, `-3`, etc.
3. Écris la note :

```markdown
---
type: ressource
statut: actif
maj: AAAA-MM-JJ
---

# <Titre>

<idée, reprise telle que donnée>
```

4. Ne modifie aucun autre fichier. Le tri se fait avec /tri-inbox.
5. Réponds en une ligne : le chemin de la note créée.
