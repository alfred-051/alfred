"""Essai d'installation complet, comme un vrai utilisateur, dans un dossier temporaire :
copie de mon-cerveau, accueil, catalogue, installation des deux modules, usage de leurs scripts installés,
état, retrait. Tout passe par la ligne de commande (sous-processus)."""
import json
import shutil
import subprocess
import sys

from conftest import DEPOT


def lancer(args, cwd):
    r = subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, r.stdout + r.stderr


def test_parcours_complet(tmp_path):
    coffre = tmp_path / "mon-cerveau"
    shutil.copytree(DEPOT / "mon-cerveau", coffre, ignore=shutil.ignore_patterns("__pycache__", "etat.json",
                                                                                   "graphify-out"))
    outil = ".claude/alfred/alfred.py"
    depuis = ["--depuis", str(DEPOT)]

    code, out = lancer([outil, "accueil"], coffre)
    assert code == 0 and "Bienvenue" in out and "[ ] newsletter-finance" in out and "[ ] budget" in out

    code, out = lancer([outil, *depuis, "installer", "studio-video"], coffre)
    assert code == 3 and "CONFIRMATION REQUISE" in out

    for m in ("studio-video", "newsletter-finance", "budget"):
        code, out = lancer([outil, *depuis, "installer", m, "--oui"], coffre)
        assert code == 0, out
        assert (coffre / ".claude/skills" / m / "SKILL.md").exists()

    # Le studio installé marche depuis le coffre
    sv = ".claude/skills/studio-video/scripts"
    code, out = lancer([f"{sv}/grille_retention.py", "creer", "--duree", "5", "--sortie", "videos/r.csv"], coffre)
    assert code == 0, out
    csv = coffre / "videos/r.csv"
    csv.write_text(csv.read_text(encoding="utf-8").replace("1,,", "1,70,").replace("5,,", "5,40,"), encoding="utf-8")
    code, out = lancer([f"{sv}/grille_retention.py", "analyser", "videos/r.csv"], coffre)
    assert code == 0 and "Entonnoir" in out, out
    code, out = lancer([f"{sv}/meta_connexion.py", "guide"], coffre)
    assert code == 0 and "professionnel" in out.lower()

    # La newsletter installée génère un numéro hors ligne
    nls = ".claude/skills/newsletter-finance/scripts/newsletter.py"
    assert lancer([nls, "init"], coffre)[0] == 0
    donnees = {"marches": {"groupes": [{"titre": "Indices", "lignes": [
        {"nom": "CAC 40", "valeur": 8000.0, "variation": 0.5, "source": "Yahoo Finance", "etat": "ok"}]}],
        "erreurs": []}, "actus": {"themes": {}, "erreurs": []}}
    (coffre / "d.json").write_text(json.dumps(donnees), encoding="utf-8")
    code, out = lancer([nls, "generer", "--hors-ligne", "d.json", "--date", "2026-12-12"], coffre)
    assert code == 0, out
    page = (coffre / "newsletter/2026-12-12.html").read_text(encoding="utf-8")
    assert "Pas un conseil en investissement" in page and "CAC 40" in page

    code, out = lancer([outil, "etat"], coffre)
    assert code == 0 and "studio-video 1.1.0" in out and "newsletter-finance 1.4.0" in out and "budget 1.0.0" in out

    for m in ("studio-video", "newsletter-finance", "budget"):
        code, out = lancer([outil, "retirer", m, "--oui"], coffre)
        assert code == 0, out
        assert not (coffre / ".claude/skills" / m).exists()

    code, out = lancer([outil, "etat"], coffre)
    assert "Aucun module installé" in out
    # Les skills de base n'ont pas bougé, et les données de l'utilisateur restent
    assert (coffre / ".claude/skills/alfred/SKILL.md").exists()
    assert (coffre / "newsletter/2026-12-12.html").exists()
    code, out = lancer([outil, "accueil", "--fait"], coffre)
    assert json.loads((coffre / ".claude/alfred/etat.json").read_text(encoding="utf-8"))["accueil"]
