import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from curve import y
plt.rcParams.update({'font.family':'serif','font.serif':['Liberation Serif','Times New Roman'],'font.size':9,
 'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':9.5,'axes.titleweight':'bold',
 'axes.labelsize':9,'legend.fontsize':8,'legend.frameon':False})
NAVY='#1f3b63'; TEAL='#3f8f8a'; AMBER='#d08c2b'; GREY='#8a8f98'; LIGHT='#c9d6e8'
fan=json.load(open('fan.json')); o=json.load(open('out2.json'))
PAY=50000; CUSH=o['cushion_2033']
yrs=list(range(2027,2034))
def resv(year):
    tot=0
    for P in range(2033,2043):
        bought=2027 if P<=2038 else 2028
        if year<bought: continue
        n=P-year; tot+=PAY/(1+y(max(n,0.0001)))**n
    return tot
R=[resv(t) for t in yrs]; R[-1]+=CUSH
lock=fan['lock_med']; stk=fan['stk_med']
k=lambda v:np.array(v)/1000
fig,ax=plt.subplots(1,2,figsize=(6.5,2.5),gridspec_kw={'width_ratios':[1.35,1]})
a=ax[0]
a.bar(yrs,k(R),color=NAVY,width=0.65,label='Operating reserve (matched Treasuries)')
a.bar(yrs,k(lock),bottom=k(R),color=TEAL,width=0.65,label='Facility money locked in Treasuries')
a.bar(yrs,k(stk),bottom=k(R)+k(lock),color=AMBER,width=0.65,label='Facility money in stocks')
a.set_title('(a) Laura\'s portfolio each January, median path'); a.set_ylabel('$ thousands')
a.set_xticks(yrs); a.set_ylim(0,820); a.legend(loc='upper left',fontsize=7.2,ncol=1)
for t,r_,l,s in zip(yrs,R,lock,stk):
    sh=(l+s)/(r_+l+s)
    a.text(t,(r_+l+s)/1000+8,f'{(l)/(l+s)*100:.0f}%' if l>0 else '',ha='center',fontsize=6.8,color=TEAL)
b=ax[1]
bal=[]; B=410968+CUSH
yrs2=list(range(2033,2043))
for t in yrs2:
    bal.append(sum(PAY/(1+y(max(P-t,0.0001)))**(P-t) for P in range(t,2043))+CUSH*(1 if t<2042 else 1))
b.bar(yrs2,k(bal),color=NAVY,width=0.65,label='Reserve value before payment')
b.plot(yrs2,[50]*10,color=AMBER,lw=0,marker='v',ms=5,label='$50,000 paid out')
b.set_title('(b) Reserve each January, 2033 to 2042'); b.set_xticks(yrs2); b.set_xticklabels([str(t)[2:] for t in yrs2])
b.set_xlabel('Year (20xx)'); b.legend(loc='upper right',fontsize=7.2); b.set_ylim(0,480)
plt.tight_layout(); plt.savefig('fig1.png',dpi=220); plt.close()
# Figure 2
fig,ax=plt.subplots(1,2,figsize=(6.5,2.5))
a=ax[0]; yy=fan['years']
a.fill_between(yy,k(fan['p5']),k(fan['p95']),color=LIGHT,label='5th to 95th percentile')
a.fill_between(yy,k(fan['p25']),k(fan['p75']),color='#94aed0',label='25th to 75th percentile')
a.plot(yy,k(fan['p50']),color=NAVY,lw=1.8,label='Median')
a.plot(yy,k(fan['lock_med']),color=TEAL,lw=1.6,ls='--',label='Median amount locked')
a.axvspan(2028.6,2031.4,color=TEAL,alpha=0.07); a.text(2029.15,12,'lock-in years',fontsize=7,color=TEAL)
a.set_title('(a) Facility money, 2027 to 2033'); a.set_ylabel('$ thousands'); a.set_xticks(yy); a.legend(loc='upper left',fontsize=6.8)
a.set_ylim(0,360)
b=ax[1]
C=np.load('C.npy')/1000; C0=np.load('C0.npy')/1000
bins=np.arange(20,360,10)
b.hist(C0,bins=bins,histtype='step',color=GREY,lw=1.4,density=True,label='Same money, no lock-in')
b.hist(C,bins=bins,histtype='stepfilled',color=NAVY,alpha=0.8,density=True,label='Our strategy')
for p,lab in ((5,'5th'),(50,'median'),(95,'95th')):
    v=np.percentile(C,p); b.axvline(v,color=AMBER,lw=0.9,ls=':')
    b.text(v+3,b.get_ylim()[1]*(0.93 if p!=50 else 0.99),f'{lab} ${v:.0f}k',fontsize=6.5,color='#7a4f0f',rotation=0)
b.set_title('(b) 2033 facility contribution'); b.set_xlabel('$ thousands (nominal)'); b.set_yticks([])
b.legend(loc='upper right',fontsize=6.8,bbox_to_anchor=(1.0,0.62)); b.set_xlim(20,340)
plt.tight_layout(); plt.savefig('fig2.png',dpi=220); plt.close()
print(R, [round(v) for v in bal])
