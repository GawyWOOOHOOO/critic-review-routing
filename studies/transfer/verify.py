from pathlib import Path
import hashlib,subprocess,sys
for line in Path('artifacts.sha256').read_text().splitlines():
    digest,name=line.split(maxsplit=1)
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
assert subprocess.check_output([sys.executable,'analyze.py'])==Path('results.json').read_bytes()
assert subprocess.check_output([sys.executable,'replication.py'])==Path('replication-results.json').read_bytes()
print('Manifest and recomputed capture/shuffle results match.')
