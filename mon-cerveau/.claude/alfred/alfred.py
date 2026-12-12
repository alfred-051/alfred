"""Alfred : la plateforme de modules à la carte.

Usage (depuis le dossier mon-cerveau) :
    python .claude/alfred/alfred.py catalogue
    python .claude/alfred/alfred.py infos <module>
    python .claude/alfred/alfred.py installer <module> [--oui]
    python .claude/alfred/alfred.py retirer <module> [--oui]
    python .claude/alfred/alfred.py etat
    python .claude/alfred/alfred.py mettre-a-jour [<module>] [--oui]
    python .claude/alfred/alfred.py accueil [--fait]

Sans --oui, installer / retirer / mettre-a-jour montrent seulement ce qui va se passer
(code de sortie 3) : Claude demande l'accord, puis relance avec --oui.

Options communes :
    --racine <dossier>   dossier mon-cerveau (par défaut : deux niveaux au-dessus de ce fichier)
    --depuis <chemin>    copie locale du dépôt (dossier ou .zip) au lieu de GitHub
Variables : ALFRED_DEPUIS (comme --depuis), GITHUB_TOKEN (dépôt privé, jamais affiché).

Bibliothèque standard seulement : rien à installer pour s'en servir.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ICI = Path(__file__).resolve().parent
CODE_CONFIRMATION = 3
TAILLE_MAX_ZIP = 60 * 1024 * 1024  # 60 Mo : un module n'a rien à faire au-delà
NOM_ETAT = "etat.json"


class ErreurAlfred(Exception):
    """Erreur expliquée simplement à l'utilisateur."""


# ---------------------------------------------------------------- utilitaires

def sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def aujourd_hui() -> str:
    return _dt.date.today().isoformat()


def version_tuple(v: str) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v or "0"))


def estimer_tokens(texte: str) -> int:
    """Estimation grossière : ~4 caractères par token (français compris)."""
    return max(1, round(len(texte) / 4))


def lire_frontmatter(texte: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", texte, re.S)
    if not m:
        return {}
    meta = {}
    for ligne in m.group(1).splitlines():
        if ":" in ligne and not ligne.startswith(" "):
            cle, val = ligne.split(":", 1)
            meta[cle.strip()] = val.strip().strip('"').strip("'")
    return meta


def tokens_skill(dossier: Path) -> dict:
    """Coût d'un skill : la description est lue à chaque session (repos),
    le reste de SKILL.md seulement quand le skill sert (usage)."""
    skill = dossier / "SKILL.md"
    if not skill.exists():
        return {"repos": 0, "usage": 0}
    texte = skill.read_text(encoding="utf-8")
    meta = lire_frontmatter(texte)
    repos = estimer_tokens(meta.get("name", "") + meta.get("description", ""))
    return {"repos": repos, "usage": estimer_tokens(texte)}


def taille_ko(dossier: Path) -> int:
    total = sum(p.stat().st_size for p in dossier.rglob("*") if p.is_file())
    return max(1, round(total / 1024))


# ---------------------------------------------------------------- plateforme

class Alfred:
    def __init__(self, racine: Path, depuis: str | None = None, sortie=None):
        self.racine = Path(racine).resolve()
        self.dossier_alfred = self.racine / ".claude" / "alfred"
        self.dossier_skills = self.racine / ".claude" / "skills"
        self.depuis = depuis or os.environ.get("ALFRED_DEPUIS")
        self.out = sortie or sys.stdout
        self._zip_cache: dict[str, bytes] = {}

    # -- affichage
    def dire(self, texte: str = "") -> None:
        print(texte, file=self.out)

    # -- catalogue et état
    def catalogue(self) -> dict:
        chemin = self.dossier_alfred / "catalogue.json"
        if not chemin.exists():
            raise ErreurAlfred(f"Catalogue introuvable : {chemin}")
        return json.loads(chemin.read_text(encoding="utf-8"))

    def module(self, ident: str) -> dict:
        for m in self.catalogue()["modules"]:
            if m["id"] == ident:
                return m
        ids = ", ".join(m["id"] for m in self.catalogue()["modules"])
        raise ErreurAlfred(f"Module inconnu : « {ident} ». Modules disponibles : {ids}.")

    def etat(self) -> dict:
        chemin = self.dossier_alfred / NOM_ETAT
        if chemin.exists():
            return json.loads(chemin.read_text(encoding="utf-8"))
        return {"modules": {}}

    def sauver_etat(self, etat: dict) -> None:
        self.dossier_alfred.mkdir(parents=True, exist_ok=True)
        chemin = self.dossier_alfred / NOM_ETAT
        tmp = chemin.with_suffix(".tmp")
        tmp.write_text(json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(chemin)

    def est_installe(self, m: dict) -> bool:
        return m["type"] == "base" or m["id"] in self.etat()["modules"]

    # -- prérequis
    @staticmethod
    def prerequis_ok(p: dict) -> bool:
        if "commande" in p:
            return shutil.which(p["commande"]) is not None
        if "module_python" in p:
            import importlib.util
            return importlib.util.find_spec(p["module_python"]) is not None
        return True

    def lignes_prerequis(self, m: dict) -> list[str]:
        lignes = []
        for p in m.get("prerequis", []):
            verifiable = "commande" in p or "module_python" in p
            ok = verifiable and self.prerequis_ok(p)
            if not verifiable:
                etiquette = "à faire toi-même" + (", optionnel" if p.get("optionnel") else "")
            else:
                etiquette = "ok" if ok else ("optionnel, absent" if p.get("optionnel") else "MANQUANT")
            ligne = f"  - {p['nom']} [{etiquette}] : {p.get('pourquoi', '')}".rstrip(" :")
            if not ok:
                if "pip" in p:
                    ligne += f"\n      installation : {sys.executable} -m pip install {p['pip']}"
                elif "aide" in p:
                    ligne += f"\n      installation : {p['aide']}"
            lignes.append(ligne)
        return lignes

    # -- téléchargement
    def _url_zip(self, depot: str, ref: str) -> tuple[str, dict]:
        jeton = os.environ.get("GITHUB_TOKEN")
        if jeton:  # dépôt privé : l'API GitHub accepte le jeton
            return (f"https://api.github.com/repos/{depot}/zipball/{ref}",
                    {"Authorization": f"Bearer {jeton}", "Accept": "application/vnd.github+json"})
        return f"https://codeload.github.com/{depot}/zip/refs/heads/{ref}", {}

    def telecharger_zip(self, depot: str, ref: str) -> bytes:
        cle = f"{depot}@{ref}"
        if cle in self._zip_cache:
            return self._zip_cache[cle]
        url, entetes = self._url_zip(depot, ref)
        entetes["User-Agent"] = "alfred-modules"
        req = urllib.request.Request(url, headers=entetes)
        try:
            with urllib.request.urlopen(req, timeout=60) as rep:
                donnees = rep.read(TAILLE_MAX_ZIP + 1)
        except Exception as e:  # réseau, 404 (dépôt privé sans jeton)…
            raise ErreurAlfred(
                f"Téléchargement impossible depuis GitHub ({depot}, branche {ref}) : {e}. "
                "Vérifie ta connexion. Si le dépôt est privé, il faut GITHUB_TOKEN."
            ) from None
        if len(donnees) > TAILLE_MAX_ZIP:
            raise ErreurAlfred("Archive trop grosse : installation annulée par sécurité.")
        self._zip_cache[cle] = donnees
        return donnees

    def extraire_dossier(self, source: dict, destination: Path) -> Path:
        """Copie le sous-dossier `source['dossier']` du dépôt dans destination.
        Source : --depuis (dossier ou zip local) sinon le zip GitHub."""
        sous_dossier = PurePosixPath(source.get("dossier", ""))
        if self.depuis and Path(self.depuis).is_dir():
            origine = Path(self.depuis) / Path(*sous_dossier.parts)
            if not origine.is_dir():
                raise ErreurAlfred(f"Dossier absent de la copie locale : {sous_dossier}")
            shutil.copytree(origine, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            return destination
        if self.depuis:
            donnees = Path(self.depuis).read_bytes()
        else:
            donnees = self.telecharger_zip(source["depot"], source.get("ref", "main"))
        destination.mkdir(parents=True, exist_ok=True)
        trouve = False
        with zipfile.ZipFile(io.BytesIO(donnees)) as z:
            total = 0
            for info in z.infolist():
                parties = PurePosixPath(info.filename).parts
                if not parties:
                    continue
                # Les zips GitHub ont un dossier racine « depot-ref/ » : on l'ignore.
                relatif = PurePosixPath(*parties[1:]) if len(parties) > 1 else PurePosixPath()
                try:
                    interne = relatif.relative_to(sous_dossier) if str(sous_dossier) not in ("", ".") else relatif
                except ValueError:
                    continue
                if info.is_dir() or str(interne) in ("", "."):
                    continue
                if interne.is_absolute() or ".." in interne.parts or "__pycache__" in interne.parts:
                    raise ErreurAlfred(f"Chemin suspect dans l'archive : {info.filename}. Installation annulée.")
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ErreurAlfred(f"Lien symbolique refusé dans l'archive : {info.filename}.")
                total += info.file_size
                if total > TAILLE_MAX_ZIP:
                    raise ErreurAlfred("Module trop gros : installation annulée par sécurité.")
                cible = destination.joinpath(*interne.parts)
                cible.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, open(cible, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                trouve = True
        if not trouve:
            raise ErreurAlfred(f"Le dossier {sous_dossier} est absent de l'archive téléchargée.")
        return destination

    def verifier_module(self, m: dict, dossier: Path) -> dict:
        manifeste = dossier / "module.json"
        if not manifeste.exists():
            raise ErreurAlfred(f"module.json manquant : ce n'est pas un module Alfred ({m['id']}).")
        info = json.loads(manifeste.read_text(encoding="utf-8"))
        if info.get("id") != m["id"]:
            raise ErreurAlfred(f"Le module téléchargé s'appelle « {info.get('id')} », pas « {m['id']} ».")
        skill = dossier / "SKILL.md"
        if not skill.exists():
            raise ErreurAlfred("SKILL.md manquant dans le module.")
        meta = lire_frontmatter(skill.read_text(encoding="utf-8"))
        if meta.get("name") != m["id"] or not meta.get("description"):
            raise ErreurAlfred("SKILL.md invalide (name ou description manquant).")
        return info

    # -- commandes
    def cmd_catalogue(self) -> int:
        cat = self.catalogue()
        self.dire(f"Catalogue Alfred (version {cat.get('version', '?')}) — un module à la fois, sur demande.\n")
        for m in cat["modules"]:
            case = "[x]" if self.est_installe(m) else "[ ]"
            tok = m.get("tokens", {})
            if m["type"] == "base":
                cout = "inclus"
            elif not tok.get("repos") and not tok.get("usage"):
                cout = "0 token par session (outil en ligne de commande, aucun skill chargé)"
            else:
                cout = f"~{tok.get('repos', '?')} tokens au repos, ~{tok.get('usage', '?')} à l'usage"
            externe = " (externe)" if m["type"] == "externe" else ""
            self.dire(f"{case} {m['id']:<20} {m['nom']}{externe}")
            self.dire(f"      {m['resume']}")
            self.dire(f"      {cout} · {m['licence']} · {m['auteur']}")
        self.dire("\nDétail : alfred.py infos <module>   ·   Installer : alfred.py installer <module>")
        return 0

    def cmd_infos(self, ident: str) -> int:
        m = self.module(ident)
        self.dire(f"{m['nom']}  ({m['id']}, version {m['version']})")
        self.dire(f"Type : {m['type']}" + (" — installé" if self.est_installe(m) else " — pas installé"))
        self.dire(f"\n{m['description']}\n")
        if m.get("installe"):
            self.dire("Ce qu'il installe :")
            for ligne in m["installe"]:
                self.dire(f"  - {ligne}")
        tok = m.get("tokens", {})
        if m["type"] != "base":
            self.dire(f"\nCoût en tokens : ~{tok.get('repos', '?')} à chaque session (sa description seule), "
                      f"~{tok.get('usage', '?')} quand il sert (son contenu est chargé à la demande).")
        if m.get("taille_ko"):
            self.dire(f"Taille : ~{m['taille_ko']} Ko")
        if m.get("prerequis"):
            self.dire("\nPrérequis :")
            for ligne in self.lignes_prerequis(m):
                self.dire(ligne)
        self.dire(f"\nAuteur : {m['auteur']} · Licence : {m['licence']}")
        if m.get("lien"):
            self.dire(f"Source officielle : {m['lien']}")
        if m["type"] == "externe":
            self.dire("Module d'un autre auteur : Alfred ne le copie pas, il l'installe depuis sa source officielle, "
                      "seulement avec ton accord.")
            for c in m["source"].get("installer", []):
                self.dire(f"  commande : {' '.join(self._commande(c))}")
        return 0

    def _commande(self, c: list[str]) -> list[str]:
        return [sys.executable if x == "{python}" else x for x in c]

    def cmd_installer(self, ident: str, oui: bool, forcer: bool = False) -> int:
        m = self.module(ident)
        if m["type"] == "base":
            self.dire(f"« {m['nom']} » fait partie de la base d'Alfred : il est déjà là.")
            return 0
        etat = self.etat()
        if ident in etat["modules"] and not forcer:
            self.dire(f"« {m['nom']} » est déjà installé (version {etat['modules'][ident]['version']}). "
                      "Pour une nouvelle version : alfred.py mettre-a-jour.")
            return 0
        manquants = [p for p in m.get("prerequis", []) if not p.get("optionnel") and not self.prerequis_ok(p)]
        if not oui:
            self.dire(f"Installer « {m['nom']} » (version {m['version']}) :")
            if m["type"] == "externe":
                self.dire(f"  module d'un autre auteur ({m['auteur']}), depuis sa source officielle : {m['lien']}")
                for c in m["source"].get("installer", []):
                    self.dire(f"  lancera : {' '.join(self._commande(c))}")
            else:
                src = m["source"]
                origine = self.depuis or f"github.com/{src['depot']} (branche {src.get('ref', 'main')})"
                self.dire(f"  depuis {origine}, dossier {src['dossier']}")
                self.dire(f"  vers .claude/skills/{ident}/")
            for ligne in m.get("installe", []):
                self.dire(f"  - {ligne}")
            if m.get("prerequis"):
                self.dire("  Prérequis :")
                for ligne in self.lignes_prerequis(m):
                    self.dire("  " + ligne)
            self.dire("\nCONFIRMATION REQUISE : demande l'accord de l'utilisateur, puis relance avec --oui.")
            return CODE_CONFIRMATION
        if m["type"] == "externe":
            return self._installer_externe(m, etat)
        cible = self.dossier_skills / ident
        if cible.exists() and ident not in etat["modules"]:
            raise ErreurAlfred(f"Un dossier .claude/skills/{ident}/ existe déjà et n'a pas été installé par Alfred. "
                               "Renomme-le ou déplace-le dans 90-archives/, puis recommence.")
        with tempfile.TemporaryDirectory(prefix="alfred-") as tmp:
            dossier = self.extraire_dossier(m["source"], Path(tmp) / ident)
            info = self.verifier_module(m, dossier)
            if cible.exists():  # réinstallation / mise à jour : tes fichiers modifiés vont aux archives
                garde = self._supprimer_installes(etat["modules"][ident])
                if garde:
                    self.dire(f"Tes fichiers modifiés sont gardés dans {garde.relative_to(self.racine).as_posix()}/")
            shutil.copytree(dossier, cible, dirs_exist_ok=True)
        fichiers = {p.relative_to(cible).as_posix(): sha256(p) for p in sorted(cible.rglob("*")) if p.is_file()}
        etat["modules"][ident] = {
            "version": info.get("version", m["version"]),
            "installe_le": aujourd_hui(),
            "source": self.depuis or f"{m['source']['depot']}@{m['source'].get('ref', 'main')}",
            "dossier": f".claude/skills/{ident}",
            "fichiers": fichiers,
        }
        self.sauver_etat(etat)
        self.dire(f"« {m['nom']} » installé dans .claude/skills/{ident}/ ({len(fichiers)} fichiers).")
        if manquants:
            self.dire("Il manque encore :")
            for ligne in self.lignes_prerequis(m):
                if "MANQUANT" in ligne:
                    self.dire(ligne)
        if m.get("premier_pas"):
            self.dire(f"Premier pas : {m['premier_pas']}")
        return 0

    def _lancer(self, commande: list[str]) -> None:
        cmd = self._commande(commande)
        self.dire(f"  > {' '.join(cmd)}")
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            fin = (r.stderr or r.stdout).strip().splitlines()[-3:]
            raise ErreurAlfred(f"La commande a échoué ({' '.join(cmd)}) : {' / '.join(fin)}")

    def _installer_externe(self, m: dict, etat: dict) -> int:
        self.dire(f"Installation de « {m['nom']} » depuis sa source officielle ({m['lien']}) :")
        for c in m["source"].get("installer", []):
            self._lancer(c)
        etat["modules"][m["id"]] = {"version": m["version"], "installe_le": aujourd_hui(),
                                    "source": m["lien"], "externe": True, "fichiers": {}}
        self.sauver_etat(etat)
        self.dire(f"« {m['nom']} » installé.")
        if m.get("premier_pas"):
            self.dire(f"Premier pas : {m['premier_pas']}")
        return 0

    def _archiver(self, chemin: Path, nom: str) -> Path:
        base = self.racine / "90-archives" / "modules-retires"
        base.mkdir(parents=True, exist_ok=True)
        dest = base / f"{nom}-{aujourd_hui()}"
        i = 2
        while dest.exists():
            dest = base / f"{nom}-{aujourd_hui()}-{i}"
            i += 1
        shutil.move(str(chemin), str(dest))
        return dest

    def cmd_retirer(self, ident: str, oui: bool) -> int:
        m = self.module(ident)
        if m["type"] == "base":
            raise ErreurAlfred(f"« {m['nom']} » est la base d'Alfred : il ne se retire pas.")
        etat = self.etat()
        if ident not in etat["modules"]:
            self.dire(f"« {m['nom']} » n'est pas installé.")
            return 0
        info = etat["modules"][ident]
        if not oui:
            self.dire(f"Retirer « {m['nom']} » :")
            if info.get("externe"):
                for c in m["source"].get("retirer", []):
                    self.dire(f"  lancera : {' '.join(self._commande(c))}")
            else:
                modifies = self._fichiers_modifies(info)
                self.dire(f"  supprime .claude/skills/{ident}/ ({len(info['fichiers'])} fichiers installés par Alfred)")
                if modifies:
                    self.dire(f"  {len(modifies)} fichier(s) modifié(s) ou ajouté(s) par toi seront rangés dans "
                              "90-archives/modules-retires/ (rien n'est perdu)")
            self.dire("\nCONFIRMATION REQUISE : demande l'accord de l'utilisateur, puis relance avec --oui.")
            return CODE_CONFIRMATION
        if info.get("externe"):
            for c in m["source"].get("retirer", []):
                self._lancer(c)
        else:
            garde = self._supprimer_installes(info)
            if garde:
                self.dire(f"Tes fichiers modifiés sont gardés dans {garde.relative_to(self.racine).as_posix()}/")
        del etat["modules"][ident]
        self.sauver_etat(etat)
        self.dire(f"« {m['nom']} » retiré.")
        return 0

    def _fichiers_modifies(self, info: dict) -> list[str]:
        dossier = self.racine / info["dossier"]
        if not dossier.exists():
            return []
        res = []
        for p in dossier.rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            rel = p.relative_to(dossier).as_posix()
            if rel not in info["fichiers"] or sha256(p) != info["fichiers"][rel]:
                res.append(rel)
        return sorted(res)

    def _supprimer_installes(self, info: dict) -> Path | None:
        """Supprime les fichiers installés intacts ; range le reste dans les archives."""
        dossier = self.racine / info["dossier"]
        if not dossier.exists():
            return None
        for cache in list(dossier.rglob("__pycache__")):
            shutil.rmtree(cache, ignore_errors=True)
        for rel, empreinte in info["fichiers"].items():
            p = dossier / rel
            if p.is_file() and sha256(p) == empreinte:
                p.unlink()
        for d in sorted((d for d in dossier.rglob("*") if d.is_dir()), key=lambda x: len(x.parts), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()
        if dossier.exists() and not any(dossier.iterdir()):
            dossier.rmdir()
            return None
        if dossier.exists():
            return self._archiver(dossier, dossier.name)
        return None

    def cmd_etat(self) -> int:
        etat = self.etat()
        cat = {m["id"]: m for m in self.catalogue()["modules"]}
        self.dire("Modules de base : " + ", ".join(m["nom"] for m in cat.values() if m["type"] == "base"))
        if not etat["modules"]:
            self.dire("Aucun module installé. Voir : alfred.py catalogue")
            return 0
        total = 0
        self.dire("Modules installés :")
        for ident, info in sorted(etat["modules"].items()):
            m = cat.get(ident)
            ligne = f"  - {ident} {info['version']} (installé le {info['installe_le']})"
            if m and version_tuple(m["version"]) > version_tuple(info["version"]):
                ligne += f" → version {m['version']} disponible"
            if not info.get("externe"):
                dossier = self.racine / info["dossier"]
                if not dossier.exists():
                    ligne += " [DOSSIER ABSENT]"
                else:
                    t = tokens_skill(dossier)
                    total += t["repos"]
                    ligne += f" · ~{t['repos']} tokens au repos"
                    modifies = self._fichiers_modifies(info)
                    if modifies:
                        ligne += f" · {len(modifies)} fichier(s) modifié(s) par toi"
            elif m:
                total += m.get("tokens", {}).get("repos", 0)
            self.dire(ligne)
        self.dire(f"Coût total au repos des modules : ~{total} tokens par session.")
        return 0

    def _catalogue_distant(self) -> dict | None:
        cat = self.catalogue()
        src = cat.get("source_catalogue")
        if not src:
            return None
        with tempfile.TemporaryDirectory(prefix="alfred-cat-") as tmp:
            dossier = self.extraire_dossier(src, Path(tmp) / "cat")
            chemin = dossier / "catalogue.json"
            if not chemin.exists():
                return None
            return json.loads(chemin.read_text(encoding="utf-8"))

    def cmd_mettre_a_jour(self, ident: str | None, oui: bool) -> int:
        try:
            distant = self._catalogue_distant()
        except ErreurAlfred as e:
            self.dire(f"Catalogue en ligne indisponible ({e}) : je compare avec le catalogue local.")
            distant = None
        local = self.catalogue()
        if distant and version_tuple(distant.get("version", "0")) >= version_tuple(local.get("version", "0")):
            if distant != local:
                if not oui:
                    self.dire(f"Nouveau catalogue disponible (version {distant.get('version')}).")
                else:
                    (self.dossier_alfred / "catalogue.json").write_text(
                        json.dumps(distant, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    self.dire(f"Catalogue mis à jour (version {distant.get('version')}).")
        cat = {m["id"]: m for m in (distant or local)["modules"]}
        etat = self.etat()
        cibles = [ident] if ident else sorted(etat["modules"])
        a_faire = []
        for i in cibles:
            if i not in etat["modules"]:
                raise ErreurAlfred(f"« {i} » n'est pas installé.")
            m = cat.get(i)
            if m and version_tuple(m["version"]) > version_tuple(etat["modules"][i]["version"]):
                a_faire.append(m)
        if not a_faire:
            self.dire("Tous tes modules sont à jour.")
            return 0
        for m in a_faire:
            self.dire(f"  - {m['id']} : {etat['modules'][m['id']]['version']} → {m['version']}")
        if not oui:
            self.dire("Tes fichiers modifiés seront rangés dans 90-archives/modules-retires/ avant la mise à jour.")
            self.dire("\nCONFIRMATION REQUISE : demande l'accord de l'utilisateur, puis relance avec --oui.")
            return CODE_CONFIRMATION
        for m in a_faire:
            info = self.etat()["modules"][m["id"]]
            if info.get("externe"):
                self._installer_externe(m, self.etat())
                continue
            self.cmd_installer(m["id"], oui=True, forcer=True)
        return 0

    def cmd_accueil(self, fait: bool) -> int:
        etat = self.etat()
        if fait:
            etat["accueil"] = aujourd_hui()
            self.sauver_etat(etat)
            self.dire("Accueil noté : il ne sera plus proposé.")
            return 0
        cat = self.catalogue()
        self.dire(ACCUEIL)
        for m in cat["modules"]:
            case = "[x]" if self.est_installe(m) else "[ ]"
            repos = m.get("tokens", {}).get("repos", "?")
            if m["type"] == "base":
                cout = "inclus"
            elif repos == 0:
                cout = "0 token par session"
            else:
                cout = f"~{repos} tokens par session"
            ext = ", autre auteur" if m["type"] == "externe" else ""
            self.dire(f"  {case} {m['id']} — {m['resume']} ({cout}{ext})")
        self.dire(ACCUEIL_FIN)
        return 0


ACCUEIL = """\
Bienvenue dans Alfred.

Comment t'en servir : parle-moi normalement (« range cette idée », « prépare ma semaine »).
Les commandes utiles : /capture, /tri-inbox, /revue-hebdo, /programme-semaine, /mettre-a-jour-alfred.

Les tokens, en 3 phrases :
- Chaque message utilise ton forfait Claude ; plus je lis de texte, plus ça coûte.
- Un module installé mais pas utilisé ne coûte presque rien : je ne lis que sa description (quelques dizaines de tokens).
- Son contenu n'est chargé que quand tu en as besoin. Donc installe ce qui te sert, retire le reste.

Les modules (coche ce que tu veux, un à la fois ; tu pourras changer d'avis) :"""

ACCUEIL_FIN = """
Pour chacun : « infos <module> » te dit ce qu'il fait, ce qu'il installe, ce qu'il coûte et qui l'a écrit.
Réponds par exemple : « installe studio-video ». Rien n'est installé sans ton accord.
Pour retirer un module : « retire <module> » (tes fichiers modifiés sont rangés dans 90-archives/)."""


# ---------------------------------------------------------------- entrée

def analyser_arguments(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="alfred.py", description="Alfred : modules à la carte.")
    p.add_argument("--racine", default=os.environ.get("ALFRED_RACINE") or str(ICI.parents[1]))
    p.add_argument("--depuis", default=None)
    sous = p.add_subparsers(dest="commande", required=True)
    sous.add_parser("catalogue")
    s = sous.add_parser("infos"); s.add_argument("module")
    s = sous.add_parser("installer"); s.add_argument("module"); s.add_argument("--oui", action="store_true")
    s.add_argument("--forcer", action="store_true")
    s = sous.add_parser("retirer"); s.add_argument("module"); s.add_argument("--oui", action="store_true")
    sous.add_parser("etat")
    s = sous.add_parser("mettre-a-jour"); s.add_argument("module", nargs="?"); s.add_argument("--oui", action="store_true")
    s = sous.add_parser("accueil"); s.add_argument("--fait", action="store_true")
    s = sous.add_parser("calculer-tokens"); s.add_argument("dossier")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = analyser_arguments(sys.argv[1:] if argv is None else argv)
    alf = Alfred(Path(a.racine), depuis=a.depuis)
    try:
        if a.commande == "catalogue":
            return alf.cmd_catalogue()
        if a.commande == "infos":
            return alf.cmd_infos(a.module)
        if a.commande == "installer":
            return alf.cmd_installer(a.module, a.oui, a.forcer)
        if a.commande == "retirer":
            return alf.cmd_retirer(a.module, a.oui)
        if a.commande == "etat":
            return alf.cmd_etat()
        if a.commande == "mettre-a-jour":
            return alf.cmd_mettre_a_jour(a.module, a.oui)
        if a.commande == "accueil":
            return alf.cmd_accueil(a.fait)
        if a.commande == "calculer-tokens":
            d = Path(a.dossier)
            print(json.dumps({**tokens_skill(d), "taille_ko": taille_ko(d)}))
            return 0
    except ErreurAlfred as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
