# Final WInS portfolio, Nov 6 2026 (session end), from dashboard
h = [ # ticker, name, type, qty, price_paid, last, mv, role
("IBTM","iShares iBonds Dec 2032 Term Treasury ETF","Treasury ETF",2636,21.75,22.19,58492.84,"reserve+floor"),
("IBTO","iShares iBonds Dec 2033 Term Treasury ETF","Treasury ETF",1549,22.91,23.51,36416.99,"reserve"),
("IBTP","iShares iBonds Dec 2034 Term Treasury ETF","Treasury ETF",1406,23.96,24.71,34735.23,"reserve"),
("IBTQ","iShares iBonds Dec 2035 Term Treasury ETF","Treasury ETF",1355,23.54,24.33,32960.38,"reserve"),
("B-T-4.500-15022036","T-Bond 4.500% 15-Feb-2036","Treasury Bond",29,1030.72,1039.73,30152.15,"reserve"),
("B-T-4.750-15022037","T-Bond 4.750% 15-Feb-2037","Treasury Bond",29,965.08,999.11,28974.15,"reserve"),
("VTI","Vanguard Total Stock Market ETF","ETF",26,378.14,361.93,9410.18,"growth"),
("SPY","SPDR S&P 500 ETF Trust","ETF",10,761.00,735.29,7352.90,"growth"),
("VOO","Vanguard S&P 500 ETF","ETF",10,707.01,675.99,6759.90,"growth"),
("VEA","Vanguard FTSE Developed Markets ETF","ETF",503,70.87,67.90,34153.70,"growth"),
("VWO","Vanguard FTSE Emerging Markets ETF","ETF",171,60.34,55.29,9454.59,"growth"),
("ADBE","Adobe Inc.","Stock",21,240.07,239.30,5025.30,"growth"),
("PSO","Pearson plc (ADR)","Stock",278,16.13,17.27,4801.06,"growth"),
]
cash=3331.39; total=302616.05
mv=sum(x[6] for x in h); print("sum MV",round(mv,2),"pos reported 299284.66","diff",round(299284.66-mv,2))
print("MV+cash",round(mv+cash,2),"total",total)
# weights on total portfolio value; scale to 300,000; rounding to whole dollars summing exactly
rows=[(x[0],x[1],x[2],x[6]/total) for x in h]+[("Cash","Cash","Cash",cash/total)]
amts=[round(w*300000) for *_,w in rows]
diff=300000-sum(amts); amts[-1]+=diff
print("adjust",diff)
for r,a in zip(rows,amts): print(f"{r[0]:22s} {r[2]:14s} {a:>8,d} {a/3000:6.2f}%")
print(sum(amts))
grp={}
for x in h: grp.setdefault(x[7],0); grp[x[7]]+=x[6]
for k,v in grp.items(): print(k, round(v,2), round(v/total*100,2))
eq=sum(x[6] for x in h if x[7]=="growth")
for x in h:
  if x[7]=="growth": print("sleeve share",x[0], round(x[6]/eq*100,1))
us=sum(x[6] for x in h if x[0] in("VTI","SPY","VOO"))
print("US ETFs",round(us/eq*100,1),"intl dev",round(34153.70/eq*100,1),"EM",round(9454.59/eq*100,1),"single",round((5025.30+4801.06)/eq*100,1))
# P/L attribution
pl={x[0]:(x[5]-x[4])*x[3] for x in h}
tsy=sum(pl[k] for k in ["IBTM","IBTO","IBTP","IBTQ","B-T-4.500-15022036","B-T-4.750-15022037"])
stk=sum(pl[k] for k in ["VTI","SPY","VOO","VEA","VWO","ADBE","PSO"])
real=(375.88-378.14)*53
print("tsy unreal",round(tsy,2),"stock unreal",round(stk,2),"VTI realized",round(real,2))
print("dividends 557.24 commissions -445")
