import importlib.util
import sys
from pathlib import Path

import pytest

DEPOT = Path(__file__).resolve().parents[1]
ALFRED_PY = DEPOT / "mon-cerveau" / ".claude" / "alfred" / "alfred.py"
STUDIO = DEPOT / "modules" / "studio-video" / "scripts"
NEWSLETTER = DEPOT / "modules" / "newsletter-finance" / "scripts"


def charger(nom: str, chemin: Path):
    """Charge un script par son chemin (les modules ne sont pas des paquets Python)."""
    sys.path.insert(0, str(chemin.parent))
    try:
        spec = importlib.util.spec_from_file_location(nom, chemin)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[nom] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(chemin.parent))


@pytest.fixture(scope="session")
def alfred_mod():
    return charger("alfred_plateforme", ALFRED_PY)


@pytest.fixture
def coffre(tmp_path):
    """Un coffre neuf : le strict nécessaire pour la plateforme."""
    racine = tmp_path / "mon-cerveau"
    (racine / ".claude" / "alfred").mkdir(parents=True)
    (racine / ".claude" / "skills").mkdir()
    (racine / "90-archives").mkdir()
    cat = (ALFRED_PY.parent / "catalogue.json").read_text(encoding="utf-8")
    (racine / ".claude" / "alfred" / "catalogue.json").write_text(cat, encoding="utf-8")
    return racine
