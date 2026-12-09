import hashlib
import json
from pathlib import Path

root = Path('t20_r21_return')
p = root / 'CONTRIBUTION.json'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

c = json.loads(p.read_text(encoding='utf-8'))
independent = sha(root / 'INDEPENDENT_CHECK.json')
dependency = sha(root / 'DEPENDENCY_TEST.json')
execution = sha(root / 'EXECUTION.json')
for ref in c.get('verificationRefs', []):
    if ref.get('location', '').endswith('INDEPENDENT_CHECK.json'):
        ref['digest'] = independent
        ref['revision'] = 'r21-final'
c['verificationRefs'].append({'location': 'handoffs/T20/GUIDE-FORMALIZATION-R21/return/DEPENDENCY_TEST.json', 'revision': 'r21-final', 'digest': dependency, 'selector': 'withdrawal re-consumption'})
c['executionRecordRef']['digest'] = execution
c['executionRecordRef']['revision'] = 'r21-final'
p.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'independent_sha256': independent, 'dependency_sha256': dependency, 'execution_sha256': execution, 'bytes': p.stat().st_size}))
