"""Connexion à l'API Meta (Instagram) : guide, configuration, vérification, stats, publication de Reels.

    python meta_connexion.py guide                 les étapes, expliquées simplement
    python meta_connexion.py configurer            une seule fois : échange ton jeton court contre un jeton de 60 jours
    python meta_connexion.py verifier              le compte connecté et la date d'expiration du jeton
    python meta_connexion.py stats [--nombre 12]   vues, portée, partages… des derniers Reels + médiane
    python meta_connexion.py publier video.mp4 --legende a-publier.txt [--confirmer]

Le jeton est rangé HORS du coffre, dans ~/.alfred/meta.env (lisible par toi seul).
Il n'est jamais affiché, jamais écrit ailleurs. Sans --confirmer, publier ne publie rien.
"""
from __future__ import annotations

import argparse
import datetime as dt
import getpass
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VERSION_GRAPH = os.environ.get("ALFRED_META_GRAPH_VERSION", "v23.0")
GRAPH = f"https://graph.facebook.com/{VERSION_GRAPH}"
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{VERSION_GRAPH}"
CODE_CONFIRMATION = 3
PERMISSIONS = ["instagram_basic", "instagram_content_publish", "instagram_manage_insights",
               "pages_show_list", "pages_read_engagement", "business_management"]

GUIDE = f"""\
Connecter Instagram à Alfred (15 minutes, une seule fois)

1. Compte Instagram PROFESSIONNEL : Instagram > Paramètres > Type de compte > passer en compte
   professionnel (Créateur ou Entreprise). C'est gratuit.
2. Une PAGE Facebook liée : crée une page (même vide), puis dans Instagram > Paramètres >
   Centre de comptes, relie le compte Instagram à cette page.
3. Une APP Meta développeur : https://developers.facebook.com/apps > Créer une app >
   type « Entreprise ». Ajoute le produit « Instagram » (API avec connexion Facebook).
   Note l'identifiant de l'app et sa clé secrète (Paramètres > Général).
4. Un jeton COURT : https://developers.facebook.com/tools/explorer > choisis ton app >
   « Générer un jeton d'accès » avec ces autorisations :
   {", ".join(PERMISSIONS)}.
5. Lance : python meta_connexion.py configurer
   Colle l'identifiant, la clé secrète et le jeton court quand on te les demande (rien ne s'affiche,
   c'est normal). Le script les échange contre un jeton de 60 jours, trouve ton compte Instagram
   et range tout dans ~/.alfred/meta.env, HORS du coffre.
6. Vérifie : python meta_connexion.py verifier

Sécurité : ne colle jamais ces clés dans une note, un message ou un fichier du coffre.
Le jeton expire après ~60 jours : relance « configurer » quand « verifier » te le dit.
Pour tout couper : supprime ~/.alfred/meta.env et retire l'app sur facebook.com > Paramètres >
Intégrations professionnelles.
"""


class ErreurMeta(Exception):
    pass


# ---------------------------------------------------------------- fichier secret

def chemin_env() -> Path:
    return Path(os.environ.get("ALFRED_META_ENV") or Path.home() / ".alfred" / "meta.env")


def lire_env() -> dict:
    p = chemin_env()
    if not p.exists():
        raise ErreurMeta("Pas encore connecté : lance d'abord « meta_connexion.py guide » puis « configurer ».")
    valeurs = {}
    for ligne in p.read_text(encoding="utf-8").splitlines():
        if "=" in ligne and not ligne.lstrip().startswith("#"):
            k, v = ligne.split("=", 1)
            valeurs[k.strip()] = v.strip()
    return valeurs


def ecrire_env(valeurs: dict) -> Path:
    p = chemin_env()
    p.parent.mkdir(parents=True, exist_ok=True)
    contenu = "# Alfred : accès API Meta. Ne partage jamais ce fichier.\n" + "".join(
        f"{k}={v}\n" for k, v in valeurs.items())
    # Créé directement en 600 : jamais lisible par d'autres, même un instant.
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(contenu)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    return p


def masquer(texte: str, secrets: list[str]) -> str:
    for s in secrets:
        if s:
            texte = texte.replace(s, "***")
    return re.sub(r"(access_token|client_secret|fb_exchange_token)=[^&\s\"']+", r"\1=***", texte)


# ---------------------------------------------------------------- HTTP

def _http(methode: str, url: str, params: dict | None = None, donnees: bytes | None = None,
          entetes: dict | None = None) -> dict:
    """Une requête Graph ; renvoie le JSON. Remplacée dans les tests."""
    if params and methode == "GET":
        url = url + "?" + urllib.parse.urlencode(params)
    elif params:
        donnees = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=donnees, method=methode, headers=entetes or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", str(e))
        except Exception:
            msg = str(e)
        raise ErreurMeta(f"Meta a répondu : {msg}") from None
    except urllib.error.URLError as e:
        raise ErreurMeta(f"Pas de connexion à Meta : {e.reason}") from None


class Meta:
    def __init__(self, env: dict):
        self.env = env
        self.jeton = env.get("META_TOKEN", "")
        self.ig = env.get("META_IG_ID", "")

    def appel(self, methode: str, chemin: str, params: dict | None = None, **kw) -> dict:
        params = dict(params or {})
        params["access_token"] = self.jeton
        try:
            return _http(methode, f"{GRAPH}/{chemin.lstrip('/')}", params, **kw)
        except ErreurMeta as e:
            raise ErreurMeta(masquer(str(e), [self.jeton, self.env.get("META_APP_SECRET", "")])) from None


# ---------------------------------------------------------------- commandes

def configurer(app_id: str, secret: str, jeton_court: str, choix_page=None) -> dict:
    """Échange le jeton court, trouve le compte Instagram lié, enregistre. Renvoie un résumé sans secret."""
    secrets = [secret, jeton_court]
    try:
        rep = _http("GET", f"{GRAPH}/oauth/access_token", {
            "grant_type": "fb_exchange_token", "client_id": app_id,
            "client_secret": secret, "fb_exchange_token": jeton_court})
    except ErreurMeta as e:
        raise ErreurMeta(masquer(str(e), secrets)) from None
    jeton = rep.get("access_token")
    if not jeton:
        raise ErreurMeta("Meta n'a pas donné de jeton longue durée : vérifie l'identifiant et la clé de l'app.")
    expire = int(rep.get("expires_in") or 60 * 86400)
    meta = Meta({"META_TOKEN": jeton, "META_APP_SECRET": secret})
    pages = meta.appel("GET", "me/accounts", {"fields": "id,name,instagram_business_account{id,username}"})
    avec_ig = [p for p in pages.get("data", []) if p.get("instagram_business_account")]
    if not avec_ig:
        raise ErreurMeta("Aucune page Facebook reliée à un compte Instagram professionnel : refais les étapes 1 et 2 du guide.")
    page = avec_ig[0] if len(avec_ig) == 1 or not choix_page else choix_page(avec_ig)
    ig = page["instagram_business_account"]
    date_exp = (dt.date.today() + dt.timedelta(seconds=expire)).isoformat()
    ecrire_env({"META_APP_ID": app_id, "META_APP_SECRET": secret, "META_TOKEN": jeton,
                "META_PAGE_ID": page["id"], "META_IG_ID": ig["id"], "META_TOKEN_EXPIRE": date_exp})
    return {"page": page.get("name", ""), "instagram": ig.get("username", ""), "expire": date_exp,
            "fichier": str(chemin_env())}


def verifier(meta: Meta) -> dict:
    info = meta.appel("GET", meta.ig, {"fields": "username,media_count,followers_count"})
    exp = meta.env.get("META_TOKEN_EXPIRE", "")
    jours = (dt.date.fromisoformat(exp) - dt.date.today()).days if exp else None
    return {"instagram": info.get("username"), "publications": info.get("media_count"),
            "abonnes": info.get("followers_count"), "expire": exp, "jours_restants": jours}


METRIQUES = ["views", "reach", "saved", "shares", "comments", "likes", "total_interactions",
             "ig_reels_avg_watch_time"]


def stats(meta: Meta, nombre: int = 12) -> list[dict]:
    medias = meta.appel("GET", f"{meta.ig}/media", {
        "fields": "id,caption,media_product_type,timestamp,permalink", "limit": nombre}).get("data", [])
    lignes = []
    for m in medias:
        if m.get("media_product_type") != "REELS":
            continue
        valeurs = {}
        try:
            rep = meta.appel("GET", f"{m['id']}/insights", {"metric": ",".join(METRIQUES)})
        except ErreurMeta:  # une métrique refusée : on se replie sur l'essentiel
            rep = meta.appel("GET", f"{m['id']}/insights", {"metric": "reach,saved,shares"})
        for d in rep.get("data", []):
            vals = d.get("values") or [{}]
            valeurs[d["name"]] = vals[0].get("value", d.get("total_value", {}).get("value"))
        lignes.append({"date": (m.get("timestamp") or "")[:10], "titre": (m.get("caption") or "").split("\n")[0][:60],
                       "lien": m.get("permalink", ""), **valeurs})
    return lignes


def rapport_stats(lignes: list[dict]) -> str:
    if not lignes:
        return "Aucun Reel trouvé sur les dernières publications."
    l = [f"{'date':<11}{'vues':>9}{'portée':>9}{'partages':>9}{'enreg.':>8}{'comm.':>7}{'tps moyen':>11}  titre"]
    for x in lignes:
        tps = x.get("ig_reels_avg_watch_time")
        tps = f"{tps / 1000:.1f} s" if isinstance(tps, (int, float)) else "-"
        l.append(f"{x['date']:<11}{x.get('views', '-')!s:>9}{x.get('reach', '-')!s:>9}{x.get('shares', '-')!s:>9}"
                 f"{x.get('saved', '-')!s:>8}{x.get('comments', '-')!s:>7}{tps:>11}  {x['titre']}")
    vues = [x["views"] for x in lignes if isinstance(x.get("views"), (int, float))]
    if vues:
        med = statistics.median(vues)
        hauts = [x for x in lignes if isinstance(x.get("views"), (int, float)) and med and x["views"] >= 3 * med]
        l.append(f"\nMédiane : {med:,.0f} vues. Reels à 3x la médiane : {len(hauts)}.".replace(",", " "))
        for x in hauts:
            l.append(f"  {x['views']} vues  {x['titre']}  {x['lien']}")
    l.append("La rétention seconde par seconde n'est pas dans l'API : utilise grille_retention.py avec tes captures.")
    return "\n".join(l)


def verifier_legende(texte: str) -> list[str]:
    problemes = []
    if len(texte) > 2200:
        problemes.append(f"légende trop longue ({len(texte)} caractères, maximum 2 200)")
    if len(re.findall(r"#\w+", texte)) > 30:
        problemes.append("plus de 30 hashtags")
    if not texte.strip():
        problemes.append("légende vide")
    return problemes


def publier(meta: Meta, video: str, legende: str, confirmer: bool, attente_max: int = 600,
            pause: float = 5.0, sortie=print) -> int:
    distante = video.startswith(("http://", "https://"))
    taille = None
    if not distante:
        p = Path(video)
        if not p.is_file():
            raise ErreurMeta(f"Vidéo introuvable : {video}")
        taille = p.stat().st_size
        if taille > 300 * 1024 * 1024:
            raise ErreurMeta("Vidéo de plus de 300 Mo : fais une copie plus légère (crf 26).")
    problemes = verifier_legende(legende)
    if problemes:
        raise ErreurMeta("Légende à corriger : " + " ; ".join(problemes))
    compte = verifier(meta)
    if not confirmer:
        sortie(f"Prêt à publier sur @{compte['instagram']} :")
        sortie(f"  vidéo : {video}" + (f" ({taille / 1e6:.1f} Mo)" if taille else ""))
        sortie(f"  légende : {legende[:120]}{'…' if len(legende) > 120 else ''}")
        sortie("\nRIEN N'EST PUBLIÉ. Publier est public : montre la vidéo et la légende, attends un oui explicite,"
               " puis relance avec --confirmer.")
        return CODE_CONFIRMATION
    if distante:
        cont = meta.appel("POST", f"{meta.ig}/media", {"media_type": "REELS", "video_url": video, "caption": legende})
    else:
        cont = meta.appel("POST", f"{meta.ig}/media", {"media_type": "REELS", "upload_type": "resumable",
                                                        "caption": legende})
        uri = cont.get("uri") or f"{RUPLOAD}/{cont['id']}"
        try:
            _http("POST", uri, donnees=Path(video).read_bytes(), entetes={
                "Authorization": f"OAuth {meta.jeton}", "offset": "0", "file_size": str(taille)})
        except ErreurMeta as e:
            raise ErreurMeta(masquer(str(e), [meta.jeton])) from None
    ident = cont["id"]
    debut = time.monotonic()
    while True:
        st = meta.appel("GET", ident, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise ErreurMeta(f"Meta a refusé la vidéo ({st.get('status', code)}). Format conseillé : MP4 H.264, AAC, 9:16, 3 à 90 s.")
        if time.monotonic() - debut > attente_max:
            raise ErreurMeta("Meta traite encore la vidéo après 10 minutes : réessaie plus tard.")
        time.sleep(pause)
    pub = meta.appel("POST", f"{meta.ig}/media_publish", {"creation_id": ident})
    lien = meta.appel("GET", pub["id"], {"fields": "permalink"}).get("permalink", "")
    sortie(f"Publié sur @{compte['instagram']} : {lien}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("guide"); s.add_parser("configurer"); s.add_parser("verifier")
    st = s.add_parser("stats"); st.add_argument("--nombre", type=int, default=12)
    pu = s.add_parser("publier"); pu.add_argument("video"); pu.add_argument("--legende", type=Path, required=True)
    pu.add_argument("--confirmer", action="store_true")
    a = p.parse_args(argv)
    try:
        if a.cmd == "guide":
            print(GUIDE)
            return 0
        if a.cmd == "configurer":
            app_id = input("Identifiant de l'app Meta : ").strip()
            secret = getpass.getpass("Clé secrète de l'app (invisible) : ").strip()
            court = getpass.getpass("Jeton court de l'explorateur (invisible) : ").strip()

            def choisir(pages):
                for i, pg in enumerate(pages, 1):
                    print(f"  {i}. {pg.get('name')} → @{pg['instagram_business_account'].get('username')}")
                return pages[int(input("Numéro du compte à utiliser : ")) - 1]
            r = configurer(app_id, secret, court, choisir)
            print(f"Connecté : @{r['instagram']} (page {r['page']}). Jeton valable jusqu'au {r['expire']}, "
                  f"rangé dans {r['fichier']} (jamais affiché).")
            return 0
        meta = Meta(lire_env())
        if a.cmd == "verifier":
            r = verifier(meta)
            print(f"Connecté à @{r['instagram']} ({r['publications']} publications, {r['abonnes']} abonnés).")
            if r["jours_restants"] is not None:
                alerte = " → relance « configurer » bientôt" if r["jours_restants"] < 10 else ""
                print(f"Jeton valable jusqu'au {r['expire']} ({r['jours_restants']} jours){alerte}.")
            return 0
        if a.cmd == "stats":
            print(rapport_stats(stats(meta, a.nombre)))
            return 0
        if a.cmd == "publier":
            return publier(meta, a.video, a.legende.read_text(encoding="utf-8").strip(), a.confirmer)
    except ErreurMeta as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
