"""R2 manifest integration: local fixed Git objects, read-only sources.
No admission or inferred game effects. Requires repository objects already available.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'receiver-r2'))
from workspace_r2 import Workspace, parse_json, require

INDEX_PATH = 'handoffs/T07/AI-NATIVE-FRAMEWORK-R3/function-first-exploration-mvp-r1/manifest-access-r1/manifest-access.json'
INDEX_COMMIT = '9cc4183fbeeeb22e1c18b58cdb135c77cc26dbeb'
INDEX_BLOB = '6ae20e6038f3f70a0d4d4299e83f403580e99598'


def git_blob(repo, path, commit, expected):
    raw = subprocess.check_output(['git', '-C', str(repo), 'show', commit + ':' + path])
    actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\x00' + raw).hexdigest()
    require(actual == expected, 'fixed asset blob mismatch: ' + path)
    return parse_json(raw.decode('utf-8'))


def selector(data, path):
    if path is None: return data
    keys = [x.replace('~1', '/').replace('~0', '~') for x in path[1:].split('/')] if path.startswith('/') else path.split('.')
    for key in keys:
        data = data[int(key)] if isinstance(data, list) else data[key]
    return data


def records(value, path=()):
    if isinstance(value, dict):
        if value.get('schema') == 'ggk.record.r3':
            yield path, value
        else:
            for k, v in value.items(): yield from records(v, path+(k,))
    elif isinstance(value, list):
        for k, v in enumerate(value): yield from records(v, path+(str(k),))


def refkey(rec):
    return (rec['scope'], rec['id'], rec.get('revision', rec.get('context', {}).get('knowledgeRevision')))


def load_access(repo, index):
    m = index['manifest']
    manifest = git_blob(repo, m['path'], m['commit'], m['blob'])
    require(manifest['scope'] == m['scope'] and manifest['knowledgeRevision'] == m['revision'], 'manifest identity mismatch')
    require(len(manifest['datasets']) == len(index['datasets']), 'dataset count mismatch')
    assets = {a['id']: a for a in index['assets']}
    payloads = {k: git_blob(repo, a['path'], a['commit'], a['blob']) for k, a in assets.items()}
    active, all_refs = {}, {}
    for d in index['datasets']:
        original = manifest['datasets'][d['i']]
        a = assets[d['asset']]; loc = original['location']
        require(original['domain'] == d['domain'] and original['status'] == d['status'] and original['digest'] == a['blob'], 'dataset mismatch')
        require((loc.get('path') or loc['location'].split('github:s10459020/generic_game_knowledge/', 1)[-1]) == a['path'] and (loc.get('ref') or loc.get('revision')) == a['commit'], 'asset locator mismatch')
        expected = index['legacyMap'].get(loc.get('selector'), [loc.get('selector')])
        require(expected == d['selectors'], 'selector mismatch')
        count = 0
        for s in expected:
            for relative, rec in records(selector(payloads[a['id']], s)):
                count += 1
                key = refkey(rec)
                item = {'record':rec,'asset':{'location':'github:s10459020/generic_game_knowledge/'+a['path'],'revision':a['commit'],'digest':a['blob'],'selector':s},'dataset':d['i'],'relative':list(relative),'datasetStatus':d['status']}
                all_refs.setdefault(key, []).append(item)
                if d['status'].startswith('accepted') or d['status'] == 'supported_bounded_wiki_result':
                    require(key not in active, 'duplicate active reference')
                    active[key] = item
        require(count == d['recordCount'] and (original.get('count') is None or count == original['count']), 'record count mismatch')
    expected_keys = {refkey(r) for r in index['activeRecords']}
    require(set(active)==expected_keys, 'active reference set mismatch')
    supported = {key: item for key, item in active.items() if item['record']['status']=='ok' and item['record']['qualification']=='supported'}
    require(len(supported)==index['counts']['supported'] and len({k[1] for k in supported})==len(supported), 'R2 import identity mismatch')
    return manifest, active, supported, all_refs


def sync(workspace, repo, index, index_ref):
    manifest, active, supported, _ = load_access(repo, index)
    def op(s):
        require(s['scope'] == manifest['scope'], 'scope mismatch')
        previous = s.get('manifest_access')
        require(previous is None or previous['indexRef']==index_ref, 'different manifest; explicit migration required')
        inserted = 0
        for key, item in supported.items():
            id = key[1]; record = item['record']; asset = item['asset']
            require(id not in s['candidates'], 'candidate identity conflict')
            if id in s['history']:
                old = s['history'][id]
                require(old['record']==record and all(old['asset'].get(k)==asset[k] for k in ('location','revision','digest')), 'historical identity conflict')
            else:
                s['history'][id]={'record':record,'asset':asset}; inserted += 1
        s['manifest_access']={'indexRef':index_ref,'manifest':index['manifest'],'datasets':len(index['datasets']),'active':len(active),'supported':len(supported),'otherActiveRefs':[{'scope':k[0],'id':k[1],'revision':k[2],'qualification':v['record']['qualification']} for k,v in active.items() if k not in supported],'coverage':'fixed historical assets; not fresh native acquisition'}
        return s, {'inserted':inserted,'supported':len(supported),'active':len(active),'datasets':len(index['datasets'])}
    return workspace.change(op)


def resolve(repo, index, scope, id, revision):
    _, _, _, refs = load_access(repo,index)
    items=refs.get((scope,id,revision),[])
    if not items: return {'status':'unknown','scope':'declared manifest datasets only'}
    require(all(i['record']==items[0]['record'] for i in items), 'conflicting exact ref')
    return {'status':'located','record':items[0]['record'],'locations':[{'asset':i['asset'],'relative':i['relative'],'datasetStatus':i['datasetStatus']} for i in items]}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('workspace');p.add_argument('operation', choices=['sync','resolve']);p.add_argument('ref', nargs='*');a=p.parse_args()
    index=git_blob(a.repo,INDEX_PATH,INDEX_COMMIT,INDEX_BLOB)
    if a.operation=='sync': result=sync(Workspace(a.workspace),a.repo,index,{'path':INDEX_PATH,'commit':INDEX_COMMIT,'blob':INDEX_BLOB})
    else: result=resolve(a.repo,index,*a.ref)
    print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
