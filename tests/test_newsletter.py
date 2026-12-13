"""Tests du module newsletter-finance (sans réseau : les sources sont simulées)."""
import datetime as dt
import json
from types import SimpleNamespace

import pytest

from conftest import NEWSLETTER, charger

marches = charger("marches", NEWSLETTER / "marches.py")
actus = charger("actus", NEWSLETTER / "actus.py")
nl = charger("newsletter", NEWSLETTER / "newsletter.py")


def yahoo_json(prix, closes):
    return json.dumps({"chart": {"result": [{"meta": {"regularMarketPrice": prix, "currency": "EUR"},
                                             "indicators": {"quote": [{"close": closes}]}}]}}).encode()


BCE_XML = b"""<?xml version="1.0"?><gesmes:Envelope xmlns:gesmes="http://www.gesmes.org/xml/2002-08-01"
xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref"><Cube><Cube time="2026-12-11">
<Cube currency="USD" rate="1.0820"/><Cube currency="GBP" rate="0.8350"/></Cube></Cube></gesmes:Envelope>"""
BCE_CSV = b"KEY,TIME_PERIOD,OBS_VALUE\nx,2026-12-10,3.23\nx,2026-12-11,3.20\n"
RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Le CAC 40 chute de 2 % après la Fed</title><link>https://ex.fr/1</link><pubDate>{d}</pubDate></item>
<item><title>Sanctions contre la Russie : nouveau paquet</title><link>https://ex.fr/2</link><pubDate>{d}</pubDate></item>
<item><title>Nvidia shares soar to a record</title><link>https://ex.fr/3</link><pubDate>{d}</pubDate></item>
<item><title>Le CAC 40 chute de 2 % après la Fed</title><link>https://ex.fr/1b</link><pubDate>{d}</pubDate></item>
<item><title>Recette de la tarte aux pommes</title><link>https://ex.fr/4</link><pubDate>{d}</pubDate></item>
<item><title>Vieille nouvelle sur les marchés</title><link>https://ex.fr/5</link><pubDate>Mon, 01 Jan 2024 08:00:00 GMT</pubDate></item>
</channel></rss>"""
ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Oil prices drop on OPEC news</title>
<link href="https://ex.com/a"/><updated>2026-12-12T07:00:00Z</updated></entry></feed>"""
MAINTENANT = dt.datetime(2026, 12, 12, 9, 0, tzinfo=dt.timezone.utc)


def faux_lire(url):
    if "yahoo" in url:
        if "BAD" in url:
            raise OSError("panne")
        if "%5ETNX" in url:
            return yahoo_json(4.88, [4.93, 4.88])
        if "NVDA" in url:
            return yahoo_json(110, [100, 100])
        return yahoo_json(97, [100, 100])
    if "eurofxref" in url:
        return BCE_XML
    if "data-api.ecb" in url:
        return BCE_CSV
    raise AssertionError(url)


CONFIG = {"marches": [{"titre": "Test", "items": [{"nom": "CAC 40", "symbole": "^FCHI"},
                                                 {"nom": "Nvidia", "symbole": "NVDA"},
                                                 {"nom": "Cassé", "symbole": "BAD"}]}],
          "devises": ["USD", "GBP", "XXX"], "taux": True, "flux": [{"nom": "Source A", "url": "a"}]}


def test_yahoo_variation():
    r = marches.yahoo("^FCHI", faux_lire)
    assert r["valeur"] == 97 and r["variation"] == -3.0


def test_collecter_marches_robuste():
    res = marches.collecter(CONFIG, faux_lire)
    lignes = {l["nom"]: l for g in res["groupes"] for l in g["lignes"]}
    assert lignes["Cassé"]["etat"] == "indisponible" and "valeur" not in lignes["Cassé"]
    assert lignes["EUR/USD"]["valeur"] == 1.082 and "EUR/XXX" not in lignes
    assert lignes["Taux 10 ans zone euro (AAA)"]["ecart_points"] == pytest.approx(-0.03)
    assert lignes["Taux 10 ans États-Unis"]["ecart_points"] == pytest.approx(-0.05)
    assert res["erreurs"] and "Cassé" in res["erreurs"][0]
    hb = marches.hausses_baisses(res)
    assert [l["nom"] for l in hb["hausses"]] == ["Nvidia"] and [l["nom"] for l in hb["baisses"]] == ["CAC 40"]


def test_actus_classement_doublons_et_age():
    rss = RSS.format(d="Sat, 12 Dec 2026 07:00:00 GMT").encode()
    res = actus.collecter([{"nom": "A", "url": "rss"}, {"nom": "B", "url": "atom"}], heures=36,
                          lire=lambda u: rss if u == "rss" else ATOM, maintenant=MAINTENANT)
    t = res["themes"]
    assert [a["titre"] for a in t["baisse"]] == ["Oil prices drop on OPEC news"] or \
        any("chute" in a["titre"] for a in t["baisse"])
    assert any("Sanctions" in a["titre"] for a in t["geopolitique"])
    assert any("Nvidia" in a["titre"] for a in t["hausse"])
    assert any("tarte" in a["titre"] for a in t["autre"])
    tous = [a["titre"] for v in t.values() for a in v]
    assert tous.count("Le CAC 40 chute de 2 % après la Fed") == 1  # doublon retiré
    assert not any("Vieille" in x for x in tous)  # trop ancienne
    assert all(a["source"] in ("A", "B") for v in t.values() for a in v)


def test_actus_flux_en_panne():
    def lire(u):
        raise OSError("down")
    res = actus.collecter([{"nom": "A", "url": "x"}], lire=lire)
    assert res["nb"] == 0 and res["erreurs"] == ["A : OSError"]


def test_filtre_garder():
    rss = RSS.format(d="Sat, 12 Dec 2026 07:00:00 GMT").encode()
    res = actus.collecter([{"nom": "A", "url": "r", "garder": ["geopolitique"]}], lire=lambda u: rss,
                          maintenant=MAINTENANT)
    assert res["nb"] == 1 and res["themes"]["geopolitique"]


def donnees_hors_ligne():
    rss = RSS.format(d="Sat, 12 Dec 2026 07:00:00 GMT").encode()
    return {"marches": marches.collecter(CONFIG, faux_lire),
            "actus": actus.collecter(CONFIG["flux"], lire=lambda u: rss, maintenant=MAINTENANT)}


def test_rendu_html_avec_mention_et_sources(tmp_path):
    d = donnees_hors_ligne()
    page = nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12))
    assert "Pas un conseil en investissement" in page
    assert "samedi 12 décembre 2026" in page
    assert "Plus fortes hausses" in page and "Plus fortes baisses" in page
    assert "— Source A" in page and "https://ex.fr/2" in page
    assert "indisponible" in page and "−3,00 %" in page
    assert "<script" not in page


def test_echappement_html():
    d = donnees_hors_ligne()
    d["actus"]["themes"]["autre"] = [{"titre": "<script>alert(1)</script>", "lien": "javascript:x", "source": "S"}]
    page = nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12))
    assert "<script>alert" not in page


@pytest.mark.parametrize("mot", ["Achète Nvidia maintenant.", "Il faut vendre l'or.", "Je te recommande ce fonds.",
                                 "Investis dans le CAC 40."])
def test_conseil_refuse(mot):
    d = donnees_hors_ligne()
    with pytest.raises(nl.ErreurNewsletter, match="interdite"):
        nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12), mot=mot)


def test_mot_factuel_accepte():
    d = donnees_hors_ligne()
    page = nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12),
                     mot="Le CAC 40 a reculé après la Fed, selon Le Monde.")
    assert "Le mot du jour" in page


def test_mention_obligatoire(monkeypatch, tmp_path):
    faux = tmp_path / "modele.html"
    faux.write_text("<html>$resume</html>", encoding="utf-8")
    monkeypatch.setattr(nl, "MODELE", faux)
    d = donnees_hors_ligne()
    with pytest.raises(nl.ErreurNewsletter, match="manque"):
        nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12))


def test_generer_et_archiver(tmp_path):
    d = json.loads(json.dumps(donnees_hors_ligne(), default=str))
    for j in (11, 12):
        nl.generer(nl.charger_config(None), tmp_path / "nl", dt.date(2026, 12, j), hors_ligne=d)
    assert (tmp_path / "nl/2026-12-12.html").exists() and (tmp_path / "nl/donnees/2026-12-11.json").exists()
    index = (tmp_path / "nl/index.html").read_text(encoding="utf-8")
    assert index.index("12 décembre") < index.index("11 décembre")
    assert (tmp_path / "nl/derniere.html").read_text(encoding="utf-8") == \
        (tmp_path / "nl/2026-12-12.html").read_text(encoding="utf-8")


def test_cli_init_et_generer_hors_ligne(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert nl.main(["init"]) == 0
    (tmp_path / "d.json").write_text(json.dumps(donnees_hors_ligne(), default=str), encoding="utf-8")
    assert nl.main(["generer", "--hors-ligne", "d.json", "--date", "2026-12-12"]) == 0
    assert (tmp_path / "newsletter/2026-12-12.html").exists()


def test_commande_windows_et_cron(tmp_path):
    cmd = nl.commande_planification("07:30", tmp_path / "newsletter.py", tmp_path / "newsletter/config.json",
                                    False, systeme="Windows", python="py")
    assert cmd[:3] == ["schtasks", "/Create", "/SC"] and "MON,TUE,WED,THU,FRI" in cmd and "07:30" in cmd
    cron = nl.commande_planification("07:05", tmp_path / "n.py", tmp_path / "newsletter/config.json", True,
                                     systeme="Linux", python="python3")
    assert cron.startswith("5 7 * * * ") and nl.MARQUEUR_CRON in cron
    with pytest.raises(nl.ErreurNewsletter):
        nl.commande_planification("25:00", tmp_path, tmp_path, False, systeme="Linux")


def test_planifier_demande_accord_puis_lance(tmp_path, capsys):
    appels = []

    def lancer(cmd, **k):
        appels.append((cmd, k.get("input")))
        return SimpleNamespace(returncode=0, stdout="0 6 * * * autre tache\n", stderr="")
    conf = tmp_path / "newsletter/config.json"
    assert nl.planifier("07:30", conf, False, False, oui=False, systeme="Windows", lancer=lancer) == 3
    assert not appels
    assert nl.planifier("07:30", conf, False, False, oui=True, systeme="Windows", lancer=lancer) == 0
    assert appels[0][0][0] == "schtasks"
    appels.clear()
    assert nl.planifier("07:30", conf, False, False, oui=True, systeme="Linux", lancer=lancer) == 0
    nouveau = appels[-1][1]
    assert "autre tache" in nouveau and nl.MARQUEUR_CRON in nouveau


# ---------------------------------------------------------------- envoi par mail

class FauxSMTP:
    instances = []

    def __init__(self, hote, port, context=None, timeout=None):
        self.hote, self.port, self.tls, self.login_ok, self.envoyes = hote, port, False, None, []
        FauxSMTP.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def starttls(self, context=None):
        self.tls = True

    def login(self, user, mdp):
        if mdp != "bon-mot-de-passe":
            raise nl.smtplib.SMTPAuthenticationError(535, b"refuse")
        self.login_ok = user

    def send_message(self, msg):
        self.envoyes.append(msg)


CONF_MAIL = {"SMTP_HOTE": "smtp.exemple.fr", "SMTP_PORT": "465", "SMTP_UTILISATEUR": "lea@example.com",
             "SMTP_MOT_DE_PASSE": "bon-mot-de-passe", "MAIL_DESTINATAIRE": "lea@example.com"}
PAGE = "<html><head><style>b{color:red}</style></head><body><h1>Titre</h1><p>CAC 40 &amp; DAX</p></body></html>"


def test_mail_html_et_texte_ssl():
    FauxSMTP.instances.clear()
    dest = nl.envoyer_mail(PAGE, "Sujet", dict(CONF_MAIL), smtp_ssl=FauxSMTP, smtp=None)
    s = FauxSMTP.instances[0]
    assert dest == "lea@example.com" and s.port == 465 and s.login_ok == "lea@example.com"
    msg = s.envoyes[0]
    assert msg["Subject"] == "Sujet"
    types = [p.get_content_type() for p in msg.walk()]
    assert "text/plain" in types and "text/html" in types
    texte = msg.get_body(("plain",)).get_content()
    assert "CAC 40 & DAX" in texte and "color:red" not in texte


def test_mail_starttls_port_587():
    FauxSMTP.instances.clear()
    nl.envoyer_mail(PAGE, "S", dict(CONF_MAIL, SMTP_PORT="587"), smtp_ssl=None, smtp=FauxSMTP)
    assert FauxSMTP.instances[0].tls is True


def test_mail_mauvais_mot_de_passe_message_clair():
    with pytest.raises(nl.ErreurNewsletter, match="mot de passe d'application") as x:
        nl.envoyer_mail(PAGE, "S", dict(CONF_MAIL, SMTP_MOT_DE_PASSE="faux"), smtp_ssl=FauxSMTP)
    assert "faux" not in str(x.value)


def test_mail_pas_configure(monkeypatch, tmp_path):
    monkeypatch.setenv("ALFRED_MAIL_ENV", str(tmp_path / "rien.env"))
    with pytest.raises(nl.ErreurNewsletter, match="mail-configurer"):
        nl.envoyer_mail(PAGE, "S")


def test_mail_configurer_ecrit_hors_coffre(monkeypatch, tmp_path, capsys):
    f = tmp_path / "secret" / "mail.env"
    monkeypatch.setenv("ALFRED_MAIL_ENV", str(f))
    monkeypatch.setitem(nl.FOURNISSEURS, "example.com", ("smtp.gmail.com", 465))
    reponses = iter(["lea@example.com", ""])
    assert nl.mail_configurer(entree=lambda _: next(reponses), secret=lambda _: "abcd efgh ijkl mnop") == 0
    conf = nl.lire_mail()
    assert conf["SMTP_HOTE"] == "smtp.gmail.com" and conf["SMTP_PORT"] == "465"
    assert conf["SMTP_MOT_DE_PASSE"] == "abcdefghijklmnop" and conf["MAIL_DESTINATAIRE"] == "lea@example.com"
    assert "abcd" not in capsys.readouterr().out


def test_planifier_avec_envoi(tmp_path, monkeypatch, capsys):
    cfg = tmp_path / "newsletter" / "config.json"
    win = nl.commande_planification("07:30", tmp_path / "n.py", cfg, False, "Windows", "py", envoyer=True)
    assert win[win.index("/TR") + 1].endswith("--envoyer")
    cron = nl.commande_planification("07:30", tmp_path / "n.py", cfg, True, "Linux", "python3", envoyer=True)
    assert "--envoyer # alfred-newsletter" in cron
    monkeypatch.setenv("ALFRED_MAIL_ENV", str(tmp_path / "rien.env"))
    with pytest.raises(nl.ErreurNewsletter, match="mail-configurer"):
        nl.planifier("07:30", cfg, False, False, True, "Windows", lancer=None, envoyer=True)


def test_yahoo_contrat_a_terme_prend_la_cloture_officielle():
    # Cas réel Brent (11/12) : dernier échange 83,04 mais clôture du jour 84,77, veille 90,18 → −6,00 %.
    jour = 1797026373  # 11/12 21:59 UTC
    corps = json.dumps({"chart": {"result": [{
        "meta": {"regularMarketPrice": 83.04, "regularMarketTime": jour, "currency": "USD"},
        "timestamp": [jour - 2 * 86400, jour - 86400, jour - 3600, jour + 2 * 86400],
        "indicators": {"quote": [{"close": [89.70, 90.18, 84.77, None]}]}}]}}).encode()
    r = marches.yahoo("BZ=F", lambda url: corps)
    assert r["valeur"] == 84.77 and r["precedent"] == 90.18 and r["variation"] == -6.0


def test_mail_en_styles_en_ligne_et_themes():
    d = donnees_hors_ligne()
    clair = nl.rendre(nl.charger_config(None), d["marches"], d["actus"], dt.date(2026, 12, 12))
    assert "<style" not in clair and "var(--" not in clair and "${" not in clair  # Gmail ignore <style> et les variables
    assert "#ffffff" in clair and "#1d4ed8" in clair  # par défaut : fond blanc, titres bleus
    sombre = nl.rendre(dict(nl.charger_config(None), theme="sombre"), d["marches"], d["actus"], dt.date(2026, 12, 12))
    assert "#0f172a" in sombre and "#e5c35a" in sombre
    perso = nl.palette({"theme": {"accent": "#ff0000", "fond": "pas une couleur"}})
    assert perso["accent"] == "#ff0000" and perso["fond"] == nl.PALETTES["clair"]["fond"]


def test_mise_en_garde_pas_classee_en_hausse():
    a = {"titre": "Investors deliver a bull market warning as stocks climb", "resume": ""}
    assert actus.classer(a) == "marches"
    assert actus.classer({"titre": "Le CAC 40 grimpe de 2 %", "resume": ""}) == "hausse"


def test_devises_avec_veille_et_hors_palmares():
    xml = b"""<?xml version="1.0"?><gesmes:Envelope xmlns:gesmes="http://www.gesmes.org/xml/2002-08-01"
xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref"><Cube>
<Cube time="2026-12-11"><Cube currency="USD" rate="1.0762"/></Cube>
<Cube time="2026-12-10"><Cube currency="USD" rate="1.0892"/></Cube></Cube></gesmes:Envelope>"""
    t = marches.bce_devises(lambda url: xml)
    assert t["USD"] == ("2026-12-11", 1.0762, 1.0892)
    d = marches.collecter({"marches": [], "devises": ["USD"], "taux": False}, lambda url: xml)
    l = d["groupes"][0]["lignes"][0]
    assert l["precedent"] == 1.0892 and l["variation"] == -1.19
    assert marches.hausses_baisses(d) == {"hausses": [], "baisses": []}


def test_le_dimanche_dit_de_quelle_seance_il_sagit():
    vendredi = int(dt.datetime(2026, 12, 11, 16, 30, tzinfo=dt.timezone.utc).timestamp())
    d = {"groupes": [{"titre": "Indices", "lignes": [
        {"nom": "CAC 40", "etat": "ok", "valeur": 8230.29, "variation": -0.37, "horodatage": vendredi}]}]}
    hb = {"hausses": [], "baisses": []}
    assert nl.resume_auto(d, hb, dt.date(2026, 12, 13)).startswith("Séance du vendredi 11 décembre 2026 :")
    assert nl.resume_auto(d, hb, dt.date(2026, 12, 11)).startswith("Séance :")
