import hashlib
import json
from pathlib import Path

root = Path('t20_r20_return')
contribution_path = root / 'CONTRIBUTION.json'

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

independent_digest = sha(root / 'INDEPENDENT_CHECK.json')
execution_digest = sha(root / 'EXECUTION.json')
dependency_digest = sha(root / 'DEPENDENCY_TEST.json')

c = json.loads(contribution_path.read_text(encoding='utf-8'))
for ref in c.get('verificationRefs', []):
    if ref.get('location', '').endswith('INDEPENDENT_CHECK.json'):
        ref['digest'] = independent_digest
        ref['revision'] = 'r20-final'
c['verificationRefs'].append({
    'location': 'handoffs/T20/STOCK-FLOW-SEMANTICS-R20/return/DEPENDENCY_TEST.json',
    'revision': 'r20-final',
    'digest': dependency_digest,
    'selector': 'localized observation withdrawal and re-consumption'
})
c['executionRecordRef']['digest'] = execution_digest
c['executionRecordRef']['revision'] = 'r20-final'
contribution_path.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({
    'independent_sha256': independent_digest,
    'dependency_sha256': dependency_digest,
    'execution_sha256': execution_digest,
    'bytes': contribution_path.stat().st_size
}))
