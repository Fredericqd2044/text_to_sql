import json,csv,re,sys
RUNS={'dev':{'baseline':'runs/dev/dev80_hfx1','planpool':'runs/dev/dev80_hfx1','planpool_fixed':'runs/dev/dev80_pfix1','planpool_v1':'runs/dev/dev80_hfx1'},
      'test':{'baseline':'runs/test/test220_hfx1','planpool':'runs/test/test220_hfx1','planpool_fixed':'runs/test/test220_pfix1','planpool_v1':'runs/test/test220_hfx1'}}
M=['baseline','planpool','planpool_fixed','planpool_v1']
def load_csv(p,m): return {r['instance_id']:r for r in csv.DictReader(open(p+'/per_sample.csv')) if r['method']==m}
def load_tr(p,m):
    T={}
    for l in open(f'{p}/{m}/results.jsonl'):
        r=json.loads(l);T[r['original_data']['instance_id']]=r
    return T
for split in ['dev','test']:
    print(f'\n### {split}')
    rows={}
    for m in M:
        S=load_csv(RUNS[split][m],m);T=load_tr(RUNS[split][m],m);ids=sorted(S);n=len(ids)
        assert set(T)>=set(ids),(m,len(T),n)
        acts=[[h.get('action') or '' for h in T[i]['interaction_history']] for i in ids]
        obs=[[h.get('observation') or '' for h in T[i]['interaction_history']] for i in ids]
        R={}
        k=sum(int(S[i]['success']) for i in ids);R['EX']=f'{k}/{n} ({k/n*100:.1f}%)'
        ar=[float(S[i]['amb_recall']) for i in ids];R['AR']=f'{sum(ar)/n:.3f}'
        R['full AR (all amb. hit)']=f"{sum(a>=0.999 for a in ar)/n*100:.0f}%"
        R['questions/task']=f"{sum(int(S[i]['questions']) for i in ids)/n:.2f}"
        if m!='baseline':
            ini=[]
            for A,O in zip(acts,obs):
                for a,o in zip(A,O):
                    if a.startswith('pool_generate') and not o.startswith('Error'):
                        ini.append(len(re.findall(r'^\s*\[?#?\d+\]?',o,re.M)));break
            gen=[next((t for t,a in enumerate(A) if a.startswith('pool_generate')),None) for A in acts]
            g=[x+1 for x in gen if x is not None]
            R['first pool_generate step']=f'{sum(g)/len(g):.1f}' if g else '-'
            R['pool_add / task']=f"{sum(a.startswith('pool_add') for A in acts for a in A)/n:.2f}"
            R['pool_drop total']=str(sum(a.startswith('pool_drop') for A in acts for a in A))
            R['runs trying disabled ask()']=f"{sum(any(a.startswith('ask(') for a in A) for A in acts)} ({sum(any(a.startswith('ask(') for a in A) for A in acts)/n*100:.0f}%)"
            R['pool tool errors']=str(sum(1 for A,O in zip(acts,obs) for a,o in zip(A,O) if a.startswith('pool_') and o.startswith('Error')))
        else:
            for kk in ['first pool_generate step','pool_add / task','pool_drop total','runs trying disabled ask()','pool tool errors']: R[kk]='-'
        R['execute calls/task']=f"{sum(a.startswith('execute') for A in acts for a in A)/n:.1f}"
        se=sum(1 for A,O in zip(acts,obs) for a,o in zip(A,O) if a.startswith(('execute','submit')) and 'error' in o[:300].lower() and 'failed test case in Phase' not in o[:120])
        R['SQL errors/task']=f'{se/n:.2f}'
        R['quote-mangled SQL']=str(sum(1 for A in acts for a in A if a.startswith(('submit','execute')) and ("'\"'\"'" in a or "'\\''" in a)))
        fs=[int(S[i]['forced_submit']) for i in ids]
        R['forced submit']=f'{sum(fs)/n*100:.0f}%'
        vol=[i for i,f in zip(ids,fs) if not f];R['EX | voluntary submit']=f"{sum(int(S[i]['success']) for i in vol)}/{len(vol)}"
        frc=[i for i,f in zip(ids,fs) if f];R['EX | forced submit']=f"{sum(int(S[i]['success']) for i in frc)}/{len(frc)}"
        hi=[i for i in ids if float(S[i]['amb_recall'])>=0.999];lo=[i for i in ids if float(S[i]['amb_recall'])<0.999]
        R['EX | full AR']=f"{sum(int(S[i]['success']) for i in hi)}/{len(hi)}";R['EX | partial AR']=f"{sum(int(S[i]['success']) for i in lo)}/{len(lo)}"
        R['no submission + max_turns']=str(sum(S[i]['failure_category'] in('no_submission','max_turns_reached') for i in ids))
        R['mean turns']=f"{sum(int(S[i]['turns']) for i in ids)/n:.1f}"
        R['agent out tokens/task']=f"{sum(int(S[i]['agent_out']) for i in ids)/n/1000:.1f}k"
        R['cost (list)']=f"${sum(float(S[i]['est_cost_usd']) for i in ids):.2f}"
        rows[m]=R
    print('| metric | '+' | '.join(M)+' |');print('|---|'+'---|'*4)
    for k in rows['planpool_v1']: print(f'| {k} | '+' | '.join(rows[m][k] for m in M)+' |')
