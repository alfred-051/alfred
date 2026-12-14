# Versions

## 2.4.0 (14/12/2026)
- Page : case « Noter une idée » sur l'accueil (et outil `noter_idee` dans le chat) ; la mise à jour range les idées dans `00-inbox` et les marque « rangée ». Carte « Programme de la semaine » sur l'accueil. Barre du bas du téléphone sur une seule ligne, quel que soit le nombre d'onglets.
- Programme de la semaine : tableau Actif / Passif (ce qui demande ton temps, ce qui avance sans toi) et bloc « Lancer puis réviser » (tu lances Claude, tu travailles 30 min, tu valides).
- Studio vidéo 1.2.0 : le réalisme 3D par 5 couches (matières, lumière visible, brouillard, reflets, halo/grain/vignette) avec le code, une image par idée avec un fil conducteur visuel, les 6 principes d'animation (chevauchement, anticipation, décalage, flou, composition, easing), un seul gros impact sonore.

## 2.3.0 (13/12/2026)
- Nouveau module **Budget** : un onglet Budget dans la page Alfred, des enveloppes virtuelles sur un seul compte (Sécurité, Projet, Plaisir par défaut, tout se change), dépense notée avec sa raison qui choisit l'enveloppe, argent reçu réparti selon ta règle (Sécurité remise à 50 €, puis 50/50), tableau Reçu / Dépensé, vérification avec le vrai compte, outils `noter_depense` et `noter_rentree` dans le chat. 100 % manuel, aucune donnée bancaire, jamais de conseil.
- Studio vidéo 1.1.0 : le mouvement d'abord (caméra jamais immobile, contrastes d'échelle), la 3D dessin animé dans Remotion au lieu de Blender image par image (recette et pièges dans `references/3d-remotion.md`), la voix envoyée en un seul bloc et mesurée avant le montage (`mesurer_voix.py`), un script juste du premier coup.

## 2.2.0 (13/12/2026)
Corrections relevées pendant un essai d'installation complet :
- Une habitude n'a plus besoin d'un projet (« 20 pompes ») ; les rendez-vous hors projet (dentiste) vont dans l'agenda de la page (`rendezvous`), aussi depuis le chat.
- Le skill d'installation reconnaît les deux noms des outils de pages (`Artifact` / `ArtifactData`, ou `claude-artifacts` : `publish_files`, `db_write`…).
- Pilote automatique : explique l'environnement cloud nécessaire et passe au secours local proprement s'il n'y en a pas.
- Programme : installé un week-end, il couvre la semaine qui commence lundi.
- Hooks : accents lisibles sous Windows, pas d'erreur brute lancés à la main ; `py` essayé avant `python3`. Page : balise de description pour la recherche.
- Newsletter finance 1.4.0 : dit de quelle séance il s'agit (« Séance du vendredi 11 décembre » un dimanche), devises avec la veille et leur variation, une mise en garde n'est plus rangée dans « Ce qui monte ».

## 2.1.0 (13/12/2026)
- Installation plus rapide : un seul grand message explique tout et pose toutes les questions ; on répond en une fois, Alfred ne relance que s'il manque l'essentiel (prénom, un projet et son petit pas), puis installe tout d'un coup.
- Les accords (graphify, Google Agenda) et l'annonce de la mise à jour automatique sont dans ce même message.
- Ce message présente aussi les installations en plus pour le quotidien (studio vidéo, newsletter finance…, tirées du catalogue) : on écrit leur nom dans la même réponse et elles s'installent à la fin. Il rappelle que tout se personnalise, rien n'est figé.
- Le grand message explique qu'Alfred est une plateforme qui rend Claude plus précis et économe, chiffres mesurés à l'appui (99 % de tokens en moins pour retrouver une info, 88 à 94 % pour un module au repos).
- Newsletter finance 1.1.0 : envoi par mail chaque matin à l'heure choisie (`--envoyer`, `mail-configurer`, `mail-tester`) depuis sa propre boîte ; le mot de passe d'application est tapé par l'utilisateur lui-même et rangé hors du coffre (`~/.alfred/newsletter-mail.env`), jamais vu par Claude.
- Newsletter finance 1.2.0 : quand on la choisit, Alfred montre d'abord un vrai numéro du jour (les réglages de base), puis tout ce qui peut se changer (actions, sources, look, heure) en un seul message.
- Newsletter finance 1.3.0 : mise en page de vrai mail (tableaux et styles en ligne, comme Gmail les affiche), claire par défaut (fond blanc, titres bleus) ou sombre, couleurs au choix ; colonne « Veille », flèches ▲▼, taux en points de base ; clôture officielle du jour pour les contrats à terme.

## 2.0.0 (12/12/2026)
- Alfred devient une plateforme de modules à la carte : catalogue (`catalogue.json`) et outil `alfred.py` (catalogue, infos, installer, retirer, etat, mettre-a-jour, accueil), sans dépendance.
- Message d'accueil au premier lancement : mode d'emploi, gestion des tokens, liste des modules à cocher (skill `alfred`).
- Chaque module s'installe depuis GitHub à la demande (zip, sans git), est vérifié avant copie, noté dans un fichier d'état, et se retire proprement (fichiers modifiés rangés dans `90-archives/`).
- Nouveau module **Studio vidéo** : méthode complète + `analyser_compte.py` (médiane, vidéos à 3x), `grille_retention.py` (rétention seconde par seconde), `meta_connexion.py` (connexion API Instagram, stats des Reels, publication après accord ; jeton hors du coffre).
- Nouveau module **Newsletter finance** : marchés et actus sans clé, page HTML archivée chaque jour, programmable (Windows ou cron), jamais de conseil d'achat.
- graphify devient un module externe, installé depuis sa source officielle avec accord.
- `outils/verifier_donnees_perso.py` bloque toute publication contenant des données personnelles ; tests pytest.

## 1.1.0 (30/11/2026)
- La page apparaît dès le début de l'installation et se remplit en direct.
- Chat qui agit : tâches, habitudes, projets, chiffres, dates, couleurs.
- Habitudes avec séries et progression par semaine, image à partager sans info privée.
- Conversation vocale, photos dans le chat, mode holographique 3D.
- Reprise d'une installation interrompue, test final, `/mettre-a-jour-alfred`.
- Voix : la voix Claude est choisie par défaut, la réponse est lue en une fois, plus de repli sur la voix de l'ordinateur.
- Mise à jour automatique chaque soir (en ligne, sinon sur l'ordinateur).
- Guide pour mettre Alfred sur le téléphone.

## 1.0.0 (30/11/2026)
- Première version publique : coffre, 5 commandes, page perso, graphe.
