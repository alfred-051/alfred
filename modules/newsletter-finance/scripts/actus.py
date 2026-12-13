"""Actualités par flux RSS / Atom : titre, source, lien, date ; classées par thème
(géopolitique, hausse, baisse, autre). Les titres sont cités tels quels, avec leur source."""
from __future__ import annotations

import email.utils
import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (alfred-newsletter)"}

# Racines de mots (on cherche le début du mot : « sanction » trouve « sanctions »).
MOTS = {
    "geopolitique": ["guerre", "conflit", "sanction", "otan", "nato", "iran", "russie", "russia", "ukrain", "chine",
                     "china", "taïwan", "taiwan", "israël", "israel", "gaza", "liban", "tarif", "tariff", "douane",
                     "élection", "election", "missile", "ormuz", "hormuz", "embargo", "sommet", "diplomat",
                     "géopolit", "geopolit", "war ", "ceasefire", "cessez-le-feu", "accord de libre-échange",
                     "trade deal", "trade war", "kremlin", "pentagone", "pentagon", "opep", "opec"],
    "hausse": ["hausse", "grimpe", "bondi", "record", "s'envole", "progress", "rebond", "rally", "surg", "jump",
               "soar", "rise", "gain", "climb", "higher"],
    "baisse": ["baisse", "chute", "recul", "plong", "dégringol", "repli", "falls", "drop", "slump", "plunge",
               "tumbl", "sink", "lower", "loss", "sell-off", "selloff"],
}
# Mise en garde : un titre qui avertit d'un risque n'est pas une « hausse », même s'il parle de « bull market ».
PRUDENCE = ["warn", "avert", "risque", "risk", "craint", "fear", "peur", "bulle", "bubble", "crash", "danger",
            "caution", "prudence", "méfi", "menace", "threat", "worr", "inquiét", "alert"]
# Hausse / baisse : seulement si l'article parle d'un marché, d'un prix ou d'une entreprise cotée.
MARCHE = ["bourse", "action", "marché", "indice", "cac", "nasdaq", "dow", "s&p", "wall street", "stock", "share",
          "market", "pétrole", "oil", "brent", "or ", "gold", "dollar", "euro", "bitcoin", "crypto", "taux", "yield",
          "bond", "obligat", "inflation", "prix", "price", "résultat", "earnings", "profit", "chiffre d'affaires",
          "revenue", "fed", "bce", "ecb", "banque centrale", "central bank", "valorisation", "capitalisation"]


def _texte(el, *noms) -> str:
    for n in noms:
        x = el.find(n)
        if x is not None and (x.text or "").strip():
            return html.unescape(re.sub(r"<[^>]+>", "", x.text)).strip()
    return ""


def _date(brut: str) -> datetime | None:
    if not brut:
        return None
    try:
        d = email.utils.parsedate_to_datetime(brut)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(brut.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def lire_flux(contenu: bytes, source: str) -> list[dict]:
    racine = ET.fromstring(contenu)
    atom = "{http://www.w3.org/2005/Atom}"
    articles = []
    for it in racine.iter("item"):
        articles.append({"titre": _texte(it, "title"), "lien": _texte(it, "link"),
                         "date": _date(_texte(it, "pubDate", "{http://purl.org/dc/elements/1.1/}date")),
                         "resume": _texte(it, "description")[:240], "source": source})
    for e in racine.iter(f"{atom}entry"):
        lien = e.find(f"{atom}link")
        articles.append({"titre": _texte(e, f"{atom}title"),
                         "lien": lien.attrib.get("href", "") if lien is not None else "",
                         "date": _date(_texte(e, f"{atom}updated", f"{atom}published")),
                         "resume": _texte(e, f"{atom}summary")[:240], "source": source})
    return [a for a in articles if a["titre"]]


def _contient(texte: str, racines: list[str]) -> bool:
    return any(re.search(rf"(?<!\w){re.escape(r)}", texte) for r in racines)


def classer(article: dict) -> str:
    t = f" {article['titre']} {article.get('resume', '')} ".lower()
    if _contient(t, MOTS["geopolitique"]):
        return "geopolitique"
    if _contient(t, MARCHE):
        if _contient(t, MOTS["baisse"]):
            return "baisse"
        if _contient(t, MOTS["hausse"]) and not _contient(t, PRUDENCE):
            return "hausse"
        return "marches"
    return "autre"


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read()


def collecter(flux: list[dict], max_par_theme: int = 5, heures: int = 36, lire=_get, maintenant=None) -> dict:
    maintenant = maintenant or datetime.now(timezone.utc)
    vus, tous, erreurs = set(), [], []
    for f in flux:
        try:
            arts = lire_flux(lire(f["url"]), f["nom"])
        except Exception as e:
            erreurs.append(f"{f['nom']} : {type(e).__name__}")
            continue
        for a in arts:
            cle = re.sub(r"\W+", "", a["titre"].lower())[:80]
            if cle in vus:
                continue
            if a["date"] and (maintenant - a["date"]).total_seconds() > heures * 3600:
                continue
            vus.add(cle)
            a["theme"] = classer(a)
            if f.get("garder") and a["theme"] not in f["garder"]:
                continue
            tous.append(a)
    tous.sort(key=lambda a: a["date"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    themes = {t: [a for a in tous if a["theme"] == t][:max_par_theme] for t in ("geopolitique", "hausse", "baisse", "marches", "autre")}
    return {"themes": themes, "nb": len(tous), "erreurs": erreurs}
