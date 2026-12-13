"""Données de marché gratuites, sans clé : indices, actions, matières, crypto (Yahoo Finance),
devises (taux de référence BCE), taux à 10 ans (BCE, zone euro AAA ; Yahoo pour les États-Unis).

Chaque ligne indique sa source et si la valeur est « ok » ou « indisponible ». Jamais de valeur inventée.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 (alfred-newsletter)"}


def _get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _jour(ts: int) -> str:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat()


def yahoo(symbole: str, lire=_get) -> dict:
    """Dernier cours et variation depuis la clôture précédente (Yahoo Finance, graphique 10 jours)."""
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           f"{urllib.parse.quote(symbole)}?range=10d&interval=1d")
    res = json.loads(lire(url))["chart"]["result"][0]
    meta = res["meta"]
    cours = meta.get("regularMarketPrice")
    brut = res.get("indicators", {}).get("quote", [{}])[0].get("close") or []
    stamps = res.get("timestamp") or []
    paires = [(t, c) for t, c in zip(stamps, brut) if c is not None] if len(stamps) == len(brut) else []
    closes = [c for c in brut if c is not None]
    # Clôture précédente : avant-dernière clôture journalière (plus fiable que chartPreviousClose).
    precedent = closes[-2] if len(closes) >= 2 else meta.get("previousClose") or meta.get("chartPreviousClose")
    # Séance terminée (dernière barre du même jour que le dernier cours) : on prend sa clôture officielle.
    # Sur les contrats à terme (Brent, or), le dernier échange peut s'écarter du cours de compensation.
    rmt = meta.get("regularMarketTime")
    if len(paires) >= 2 and rmt and _jour(paires[-1][0]) == _jour(rmt):
        cours, precedent = paires[-1][1], paires[-2][1]
    if cours is None or not precedent:
        raise ValueError("cours manquant")
    return {"valeur": float(cours), "variation": round((cours / precedent - 1) * 100, 2), "precedent": float(precedent),
            "devise": meta.get("currency", ""), "horodatage": meta.get("regularMarketTime")}


def bce_devises(lire=_get) -> dict:
    """Taux de référence BCE : {code: (date, valeur pour 1 EUR, valeur de la veille ou None)}.
    Fichier des 90 derniers jours (le plus récent en premier) pour avoir aussi la veille."""
    racine = ET.fromstring(lire("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml"))
    jours = []
    for cube in racine.iter():
        if cube.tag.endswith("Cube") and "time" in cube.attrib:
            jours.append((cube.attrib["time"], {c.attrib["currency"]: float(c.attrib["rate"]) for c in cube}))
    jours.sort(key=lambda j: j[0], reverse=True)
    res = {}
    if jours:
        jour, taux = jours[0]
        veille = jours[1][1] if len(jours) > 1 else {}
        for code, v in taux.items():
            res[code] = (jour, v, veille.get(code))
    return res


def bce_taux_10ans(lire=_get) -> dict:
    """Taux à 10 ans de la zone euro (courbe AAA, BCE) : dernière valeur et écart avec la précédente."""
    url = ("https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y"
           "?lastNObservations=2&format=csvdata")
    lignes = list(csv.DictReader(io.StringIO(lire(url).decode("utf-8"))))
    vals = [(l["TIME_PERIOD"], float(l["OBS_VALUE"])) for l in lignes if l.get("OBS_VALUE")]
    if not vals:
        raise ValueError("pas de données BCE")
    date, v = vals[-1]
    ecart = round(v - vals[-2][1], 3) if len(vals) > 1 else None
    return {"valeur": v, "ecart_points": ecart, "date": date}


def collecter(config: dict, lire=_get) -> dict:
    """Interroge toutes les sources de la config. Une source en panne n'arrête pas le reste."""
    res = {"groupes": [], "erreurs": []}
    for groupe in config.get("marches", []):
        lignes = []
        for item in groupe["items"]:
            ligne = {"nom": item["nom"], "symbole": item["symbole"], "source": "Yahoo Finance"}
            try:
                ligne.update(yahoo(item["symbole"], lire))
                ligne["etat"] = "ok"
            except Exception as e:
                ligne["etat"] = "indisponible"
                res["erreurs"].append(f"{item['nom']} ({item['symbole']}) : {type(e).__name__}")
            lignes.append(ligne)
        res["groupes"].append({"titre": groupe["titre"], "lignes": lignes})
    devises = config.get("devises", [])
    if devises:
        lignes = []
        try:
            taux = bce_devises(lire)
            for code in devises:
                if code in taux:
                    jour, v, prec = taux[code]
                    lignes.append({"nom": f"EUR/{code}", "valeur": v, "date": jour, "precedent": prec,
                                   "variation": round((v / prec - 1) * 100, 2) if prec else None,
                                   "source": "BCE (taux de référence)", "etat": "ok", "devise_bce": True})
        except Exception as e:
            res["erreurs"].append(f"Devises BCE : {type(e).__name__}")
        res["groupes"].append({"titre": "Devises (pour 1 €)", "lignes": lignes})
    if config.get("taux", True):
        lignes = []
        try:
            t = bce_taux_10ans(lire)
            lignes.append({"nom": "Taux 10 ans zone euro (AAA)", "valeur": t["valeur"], "ecart_points": t["ecart_points"],
                           "date": t["date"], "source": "BCE", "etat": "ok", "unite": "%"})
        except Exception as e:
            res["erreurs"].append(f"Taux BCE : {type(e).__name__}")
        try:
            t = yahoo("^TNX", lire)
            lignes.append({"nom": "Taux 10 ans États-Unis", "valeur": t["valeur"],
                           "ecart_points": round(t["valeur"] - t["precedent"], 3),
                           "source": "Yahoo Finance", "etat": "ok", "unite": "%"})
        except Exception as e:
            res["erreurs"].append(f"Taux US : {type(e).__name__}")
        res["groupes"].append({"titre": "Taux", "lignes": lignes})
    return res


def hausses_baisses(marches: dict, nombre: int = 3) -> dict:
    """Les plus fortes hausses ET baisses du jour, toutes lignes confondues (hors devises et taux)."""
    lignes = [l for g in marches["groupes"] for l in g["lignes"]
              if l.get("etat") == "ok" and isinstance(l.get("variation"), (int, float)) and l.get("unite") != "%"
              and not l.get("devise_bce")]
    tri = sorted(lignes, key=lambda l: l["variation"], reverse=True)
    return {"hausses": [l for l in tri if l["variation"] > 0][:nombre],
            "baisses": [l for l in reversed(tri) if l["variation"] < 0][:nombre]}
