"""Au démarrage de chaque session : projets actifs (titre + prochaine action),
dernier bilan de la semaine, et rappel si le graphe n'est pas à jour."""
import os, re, subprocess, sys
for _f in (sys.stdout, sys.stderr):  # Windows : sortie en UTF-8, sinon accents illisibles
    try:
        _f.reconfigure(encoding='utf-8')
    except Exception:
        pass
from pathlib import Path

root = Path(os.environ.get('CLAUDE_PROJECT_DIR') or Path(__file__).resolve().parents[2])

if '{{PRENOM}}' in (root / 'CLAUDE.md').read_text(encoding='utf-8'):
    print("=== Alfred n'est pas encore installé ===")
    print("Dis à l'utilisateur : tape « installe Alfred » (ou /installer-alfred) pour commencer.")
    sys.exit(0)

print('=== Projets actifs ===')
found = False
for f in sorted(root.glob('10-projets/*/README.md')):
    t = f.read_text(encoding='utf-8')
    if 'statut: actif' not in t:
        continue
    found = True
    title = (re.search(r'^# (.+)$', t, re.M) or [None, f.parent.name])[1]
    m = re.search(r'^## Prochaine action\s*\n+(.+)$', t, re.M)
    print(f'- {title} : {m.group(1).strip() if m else "(pas définie)"}')
if not found:
    print('(aucun projet actif)')

notes = sorted((root / '40-journal').glob('*-W*.md'))
print('\n=== Dernier bilan ===')
print(notes[-1].read_text(encoding='utf-8')[:800] if notes else '(aucun bilan)')

try:
    out = subprocess.run([sys.executable, '.claude/graphify/update.py', 'check'], cwd=root,
                         capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=25).stdout.strip()
    if out:
        print('\n=== Graphe ===\n' + out)
except Exception:
    pass

# Modules à la carte : proposer l'accueil tant qu'il n'a pas été montré.
try:
    import json
    etat_modules = root / '.claude' / 'alfred' / 'etat.json'
    etat = json.loads(etat_modules.read_text(encoding='utf-8')) if etat_modules.exists() else {}
    if not etat.get('accueil'):
        print("\n=== Accueil Alfred à montrer ===")
        print("Lance le skill alfred : message d'accueil, gestion des tokens, choix des modules.")
except Exception:
    pass
