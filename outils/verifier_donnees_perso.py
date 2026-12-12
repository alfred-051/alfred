"""Vérifie qu'aucune donnée personnelle ne part avec le dépôt. À lancer AVANT chaque publication.

    python outils/verifier_donnees_perso.py [dossier]          (par défaut : le dépôt)

Bloque (code 1) s'il trouve : jetons et clés (GitHub, Meta, OpenAI, Anthropic, ElevenLabs, AWS, Google…),
chemins personnels (C:\\Users\\<nom>, /Users/<nom>, /home/<nom>), adresses e-mail, numéros de téléphone,
statistiques chiffrées (vues, abonnés, j'aime…) et les termes de ta liste privée.

Ta liste privée (noms de comptes, prénom, pseudos…) vit HORS du dépôt, une entrée par ligne :
    ~/.alfred/donnees-perso.txt      (ou la variable ALFRED_DONNEES_PERSO)
Exceptions voulues, dans le dépôt : .verifier-ignore
    chemin/glob                      ignore tout le fichier (ex. tests/donnees/*)
    chemin/glob : motif              autorise ce motif dans ce fichier (ex. README.md : instagram.com/macompte)
et, sur une ligne précise, le commentaire « verifier:ok ».
"""
from __future__ import annotations

import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path

EXTENSIONS_TEXTE = {".md", ".txt", ".py", ".json", ".html", ".js", ".ts", ".tsx", ".css", ".yml", ".yaml",
                    ".toml", ".cfg", ".ini", ".sh", ".ps1", ".bat", ".csv", ".xml", ".env", ".svg", ""}
DOSSIERS_IGNORES = {".git", "__pycache__", "node_modules", ".pytest_cache", "graphify-out", ".venv", "venv"}

# (nom, motif). Les motifs génériques visent ce qui ne doit JAMAIS être publié.
REGLES = [
    ("jeton GitHub", r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    ("jeton Meta / Facebook", r"\bEAA[A-Za-z0-9]{40,}"),
    ("clé OpenAI / Anthropic", r"\bsk-(ant-)?[A-Za-z0-9_\-]{20,}"),
    ("clé ElevenLabs", r"\bsk_[a-f0-9]{40,}\b"),
    ("clé AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("clé Google", r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    ("jeton Slack", r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("clé privée", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("secret en clair", r"(?i)\b(api[_-]?key|secret|token|password|mot[_ ]de[_ ]passe|access_token)\b\s*[:=]\s*"
                        r"['\"]?[A-Za-z0-9_\-\.]{16,}"),
    ("chemin personnel Windows", r"(?i)\b[A-Z]:[\\/]+(Users|Utilisateurs)[\\/]+(?!<|\{|%|\$|nom\b|toi\b|Public\b|USERNAME\b)[^\\/\s\"'`]+"),
    ("chemin personnel Mac/Linux", r"(?<![\w.])/(Users|home)/(?!<|\{|\$|nom\b|toi\b|runner\b|user\b)[A-Za-z0-9._\-]+"),
    ("adresse e-mail", r"\b[A-Za-z0-9._%+\-]+@(?!example\.|exemple\.|anthropic\.com|users\.noreply\.github\.com)"
                       r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
    ("téléphone", r"(?<![\d.,])(?:\+33\s?|0)[67](?:[\s.\-]?\d{2}){4}(?![\d])"),
    ("statistique chiffrée", r"(?i)\b\d[\d\s\u202f.,]*\s?(k|m|k€)?\s?(vues|views|abonnés|followers|likes|j'aime|"
                             r"partages|enregistrements|impressions)\b"),
]


def charger_liste_privee() -> list[str]:
    chemin = Path(os.environ.get("ALFRED_DONNEES_PERSO") or Path.home() / ".alfred" / "donnees-perso.txt")
    if not chemin.exists():
        return []
    termes = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#") and len(ligne) >= 3:
            termes.append(ligne)
    return termes


def charger_exceptions(racine: Path) -> tuple[list[str], list[tuple[str, str]]]:
    fichiers, motifs = [], []
    chemin = racine / ".verifier-ignore"
    if chemin.exists():
        for ligne in chemin.read_text(encoding="utf-8").splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            if " : " in ligne:
                g, m = ligne.split(" : ", 1)
                motifs.append((g.strip(), m.strip().lower()))
            else:
                fichiers.append(ligne)
    return fichiers, motifs


def lister_fichiers(racine: Path) -> list[Path]:
    """Les fichiers suivis par git (ce qui sera publié) ; sinon tout le dossier."""
    try:
        r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=racine,
                           capture_output=True, text=True, encoding="utf-8", check=True)
        fichiers = [racine / l for l in r.stdout.splitlines() if l.strip()]
        if fichiers:
            return [f for f in fichiers if f.is_file()]
    except (OSError, subprocess.CalledProcessError):
        pass
    return [p for p in racine.rglob("*") if p.is_file() and not (set(p.relative_to(racine).parts) & DOSSIERS_IGNORES)]


def scanner(racine: Path, termes_prives: list[str] | None = None) -> list[dict]:
    racine = racine.resolve()
    termes_prives = charger_liste_privee() if termes_prives is None else termes_prives
    ignores, autorises = charger_exceptions(racine)
    regles = [(n, re.compile(m)) for n, m in REGLES]
    regles += [(f"terme privé n°{i + 1}", re.compile(r"(?i)(?<!\w)" + re.escape(t) + r"(?!\w)"))
               for i, t in enumerate(termes_prives)]
    trouves = []
    for f in lister_fichiers(racine):
        rel = f.relative_to(racine).as_posix()
        if rel == ".verifier-ignore":  # le fichier d'exceptions est relu à la main, pas scanné
            continue
        if f.suffix.lower() not in EXTENSIONS_TEXTE or any(fnmatch.fnmatch(rel, g) for g in ignores):
            continue
        try:
            texte = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        ok_ici = [m for g, m in autorises if fnmatch.fnmatch(rel, g)]
        for num, ligne in enumerate(texte.splitlines(), 1):
            if "verifier:ok" in ligne:
                continue
            for nom, rx in regles:
                for m in rx.finditer(ligne):
                    extrait = m.group(0)
                    if any(a in ligne.lower() for a in ok_ici):  # exception voulue pour ce fichier
                        continue
                    trouves.append({"fichier": rel, "ligne": num, "regle": nom, "extrait": masquer(nom, extrait)})
    return trouves


def masquer(regle: str, extrait: str) -> str:
    """N'affiche jamais un secret en entier."""
    if regle.startswith(("jeton", "clé", "secret")):
        return extrait[:6] + "…" if len(extrait) > 6 else "…"
    if regle.startswith("terme privé"):
        return extrait[:2] + "…"
    return extrait[:60]


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    racine = Path(argv[0]) if argv else Path(__file__).resolve().parents[1]
    prives = charger_liste_privee()
    trouves = scanner(racine, prives)
    if not prives:
        print("Note : pas de liste privée (~/.alfred/donnees-perso.txt) : seuls les motifs génériques sont vérifiés.")
    if not trouves:
        print("OK : aucune donnée personnelle trouvée. Publication possible.")
        return 0
    print(f"BLOQUÉ : {len(trouves)} élément(s) à retirer avant publication :")
    for t in trouves:
        print(f"  {t['fichier']}:{t['ligne']}  [{t['regle']}]  {t['extrait']}")
    print("\nRetire-les, ou, si c'est voulu, ajoute une exception dans .verifier-ignore.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
