import json
from pathlib import Path

p = Path('t20_r20_return/CONTRIBUTION.json')
c = json.loads(p.read_text(encoding='utf-8'))
obs = c['changes']['analyze']['analyze.observation']
seen = set()
renamed = None
for record in obs:
    old = record['id']
    if old in seen:
        archive = record['content']['nativeLocator']['archive']
        suffix = archive.replace('packs/', '').replace('_win_data.zip', '').replace('/', '-')
        new = old + '-' + suffix
        record['id'] = new
        renamed = (old, new)
        result = c['changes']['app']['app.result'][0]
        for key in ('usedKnowledgeRefs',):
            values = result['content'][key]
            for i, value in enumerate(values):
                if value.get('id') == old and i > 0:
                    values[i] = {'scope': 'riftbreaker', 'id': new, 'revision': record['context']['knowledgeRevision']}
                    break
        for i, value in enumerate(result['inputs']):
            if value.get('id') == old and i > 0:
                result['inputs'][i] = {'scope': 'riftbreaker', 'id': new, 'revision': record['context']['knowledgeRevision']}
                break
    seen.add(record['id'])
if not renamed:
    raise SystemExit('no duplicate observation found')
p.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'renamed': renamed}))
