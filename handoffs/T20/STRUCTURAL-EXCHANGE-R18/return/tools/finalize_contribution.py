import hashlib
import json
import pathlib


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


root = pathlib.Path('t20_r18_return')
path = root / 'CONTRIBUTION.json'
data = json.loads(path.read_text(encoding='utf-8'))
independent = digest(root / 'INDEPENDENT_CHECK.json')
execution = digest(root / 'EXECUTION.json')
independent_asset = {"location":"handoffs/T20/STRUCTURAL-EXCHANGE-R18/return/INDEPENDENT_CHECK.json","revision":"r18-final","digest":independent,"selector":"exact block and variant checks"}
execution_asset = {"location":"handoffs/T20/STRUCTURAL-EXCHANGE-R18/return/EXECUTION.json","revision":"r18-final","digest":execution,"selector":"execution record"}
data['verificationRefs'] = [independent_asset]
data['executionRecordRef'] = execution_asset
for record in data['changes']['app']['app.result']:
    record['content']['verificationRefs'] = [independent_asset]
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({"status":"PASS","independent_sha256":independent,"execution_sha256":execution}))

