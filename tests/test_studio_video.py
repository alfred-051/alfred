"""Tests des scripts du module studio-video (sans réseau)."""
import json
import os

import pytest

from conftest import STUDIO, charger

ac = charger("analyser_compte", STUDIO / "analyser_compte.py")
gr = charger("grille_retention", STUDIO / "grille_retention.py")
mc = charger("meta_connexion", STUDIO / "meta_connexion.py")
mv = charger("mesurer_voix", STUDIO / "mesurer_voix.py")


# ---------------------------------------------------------------- analyser_compte

def test_mediane_et_outliers():
    videos = [{"titre": f"v{i}", "vues": v, "lien": ""} for i, v in enumerate([100, 200, 300, 400, 5000, 950])]
    res = ac.analyser(videos)
    assert res["mediane"] == 350
    assert [v["titre"] for v in res["outliers"]] == ["v4"]  # 5000 ≥ 3 x 350 ; 950 < 1050
    assert res["outliers"][0]["ratio"] == pytest.approx(14.29, 0.01)


def test_videos_sans_vues():
    with pytest.raises(ac.ErreurAnalyse, match="CSV"):
        ac.analyser([{"titre": "a", "vues": None}])


def test_normaliser_onglets_youtube():
    info = [{"_type": "playlist", "entries": [{"title": "a", "view_count": 10, "url": "u1"},
                                               {"title": "b", "view_count": None}]}]
    vids = ac.normaliser(info)
    assert [v["vues"] for v in vids] == [10, None]


def test_csv_avec_k(tmp_path):
    f = tmp_path / "v.csv"
    f.write_text("titre,vues\nun,1.2k\ndeux,850\ntrois,3 400\nquatre,2M\n", encoding="utf-8")
    assert [v["vues"] for v in ac.lire_csv(f)] == [1200, 850, 3400, 2_000_000]


def test_cli_csv(tmp_path, capsys):
    f = tmp_path / "v.csv"
    f.write_text("titre,vues\na,100\nb,100\nc,900\n", encoding="utf-8")
    assert ac.main(["--csv", str(f), "--sortie", str(tmp_path / "out")]) == 0
    assert "x9.0" in capsys.readouterr().out
    assert json.loads((tmp_path / "out/analyse.json").read_text(encoding="utf-8"))["mediane"] == 100


# ---------------------------------------------------------------- grille_retention

def test_grille_creer_et_analyser(tmp_path, capsys):
    f = tmp_path / "r.csv"
    gr.creer(10, f)
    with pytest.raises(gr.ErreurGrille):
        gr.creer(10, f)  # jamais écrasée
    lignes = f.read_text(encoding="utf-8").splitlines()
    valeurs = {0: 100, 1: 60, 2: 55, 3: 52, 5: 48, 10: 40}
    sortie = [lignes[0]]
    for l in lignes[1:]:
        s = l.split(",")
        sec = int(s[0])
        s[1] = str(valeurs.get(sec, ""))
        if sec == 1:
            s[2] = "plan fixe"
        sortie.append(",".join(s))
    f.write_text("\n".join(sortie) + "\n", encoding="utf-8")
    res = gr.analyser(gr.lire(f))
    assert res["pires_chutes"][0]["de"] == 0 and res["pires_chutes"][0]["perte"] == 40
    assert res["pires_chutes"][0]["plan"] == "plan fixe"
    assert res["premiere_etape_faible"]["etape"].startswith("0-1 s")
    assert res["fin_pct"] == 40
    # seconde 4 non lue : interpolée entre 52 et 48
    seconde4 = next(l for l in gr.interpoler(gr.lire(f)) if l["seconde"] == 4)
    assert seconde4["pct"] == 50 and seconde4["lu"] is False
    assert gr.main(["analyser", str(f)]) == 0
    assert "À corriger en premier" in capsys.readouterr().out


def test_grille_trop_peu_de_valeurs(tmp_path):
    f = tmp_path / "r.csv"
    gr.creer(5, f)
    with pytest.raises(gr.ErreurGrille, match="deux valeurs"):
        gr.analyser(gr.lire(f))


# ---------------------------------------------------------------- meta_connexion

JETON_COURT = "court" + "X" * 30
JETON_LONG = "long" + "Y" * 40
SECRET = "secret" + "Z" * 20


@pytest.fixture
def env_meta(tmp_path, monkeypatch):
    chemin = tmp_path / "secret" / "meta.env"
    monkeypatch.setenv("ALFRED_META_ENV", str(chemin))
    return chemin


class FauxGraph:
    def __init__(self, statuts=("IN_PROGRESS", "FINISHED")):
        self.appels = []
        self.statuts = list(statuts)

    def __call__(self, methode, url, params=None, donnees=None, entetes=None):
        self.appels.append((methode, url, dict(params or {}), entetes))
        if url.endswith("/oauth/access_token"):
            return {"access_token": JETON_LONG, "expires_in": 5184000}
        if url.endswith("/me/accounts"):
            return {"data": [{"id": "P1", "name": "Ma page",
                              "instagram_business_account": {"id": "IG1", "username": "moncompte"}}]}
        if url.endswith("/IG1") and methode == "GET":
            return {"username": "moncompte", "media_count": 3, "followers_count": 10}
        if url.endswith("/IG1/media") and methode == "GET":
            return {"data": [{"id": "M1", "media_product_type": "REELS", "caption": "a", "timestamp": "2026-12-01T10:00:00"},
                             {"id": "M2", "media_product_type": "REELS", "caption": "b", "timestamp": "2026-12-02T10:00:00"},
                             {"id": "M3", "media_product_type": "FEED", "caption": "c"}]}
        if "/insights" in url:
            v = 900 if "M1" in url else 100
            return {"data": [{"name": "views", "values": [{"value": v}]}, {"name": "shares", "values": [{"value": 2}]}]}
        if url.endswith("/IG1/media") and methode == "POST":
            return {"id": "C1", "uri": "https://rupload.exemple/C1"}
        if url.startswith("https://rupload"):
            return {"success": True}
        if url.endswith("/C1"):
            return {"status_code": self.statuts.pop(0)}
        if url.endswith("/media_publish"):
            return {"id": "R1"}
        if url.endswith("/R1"):
            return {"permalink": "https://instagram.exemple/reel/R1"}
        raise AssertionError(url)


def test_configurer_range_le_jeton_hors_du_coffre(env_meta, monkeypatch):
    faux = FauxGraph()
    monkeypatch.setattr(mc, "_http", faux)
    r = mc.configurer("123", SECRET, JETON_COURT)
    assert r["instagram"] == "moncompte" and JETON_LONG not in json.dumps(r)
    contenu = env_meta.read_text(encoding="utf-8")
    assert f"META_TOKEN={JETON_LONG}" in contenu and "META_IG_ID=IG1" in contenu
    if os.name != "nt":
        assert (env_meta.stat().st_mode & 0o777) == 0o600


def test_erreurs_masquent_les_secrets(env_meta, monkeypatch):
    def refus(*a, **k):
        raise mc.ErreurMeta(f"Meta a répondu : jeton {JETON_COURT} invalide (client_secret={SECRET})")
    monkeypatch.setattr(mc, "_http", refus)
    with pytest.raises(mc.ErreurMeta) as e:
        mc.configurer("123", SECRET, JETON_COURT)
    assert JETON_COURT not in str(e.value) and SECRET not in str(e.value)


def test_stats_et_rapport(env_meta, monkeypatch):
    monkeypatch.setattr(mc, "_http", FauxGraph())
    meta = mc.Meta({"META_TOKEN": JETON_LONG, "META_IG_ID": "IG1"})
    lignes = mc.stats(meta)
    assert len(lignes) == 2 and lignes[0]["views"] == 900
    texte = mc.rapport_stats(lignes)
    assert "Médiane : 500" in texte and JETON_LONG not in texte


def test_publier_sans_confirmer_ne_publie_rien(env_meta, monkeypatch, tmp_path):
    faux = FauxGraph()
    monkeypatch.setattr(mc, "_http", faux)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"0" * 1000)
    meta = mc.Meta({"META_TOKEN": JETON_LONG, "META_IG_ID": "IG1"})
    assert mc.publier(meta, str(video), "Ma légende", confirmer=False, sortie=lambda *a: None) == 3
    assert not any(m == "POST" for m, *_ in faux.appels)


def test_publier_reel_local(env_meta, monkeypatch, tmp_path):
    faux = FauxGraph()
    monkeypatch.setattr(mc, "_http", faux)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"0" * 1000)
    meta = mc.Meta({"META_TOKEN": JETON_LONG, "META_IG_ID": "IG1"})
    dits = []
    assert mc.publier(meta, str(video), "Ma légende", confirmer=True, pause=0, sortie=dits.append) == 0
    upload = next(a for a in faux.appels if a[1].startswith("https://rupload"))
    assert upload[3]["file_size"] == "1000" and upload[3]["offset"] == "0"
    creation = next(a for a in faux.appels if a[0] == "POST" and a[1].endswith("/IG1/media"))
    assert creation[2]["media_type"] == "REELS" and creation[2]["upload_type"] == "resumable"
    assert "reel/R1" in dits[-1]


def test_publier_refuse_mauvaise_legende(env_meta, monkeypatch, tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"0")
    meta = mc.Meta({"META_TOKEN": JETON_LONG, "META_IG_ID": "IG1"})
    with pytest.raises(mc.ErreurMeta, match="2 200"):
        mc.publier(meta, str(video), "x" * 2300, confirmer=True)
    assert mc.verifier_legende(" ".join(f"#t{i}" for i in range(31))) == ["plus de 30 hashtags"]


def test_pas_connecte(env_meta):
    with pytest.raises(mc.ErreurMeta, match="guide"):
        mc.lire_env()


def test_guide_sans_donnee_perso(capsys):
    assert mc.main(["guide"]) == 0
    texte = capsys.readouterr().out
    assert "instagram_content_publish" in texte and "~/.alfred/meta.env" in texte


# ---------------------------------------------------------------- mesurer_voix

SORTIE_FFMPEG = """[silencedetect @ 0x1] silence_start: 0
[silencedetect @ 0x1] silence_end: 0.3 | silence_duration: 0.3
[silencedetect @ 0x1] silence_start: 2.1
[silencedetect @ 0x1] silence_end: 2.9 | silence_duration: 0.8
[silencedetect @ 0x1] silence_start: 5.0
[silencedetect @ 0x1] silence_end: 5.4 | silence_duration: 0.4
[silencedetect @ 0x1] silence_start: 9.6
[silencedetect @ 0x1] silence_end: 10 | silence_duration: 0.4"""


def test_voix_pauses_longues_hors_debut_et_fin():
    r = mv.analyser(mv.lire_silences(SORTIE_FFMPEG), 10.0)
    assert r["pauses_longues"] == 1 and r["detail"] == [(2.1, 0.8)]
    assert r["silence_pct"] == 19.0 and r["verdict"] == "ok"


def test_voix_hachee_a_refaire():
    silences = [(1.0 + 2 * i, 1.7 + 2 * i) for i in range(4)]
    assert mv.analyser(silences, 10.0)["verdict"] == "à refaire"


@pytest.mark.skipif(not (mv.shutil.which("ffmpeg") and mv.shutil.which("ffprobe")), reason="ffmpeg absent")
def test_voix_vraie_mesure_ffmpeg(tmp_path):
    f = tmp_path / "voix.wav"
    # 1 s de son, 0,8 s de silence, 1 s de son : une pause longue
    mv.subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                       "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=0.8", "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                       "-filter_complex", "[0][1][2]concat=n=3:v=0:a=1", str(f)], check=True)
    r = mv.mesurer(str(f))
    assert r["pauses_longues"] == 1 and 2.7 < r["duree_s"] < 2.9 and r["verdict"] == "ok"
