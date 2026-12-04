import numpy as np
# H.15 constant-maturity Treasury yields, Nov 5 2026 (percent)
PTS=[(1,4.28),(2,4.46),(3,4.53),(5,4.59),(7,4.70),(10,4.84),(20,5.27),(30,5.25)]
def y(T,shift=0.0):
    xs=[p[0] for p in PTS]; ys=[p[1] for p in PTS]
    if T<=xs[0]: v=ys[0]
    else: v=float(np.interp(T,xs,ys))
    return max(v/100+shift,0.0001)
def pv(cf,T,shift=0.0): return cf/(1+y(T,shift))**T
