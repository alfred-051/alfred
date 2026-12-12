"""Tests du nettoyeur. Les fausses données sont assemblées à l'exécution :
le fichier de test lui-même reste propre (le nettoyeur scanne aussi tests/)."""
import pytest

from conftest import DEPOT, charger

vd = charger("verifier_donnees_perso", DEPOT / "outils" / "verifier_donnees_perso.py")

CAS = {
    "jeton GitHub": "gh" + "p_" + "a1B2" * 9,
    "jeton Meta / Facebook": "EA" + "AB" + "x9" * 25,
    "clé OpenAI / Anthropic": "s" + "k-ant-" + "abcd1234" * 4,
    "chemin personnel Windows": "C:" + "\\Users\\" + "bob\\Desktop",
    "chemin personnel Mac/Linux": "/ho" + "me/bob/projet",
    "adresse e-mail": "bob.martin" + "@" + "gmail.com",
    "téléphone": "06 12 " + "34 56 78",
    "statistique chiffrée": "la V12 a fait 3 400 " + "vues",
    "secret en clair": "api" + "_key = " + "Zq8" * 8,
}


@pytest.mark.parametrize("regle,texte", list(CAS.items()))
def test_detecte(tmp_path, regle, texte):
    (tmp_path / "note.md").write_text(f"début\n{texte}\nfin\n", encoding="utf-8")
    trouves = vd.scanner(tmp_path, [])
    assert any(t["regle"] == regle for t in trouves), trouves
    assert all(t["ligne"] == 2 for t in trouves)


def test_secret_jamais_affiche_en_entier(tmp_path):
    jeton = CAS["jeton GitHub"]
    (tmp_path / "a.py").write_text(f'X = "{jeton}"\n', encoding="utf-8")
    t = vd.scanner(tmp_path, [])[0]
    assert jeton not in t["extrait"] and len(t["extrait"]) <= 7


def test_liste_privee_et_exceptions(tmp_path):
    nom = "Mon" + "pseudo"
    (tmp_path / "README.md").write_text(f"par {nom}\n", encoding="utf-8")
    (tmp_path / "code.py").write_text(f"# {nom}\nok = 1  # {nom} verifier:ok\n", encoding="utf-8")
    trouves = vd.scanner(tmp_path, [nom])
    assert {(t["fichier"], t["ligne"]) for t in trouves} == {("README.md", 1), ("code.py", 1)}
    (tmp_path / ".verifier-ignore").write_text(f"README.md : {nom.lower()}\ncode.py\n", encoding="utf-8")
    assert vd.scanner(tmp_path, [nom]) == []


def test_faux_positifs_courants(tmp_path):
    (tmp_path / "doc.md").write_text(
        "Le jeton est dans ~/.alfred/meta.env\n"
        "C:" + "\\Users\\<nom>\\Documents\n"
        "contact : quelqu" + "un@example.com\n"
        "noreply" + "@anthropic.com\n"
        "Le CAC 40 vaut 8 230 points.\n", encoding="utf-8")
    assert vd.scanner(tmp_path, []) == []


def test_main_bloque(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("ALFRED_DONNEES_PERSO", str(tmp_path / "absent.txt"))
    (tmp_path / "x.md").write_text(CAS["adresse e-mail"], encoding="utf-8")
    assert vd.main([str(tmp_path)]) == 1
    assert "BLOQUÉ" in capsys.readouterr().out


def test_le_depot_est_propre(monkeypatch):
    """Le dépôt lui-même ne contient aucune donnée personnelle (motifs génériques + liste privée si présente)."""
    trouves = vd.scanner(DEPOT, vd.charger_liste_privee())
    assert trouves == [], trouves
