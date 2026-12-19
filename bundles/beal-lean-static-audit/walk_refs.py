import os,re,sys,json,collections
sys.path.insert(0,'.')
from stripmod import strip
root=sys.argv[1]
DK=r'(?:theorem|lemma|def|abbrev|structure|class|inductive|instance|axiom|opaque|example)'
MOD=r'(?:(?:public|private|protected|noncomputable|unsafe|partial|nonrec|meta|scoped|local|@\[[^\]]*\])\s+)*'
declre=re.compile(r'^[ \t]*'+MOD+r'(?:class\s+)?('+DK+r')\b[ \t]*(?:\n[ \t]*)?([^\s:({\[⦃]*)',re.M)
cmdre=re.compile(r'^[ \t]*(?:public\s+)?(namespace|section|end|open|export)\b([^\n]*)',re.M)
identre=re.compile(r"[A-Za-z_«][\w'.«»!?]*")
decls={}  # fullname -> dict(mod, start,end,text,doc)
order=[]
files={}
for dp,dn,fn in os.walk(root+'/lean/OAI'):
    for f in fn:
        if f.endswith('.lean'):
            p=os.path.join(dp,f);mod=os.path.relpath(p,root+'/lean')[:-5].replace(os.sep,'.');files[mod]=p
modinfo={}
for mod,p in files.items():
    raw=open(p,encoding='utf-8').read();st=strip(raw)
    # events: positions of decl starts and commands
    ev=[]
    for m in declre.finditer(st): ev.append((m.start(),'decl',m))
    for m in cmdre.finditer(st): ev.append((m.start(),'cmd',m))
    ev.sort(key=lambda x:x[0])
    ns=[];stack=[];opens=[[]]  # stack entries (kind,name,nsparts,opens_len)
    cur_ns=[];cur_open=[]
    stk=[]
    cur=None
    anon=0
    for idx,(pos,kind,m) in enumerate(ev):
        if kind=='cmd':
            c,rest=m.group(1),m.group(2).strip()
            if cur is not None: cur['end']=pos;cur=None
            if c=='namespace':
                parts=rest.split('.');stk.append(('ns',len(parts),list(cur_open)));cur_ns+=parts
            elif c=='section':
                stk.append(('sec',0,list(cur_open)))
            elif c=='end':
                if stk:
                    k,n,o=stk.pop()
                    if n: del cur_ns[-n:]
                    cur_open=o
            elif c in('open','export'):
                line=rest
                if re.search(r'\bin\s*$',line): pass
                names=[w for w in re.split(r'\s+',re.sub(r'\b(scoped|in)\b','',line.split('(')[0])) if w and re.match(r'^[\w.«»\']+$',w)]
                # `open A (x y)` or `open A hiding`: first name only is namespace
                if '(' in line or 'hiding' in line or 'renaming' in line: names=names[:1]
                cur_open=cur_open+names
            continue
        # decl
        if cur is not None: cur['end']=pos
        k,name=m.group(1),m.group(2)
        if k=='instance' or k=='example' or not name or name in('where','extends'):
            anon+=1;name='_anon%d'%anon
            if k not in('instance','example'): pass
        full=name
        if name.startswith('_root_.'): full=name[7:]
        elif not name.startswith('_anon'): full='.'.join(cur_ns+[name]) if cur_ns else name
        else: full='.'.join(cur_ns+[name]);full=mod+'::'+full
        dstart=pos
        doc=''
        pre=raw[:pos].rstrip()
        if pre.endswith('-/'):
            q=pre.rfind('/-');doc=pre[q:][:400]
        d={'mod':mod,'start':pos,'end':len(st),'kind':k,'ns':list(cur_ns),'open':list(cur_open),'doc':doc,'st':st}
        if full in decls and not name.startswith('_anon'):
            full=full+'#'+mod
        decls[full]=d;cur=d
    if cur is not None: cur['end']=len(st)
# build name index (strip # suffix)
byname=collections.defaultdict(list)
for f in decls:
    base=f.split('#')[0]
    byname[base].append(f)
names=set(byname)
def resolve(tok,d):
    t=tok
    ns=d['ns'];op=d['open']
    cands=[]
    while t:
        for i in range(len(ns),-1,-1):
            cands.append('.'.join(ns[:i]+[t]))
        for o in op:
            cands.append(o+'.'+t)
            # also opened relative to namespaces
            for i in range(len(ns),0,-1): cands.append('.'.join(ns[:i]+[o,t]))
        for c in cands:
            if c in names: return c
        cands=[]
        if '.' not in t: break
        t=t.rsplit('.',1)[0]
    return None
edges={}
unres=0
for full,d in decls.items():
    body=d['st'][d['start']:d['end']]
    s=set()
    for tok in set(identre.findall(body)):
        r=resolve(tok.strip('.'),d)
        if r:
            for target in byname[r]:
                if target!=full: s.add(target)
    edges[full]=s
json.dump({k:sorted(v) for k,v in edges.items()},open('edges.json','w'))
json.dump({k:{'mod':d['mod'],'kind':d['kind'],'doc':d['doc']} for k,d in decls.items()},open('decls.json','w'))
print(len(decls),sum(len(v) for v in edges.values()),len(files))
import pickle
pickle.dump({k:(d['mod'],d['kind'],d['st'][d['start']:d['end']],d['doc']) for k,d in decls.items()},open('decltext.pkl','wb'))
