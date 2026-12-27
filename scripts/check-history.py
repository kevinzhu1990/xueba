"""CI: previously committed review decisions must remain unchanged."""
import json
from pathlib import Path
import sys
prior=json.loads(Path(sys.argv[1]).read_text())
current=json.loads(Path('review/decisions.json').read_text())
if not isinstance(current,list) or current[:len(prior)]!=prior:
    sys.exit('审核记录只能追加。请恢复原记录，并追加新的决定。')
