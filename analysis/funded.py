from curve import y,pv
import datetime as dt
v=dt.date(2026,11,6)
def yrs(d): return (d-v).days/365.25
rungs=[ # payment date, reserve MV in WInS, instrument maturity
 ("Jan 2033",1724*22.19, dt.date(2033,1,1)),
 ("Jan 2034",36416.99, dt.date(2034,1,1)),
 ("Jan 2035",34735.23, dt.date(2035,1,1)),
 ("Jan 2036",32960.38, dt.date(2036,1,1)),
 ("Jan 2037",30152.15+289.6, dt.date(2037,1,1)),
 ("Jan 2038",28974.15+305.7, dt.date(2038,1,1)),
]
tot=0;need=0
for n,mvv,d in rungs:
    T=yrs(d); p=pv(50000,T); tot+=mvv; need+=p
    print(f"{n}: MV {mvv:,.0f}  PV(50k) {p:,.0f} @ {y(T)*100:.2f}%  ratio {mvv/p*100:.1f}%")
print(f"TOTAL MV {tot:,.0f} need {need:,.0f} funded ratio {tot/need*100:.1f}%")
print("floor test shares value", round(912*22.19,2))
