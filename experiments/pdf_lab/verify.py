"""Verify hashes, unique identity, evidence addresses, PDF text and dynamic shape."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
m = json.loads((root / 'gold.json').read_text())
docs = {d['document_id']: d for d in m['documents']}
assert len(docs) == len(m['documents'])
assert len(set(q['id'] for q in m['questions'])) == len(m['questions'])
assert len(docs) == len(m['questions'])
assert set(p.relative_to(root).as_posix() for p in (root / 'pdfs').iterdir()) == {d['path'] for d in docs.values()}
for k,d in docs.items():
    p = root / d['path']
    assert p.suffix == '.pdf'
    assert sha256(p.read_bytes()).hexdigest() == d['sha256']
    pages = subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True).strip().split('\f')
    assert len(pages) == d['pages'], (k,len(pages))
    assert all(k in v and 'SYNTHETIC TRAINING DATA' in v for v in pages), k
for q in m['questions']:
    for e in q['evidence']:
        assert 1 <= e['page'] <= docs[e['document_id']]['pages'], q['id']
print(f"Verified {len(docs)} PDFs and {len(m['questions'])} gold cases")
