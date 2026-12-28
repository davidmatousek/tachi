import spike,collections,random,copy,re,json,glob,os
S=spike.S
def rate(tag,fn):
    L=spike.load(f'{S}/labels/{tag}.json'); by={i['id']:i for i in L}; r=w=m=same=non=nw=u=0
    ln={}
    for f in sorted(os.listdir(f'{S}/{tag}/inputs')):
        for g in spike.load(f'{S}/{tag}/inputs/{f}')['groups']:
            for n in g['new']: ln[n['id']]=fn(n,g)
    for i in L:
        t=ln.get(i['id']); how=None
        if t:
            if i['set']=='kept' and i['verdict']=='NEW': how='w'
            elif t==i['named']: how='w' if i['verdict']=='DIFFERENT' else 'r'
            else: how='u'
        r+=how=='r'; w+=how=='w'; u+=how=='u'
        if i['verdict']=='SAME': same+=1; m+=how!='r'
        if i['verdict'] in('NEW','DIFFERENT'): non+=1; nw+=how=='w'
    return f'links {r+w+u} unjudged {u} | SC-1 {w}/{r+w} | SC-2 {m}/{same} | SC-3 {nw}/{non}'
rnd=random.Random(1)
print('always first  :',rate('b2',lambda n,g:g['carried'][0]['id']))
print('random target :',rate('b2',lambda n,g:rnd.choice(g['carried'])['id']))
print('never         :',rate('b2',lambda n,g:None))
def words(s): return set(re.findall(r'[a-z]{4,}',s.lower()))
def jac(a,b): a,b=words(a),words(b); return len(a&b)/len(a|b)
print('best word overlap, link always:',rate('b2',lambda n,g:max(g['carried'],key=lambda c:jac(n['threat'],c['threat']))['id']))
# ordinal alignment: does the k-th new finding of a group match the k-th carried?
print('k-th to k-th  :',rate('b2',lambda n,g:(lambda k:g['carried'][k]['id'] if k<len(g['carried']) else None)([x['id'] for x in g['new']].index(n['id']))))
P=os.path.expanduser('~/.claude/projects/')
for f in glob.glob(P+'*511-spike-b2-*/**/*.jsonl',recursive=True):
    rows=[json.loads(l) for l in open(f)]; ts=[r['timestamp'] for r in rows if r.get('timestamp')]
    tl=[(x['name'],str(x['input'])[:140]) for r in rows if r['type']=='assistant' for x in r['message']['content'] if x['type']=='tool_use' and x['name'] not in('Agent','SubagentHandback')]
    print(f.split('/')[-1][:20],'sub' if 'subagents' in f else 'main',ts[0][11:19],ts[-1][11:19],tl)
