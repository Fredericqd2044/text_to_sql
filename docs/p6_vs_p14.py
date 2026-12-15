"""Paired V1 patience=6 vs patience=14 comparison. Official labels only; no reference SQL.
usage: python docs/p6_vs_p14.py <p6_exp_dir> <p14_exp_dir> [method]"""
import csv,json,random,sys,math
from math import comb
p6,p14=sys.argv[1],sys.argv[2]; m=sys.argv[3] if len(sys.argv)>3 else 'planpool_v1'
def L(p): return {r['instance_id']:r for r in csv.DictReader(open(p+'/per_sample.csv')) if r['method']==m}
def T(p):
    d={}
    for l in open(f'{p}/{m}/results.jsonl'):
        r=json.loads(l); d[r['original_data']['instance_id']]=r
    return d
A,B=L(p6),L(p14); TA,TB=T(p6),T(p14); ids=sorted(A); assert set(ids)==set(B); n=len(ids)
def wil(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return c-h,c+h
def b2(a,b):
    t=a+b;k=min(a,b);return 1.0 if t==0 else min(1,2*sum(comb(t,i) for i in range(k+1))/2**t)
def boot(x,y):
    g=random.Random(12345);d=sorted(sum(x[i]-y[i] for i in [g.randrange(n) for _ in range(n)])/n for _ in range(10000));return d[249],d[9749]
def col(S,k,f=float): return [f(S[i][k]) for i in ids]
def acts(TT,i): return [h.get('action') or '' for h in TT[i]['interaction_history']]
def met(S,TT):
    s=col(S,'success',int); ar=col(S,'amb_recall'); gs=[int(a==1 and r>=0.999) for a,r in zip(s,ar)]
    ad=[sum(a.startswith('pool_add') for a in acts(TT,i)) for i in ids]; dr=[sum(a.startswith('pool_drop') for a in acts(TT,i)) for i in ids]
    gen=[any(a.startswith('pool_generate') for a in acts(TT,i)) for i in ids]
    return dict(s=s,ar=ar,gs=gs,ad=ad,dr=dr,gen=gen,fs=col(S,'forced_submit',int),q=col(S,'questions'),bu=col(S,'budget_used'),tb=col(S,'total_budget'),
                tu=col(S,'turns'),mt=[S[i]['failure_category']=='max_turns_reached' for i in ids],ns=[S[i]['failure_category']=='no_submission' for i in ids],
                fe=col(S,'format_errors'),ex=col(S,'executes'),c=col(S,'est_cost_usd'),ai=col(S,'agent_in'),ao=col(S,'agent_out'),api=col(S,'api_error',int),lk=col(S,'leak',int))
X,Y=met(A,TA),met(B,TB)
pct=lambda v:f"{sum(v)}/{n} ({sum(v)/n*100:.1f}%)"
print(f"| metric | p=6 ({p6}) | p=14 ({p14}) |\n|---|---|---|")
for lab,f in [('total budget (mean, range)',lambda M:f"{sum(M['tb'])/n:.2f} ({min(M['tb']):.0f}–{max(M['tb']):.0f})"),
 ('execution accuracy (EX) [Wilson 95%]',lambda M:f"{pct(M['s'])} [{wil(sum(M['s']),n)[0]*100:.1f}–{wil(sum(M['s']),n)[1]*100:.1f}]"),
 ('ambiguity recall (AR)',lambda M:f"{sum(M['ar'])/n:.3f}"),
 ('grounded success (correct AND AR=1)',lambda M:pct(M['gs'])),
 ('tasks with AR=1',lambda M:pct([r>=0.999 for r in M['ar']])),
 ('questions answered / task',lambda M:f"{sum(M['q'])/n:.2f}"),
 ('pool_add / task',lambda M:f"{sum(M['ad'])/n:.2f}"),('pool_drop total',lambda M:str(sum(M['dr']))),
 ('tasks with pool modified (≥1 add or drop)',lambda M:pct([a+d>0 for a,d in zip(M['ad'],M['dr'])])),
 ('forced submits',lambda M:pct(M['fs'])),('EX | voluntary / forced',lambda M:f"{sum(s for s,f in zip(M['s'],M['fs']) if not f)}/{n-sum(M['fs'])} / {sum(s for s,f in zip(M['s'],M['fs']) if f)}/{sum(M['fs'])}"),
 ('max_turns reached / no submission',lambda M:f"{sum(M['mt'])} / {sum(M['ns'])}"),
 ('mean budget used',lambda M:f"{sum(M['bu'])/n:.1f}"),('mean turns',lambda M:f"{sum(M['tu'])/n:.1f}"),('execute calls / task',lambda M:f"{sum(M['ex'])/n:.1f}"),
 ('format errors',lambda M:str(int(sum(M['fe'])))),('API errors / leaks',lambda M:f"{sum(M['api'])} / {sum(M['lk'])}"),
 ('agent tokens in/out (M)',lambda M:f"{sum(M['ai'])/1e6:.1f} / {sum(M['ao'])/1e6:.2f}"),
 ('cost, list price (per task)',lambda M:f"${sum(M['c']):.2f} (${sum(M['c'])/n:.4f})")]:
    print(f"| {lab} | {f(X)} | {f(Y)} |")
print("\nPaired p=14 − p=6 (same tasks):\n\n| metric | Δ [95% paired bootstrap] | discordant (p14-only / p6-only) | p |\n|---|---|---|---|")
for lab,k in [('EX','s'),('grounded success','gs')]:
    x,y=Y[k],X[k];b=sum(a>c for a,c in zip(x,y));c=sum(a<c for a,c in zip(x,y));lo,hi=boot(x,y)
    print(f"| {lab} | {(sum(x)-sum(y))/n*100:+.1f} pp [{lo*100:+.1f}, {hi*100:+.1f}] | {b} / {c} | {b2(b,c):.3f} (exact McNemar) |")
x,y=Y['ar'],X['ar'];w=sum(a>c for a,c in zip(x,y));l=sum(a<c for a,c in zip(x,y));lo,hi=boot(x,y)
print(f"| AR | {(sum(x)-sum(y))/n:+.3f} [{lo:+.3f}, {hi:+.3f}] | {w} higher / {l} lower | {b2(w,l):.2g} (sign test) |")
x,y=Y['q'],X['q'];lo,hi=boot(x,y);print(f"| questions / task | {(sum(x)-sum(y))/n:+.2f} [{lo:+.2f}, {hi:+.2f}] | | |")
print("\nmax_turns tasks at p=14:",[i for i,v in zip(ids,Y['mt']) if v])
print("p14-only correct:",[i for i,a,b in zip(ids,Y['s'],X['s']) if a and not b]); print("p6-only correct:",[i for i,a,b in zip(ids,Y['s'],X['s']) if b and not a])
