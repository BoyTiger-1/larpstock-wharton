import numpy as np
src=open('model.py').read().split("G=eq_draw(N,6)")[0]
for med in (0.05,0.06,0.075):
    for commit in (0.8,):
        g={}
        exec(src.replace("MED=0.06",f"MED={med}").replace("COMMIT=0.80",f"COMMIT={commit}").replace("N=200_000","N=100_000"),g)
        G=g['eq_draw'](100000,6); r=g['rate_paths'](100000); o=g['run'](G,r)
        print("med",med,"commit",commit,"C pct10/50/90",[round(float(np.percentile(o['C'],p))) for p in (10,50,90)],
              "S31 median",round(float(np.median(o['rec'][2031][0]))))
for commit in (0.7,0.9):
    g={}
    exec(src.replace("COMMIT=0.80",f"COMMIT={commit}").replace("N=200_000","N=100_000"),g)
    G=g['eq_draw'](100000,6); r=g['rate_paths'](100000); o=g['run'](G,r)
    print("commit",commit,"C",[round(float(np.percentile(o['C'],p))) for p in (10,50,90)],"flex med",round(float(np.median(o['Rnet']-o['C']))))
