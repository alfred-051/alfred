"""Newsletter finance : marchés + actualités → une page HTML soignée, archivée chaque jour.

    python newsletter.py init [--dossier newsletter]          crée newsletter/config.json (à ton goût)
    python newsletter.py generer [--config newsletter/config.json] [--mot mot.txt] [--hors-ligne donnees.json]
    python newsletter.py generer --envoyer                    … et l'envoie par mail
    python newsletter.py mail-configurer                      à lancer TOI-MÊME dans un terminal (mot de passe d'application)
    python newsletter.py mail-tester                          envoie un mail d'essai
    python newsletter.py planifier --heure 07:30 [--envoyer] [--tous-les-jours] [--oui]
    python newsletter.py planifier --retirer [--oui]

Le mail part de TA boîte vers TA boîte (ou l'adresse choisie). Identifiants gardés hors du coffre,
dans ~/.alfred/newsletter-mail.env (lisible par toi seul), jamais affichés.

Règle absolue : jamais de conseil d'achat ou de vente. Chaque numéro porte « Pas un conseil en investissement ».
Sans --oui, planifier montre seulement la commande (code 3).
"""
from __future__ import annotations

import argparse
import datetime as dt
import getpass
import smtplib
import ssl
from email.message import EmailMessage
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from string import Template

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import actus  # noqa: E402
import marches  # noqa: E402

MODELE = ICI.parent / "modele.html"
NOM_TACHE = "Alfred newsletter"
MARQUEUR_CRON = "# alfred-newsletter"
CODE_CONFIRMATION = 3
AVERTISSEMENT = ("Pas un conseil en investissement. Informations générales, à but éducatif, issues de sources "
                 "publiques citées. Les marchés peuvent baisser : ne décide jamais sur la base de cette lettre.")
INTERDITS = re.compile(
    r"\b(ach[eè]te[sz]?|achetez|vend[sz]?|vendez|à acheter|à vendre|il faut (acheter|vendre)|"
    r"je (te |vous )?(conseille|recommande)|investis(sez)? (dans|sur)|fonce[sz]?|ne rate pas)\b", re.I)
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]

CONFIG_DEFAUT = {
    "titre": "Ma lettre des marchés",
    "dossier_sortie": "newsletter",
    "marches": [
        {"titre": "Indices", "items": [
            {"nom": "CAC 40", "symbole": "^FCHI"}, {"nom": "Euro Stoxx 50", "symbole": "^STOXX50E"},
            {"nom": "DAX", "symbole": "^GDAXI"}, {"nom": "S&P 500", "symbole": "^GSPC"},
            {"nom": "Nasdaq", "symbole": "^IXIC"}, {"nom": "Nikkei 225", "symbole": "^N225"}]},
        {"titre": "Actions suivies", "items": [
            {"nom": "LVMH", "symbole": "MC.PA"}, {"nom": "TotalEnergies", "symbole": "TTE.PA"},
            {"nom": "Airbus", "symbole": "AIR.PA"}, {"nom": "Apple", "symbole": "AAPL"},
            {"nom": "Microsoft", "symbole": "MSFT"}, {"nom": "Nvidia", "symbole": "NVDA"}]},
        {"titre": "Matières premières et crypto", "items": [
            {"nom": "Pétrole Brent", "symbole": "BZ=F"}, {"nom": "Or", "symbole": "GC=F"},
            {"nom": "Bitcoin", "symbole": "BTC-USD"}]},
    ],
    "devises": ["USD", "GBP", "JPY", "CHF"],
    "taux": True,
    "flux": [
        {"nom": "Le Monde Économie", "url": "https://www.lemonde.fr/economie/rss_full.xml"},
        {"nom": "Le Monde International", "url": "https://www.lemonde.fr/international/rss_full.xml",
         "garder": ["geopolitique"]},
        {"nom": "France 24 Économie", "url": "https://www.france24.com/fr/economie/rss"},
        {"nom": "BBC Business", "url": "https://feeds.bbci.co.uk/news/business/rss.xml"},
        {"nom": "CNBC Markets", "url": "https://www.cnbc.com/id/100003114/device/rss/rss.html"},
    ],
    "actus_par_theme": 4,
    "actus_heures": 36,
    "theme": "clair",
}


class ErreurNewsletter(Exception):
    pass


# ---------------------------------------------------------------- format

def nombre_fr(v: float, decimales: int = 2) -> str:
    s = f"{v:,.{decimales}f}"
    return s.replace(",", " ").replace(".", ",")


def variation_fr(v) -> str:
    if not isinstance(v, (int, float)):
        return "–"
    signe = "+" if v > 0 else ("−" if v < 0 else "")
    return f"{signe}{nombre_fr(abs(v))} %"


PALETTES = {
    # clair : fond blanc, titres bleus (par défaut) ; sombre : bleu nuit et or.
    "clair": {"schema": "light", "fond": "#f1f5f9", "carte": "#ffffff", "texte": "#0f172a", "doux": "#64748b",
              "ligne": "#e2e8f0", "accent": "#1d4ed8", "hausse": "#15803d", "baisse": "#b91c1c"},
    "sombre": {"schema": "dark", "fond": "#0f172a", "carte": "#1e293b", "texte": "#e5e7eb", "doux": "#94a3b8",
               "ligne": "#334155", "accent": "#e5c35a", "hausse": "#4ade80", "baisse": "#f87171"},
}


def palette(config: dict) -> dict:
    """"theme" : "clair", "sombre", ou un dict de couleurs qui complète le thème clair."""
    t = config.get("theme", "clair")
    if isinstance(t, dict):
        base = dict(PALETTES.get(t.get("base", "clair"), PALETTES["clair"]))
        base.update({k: v for k, v in t.items() if k in base and re.fullmatch(r"#[0-9a-fA-F]{3,8}|light|dark", str(v))})
        return base
    return dict(PALETTES.get(t, PALETTES["clair"]))


def couleur(v, P: dict) -> str:
    if not isinstance(v, (int, float)) or v == 0:
        return P["doux"]
    return P["hausse"] if v > 0 else P["baisse"]


def fleche(v) -> str:
    if not isinstance(v, (int, float)) or v == 0:
        return ""
    return "▲ " if v > 0 else "▼ "


def date_fr(d: dt.date) -> str:
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year}"


def e(x) -> str:
    return html.escape(str(x or ""), quote=True)


# ---------------------------------------------------------------- rendu

def verifier_sans_conseil(texte: str) -> None:
    m = INTERDITS.search(texte)
    if m:
        raise ErreurNewsletter(f"Formulation interdite (conseil d'achat/vente) : « {m.group(0)} ». "
                               "Décris ce qui s'est passé, ne dis jamais quoi faire.")


def bloc_marches(donnees: dict, P: dict) -> str:
    td = f'style="border-top:1px solid {P["ligne"]};padding:5px 4px"'
    tdn = f'align="right" style="border-top:1px solid {P["ligne"]};padding:5px 4px;white-space:nowrap"'
    parts = []
    for g in donnees["groupes"]:
        if not g["lignes"]:
            continue
        lignes = []
        for l in g["lignes"]:
            if l.get("etat") != "ok":
                lignes.append(f'<tr><td {td}>{e(l["nom"])}</td><td {tdn}>indisponible</td><td {tdn}></td><td {tdn}></td></tr>')
                continue
            prec = ""
            if l.get("unite") == "%":
                val = f"{nombre_fr(l['valeur'], 2)} %"
                if l.get("ecart_points") is not None:
                    pb = l["ecart_points"] * 100
                    var = f"{fleche(pb)}{'+' if pb > 0 else ('−' if pb < 0 else '')}{nombre_fr(abs(pb), 1)} pb"
                    cl = couleur(pb, P)
                    prec = f"{nombre_fr(l['valeur'] - l['ecart_points'], 2)} %"
                else:
                    var, cl = variation_fr(l.get("variation")), couleur(l.get("variation"), P)
            else:
                dec = 4 if l["valeur"] < 10 else 2
                dev = f" {e(l.get('devise'))}" if l.get("devise") else ""
                val = nombre_fr(l["valeur"], dec) + dev
                if isinstance(l.get("precedent"), (int, float)):
                    prec = nombre_fr(l["precedent"], dec) + dev
                var = fleche(l.get("variation")) + variation_fr(l.get("variation"))
                cl = couleur(l.get("variation"), P)
            lignes.append(f'<tr><td {td}>{e(l["nom"])}</td><td {tdn}>{val}</td><td {tdn}>{prec}</td>'
                          f'<td align="right" style="border-top:1px solid {P["ligne"]};padding:5px 4px;white-space:nowrap;'
                          f'color:{cl}">{var}</td></tr>')
        entete = (f'<tr style="color:{P["doux"]};font-size:12px"><td style="padding:4px">{e(g["titre"])}</td>'
                  f'<td align="right" style="padding:4px">Dernier</td><td align="right" style="padding:4px">Veille</td>'
                  f'<td align="right" style="padding:4px">Var.</td></tr>')
        parts.append(f'<table width="100%" role="presentation" cellpadding="0" cellspacing="0" border="0" '
                     f'style="font-size:14px;color:{P["texte"]};margin-bottom:10px">{entete}{"".join(lignes)}</table>')
    return "\n".join(parts)


def bloc_mouvements(hb: dict, P: dict) -> str:
    def liste(items):
        if not items:
            return "aucune"
        return "<br>".join(f'• <b>{e(l["nom"])}</b> <span style="color:{couleur(l["variation"], P)}">'
                           f'{fleche(l["variation"])}{variation_fr(l["variation"])}</span>' for l in items)
    return (f'<table width="100%" role="presentation" cellpadding="0" cellspacing="0" border="0" style="color:{P["texte"]}">'
            f'<tr><td valign="top" width="50%" style="padding-right:8px"><div style="color:{P["hausse"]};font-weight:bold;'
            f'font-size:13px">Plus fortes hausses</div>{liste(hb["hausses"])}</td>'
            f'<td valign="top" width="50%"><div style="color:{P["baisse"]};font-weight:bold;font-size:13px">'
            f'Plus fortes baisses</div>{liste(hb["baisses"])}</td></tr></table>')


TITRES_THEMES = {"geopolitique": "Géopolitique", "hausse": "Ce qui monte", "baisse": "Ce qui baisse",
                 "marches": "Marchés et entreprises", "autre": "Autres actualités"}


def bloc_actus(a: dict, P: dict) -> str:
    parts = []
    for theme, titre in TITRES_THEMES.items():
        arts = a["themes"].get(theme) or []
        if not arts:
            continue
        items = "<br>".join(
            f'• <a href="{e(x["lien"])}" style="color:{P["texte"]};text-decoration:underline">{e(x["titre"])}</a> '
            f'<span style="color:{P["doux"]};font-size:13px">— {e(x["source"])}</span>' for x in arts)
        parts.append(f'<div style="font-weight:bold;padding-top:8px">{titre}</div><div>{items}</div>')
    return "\n".join(parts) or "Aucune actualité récupérée aujourd'hui."


def jour_seance(donnees: dict) -> dt.date | None:
    """Date de la dernière séance (heure du dernier cours du premier marché coté)."""
    for g in donnees["groupes"]:
        for l in g["lignes"]:
            if l.get("etat") == "ok" and isinstance(l.get("horodatage"), (int, float)):
                return dt.datetime.fromtimestamp(l["horodatage"], dt.timezone.utc).date()
    return None


def resume_auto(donnees: dict, hb: dict, jour: dt.date | None = None) -> str:
    """Une phrase factuelle : ce qui s'est passé, sans jugement ni conseil."""
    seance = jour_seance(donnees)
    quand = f"Séance du {date_fr(seance)}" if seance and jour and seance != jour else "Séance"
    morceaux = []
    for g in donnees["groupes"][:1]:
        for l in g["lignes"][:4]:
            if l.get("etat") == "ok" and isinstance(l.get("variation"), (int, float)):
                morceaux.append(f"{l['nom']} {variation_fr(l['variation'])}")
    phrase = f"{quand} : " + ", ".join(morceaux) + "." if morceaux else "Données de marché partielles aujourd'hui."
    if hb["hausses"]:
        phrase += f" Plus forte hausse suivie : {hb['hausses'][0]['nom']} ({variation_fr(hb['hausses'][0]['variation'])})."
    if hb["baisses"]:
        phrase += f" Plus forte baisse suivie : {hb['baisses'][0]['nom']} ({variation_fr(hb['baisses'][0]['variation'])})."
    return phrase


def rendre(config: dict, donnees_marches: dict, donnees_actus: dict, jour: dt.date, mot: str = "") -> str:
    if mot:
        verifier_sans_conseil(mot)
    hb = marches.hausses_baisses(donnees_marches)
    P = palette(config)
    sources = sorted({l["source"] for g in donnees_marches["groupes"] for l in g["lignes"]} |
                     {f["nom"] for f in config.get("flux", [])})
    modele = Template(MODELE.read_text(encoding="utf-8"))
    page = modele.safe_substitute(
        **P,
        titre=e(config.get("titre", "Ma lettre des marchés")),
        date=e(date_fr(jour)),
        resume=e(resume_auto(donnees_marches, hb, jour)),
        mot=(f'<tr><td bgcolor="{P["carte"]}" style="background-color:{P["carte"]};padding:12px 18px;'
             f'border-left:4px solid {P["accent"]}"><div style="color:{P["accent"]};font-weight:bold">💬 Le mot du jour'
             f'</div><div style="padding-top:4px">{e(mot)}</div></td></tr>'
             '<tr><td height="10" style="line-height:10px;font-size:10px">&nbsp;</td></tr>') if mot else "",
        marches=bloc_marches(donnees_marches, P),
        mouvements=bloc_mouvements(hb, P),
        actus=bloc_actus(donnees_actus, P),
        sources=e(", ".join(sources)),
        avertissement=e(AVERTISSEMENT),
        erreurs=e(" · ".join(donnees_marches.get("erreurs", []) + donnees_actus.get("erreurs", []))),
    )
    if "Pas un conseil en investissement" not in page:
        raise ErreurNewsletter("La mention « Pas un conseil en investissement » manque au modèle : numéro bloqué.")
    return page


def archiver(page: str, donnees: dict, dossier: Path, jour: dt.date) -> Path:
    (dossier / "donnees").mkdir(parents=True, exist_ok=True)
    fichier = dossier / f"{jour.isoformat()}.html"
    fichier.write_text(page, encoding="utf-8")
    (dossier / "donnees" / f"{jour.isoformat()}.json").write_text(
        json.dumps(donnees, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    shutil.copyfile(fichier, dossier / "derniere.html")
    numeros = sorted((p for p in dossier.glob("????-??-??.html")), reverse=True)
    liens = "".join(f'<li><a href="{p.name}">{date_fr(dt.date.fromisoformat(p.stem))}</a></li>' for p in numeros)
    (dossier / "index.html").write_text(
        f'<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>Archives</title>'
        f'<body style="font-family:system-ui;max-width:640px;margin:40px auto"><h1>Archives</h1><ul>{liens}</ul>'
        f'<p><small>{e(AVERTISSEMENT)}</small></p></body></html>', encoding="utf-8")
    return fichier


def charger_config(chemin: Path | None) -> dict:
    config = json.loads(json.dumps(CONFIG_DEFAUT))
    if chemin and chemin.exists():
        config.update(json.loads(chemin.read_text(encoding="utf-8")))
    return config


def generer(config: dict, dossier: Path, jour: dt.date | None = None, mot: str = "",
            hors_ligne: dict | None = None) -> Path:
    jour = jour or dt.date.today()
    if hors_ligne:
        dm, da = hors_ligne["marches"], hors_ligne["actus"]
    else:
        dm = marches.collecter(config)
        da = actus.collecter(config.get("flux", []), config.get("actus_par_theme", 4), config.get("actus_heures", 36))
    page = rendre(config, dm, da, jour, mot)
    return archiver(page, {"marches": dm, "actus": da}, dossier, jour)


# ---------------------------------------------------------------- mail

FOURNISSEURS = {  # domaine -> (serveur SMTP, port) ; 465 = SSL, 587 = STARTTLS
    "gmail.com": ("smtp.gmail.com", 465), "googlemail.com": ("smtp.gmail.com", 465),
    "outlook.com": ("smtp-mail.outlook.com", 587), "outlook.fr": ("smtp-mail.outlook.com", 587),
    "hotmail.com": ("smtp-mail.outlook.com", 587), "hotmail.fr": ("smtp-mail.outlook.com", 587),
    "live.com": ("smtp-mail.outlook.com", 587), "live.fr": ("smtp-mail.outlook.com", 587),
    "yahoo.com": ("smtp.mail.yahoo.com", 465), "yahoo.fr": ("smtp.mail.yahoo.com", 465),
    "icloud.com": ("smtp.mail.me.com", 587), "me.com": ("smtp.mail.me.com", 587),
    "orange.fr": ("smtp.orange.fr", 465), "wanadoo.fr": ("smtp.orange.fr", 465),
    "free.fr": ("smtp.free.fr", 465), "laposte.net": ("smtp.laposte.net", 465),
}
AIDE_MOT_DE_PASSE = {
    "smtp.gmail.com": "Gmail : active la validation en 2 étapes, puis crée un « mot de passe d'application » sur "
                      "https://myaccount.google.com/apppasswords (16 lettres). Ce n'est PAS ton mot de passe Gmail.",
    "smtp.mail.yahoo.com": "Yahoo : Sécurité du compte > « Générer un mot de passe d'application ».",
    "smtp.mail.me.com": "iCloud : https://account.apple.com > Connexion et sécurité > « Mots de passe pour app ».",
    "smtp-mail.outlook.com": "Outlook/Hotmail : Microsoft peut refuser l'envoi par mot de passe ; si l'essai échoue, "
                             "utilise une adresse Gmail pour l'envoi.",
}


def fichier_mail() -> Path:
    return Path(os.environ.get("ALFRED_MAIL_ENV") or Path.home() / ".alfred" / "newsletter-mail.env")


def lire_mail() -> dict:
    f = fichier_mail()
    if not f.exists():
        return {}
    conf = {}
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if "=" in ligne and not ligne.lstrip().startswith("#"):
            k, v = ligne.split("=", 1)
            conf[k.strip()] = v.strip()
    return conf


def ecrire_mail(conf: dict) -> Path:
    f = fichier_mail()
    f.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as h:
        h.write("# Newsletter Alfred : identifiants d'envoi. Ne partage jamais ce fichier.\n")
        h.writelines(f"{k}={v}\n" for k, v in conf.items())
    try:
        os.chmod(f, 0o600)
    except OSError:
        pass
    return f


def serveur_pour(adresse: str) -> tuple[str, int] | None:
    return FOURNISSEURS.get(adresse.rsplit("@", 1)[-1].lower().strip())


def texte_brut(page: str) -> str:
    t = re.sub(r"(?is)<(style|script)\b.*?</\1>", "", page)
    t = re.sub(r"(?i)<br\s*/?>|</(p|li|tr|h[1-6]|div|section)>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return "\n".join(l.strip() for l in re.sub(r"[ \t]+", " ", t).splitlines() if l.strip())


def construire_mail(page: str, sujet: str, expediteur: str, destinataire: str) -> EmailMessage:
    m = EmailMessage()
    m["Subject"], m["From"], m["To"] = sujet, expediteur, destinataire
    m.set_content(texte_brut(page))
    m.add_alternative(page, subtype="html")
    return m


def envoyer_mail(page: str, sujet: str, conf: dict | None = None, smtp_ssl=smtplib.SMTP_SSL,
                 smtp=smtplib.SMTP) -> str:
    conf = conf if conf is not None else lire_mail()
    manque = [k for k in ("SMTP_HOTE", "SMTP_PORT", "SMTP_UTILISATEUR", "SMTP_MOT_DE_PASSE") if not conf.get(k)]
    if manque:
        raise ErreurNewsletter("Envoi par mail pas encore réglé : lance `newsletter.py mail-configurer` "
                               "toi-même dans un terminal.")
    hote, port = conf["SMTP_HOTE"], int(conf["SMTP_PORT"])
    user, mdp = conf["SMTP_UTILISATEUR"], conf["SMTP_MOT_DE_PASSE"]
    dest = conf.get("MAIL_DESTINATAIRE") or user
    msg = construire_mail(page, sujet, user, dest)
    ctx = ssl.create_default_context()
    try:
        if port == 465:
            with smtp_ssl(hote, port, context=ctx, timeout=30) as s:
                s.login(user, mdp)
                s.send_message(msg)
        else:
            with smtp(hote, port, timeout=30) as s:
                s.starttls(context=ctx)
                s.login(user, mdp)
                s.send_message(msg)
    except smtplib.SMTPAuthenticationError:
        raise ErreurNewsletter("Connexion refusée par la boîte mail : il faut un « mot de passe d'application », "
                               "pas ton mot de passe habituel. Relance `newsletter.py mail-configurer`.") from None
    except (smtplib.SMTPException, OSError) as x:
        raise ErreurNewsletter(f"Le mail n'est pas parti ({type(x).__name__}). Vérifie ta connexion, "
                               "puis `newsletter.py mail-tester`.") from None
    return dest


def mail_configurer(entree=input, secret=getpass.getpass) -> int:
    print("Réglage de l'envoi par mail. Ton mot de passe ne s'affiche pas et reste sur cet ordinateur,\n"
          f"dans {fichier_mail()} (jamais dans le coffre).\n")
    adresse = entree("Ton adresse mail (celle qui envoie) : ").strip()
    if "@" not in adresse:
        print("Adresse invalide.", file=sys.stderr)
        return 1
    srv = serveur_pour(adresse)
    if srv:
        hote, port = srv
    else:
        hote = entree("Serveur SMTP de ta boîte (ex. smtp.exemple.fr) : ").strip()
        port = int(entree("Port (465 ou 587) : ").strip() or "465")
    if hote in AIDE_MOT_DE_PASSE:
        print("\n" + AIDE_MOT_DE_PASSE[hote] + "\n")
    mdp = secret("Mot de passe d'application (invisible) : ").strip().replace(" ", "")
    dest = entree(f"Adresse qui reçoit la newsletter [Entrée = {adresse}] : ").strip() or adresse
    f = ecrire_mail({"SMTP_HOTE": hote, "SMTP_PORT": str(port), "SMTP_UTILISATEUR": adresse,
                     "SMTP_MOT_DE_PASSE": mdp, "MAIL_DESTINATAIRE": dest})
    print(f"Enregistré dans {f}. Teste maintenant : newsletter.py mail-tester")
    return 0


def sujet_du_jour(config: dict, jour: dt.date) -> str:
    return f"{config.get('titre', 'Ma lettre des marchés')} — {date_fr(jour)}"


# ---------------------------------------------------------------- planification

def commande_planification(heure: str, script: Path, config: Path, tous_les_jours: bool,
                           systeme: str | None = None, python: str | None = None,
                           envoyer: bool = False) -> list[str] | str:
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", heure):
        raise ErreurNewsletter("Heure au format HH:MM, par exemple 07:30.")
    systeme = systeme or platform.system()
    python = python or sys.executable
    option = " --envoyer" if envoyer else ""
    if systeme == "Windows":
        action = f'"{python}" "{script}" generer --config "{config}"{option}'
        cmd = ["schtasks", "/Create", "/TN", NOM_TACHE, "/TR", action, "/ST", heure, "/F"]
        cmd[2:2] = ["/SC", "DAILY"] if tous_les_jours else ["/SC", "WEEKLY", "/D", "MON,TUE,WED,THU,FRI"]
        return cmd
    h, m = heure.split(":")
    jours = "*" if tous_les_jours else "1-5"
    return (f'{int(m)} {int(h)} * * {jours} cd "{config.parent.parent}" && "{python}" "{script}" generer '
            f'--config "{config}"{option} {MARQUEUR_CRON}')


def planifier(heure: str | None, config: Path, tous_les_jours: bool, retirer: bool, oui: bool,
              systeme: str | None = None, lancer=subprocess.run, envoyer: bool = False) -> int:
    systeme = systeme or platform.system()
    script = Path(__file__).resolve()
    if retirer:
        cmd = ["schtasks", "/Delete", "/TN", NOM_TACHE, "/F"] if systeme == "Windows" else "crontab (ligne alfred-newsletter)"
    else:
        if not heure:
            raise ErreurNewsletter("Donne l'heure : --heure 07:30")
        if envoyer and not lire_mail():
            raise ErreurNewsletter("Règle d'abord l'envoi par mail : `newsletter.py mail-configurer` dans un terminal.")
        cmd = commande_planification(heure, script, config.resolve(), tous_les_jours, systeme, envoyer=envoyer)
    affichage = " ".join(f'"{c}"' if " " in c else c for c in cmd) if isinstance(cmd, list) else cmd
    if not oui:
        print(("Retirer" if retirer else "Programmer") + " la newsletter :")
        print(f"  {affichage}")
        print("\nCONFIRMATION REQUISE : demande l'accord de l'utilisateur, puis relance avec --oui.")
        return CODE_CONFIRMATION
    if isinstance(cmd, list):
        r = lancer(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise ErreurNewsletter(f"Le Planificateur de tâches a refusé : {(r.stderr or r.stdout).strip()}")
    else:
        actuel = lancer(["crontab", "-l"], capture_output=True, text=True)
        lignes = [l for l in (actuel.stdout or "").splitlines() if MARQUEUR_CRON not in l]
        if not retirer:
            lignes.append(cmd)
        r = lancer(["crontab", "-"], input="\n".join(lignes) + "\n", capture_output=True, text=True)
        if r.returncode != 0:
            raise ErreurNewsletter(f"crontab a refusé : {r.stderr.strip()}")
    print("Planification retirée." if retirer else f"Newsletter programmée à {heure}"
          + (" tous les jours" if tous_les_jours else " du lundi au vendredi")
          + (", envoyée par mail." if envoyer else "."))
    return 0


# ---------------------------------------------------------------- entrée

def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    i = s.add_parser("init"); i.add_argument("--dossier", type=Path, default=Path("newsletter"))
    g = s.add_parser("generer"); g.add_argument("--config", type=Path, default=Path("newsletter/config.json"))
    g.add_argument("--mot", type=Path, help="fichier texte : le mot du jour (factuel, jamais un conseil)")
    g.add_argument("--hors-ligne", type=Path, help="données déjà collectées (JSON), sans réseau")
    g.add_argument("--date", help="AAAA-MM-JJ (par défaut aujourd'hui)")
    g.add_argument("--envoyer", action="store_true", help="envoie aussi le numéro par mail")
    s.add_parser("mail-configurer"); s.add_parser("mail-tester")
    pl = s.add_parser("planifier"); pl.add_argument("--heure"); pl.add_argument("--tous-les-jours", action="store_true")
    pl.add_argument("--envoyer", action="store_true", help="chaque numéro part aussi par mail")
    pl.add_argument("--retirer", action="store_true"); pl.add_argument("--oui", action="store_true")
    pl.add_argument("--config", type=Path, default=Path("newsletter/config.json"))
    a = p.parse_args(argv)
    try:
        if a.cmd == "init":
            a.dossier.mkdir(parents=True, exist_ok=True)
            cible = a.dossier / "config.json"
            if cible.exists():
                print(f"{cible} existe déjà : je le garde.")
            else:
                conf = dict(CONFIG_DEFAUT, dossier_sortie=str(a.dossier))
                cible.write_text(json.dumps(conf, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"Config créée : {cible} (modifie les actions, devises et flux à ton goût).")
            return 0
        if a.cmd == "generer":
            config = charger_config(a.config)
            base = a.config.parent.parent if a.config.exists() else Path.cwd()
            dossier = Path(config.get("dossier_sortie", "newsletter"))
            dossier = dossier if dossier.is_absolute() else base / dossier
            mot = a.mot.read_text(encoding="utf-8").strip() if a.mot else ""
            hl = json.loads(a.hors_ligne.read_text(encoding="utf-8")) if a.hors_ligne else None
            jour = dt.date.fromisoformat(a.date) if a.date else None
            f = generer(config, dossier, jour, mot, hl)
            print(f"Newsletter prête : {f}")
            if a.envoyer:
                dest = envoyer_mail(f.read_text(encoding="utf-8"), sujet_du_jour(config, jour or dt.date.today()))
                print(f"Envoyée par mail à {dest}.")
            return 0
        if a.cmd == "mail-configurer":
            return mail_configurer()
        if a.cmd == "mail-tester":
            page = ("<!DOCTYPE html><html lang=\"fr\"><meta charset=\"utf-8\"><body style=\"font-family:system-ui\">"
                    "<h2>Ça marche !</h2><p>Ta newsletter Alfred arrivera ici, à l'heure choisie.</p>"
                    f"<p><small>{e(AVERTISSEMENT)}</small></p></body></html>")
            dest = envoyer_mail(page, "Alfred : mail d'essai de ta newsletter")
            print(f"Mail d'essai envoyé à {dest}. Regarde ta boîte (et les spams).")
            return 0
        if a.cmd == "planifier":
            return planifier(a.heure, a.config, a.tous_les_jours, a.retirer, a.oui, envoyer=a.envoyer)
    except ErreurNewsletter as e_:
        print(f"Erreur : {e_}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
