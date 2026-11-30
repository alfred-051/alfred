"""Hook Stop : si des notes ont changé depuis la dernière mise à jour du graphe,
demande à Claude de mettre graphify à jour avant de finir son tour."""
import json, os, sys
from pathlib import Path

data = json.load(sys.stdin)
if data.get('stop_hook_active'):  # déjà relancé une fois par ce hook : on ne boucle pas
    sys.exit(0)

root = Path(os.environ.get('CLAUDE_PROJECT_DIR', '.'))
os.chdir(root)
sys.path.insert(0, str(root / '.claude' / 'graphify'))
try:
    from update import uncached_files
    _, _, un = uncached_files()
except Exception:
    sys.exit(0)  # graphify absent ou cassé : ne jamais bloquer Claude

PY = '"' + sys.executable + '"'
if un:
    print(json.dumps({'decision': 'block', 'reason': (
        f'Graphe graphify à jour ? Non : {len(un)} fichier(s) modifié(s) ({", ".join(un)}). '
        'Mets-le à jour : ' + PY + ' .claude/graphify/update.py prepare, extrais ces fichiers '
        '(directement si <= 3, sinon un sous-agent par lot de ~20) dans graphify-out/tmp/chunk<N>.json, '
        'puis ' + PY + ' .claude/graphify/update.py build. Dis-le en une ligne.')}))  # ASCII : sûr sous Windows
