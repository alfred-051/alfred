"""Hook Stop : si une note suivie par le tableau Alfred a changé depuis la dernière
synchronisation, demande à Claude de mettre le tableau à jour avant de finir son tour.

  python .claude/hooks/alfred-stop.py         -> mode hook (lit le JSON du hook sur stdin)
  python .claude/hooks/alfred-stop.py check   -> affiche les fichiers à synchroniser
  python .claude/hooks/alfred-stop.py mark    -> enregistre l'état actuel comme synchronisé
"""
import json, os, sys, hashlib
for _f in (sys.stdout, sys.stderr):  # Windows : sortie en UTF-8, sinon accents illisibles
    try:
        _f.reconfigure(encoding='utf-8')
    except Exception:
        pass
from pathlib import Path

root = Path(os.environ.get('CLAUDE_PROJECT_DIR') or Path(__file__).resolve().parents[2])
STATE = root / '.claude' / 'alfred-last-sync.json'
PY = '"' + sys.executable + '"'


def tracked():
    files = []
    for pat in ('10-projets/*/*.md', '10-projets/*/*.txt', '50-programmes/*.txt', '40-journal/*.md'):
        files += [p.relative_to(root).as_posix() for p in sorted(root.glob(pat))]
    return files


def digest(rel):
    try:
        return hashlib.sha1((root / rel).read_bytes()).hexdigest()
    except OSError:
        return None


def load():
    try:
        return json.loads(STATE.read_text(encoding='utf-8'))
    except Exception:
        return {'files': {}, 'nagged': None}


def save(state):
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding='utf-8')


mode = sys.argv[1] if len(sys.argv) > 1 else 'hook'
state = load()
cur = {f: digest(f) for f in tracked()}
old = state.get('files', {})
diff = sorted(f for f in cur if cur[f] != old.get(f)) + sorted(f for f in old if f not in cur)

if mode == 'mark':
    save({'files': cur, 'nagged': None})
    print('Alfred : tableau marqué comme à jour (%d fichiers suivis).' % len(cur))
    sys.exit(0)
if mode == 'check':
    print('\n'.join(diff) if diff else 'Alfred à jour.')
    sys.exit(0)

# Mode hook : ne jamais bloquer Claude en cas de problème.
try:
    data = json.load(sys.stdin)
except Exception:
    data = {}
if not diff or '{{PRENOM}}' in (root / 'CLAUDE.md').read_text(encoding='utf-8'):
    sys.exit(0)
sig = hashlib.sha1('|'.join(diff).encode()).hexdigest()
if data.get('stop_hook_active') and state.get('nagged') == sig:
    sys.exit(0)  # déjà demandé pour ces mêmes changements : on ne boucle pas
state['nagged'] = sig
save(state)
print(json.dumps({'decision': 'block', 'reason': (
    f'Tableau Alfred à mettre à jour : {len(diff)} note(s) modifiée(s) ({", ".join(diff[:12])}'
    + (' ...' if len(diff) > 12 else '') + '). '
    'Suis alfred/synchro.md (page Alfred ou alfred/alfred-data.js), puis ' + PY + ' .claude/hooks/alfred-stop.py mark. '
    'Si rien ne change pour le tableau, lance seulement mark. Dis-le en une ligne.')}, ensure_ascii=True))
