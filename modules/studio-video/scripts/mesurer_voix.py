"""Mesure une voix (synthèse ou micro) AVANT de la monter : pauses longues et part de silence.

    python mesurer_voix.py voix.mp3 [--seuil-db -35] [--pause 0.6] [--json]

Verdict « à refaire » s'il y a plus de 3 pauses de plus de 0,6 s : c'est le signe d'un texte envoyé
phrase par phrase. Renvoie le texte en un seul bloc plutôt que de couper les silences (voix hachée).
Besoin de ffmpeg (et ffprobe) dans le PATH.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys

MAX_PAUSES = 3


def lire_silences(sortie_ffmpeg: str) -> list[tuple[float, float]]:
    """Extrait les silences (début, fin) de la sortie de `ffmpeg -af silencedetect`."""
    debuts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", sortie_ffmpeg)]
    fins = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", sortie_ffmpeg)]
    return [(max(0.0, d), f) for d, f in zip(debuts, fins)]


def analyser(silences: list[tuple[float, float]], duree: float, pause: float = 0.6) -> dict:
    """Ignore le silence du tout début et de la toute fin (ce ne sont pas des pauses dans la phrase)."""
    internes = [(d, f) for d, f in silences if d > 0.05 and f < duree - 0.05]
    total = sum(f - d for d, f in silences)
    longues = [(round(d, 2), round(f - d, 2)) for d, f in internes if f - d > pause]
    return {
        "duree_s": round(duree, 2),
        "silence_pct": round(100 * total / duree, 1) if duree else 0.0,
        "pauses_longues": len(longues),
        "detail": longues,
        "verdict": "à refaire" if len(longues) > MAX_PAUSES else "ok",
    }


def mesurer(fichier: str, seuil_db: float = -35, pause: float = 0.6) -> dict:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("ffmpeg introuvable : installe-le (Windows : winget install Gyan.FFmpeg ; Mac : brew install ffmpeg).")
    duree = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", fichier],
        capture_output=True, text=True, check=True).stdout.strip())
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", fichier, "-af",
                        f"silencedetect=noise={seuil_db}dB:d=0.25", "-f", "null", "-"],
                       capture_output=True, text=True)
    return analyser(lire_silences(r.stderr), duree, pause)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fichier")
    p.add_argument("--seuil-db", type=float, default=-35)
    p.add_argument("--pause", type=float, default=0.6)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    res = mesurer(a.fichier, a.seuil_db, a.pause)
    if a.json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print(f"Durée {res['duree_s']} s · silence {res['silence_pct']} % · pauses de plus de {a.pause} s : {res['pauses_longues']}")
        for debut, longueur in res["detail"]:
            print(f"  - à {debut} s : {longueur} s")
        print("Verdict : " + ("ok, tu peux monter (retouche minimale)." if res["verdict"] == "ok" else
                              "à refaire : renvoie le texte en UN seul bloc, ne coupe pas les silences."))
    return 0 if res["verdict"] == "ok" else 2


if __name__ == "__main__":
    sys.exit(main())
