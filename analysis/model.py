import numpy as np, json
from curve import y
rng=np.random.default_rng(2026)
PAY=50_000; FEE=0.0007; N=200_000
RUNGS=[(2033+i,2027,6+i,i<4) for i in range(6)]+[(2039+i,2028,11+i,False) for i in range(4)]
STEPS={2029:0.30,2030:0.50,2031:0.70}; COMMIT=0.80; STRESS_R=0.0
NU=5; MED=0.06; VOL=0.16
def eq_draw(N,yrs):
    z=rng.standard_t(NU,(N,yrs))*np.sqrt((NU-2)/NU); return np.exp(np.log(1+MED)+VOL*z)
def rate_paths(N,years=16,r0=0.042,theta=0.040,kappa=0.15,sig=0.010,shift=0.0):
    r=np.empty((N,years)); r[:,0]=r0+shift
    for t in range(1,years):
        r[:,t]=np.maximum(r[:,t-1]+kappa*(theta+shift-r[:,t-1])+sig*rng.standard_normal(N),0.0)
    return r
def costs(shift28=0.0):
    c16=sum(PAY/(1+y(T))**T for p,b,T,e in RUNGS if b==2027)
    c710=sum(PAY/(1+y(T,shift28))**T for p,b,T,e in RUNGS if b==2028)
    return c16,c710
# forward cushion set in Jan 2033: shortfall if all coupons from 2033 on are reinvested at STRESS_R
def fwd_cushion(sr=STRESS_R):
    tot=0
    for P,b,T,etf in RUNGS:
        n=P-2033
        if n==0: continue
        yy=y(T); V=PAY/(1+yy)**n
        s=sum((1+sr)**k for k in range(n))           # coupons each year reinvested
        val=V*(1+yy*s)*((1-FEE)**n if etf else 1)
        tot+=(PAY-val)/(1+sr)**n
    return tot
CUSH=fwd_cushion()
def run(G, r, shift28=0.0, lockshift=0.0):
    n=G.shape[0]; c16,c710=costs(shift28)
    # --- reserve book: value at 2033 vs plan, and post-2033 payment test ---
    gap=np.zeros(n); fvpost={}
    for P,b,T,etf in RUNGS:
        yy=y(T) if b==2027 else y(T,shift28); cost=PAY/(1+yy)**T
        acc=np.zeros(n); yrs_pre=min(T,2033-b)
        for t in range(yrs_pre): acc=acc*(1+r[:,b-2027+t])+yy
        val33=cost*(1+acc)*((1-FEE)**yrs_pre if etf else 1)
        plan33=PAY/(1+yy)**(P-2033)
        gap+=plan33-val33
        # after 2033: topped-up to plan, coupons reinvested at path rates
        m=P-2033; acc2=np.zeros(n)
        for t in range(m): acc2=acc2*(1+r[:,6+t])+yy
        fvpost[P]=plan33*(1+acc2)*((1-FEE)**m if etf else 1)
    topup=np.maximum(gap,0.0); surplus=np.maximum(-gap,0.0)
    B=np.full(n,CUSH)+surplus; fail=np.zeros(n,bool)
    for t in range(6,16):
        yr=2027+t
        if t>6: B=B*(1+r[:,t])
        B=B+fvpost[yr]-PAY; fail|=B<0
    # --- facility sleeve with ratchet ---
    E=np.full(n,300_000-c16,float); L=np.zeros(n); rec={}
    for t,year in enumerate(range(2027,2033)):
        if year==2028: E=E+150_000-c710
        if year in STEPS:
            T=2033-year; df=1/(1+y(T,lockshift))**T; S=E+L*df
            Ln=np.maximum(L,STEPS[year]*S); E=E-(Ln-L)*df; L=Ln; rec[year]=(S.copy(),L.copy(),E.copy())
        E=E*G[:,t]
    R=L+E; Rnet=R-topup-CUSH
    C=np.where(Rnet>=L, np.maximum(L,COMMIT*Rnet), np.maximum(Rnet,0))
    return dict(fail=fail,topup=topup,surplus=surplus,R=R,Rnet=Rnet,C=C,L=L,rec=rec,leftB=B,c16=c16,c710=c710)
G=eq_draw(N,6); r=rate_paths(N)
o=run(G,r)
S31,L31,E31=o['rec'][2031]
g2=G[:,4]*G[:,5]; q90=float(np.quantile(g2,0.90)); q50=float(np.quantile(g2,0.5))
# range rule set in Jan 2031: low = locked amount; high = 90th pct of contribution allowing for the
# expected reserve top-up/cushion (use model median topup as known-by-2031 estimate)
med_tc=float(np.median(o['topup']))+CUSH
def rng_rule(l,e,q):
    rn=l+e*q-med_tc
    return np.maximum(l,COMMIT*rn)
Lr=np.floor(L31/5000)*5000; H=rng_rule(L31,E31,q90); Hr=np.ceil(H/5000)*5000
C=o['C']
pct=lambda a:[round(float(np.percentile(a,p))) for p in (5,10,25,50,75,90,95)]
OUT={}
OUT['cushion_2033']=round(CUSH); OUT['costs']=[round(v) for v in costs()]
OUT['topup_pct']=pct(o['topup']); OUT['P_all_paid']=round(100-o['fail'].mean()*100,2)
OUT['leftover_2042_pct']=pct(o['leftB'])
OUT['S27']=round(300_000-o['c16']); OUT['S28add']=round(150_000-o['c710'])
OUT['stock_share_after_2028']=round((450_000-o['c16']-o['c710'])/450_000*100,1)
OUT['S31']=pct(S31); OUT['L31']=pct(L31); OUT['H']=pct(H); OUT['C']=pct(C); OUT['flex']=pct(o['Rnet']-C)
OUT['P_C_ge_low']=round(float((C>=Lr).mean())*100,2); OUT['P_C_le_high']=round(float((C<=Hr).mean())*100,1)
OUT['P_in_range']=round(float(((C>=Lr)&(C<=Hr)).mean())*100,1)
OUT['P_floor_broken']=round(float((o['Rnet']<o['L']).mean())*100,3)
OUT['med_topup_plus_cushion']=round(med_tc)
for k in (100_000,125_000,150_000): OUT[f'P_C_ge_{k}']=round(float((C>=k).mean())*100,1)
sc={}
order=np.argsort(S31)
for p in (10,25,50,75,90):
    i=order[int(p/100*N)]; l,e,s=L31[i],E31[i],S31[i]
    sc[p]=dict(S31=round(s),low=int(np.floor(l/5000)*5000),high=int(np.ceil(rng_rule(l,e,q90)/5000)*5000),
               likely=round(float(rng_rule(l,e,q50))))
OUT['range_by_S31']=sc
for inf in (0.02,0.03,0.04):
    OUT[f'real_{int(inf*100)}']=[round(float(np.percentile(C,p))/(1+inf)**7) for p in (10,50,90)]
# alternatives: same dollars as ladder + same median top-up/cushion added in 2033
def alt(w,N2=200_000):
    g=eq_draw(N2,16); bnd=np.exp(np.log(1.046)+0.06*rng.standard_normal((N2,16)))
    port=w*g+(1-w)*bnd; c16,c710=costs(); V=np.full(N2,c16); ok=np.ones(N2,bool)
    for t in range(16):
        yr=2027+t
        if yr==2028: V=V+c710
        if yr==2033: V=V+med_tc
        if yr>=2033: good=V>=PAY; ok&=good; V=np.where(good,V-PAY,0)
        V=V*port[:,t]
    return round(ok.mean()*100,1)
OUT['alt']={'100_stock':alt(1.0),'60_40':alt(0.6),'40_60':alt(0.4)}
# no floor comparison: same sleeve, commit 80% of what is there
def nofloor(G,o):
    c16,c710=o['c16'],o['c710']; E=np.full(G.shape[0],300_000-c16,float)
    for t,year in enumerate(range(2027,2033)):
        if year==2028: E=E+150_000-c710
        E=E*G[:,t]
    return COMMIT*np.maximum(E-o['topup']-CUSH,0)
C0=nofloor(G,o); OUT['C_nofloor']=pct(C0)
np.save('C.npy',C[:120000]); np.save('C0.npy',C0[:120000])
# rate stress on reserve
for sh in (-0.02,+0.02):
    rr=rate_paths(N,shift=sh); oo=run(G,rr,shift28=sh,lockshift=sh)
    OUT[f'P_all_paid_shift{sh:+.2f}']=round(100-oo['fail'].mean()*100,2)
    OUT[f'C_med_shift{sh:+.2f}']=round(float(np.median(oo['C'])))
# deterministic stress tests: rates constant at level (reinvest), stocks path given
def det(rets, rlevel=0.042, shift28=0.0):
    Gd=np.array([rets]); rd=np.full((1,16),rlevel)
    oo=run(Gd,rd,shift28=shift28,lockshift=shift28)
    s,l,e=[float(v[0]) for v in oo['rec'][2031]]
    lo=np.floor(l/5000)*5000; hi=np.ceil(float(rng_rule(l,e,q90))/5000)*5000
    return dict(paid=not bool(oo['fail'][0]), topup=round(float(oo['topup'][0])), S31=round(s), low=int(lo), high=int(hi),
                C=round(float(oo['C'][0])), inrange=bool(lo<=oo['C'][0]<=hi), left2042=round(float(oo['leftB'][0])))
crash=1-0.3655; lost=[0.9097,0.8815,0.7803,1.2836,1.1074,1.0483]
OUT['stress']={
 'base':det([1.06]*6),
 'crash2027':det([crash]+[1.06]*5),
 'crash2032':det([1.06]*5+[crash]),
 'lost':det(lost),
 'rates_down2':det([1.06]*6,rlevel=0.022,shift28=-0.02),
 'rates_up2':det([1.06]*6,rlevel=0.062,shift28=+0.02),
 'crash_and_rates_down':det([crash]+[1.06]*5,rlevel=0.022,shift28=-0.02),
 'zero_rates':det([1.06]*6,rlevel=0.0),
}
# fan chart
def paths(G,o):
    n=G.shape[0]; c16,c710=o['c16'],o['c710']; E=np.full(n,300_000-c16,float); L=np.zeros(n)
    tot=[];lock=[];stk=[]
    for t,year in enumerate(range(2027,2034)):
        if year==2028: E=E+150_000-c710
        if year in STEPS:
            T=2033-year; df=1/(1+y(T))**T; S=E+L*df; Ln=np.maximum(L,STEPS[year]*S); E=E-(Ln-L)*df; L=Ln
        df=1/(1+y(2033-year))**(2033-year) if year<2033 else 1.0
        tot.append(E+L*df); lock.append(L*df); stk.append(E.copy())
        if year<2033: E=E*G[:,t]
    return np.array(tot),np.array(lock),np.array(stk)
tot,lock,stk=paths(G[:80000],o)
fan={'years':list(range(2027,2034)),**{f'p{p}':np.percentile(tot,p,axis=1).tolist() for p in (5,25,50,75,95)},
     'lock_med':np.median(lock,axis=1).tolist(),'stk_med':np.median(stk,axis=1).tolist()}
json.dump(fan,open('fan.json','w'))
OUT['q90']=round(q90,3); OUT['q50']=round(q50,3)
json.dump(OUT,open('out2.json','w'),indent=1); print(json.dumps(OUT,indent=1))
