"""Bounded GGK trust/Proof admission profile. Research only.
Trusted host supplies current root public key, exact manifest pin and epoch out of band.
No production key, key provisioning, durable rollback protection, or OS sandbox.
Ed25519 authenticates an authorized attestation, not native game truth.
"""
import copy, hashlib, json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

def require(ok, why):
    if not ok: raise ValueError(why)
def canonical(x):
    def check(v):
        if type(v) is dict:
            require(all(type(k) is str for k in v),'non-string key')
            for a in v.values():check(a)
        elif type(v) is list:
            for a in v:check(a)
        else:require(type(v) in (str,int,bool,type(None)), 'noncanonical value; exact numbers use tagged/string values')
    check(x)
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def same(a,b):return canonical(a)==canonical(b)
def refkey(x):
    require(type(x) is dict and set(x)=={'scope','id','revision'} and all(type(v) is str and v for v in x.values()),'ref shape')
    return tuple(x[k] for k in ('scope','id','revision'))
def verify(pub,payload,sig,domain):
    require(type(pub) is str and len(pub)==64 and type(sig) is str and len(sig)==128,'signature encoding')
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig),domain.encode()+b'\0'+canonical(payload))
    except (ValueError,InvalidSignature):raise ValueError('signature invalid') from None
LEVELS={'native_observation','native_declaration','local_expression','effective','hypothesis','application'}
QUALS={'observed','supported'}
def context(c):
    require(type(c) is dict and set(c)=={'snapshot','applicability'} and type(c['applicability']) is dict,'RC2 context')
    s=c['snapshot'];require(type(s) is dict,'snapshot shape')
    if s.get('tag')=='ref':require(set(s)=={'tag','ref'},'snapshot ref shape');refkey(s['ref'])
    else:require(s.get('tag') in ('common','not_applicable') and set(s)=={'tag','reason'} and type(s['reason']) is str and s['reason'],'snapshot reason')
def shape(p,depth=0):
    require(depth<=32 and type(p) is dict,'proof depth/shape')
    tag=p.get('tag')
    if tag=='unknown':require(set(p)=={'tag','reason'} and type(p['reason']) is str and p['reason'],'unknown shape')
    elif tag=='leaf':
        require(set(p)=={'tag','ref','assertion','semanticLevel','qualification','context','coverageNeed'},'leaf shape')
        refkey(p['ref']);context(p['context']);require(type(p['assertion']) is dict and type(p['coverageNeed']) is dict and p['semanticLevel'] in LEVELS and p['qualification'] in QUALS,'RC2 leaf qualification')
    else:
        require(tag in ('all','any') and set(p)==({'tag','children'} if tag=='all' else {'tag','children','completeness'}) and type(p['children']) is list and p['children'],'composition shape')
        for x in p['children']:shape(x,depth+1)
        if tag=='any':
            c=p['completeness'];require(type(c) is dict,'completeness shape')
            if c.get('tag')=='proved':require(set(c)=={'tag','proof'},'proved shape');shape(c['proof'],depth+1)
            else:require(set(c)=={'tag','reason'} and c.get('tag')=='unknown' and type(c['reason']) is str and c['reason'],'completeness unknown')
    canonical(p)
def alternative_assertion(children,demand):
    ds=sorted(digest(x) for x in children);require(len(ds)==len(set(ds)),'duplicate branch')
    return {'predicate':'complete_alternative_set','demandDigest':digest(demand),'branchDigests':ds}

class Authority:
    def __init__(self, checkpoint, signed_manifest, envelopes):
        # Caller is a trusted host, not a proof submitter; no fallback to self-supplied trust.
        cp=copy.deepcopy(checkpoint);m=copy.deepcopy(signed_manifest['payload'])
        require(set(cp)=={'rootPublicKey','epoch','manifestDigest'} and type(cp['epoch']) is int,'checkpoint shape')
        require(type(m['epoch']) is int and m['epoch']==cp['epoch'] and digest(m)==cp['manifestDigest'],'current checkpoint mismatch')
        verify(cp['rootPublicKey'],m,signed_manifest['signature'],'ggk-r13-manifest')
        require(set(m)=={'schema','epoch','grants','recordPins','revokedKeys'} and m['schema']=='ggk-r13-authority/1','manifest schema')
        grants=m['grants'];require(type(grants) is list and type(m['recordPins']) is list and type(m['revokedKeys']) is list,'manifest roster')
        require(len(set(m['recordPins']))==len(m['recordPins']) and len(set(m['recordPins']))==len(envelopes),'record count')
        records={};pins=[]
        for env in envelopes:
            require(set(env)=={'payload','signature'},'envelope shape');b=copy.deepcopy(env['payload']);pins.append(digest(env))
            require(set(b)=={'epoch','lane','issuer','ref','demandDigest','body'} and type(b['epoch']) is int and b['epoch']==m['epoch'],'record epoch/shape')
            k=refkey(b['ref']);require(k not in records,'duplicate exact Ref across lanes');require(b['lane'] in ('evidence','coverage','decision'),'lane')
            require(b['issuer'] not in m['revokedKeys'],'revoked issuer')
            matches=[g for g in grants if g['issuer']==b['issuer'] and g['lane']==b['lane'] and g['scope']==b['ref']['scope'] and g['demandDigest']==b['demandDigest']]
            require(len(matches)==1,'issuer grant missing or ambiguous');g=matches[0]
            verify(g['publicKey'],b,env['signature'],'ggk-r13-record')
            body=b['body']
            if b['lane'] in ('evidence','coverage'):
                require(set(body)=={'leaf','state','content','contentDigest'} and body['state'] in ('supported','refuted','conflict','open'),'evidence body');shape(body['leaf']);require(body['leaf']['tag']=='leaf' and same(body['leaf']['ref'],b['ref']),'leaf identity')
                leaf=body['leaf'];require(leaf['semanticLevel'] in g['levels'] and leaf['qualification'] in g['qualifications'],'grant semantic qualification')
                require(digest(leaf['coverageNeed'])==b['demandDigest'] and digest(body['content'])==body['contentDigest'],'evidence binding')
                if b['lane']=='coverage':require(leaf['semanticLevel']=='application' and leaf['qualification']=='supported' and leaf['assertion'].get('predicate')=='complete_alternative_set','GGK coverage profile')
            else:
                require(set(body)=={'demand','target','claim','context','proofDigest','result','qualification'} and body['result']=='supported' and body['qualification']=='effective','decision body')
                require('effective' in g['levels'] and 'supported' in g['qualifications'] and digest(body['demand'])==b['demandDigest'],'decision grant/demand')
                context(body['context'])
            records[k]=b
        require(sorted(pins)==sorted(m['recordPins']),'record pins')
        self.__records=records;self.__epoch=cp['epoch'];self.__manifestDigest=cp['manifestDigest']
    def record(self,r,lane,demand):
        a=self.__records.get(refkey(r))
        if not a or a['lane']!=lane or a['demandDigest']!=digest(demand):return None
        return copy.deepcopy(a)
    def checkpoint(self):return {'epoch':self.__epoch,'manifestDigest':self.__manifestDigest}
    def _leaf(self,p,demand,lane):
        if not same(p['context'],demand['context']) or not same(p['coverageNeed'],demand):return 'open'
        a=self.record(p['ref'],lane,demand)
        if not a or not same(a['body']['leaf'],p):return 'open'
        return a['body']['state']
    def proof(self,p,demand):
        try:shape(p);context(demand['context']);return self._eval(p,demand)
        except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return 'invalid'
    def _eval(self,p,demand):
        t=p['tag']
        if t=='unknown':return 'open'
        if t=='leaf':return self._leaf(p,demand,'evidence')
        children=p['children'];values=[self._eval(x,demand) for x in children]
        complete=False
        if t=='any':
            assertion=alternative_assertion(children,demand);c=p['completeness']
            if c['tag']=='proved':
                q=c['proof']
                # Nested completeness proofs are valid wire but unsupported by this profile.
                if q['tag']=='leaf':complete=same(q['assertion'],assertion) and self._leaf(q,demand,'coverage')=='supported'
        if 'invalid' in values:return 'invalid'
        if 'conflict' in values:return 'conflict'
        if t=='all':return 'refuted' if 'refuted' in values else 'supported' if all(x=='supported' for x in values) else 'open'
        return 'supported' if 'supported' in values else 'refuted' if complete and all(x=='refuted' for x in values) else 'open'
    def authorize(self,decision_ref,proof,demand,target,claim):
        # Exact per-consumer demand must name the very same claim/context/target.
        try:
            require(same(demand['target'],target) and same(demand['claim'],claim),'consumer mismatch')
            a=self.record(decision_ref,'decision',demand);require(a is not None,'decision missing')
            b=a['body'];require(same(b['target'],target) and same(b['claim'],claim) and same(b['context'],demand['context']) and same(b['demand'],demand),'decision binding')
            require(b['proofDigest']==digest(proof) and self.proof(proof,demand)=='supported','proof not supported')
            require(proof['tag']=='leaf' and proof['semanticLevel']=='effective' and proof['qualification']=='supported' and same(proof['assertion'],claim),'bounded effective leaf only')
            # Trusted authority vouches for the entailment, not a generic proof interpreter.
            return {'qualification':'effective','decisionDigest':digest(a),'proofDigest':digest(proof),'checkpoint':self.checkpoint()}
        except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return None

    def legacy_bundle(self,decision_ref,proof,demand,target,claim):
        # Host-only bridge to R12; not an untrusted submitter authority input.
        grant=self.authorize(decision_ref,proof,demand,target,claim)
        require(grant is not None,'no current signed effective decision')
        a=self.record(decision_ref,'decision',demand);v=self.record(proof['ref'],'evidence',demand)
        content={'signedEvidenceDigest':digest(v),'checkpoint':grant['checkpoint'],'content':v['body']['content']}
        ev={'ref':proof['ref'],'status':'active','qualification':'effective','assertion':claim,'context':demand['context'],'content':content,'contentDigest':digest(content),'authority':v['issuer']}
        d={'ref':decision_ref,'status':'active','authority':a['issuer'],'target':target,'reason':'resolved','qualification':'effective','claim':claim,'context':demand['context'],'evidenceRefs':[proof['ref']],'signedDecisionDigest':grant['decisionDigest'],'checkpoint':grant['checkpoint']}
        return {'authority':'R13 verified checkpoint bridge','authorizedAdjudicators':[a['issuer']],'authorizedEvidenceAuthorities':[v['issuer']],'decisions':[d],'evidence':[ev]}
