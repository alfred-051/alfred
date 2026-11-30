"""Mise à jour incrémentale du graphe graphify de ce coffre (remplace /graphify --update sur Windows).

Lancer depuis la racine du coffre avec `py` (python3 est un raccourci Microsoft Store ici) :
  py .claude/graphify/update.py check     -> nombre de fichiers à ré-extraire (rapide, pour le hook)
  py .claude/graphify/update.py prepare   -> liste les fichiers à ré-extraire dans graphify-out/tmp/uncached.txt
  (extraction : un sous-agent par lot de ~20 fichiers, ou directement si <= 3 fichiers,
   chaque lot écrit son JSON dans graphify-out/tmp/chunk<N>.json, schéma du skill graphify)
  py .claude/graphify/update.py build     -> fusionne avec le cache, reconstruit graph.json, rapport, HTML

Seuls les fichiers nouveaux ou modifiés sont ré-extraits : tout le reste vient du cache graphify-out/cache.
"""
import json, re, sys, shutil
from pathlib import Path
from graphify.detect import detect, save_manifest
from graphify.cache import check_semantic_cache, save_semantic_cache, prune_semantic_cache, file_hash

ROOT = Path('.')
TMP = ROOT / 'graphify-out' / 'tmp'  # dans graphify-out/, ignoré par detect
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')
rel = lambda f: Path(f).resolve().relative_to(ROOT.resolve()).as_posix()


def corpus():
    det = detect(ROOT)
    docs = [f for k, v in det['files'].items() if k != 'code' for f in v]
    return det, docs


def uncached_files():
    det, docs = corpus()
    _, _, _, un = check_semantic_cache(docs, root=ROOT)
    return det, docs, [rel(f) for f in un]


def load_chunks(paths=None):
    nodes, edges = [], []
    for p in paths or sorted(TMP.glob('chunk*.json')):
        try:
            d = json.loads(p.read_text(encoding='utf-8'))
            nodes += d['nodes']; edges += d['edges']
        except Exception as e:
            print(f'ATTENTION : {p.name} illisible, ignoré ({str(e)[:60]})')
    # Id canonique des nœuds-fichiers (label = nom du fichier) = slug du chemin complet,
    # pour que les variantes d'id produites par des lots différents se rejoignent.
    remap = {}
    for n in nodes:
        n['source_file'] = (n.get('source_file') or '').replace('\\', '/')
        if n['source_file'] and n.get('label') == n['source_file'].split('/')[-1]:
            remap[n['id']] = slug(n['source_file'])
    known = {slug(n['source_file']) for n in nodes if n['source_file']}

    def canon(i):
        if i in remap: return remap[i]
        for suf in ('_md', '_txt', '_pdf'):
            if i + suf in known: return i + suf
        return i

    seen, out_n = set(), []
    for n in nodes:
        n['id'] = canon(n['id'])
        if n['id'] not in seen:
            seen.add(n['id']); out_n.append(n)
    out_e = []
    for e in edges:
        e['source_file'] = (e.get('source_file') or '').replace('\\', '/')
        e['source'], e['target'] = canon(e['source']), canon(e['target'])
        if e['source'] in seen and e['target'] in seen and e['source'] != e['target']:
            out_e.append(e)
    return out_n, out_e


def build():
    from graphify.extract import extract
    from graphify.build import build_from_json
    from graphify.cluster import cluster, score_all
    from graphify.analyze import god_nodes, surprising_connections, suggest_questions
    from graphify.report import generate
    from graphify.export import to_json, to_html

    new_n, new_e = load_chunks()
    if new_n:
        # Seuls les fichiers du lot peuvent être réécrits dans le cache : un nœud qui cite
        # une autre note ne doit pas écraser l'extraction complète de cette note.
        batch = (TMP / 'uncached.txt').read_text(encoding='utf-8').split()
        print('Fichiers mis en cache :', save_semantic_cache(new_n, new_e, root=ROOT, allowed_source_files=batch))
    det, docs, un = uncached_files()
    if un:
        print('ATTENTION : encore sans extraction :', ', '.join(un))
    nodes, edges, _, _ = check_semantic_cache(docs, root=ROOT)
    code = [Path(f) for f in det['files'].get('code', [])]
    ast = extract(code, root=ROOT) if code else {'nodes': [], 'edges': []}
    ids = {n['id'] for n in ast['nodes']}
    seen, sem_n = set(ids), []
    for n in nodes:
        if n['id'] not in seen:
            seen.add(n['id']); sem_n.append(n)
    ex = {'nodes': ast['nodes'] + sem_n, 'edges': ast['edges'] + edges, 'input_tokens': 0, 'output_tokens': 0}

    G = build_from_json(ex, root=ROOT)
    comms = cluster(G)
    coh = score_all(G, comms)
    # Libellé d'un groupe = son nœud le plus relié (évite un aller-retour avec Claude).
    labels = {k: max(v, key=G.degree) for k, v in comms.items()}
    labels = {k: G.nodes[n].get('label', n)[:45] for k, n in labels.items()}
    gods, surprises = god_nodes(G), surprising_connections(G, comms)
    qs = suggest_questions(G, comms, labels)
    rep = generate(G, comms, coh, labels, gods, surprises, det, {'input': 0, 'output': 0}, '.', suggested_questions=qs)
    Path('graphify-out/GRAPH_REPORT.md').write_text(rep, encoding='utf-8')
    to_json(G, comms, 'graphify-out/graph.json', force=True, community_labels=labels)
    to_html(G, comms, 'graphify-out/graph.html', community_labels=labels)
    save_manifest(det['files'], root=ROOT)
    # Ménage : entrées de cache des fichiers supprimés, modifiés ou exclus du graphe.
    pruned = prune_semantic_cache(ROOT, {file_hash(Path(f), ROOT) for f in docs})
    if pruned:
        print(f'Cache nettoyé : {pruned} entrée(s) inutile(s) supprimée(s)')
    shutil.rmtree(TMP, ignore_errors=True)
    for f in ('graphify-out/.needs_update', 'graphify-out/needs_update'):
        Path(f).unlink(missing_ok=True)
    print(f'Graphe : {G.number_of_nodes()} nœuds, {G.number_of_edges()} liens, {len(comms)} groupes')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'check':
        _, _, un = uncached_files()
        if un:
            print(f'{len(un)} fichier(s) modifié(s) depuis la dernière mise à jour du graphe : {", ".join(un)}')
    elif cmd == 'prepare':
        _, _, un = uncached_files()
        TMP.mkdir(exist_ok=True)
        (TMP / 'uncached.txt').write_text('\n'.join(un), encoding='utf-8')
        print(f'{len(un)} fichier(s) à extraire' + (' :' if un else ' : rien à faire.'))
        for f in un: print('  ' + f)
    elif cmd == 'build':
        build()
