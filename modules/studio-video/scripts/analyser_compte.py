"""Analyser un compte : vues de chaque vidéo, médiane, vidéos à 3x la médiane ou plus.

    python analyser_compte.py <lien du compte ou de la playlist> [--max 60] [--seuil 3] [--sortie dossier]
    python analyser_compte.py --csv mes-videos.csv        (colonnes : titre, vues [, date, lien])

Source : yt-dlp (module Python ou commande), sans téléchargement des vidéos.
YouTube marche bien ; TikTok/Instagram selon les jours : sinon, relève les vues à la main dans un CSV.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import statistics
import subprocess
import sys
from pathlib import Path


class ErreurAnalyse(Exception):
    pass


def lister_videos(lien: str, maximum: int = 60) -> list[dict]:
    """Liste rapide (sans téléchargement) des vidéos d'un compte via yt-dlp."""
    options = {"extract_flat": "in_playlist", "quiet": True, "skip_download": True,
               "playlistend": maximum, "no_warnings": True}
    try:
        import yt_dlp  # type: ignore
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(lien, download=False)
    except ImportError:
        exe = shutil.which("yt-dlp")
        if not exe:
            raise ErreurAnalyse("yt-dlp n'est pas installé : python -m pip install yt-dlp") from None
        r = subprocess.run([exe, "--flat-playlist", "-J", "--playlist-end", str(maximum), lien],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            raise ErreurAnalyse(f"yt-dlp a échoué : {r.stderr.strip()[-300:]}")
        info = json.loads(r.stdout)
    except Exception as e:  # erreurs de yt-dlp (compte privé, blocage…)
        raise ErreurAnalyse(f"yt-dlp n'a pas pu lire ce compte : {e}") from None
    return normaliser(info.get("entries") or [info])


def normaliser(entrees: list[dict]) -> list[dict]:
    videos = []
    for e in entrees:
        if not e:
            continue
        if e.get("_type") == "playlist" and e.get("entries"):  # onglets (YouTube : Vidéos, Shorts)
            videos.extend(normaliser(e["entries"]))
            continue
        vues = e.get("view_count")
        videos.append({
            "titre": (e.get("title") or e.get("description") or "").strip()[:90],
            "vues": int(vues) if isinstance(vues, (int, float)) else None,
            "date": e.get("upload_date") or e.get("timestamp") or "",
            "duree": e.get("duration"),
            "lien": e.get("url") or e.get("webpage_url") or "",
        })
    return videos


def lire_csv(chemin: Path) -> list[dict]:
    videos = []
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        for ligne in csv.DictReader(f):
            brut = (ligne.get("vues") or "").replace(" ", "").replace(" ", "").replace(",", ".")
            mult = 1
            if brut.lower().endswith("k"):
                mult, brut = 1000, brut[:-1]
            elif brut.lower().endswith("m"):
                mult, brut = 1_000_000, brut[:-1]
            try:
                vues = int(float(brut) * mult)
            except ValueError:
                vues = None
            videos.append({"titre": ligne.get("titre", ""), "vues": vues,
                           "date": ligne.get("date", ""), "duree": None, "lien": ligne.get("lien", "")})
    return videos


def analyser(videos: list[dict], seuil: float = 3.0) -> dict:
    """Médiane du compte, ratio de chaque vidéo, et les vidéos au-dessus du seuil."""
    comptees = [v for v in videos if v.get("vues") is not None]
    if not comptees:
        raise ErreurAnalyse("Aucune vue lisible : la plateforme ne les donne pas. Relève-les dans un CSV (--csv).")
    mediane = statistics.median(v["vues"] for v in comptees)
    for v in comptees:
        v["ratio"] = round(v["vues"] / mediane, 2) if mediane else None
    classees = sorted(comptees, key=lambda v: v["vues"], reverse=True)
    outliers = [v for v in classees if mediane and v["vues"] >= seuil * mediane]
    return {
        "nb_videos": len(videos),
        "nb_avec_vues": len(comptees),
        "mediane": mediane,
        "moyenne": round(statistics.mean(v["vues"] for v in comptees)),
        "seuil": seuil,
        "outliers": outliers,
        "plus_faibles": classees[-3:][::-1] if len(classees) > 3 else [],
        "videos": classees,
    }


def rapport(res: dict) -> str:
    l = [f"{res['nb_avec_vues']} vidéos avec des vues (sur {res['nb_videos']}).",
         f"Médiane du compte : {res['mediane']:,.0f} vues · moyenne : {res['moyenne']:,} vues".replace(",", " "),
         "",
         f"Vidéos à {res['seuil']:g}x la médiane ou plus ({len(res['outliers'])}) : le vrai signal, à étudier image par image."]
    for v in res["outliers"]:
        l.append(f"  x{v['ratio']:<6} {v['vues']:>10,}  {v['titre']}  {v['lien']}".replace(",", " "))
    if not res["outliers"]:
        l.append("  (aucune : pas de format qui sort du lot sur cette période)")
    if res["plus_faibles"]:
        l.append("\nÀ comparer (les plus faibles) :")
        for v in res["plus_faibles"]:
            l.append(f"  x{v['ratio']:<6} {v['vues']:>10,}  {v['titre']}".replace(",", " "))
    return "\n".join(l)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lien", nargs="?")
    p.add_argument("--csv", type=Path)
    p.add_argument("--max", type=int, default=60)
    p.add_argument("--seuil", type=float, default=3.0)
    p.add_argument("--sortie", type=Path, help="dossier où écrire analyse.json et videos.csv")
    a = p.parse_args(argv)
    if not a.lien and not a.csv:
        p.error("donne un lien de compte ou --csv")
    try:
        videos = lire_csv(a.csv) if a.csv else lister_videos(a.lien, a.max)
        res = analyser(videos, a.seuil)
    except ErreurAnalyse as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(rapport(res))
    if a.sortie:
        a.sortie.mkdir(parents=True, exist_ok=True)
        (a.sortie / "analyse.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        with open(a.sortie / "videos.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["titre", "vues", "ratio", "date", "duree", "lien"], extrasaction="ignore")
            w.writeheader()
            w.writerows(res["videos"])
        print(f"\nÉcrit : {a.sortie / 'analyse.json'} et videos.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
