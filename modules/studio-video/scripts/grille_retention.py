"""Grille de rétention seconde par seconde, remplie depuis les captures
TikTok Studio (vidéo > rétention) ou Instagram (Reel > Vue d'ensemble).

    python grille_retention.py creer --duree 30 --sortie video-12/retention.csv
    (remplis la colonne pct_restant : le % de spectateurs encore là à chaque seconde,
     et ce qu'il y a à l'écran : plan, texte, son ; laisse vide si tu ne lis pas la valeur)
    python grille_retention.py analyser video-12/retention.csv

L'analyse trouve les secondes où ça décroche le plus et l'étape de l'entonnoir à corriger en premier.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

COLONNES = ["seconde", "pct_restant", "plan", "texte", "son", "note"]
ETAPES = [  # (nom, début, fin) en secondes
    ("0-1 s : image 0 + premier mot", 0, 1),
    ("1-3 s : fin du hook", 1, 3),
    ("3-5 s : première preuve", 3, 5),
    ("5-15 s : le corps", 5, 15),
    ("15 s-fin : pic et fin", 15, None),
]


class ErreurGrille(Exception):
    pass


def creer(duree: int, sortie: Path) -> Path:
    if duree < 1 or duree > 600:
        raise ErreurGrille("Durée entre 1 et 600 secondes.")
    if sortie.exists():
        raise ErreurGrille(f"{sortie} existe déjà : je ne l'écrase pas.")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLONNES)
        for s in range(duree + 1):
            w.writerow([s, "100" if s == 0 else "", "", "", "", ""])
    return sortie


def lire(chemin: Path) -> list[dict]:
    lignes = []
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        for l in csv.DictReader(f):
            brut = (l.get("pct_restant") or "").replace("%", "").replace(",", ".").strip()
            l["seconde"] = int(float(l["seconde"]))
            l["pct"] = float(brut) if brut else None
            lignes.append(l)
    return sorted(lignes, key=lambda l: l["seconde"])


def interpoler(lignes: list[dict]) -> list[dict]:
    """Complète les secondes non lues par interpolation linéaire entre deux valeurs lues."""
    connues = [(l["seconde"], l["pct"]) for l in lignes if l["pct"] is not None]
    if len(connues) < 2:
        raise ErreurGrille("Il faut au moins deux valeurs de rétention (dont la seconde 0).")
    for l in lignes:
        if l["pct"] is not None:
            l["lu"] = True
            continue
        l["lu"] = False
        avant = [c for c in connues if c[0] < l["seconde"]]
        apres = [c for c in connues if c[0] > l["seconde"]]
        if avant and apres:
            (s0, p0), (s1, p1) = avant[-1], apres[0]
            l["pct"] = p0 + (p1 - p0) * (l["seconde"] - s0) / (s1 - s0)
    return [l for l in lignes if l["pct"] is not None]


def valeur_a(lignes: list[dict], seconde: float) -> float | None:
    for l in lignes:
        if l["seconde"] >= seconde:
            return l["pct"]
    return None


def analyser(lignes: list[dict], nb_chutes: int = 3) -> dict:
    lignes = interpoler(lignes)
    chutes = []
    for a, b in zip(lignes, lignes[1:]):
        perte = a["pct"] - b["pct"]
        chutes.append({"de": a["seconde"], "a": b["seconde"], "perte": round(perte, 1),
                       "plan": b.get("plan", ""), "texte": b.get("texte", ""), "son": b.get("son", ""),
                       "estimee": not (a["lu"] and b["lu"])})
    pires = sorted(chutes, key=lambda c: c["perte"], reverse=True)[:nb_chutes]
    fin = lignes[-1]["seconde"]
    etapes = []
    for nom, debut, fin_etape in ETAPES:
        fe = fin if fin_etape is None else min(fin_etape, fin)
        if debut >= fin:
            break
        p0, p1 = valeur_a(lignes, debut), valeur_a(lignes, fe)
        if p0 is None or p1 is None:
            continue
        perte = p0 - p1
        etapes.append({"etape": nom, "debut_pct": round(p0, 1), "fin_pct": round(p1, 1),
                       "perte": round(perte, 1), "perte_par_s": round(perte / max(fe - debut, 1), 1)})
    # Première étape faible : la première qui perd plus de 2x le rythme moyen de la vidéo.
    rythme = (lignes[0]["pct"] - lignes[-1]["pct"]) / max(fin, 1)
    faible = next((e for e in etapes if e["perte_par_s"] > 2 * rythme), None)
    return {"duree": fin, "fin_pct": round(lignes[-1]["pct"], 1), "pires_chutes": pires,
            "etapes": etapes, "premiere_etape_faible": faible, "rythme_moyen_par_s": round(rythme, 1)}


def rapport(res: dict) -> str:
    l = [f"Durée : {res['duree']} s · encore là à la fin : {res['fin_pct']} % · "
         f"perte moyenne : {res['rythme_moyen_par_s']} points par seconde", "", "Entonnoir :"]
    for e in res["etapes"]:
        l.append(f"  {e['etape']:<32} {e['debut_pct']:>5} % → {e['fin_pct']:>5} %  (-{e['perte']} pts, "
                 f"{e['perte_par_s']}/s)")
    l.append("\nLes secondes où ça décroche le plus :")
    for c in res["pires_chutes"]:
        quoi = " · ".join(x for x in (c["plan"], c["texte"], c["son"]) if x) or "(décris le plan, le texte et le son)"
        est = " (estimée)" if c["estimee"] else ""
        l.append(f"  {c['de']}→{c['a']} s : -{c['perte']} pts{est} — {quoi}")
    f = res["premiere_etape_faible"]
    l.append("")
    l.append(f"À corriger en premier : {f['etape']}." if f else "Pas d'étape nettement plus faible que les autres.")
    return "\n".join(l)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("creer"); c.add_argument("--duree", type=int, required=True); c.add_argument("--sortie", type=Path, required=True)
    an = s.add_parser("analyser"); an.add_argument("fichier", type=Path)
    a = p.parse_args(argv)
    try:
        if a.cmd == "creer":
            print(f"Grille créée : {creer(a.duree, a.sortie)} (remplis pct_restant seconde par seconde)")
        else:
            print(rapport(analyser(lire(a.fichier))))
    except (ErreurGrille, OSError, ValueError, KeyError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
