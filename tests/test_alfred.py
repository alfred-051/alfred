"""Tests de la plateforme : catalogue, installer, retirer, état, mise à jour, sécurité des archives."""
import io
import json
import shutil
import zipfile
from pathlib import Path

import pytest

from conftest import DEPOT

CHAMPS = {"id", "nom", "type", "version", "resume", "description", "auteur", "licence", "tokens"}


def plateforme(alfred_mod, coffre, depuis=DEPOT):
    sortie = io.StringIO()
    return alfred_mod.Alfred(coffre, depuis=str(depuis) if depuis else None, sortie=sortie), sortie


# ---------------------------------------------------------------- catalogue

def test_catalogue_complet_et_coherent(alfred_mod):
    cat = json.loads((DEPOT / "mon-cerveau/.claude/alfred/catalogue.json").read_text(encoding="utf-8"))
    ids = [m["id"] for m in cat["modules"]]
    assert len(ids) == len(set(ids))
    for m in cat["modules"]:
        assert CHAMPS <= m.keys(), m["id"]
        assert m["type"] in ("base", "module", "externe")
        if m["type"] == "module":
            dossier = DEPOT / m["source"]["dossier"]
            manifeste = json.loads((dossier / "module.json").read_text(encoding="utf-8"))
            assert manifeste["id"] == m["id"] and manifeste["version"] == m["version"]
            reel = alfred_mod.tokens_skill(dossier)
            # Le coût annoncé doit rester honnête (±25 %).
            assert abs(reel["repos"] - m["tokens"]["repos"]) <= 0.25 * reel["repos"] + 5, m["id"]
            assert abs(reel["usage"] - m["tokens"]["usage"]) <= 0.25 * reel["usage"] + 5, m["id"]
        if m["type"] == "externe":
            assert m["lien"].startswith("https://") and m["source"]["installer"] and m["source"]["retirer"]
            assert "dossier" not in m["source"]  # jamais de copie du code d'un autre auteur


def test_modules_sans_donnees_perso_dans_les_skills():
    for skill in (DEPOT / "modules").glob("*/SKILL.md"):
        texte = skill.read_text(encoding="utf-8").lower()
        assert "c:\\users" not in texte and "/users/" not in texte


def test_commande_catalogue_et_infos(alfred_mod, coffre):
    alf, out = plateforme(alfred_mod, coffre)
    assert alf.cmd_catalogue() == 0
    texte = out.getvalue()
    assert "[x] coffre" in texte and "[ ] studio-video" in texte and "(externe)" in texte
    out.truncate(0)
    alf.cmd_infos("graphify")
    assert "Graphify-Labs/graphify" in out.getvalue() and "ne le copie pas" in out.getvalue()
    out.truncate(0)
    alf.cmd_infos("studio-video")
    assert "Compte Instagram pro + app Meta [à faire toi-même, optionnel]" in out.getvalue()


def test_module_inconnu(alfred_mod, coffre):
    alf, _ = plateforme(alfred_mod, coffre)
    with pytest.raises(alfred_mod.ErreurAlfred, match="Module inconnu"):
        alf.cmd_infos("nimporte")


# ---------------------------------------------------------------- installer / retirer

def test_installer_demande_confirmation(alfred_mod, coffre):
    alf, out = plateforme(alfred_mod, coffre)
    assert alf.cmd_installer("newsletter-finance", oui=False) == alfred_mod.CODE_CONFIRMATION
    assert "CONFIRMATION REQUISE" in out.getvalue()
    assert not (coffre / ".claude/skills/newsletter-finance").exists()


def test_installer_puis_retirer_proprement(alfred_mod, coffre):
    alf, _ = plateforme(alfred_mod, coffre)
    assert alf.cmd_installer("newsletter-finance", oui=True) == 0
    dossier = coffre / ".claude/skills/newsletter-finance"
    assert (dossier / "SKILL.md").exists() and (dossier / "scripts/newsletter.py").exists()
    etat = alf.etat()["modules"]["newsletter-finance"]
    assert etat["version"] == "1.1.0" and "scripts/newsletter.py" in etat["fichiers"]
    (dossier / "scripts" / "__pycache__").mkdir()
    (dossier / "scripts" / "__pycache__" / "x.pyc").write_bytes(b"0")
    assert alf.cmd_retirer("newsletter-finance", oui=True) == 0
    assert not dossier.exists()
    assert "newsletter-finance" not in alf.etat()["modules"]
    assert not list((coffre / "90-archives").rglob("*.md"))  # rien de modifié : rien d'archivé


def test_retirer_garde_les_fichiers_modifies(alfred_mod, coffre):
    alf, out = plateforme(alfred_mod, coffre)
    alf.cmd_installer("studio-video", oui=True)
    skill = coffre / ".claude/skills/studio-video/SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8") + "\n- ma règle perso\n", encoding="utf-8")
    (coffre / ".claude/skills/studio-video/mes-notes.txt").write_text("à moi", encoding="utf-8")
    alf.cmd_retirer("studio-video", oui=True)
    assert not (coffre / ".claude/skills/studio-video").exists()
    gardes = list((coffre / "90-archives/modules-retires").iterdir())
    assert len(gardes) == 1
    assert (gardes[0] / "SKILL.md").exists() and (gardes[0] / "mes-notes.txt").exists()
    assert not (gardes[0] / "scripts").exists()  # les fichiers intacts sont bien supprimés


def test_base_et_externe_ne_se_copient_pas(alfred_mod, coffre):
    alf, _ = plateforme(alfred_mod, coffre)
    assert alf.cmd_installer("coffre", oui=True) == 0
    with pytest.raises(alfred_mod.ErreurAlfred, match="base"):
        alf.cmd_retirer("coffre", oui=True)


def test_externe_lance_la_commande_officielle(alfred_mod, coffre, monkeypatch):
    alf, _ = plateforme(alfred_mod, coffre)
    lancees = []
    monkeypatch.setattr(alf, "_lancer", lambda c: lancees.append(alf._commande(c)))
    assert alf.cmd_installer("graphify", oui=True) == 0
    assert lancees[0][-1] == "graphifyy" and "install" in lancees[0]
    assert alf.etat()["modules"]["graphify"]["externe"] is True
    assert not (coffre / ".claude/skills/graphify").exists()
    alf.cmd_retirer("graphify", oui=True)
    assert "uninstall" in lancees[-1] and "graphify" not in alf.etat()["modules"]


def test_refuse_un_dossier_qui_n_est_pas_a_alfred(alfred_mod, coffre):
    (coffre / ".claude/skills/studio-video").mkdir()
    alf, _ = plateforme(alfred_mod, coffre)
    with pytest.raises(alfred_mod.ErreurAlfred, match="existe déjà"):
        alf.cmd_installer("studio-video", oui=True)


# ---------------------------------------------------------------- archives GitHub

def zip_comme_github(dossier_depot: Path, prefixe="alfred-main") -> bytes:
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        for p in dossier_depot.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts:
                z.write(p, f"{prefixe}/{p.relative_to(dossier_depot).as_posix()}")
    return tampon.getvalue()


def test_installer_depuis_un_zip_github(alfred_mod, coffre, tmp_path, monkeypatch):
    donnees = zip_comme_github(DEPOT / "modules", prefixe="alfred-main/modules")
    alf, _ = plateforme(alfred_mod, coffre, depuis=None)
    monkeypatch.setattr(alf, "telecharger_zip", lambda depot, ref: donnees)
    assert alf.cmd_installer("studio-video", oui=True) == 0
    assert (coffre / ".claude/skills/studio-video/scripts/meta_connexion.py").exists()


def test_zip_avec_chemin_suspect_refuse(alfred_mod, coffre, tmp_path):
    chemin = tmp_path / "mechant.zip"
    with zipfile.ZipFile(chemin, "w") as z:
        z.writestr("alfred-main/modules/studio-video/module.json", "{}")
        z.writestr("alfred-main/modules/studio-video/../../../evil.txt", "x")
    alf, _ = plateforme(alfred_mod, coffre, depuis=chemin)
    with pytest.raises(alfred_mod.ErreurAlfred, match="suspect"):
        alf.cmd_installer("studio-video", oui=True)


def test_module_falsifie_refuse(alfred_mod, coffre, tmp_path):
    faux = tmp_path / "depot"
    shutil.copytree(DEPOT / "modules", faux / "modules")
    (faux / "modules/studio-video/module.json").write_text('{"id": "autre", "version": "1.0.0"}', encoding="utf-8")
    alf, _ = plateforme(alfred_mod, coffre, depuis=faux)
    with pytest.raises(alfred_mod.ErreurAlfred, match="s'appelle"):
        alf.cmd_installer("studio-video", oui=True)
    assert not (coffre / ".claude/skills/studio-video").exists()


def test_github_injoignable_explique(alfred_mod, coffre, monkeypatch):
    alf, _ = plateforme(alfred_mod, coffre, depuis=None)

    def panne(*a, **k):
        raise OSError("réseau coupé")
    monkeypatch.setattr(alfred_mod.urllib.request, "urlopen", panne)
    with pytest.raises(alfred_mod.ErreurAlfred, match="Téléchargement impossible"):
        alf.cmd_installer("newsletter-finance", oui=True)


# ---------------------------------------------------------------- état et mise à jour

def test_etat_et_mise_a_jour(alfred_mod, coffre, tmp_path):
    faux = tmp_path / "depot"
    shutil.copytree(DEPOT / "modules", faux / "modules")
    shutil.copytree(DEPOT / "mon-cerveau/.claude/alfred", faux / "mon-cerveau/.claude/alfred",
                    ignore=shutil.ignore_patterns("etat.json", "__pycache__"))
    alf, out = plateforme(alfred_mod, coffre, depuis=faux)
    alf.cmd_installer("newsletter-finance", oui=True)
    perso = coffre / ".claude/skills/newsletter-finance/modele.html"
    perso.write_text("<!-- mon modèle -->", encoding="utf-8")
    alf.cmd_etat()
    assert "newsletter-finance 1.1.0" in out.getvalue() and "modifié" in out.getvalue()

    # Nouvelle version publiée (catalogue distant + module)
    (faux / "modules/newsletter-finance/module.json").write_text(
        '{"id": "newsletter-finance", "version": "1.2.0"}', encoding="utf-8")
    (faux / "modules/newsletter-finance/NOUVEAU.txt").write_text("nouveau", encoding="utf-8")
    cat_distant = faux / "mon-cerveau/.claude/alfred/catalogue.json"
    cat = json.loads(cat_distant.read_text(encoding="utf-8"))
    cat["version"] = "2.0.1"
    next(m for m in cat["modules"] if m["id"] == "newsletter-finance")["version"] = "1.2.0"
    cat_distant.write_text(json.dumps(cat), encoding="utf-8")

    assert alf.cmd_mettre_a_jour(None, oui=False) == alfred_mod.CODE_CONFIRMATION
    assert alf.etat()["modules"]["newsletter-finance"]["version"] == "1.1.0"
    assert alf.cmd_mettre_a_jour(None, oui=True) == 0
    assert alf.etat()["modules"]["newsletter-finance"]["version"] == "1.2.0"
    assert (coffre / ".claude/skills/newsletter-finance/NOUVEAU.txt").exists()
    assert "mon modèle" not in perso.read_text(encoding="utf-8")
    gardes = list((coffre / "90-archives/modules-retires").rglob("modele.html"))
    assert gardes and "mon modèle" in gardes[0].read_text(encoding="utf-8")


def test_accueil(alfred_mod, coffre):
    alf, out = plateforme(alfred_mod, coffre)
    alf.cmd_accueil(fait=False)
    t = out.getvalue()
    assert "Bienvenue" in t and "tokens" in t and "[ ] studio-video" in t and "[x] coffre" in t
    alf.cmd_accueil(fait=True)
    assert alf.etat()["accueil"]


def test_main_code_de_sortie(alfred_mod, coffre, capsys):
    assert alfred_mod.main(["--racine", str(coffre), "--depuis", str(DEPOT), "installer", "studio-video"]) == 3
    assert alfred_mod.main(["--racine", str(coffre), "infos", "inconnu"]) == 1
    assert "Module inconnu" in capsys.readouterr().err
