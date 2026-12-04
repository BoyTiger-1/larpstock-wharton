"""Draw Figures 1 and 2 for the Final Report from the simulation output.

Run from this folder after model.py (which writes fan.json, out2.json, C.npy, C0.npy):
    python model.py && python make_figures.py
Writes ../report/figures/fig1.pdf and fig2.pdf (vector, Times-style font).
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from curve import y

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["TeX Gyre Termes", "Times New Roman", "Times", "Liberation Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.5, "axes.titlesize": 9, "axes.titleweight": "bold",
    "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#dddddd", "grid.linewidth": 0.6,
    "axes.axisbelow": True, "pdf.fonttype": 42,
})
# one palette; lightness steps dark -> mid -> light so it reads in grayscale
NAVY = "#1F3B63"     # reserve
TEAL = "#2E8B84"     # facility money locked in Treasuries
ORANGE = "#E69F00"   # facility money in stocks
GREY = "#7F7F7F"
BAND_OUT = "#D6E2EF"
BAND_IN = "#9DB6D3"
W, H = 5.85, 2.3     # printed size in inches (0.9 x text width)

fan = json.load(open("fan.json"))
out = json.load(open("out2.json"))
PAY = 50_000
CUSH = out["cushion_2033"]
kfmt = FuncFormatter(lambda v, _: f"${v:,.0f}k")
k = lambda v: np.asarray(v, dtype=float) / 1000


def reserve_value(year):
    """Value of the reserve bought so far, at today's yield curve, in January of `year`."""
    tot = 0.0
    for P in range(max(year, 2033), 2043):
        bought = 2027 if P <= 2038 else 2028
        if year < bought:
            continue
        n = P - year
        tot += PAY / (1 + y(max(n, 1e-4))) ** n
    return tot


# ------------------------------------------------------------------ Figure 1
yrs = list(range(2027, 2034))
R = [reserve_value(t) for t in yrs]
R[-1] += CUSH
lock, stk = fan["lock_med"], fan["stk_med"]
share = [l / (l + s) * 100 if l > 0 else None for l, s in zip(lock, stk)]

fig, (a, b) = plt.subplots(1, 2, figsize=(W, H), gridspec_kw={"width_ratios": [1.3, 1]})
a.bar(yrs, k(R), color=NAVY, width=0.68, label="Operating reserve")
a.bar(yrs, k(lock), bottom=k(R), color=TEAL, width=0.68, hatch="////", edgecolor="white",
      linewidth=0, label="Facility money locked")
a.bar(yrs, k(stk), bottom=k(R) + k(lock), color=ORANGE, width=0.68, label="Facility money in stocks")
for t, r_, l, s, sh in zip(yrs, R, lock, stk, share):
    if sh is not None:
        a.text(t, (r_ + l + s) / 1000 + 10, f"{sh:.0f}%", ha="center", va="bottom", fontsize=8, color=TEAL)
a.set_title("(a) Laura's money each January, median path")
a.set_ylabel("Market value")
a.set_xlabel("Year")
a.yaxis.set_major_formatter(kfmt)
a.set_xticks(yrs)
a.set_xticklabels([f"'{str(t)[2:]}" for t in yrs])
a.set_ylim(0, 900)
a.legend(loc="upper left", handlelength=1.2, borderaxespad=0.1)

yrs2 = list(range(2033, 2043))
bal = [sum(PAY / (1 + y(max(P - t, 1e-4))) ** (P - t) for P in range(t, 2043)) + CUSH for t in yrs2]
b.bar(yrs2, k(bal), color=NAVY, width=0.68, label="Reserve before payment")
b.scatter(yrs2, [50] * len(yrs2), marker="v", s=22, color=ORANGE, zorder=3, label="$50,000 paid out")
b.set_title("(b) Reserve each January, 2033 to 2042")
b.set_xlabel("Year")
b.set_ylabel("Market value")
b.yaxis.set_major_formatter(kfmt)
b.set_xticks(yrs2)
b.set_xticklabels([f"'{str(t)[2:]}" for t in yrs2])
b.set_ylim(0, 520)
b.legend(loc="upper right", handlelength=1.2, borderaxespad=0.1)
fig.tight_layout(w_pad=1.2)
fig.savefig("../report/figures/fig1.pdf")
plt.close(fig)

# ------------------------------------------------------------------ Figure 2
fig, (a, b) = plt.subplots(1, 2, figsize=(W, H), gridspec_kw={"width_ratios": [1, 1.1]})
yy = fan["years"]
a.axvspan(2028.5, 2031.5, color=TEAL, alpha=0.08, lw=0)
a.text(2030, 8, "lock-in years", ha="center", va="bottom", fontsize=8, color=TEAL)
a.fill_between(yy, k(fan["p5"]), k(fan["p95"]), color=BAND_OUT, lw=0, label="5th to 95th pct.")
a.fill_between(yy, k(fan["p25"]), k(fan["p75"]), color=BAND_IN, lw=0, label="25th to 75th pct.")
a.plot(yy, k(fan["p50"]), color=NAVY, lw=1.8, label="Median")
a.plot(yy, k(fan["lock_med"]), color=TEAL, lw=1.6, ls="--", label="Median locked")
a.set_title("(a) Facility money, 2027 to 2033")
a.set_xlabel("Year")
a.set_ylabel("Market value")
a.yaxis.set_major_formatter(kfmt)
a.set_xticks(yy)
a.set_xticklabels([f"'{str(t)[2:]}" for t in yy])
a.set_ylim(0, 380)
a.legend(loc="upper left", handlelength=1.4, borderaxespad=0.1)

C = np.load("C.npy") / 1000
C0 = np.load("C0.npy") / 1000
bins = np.arange(20, 360, 10)
wC = np.full(C.shape, 100 / C.size)
wC0 = np.full(C0.shape, 100 / C0.size)
b.hist(C, bins=bins, weights=wC, color=NAVY, alpha=0.85, label="Our strategy")
b.hist(C0, bins=bins, weights=wC0, histtype="step", color=ORANGE, lw=1.5, label="No lock-in")
ymax = b.get_ylim()[1] * 1.5
b.set_ylim(0, ymax)
for p, lab, h in ((5, "5th", 0.99), (50, "Median", 0.99), (95, "95th", 0.99)):
    v = np.percentile(C, p)
    b.axvline(v, color=GREY, lw=0.9, ls=":")
    b.text(v + 3, ymax * h, f"{lab}\n${v:.0f}k", fontsize=8, color="#333333", va="top")
b.set_title("(b) 2033 facility contribution")
b.set_xlabel("Contribution")
b.set_ylabel("Share of simulations (%)")
b.xaxis.set_major_formatter(kfmt)
b.set_xlim(20, 340)
b.set_xticks([50, 100, 150, 200, 250, 300])
b.legend(loc="center right", bbox_to_anchor=(1.0, 0.45), handlelength=1.4)
fig.tight_layout(w_pad=1.2)
fig.savefig("../report/figures/fig2.pdf")
plt.close(fig)
print("labels", [None if s is None else round(s) for s in share])
print("reserve 2033-2042 ($k)", [round(v / 1000) for v in bal])
print("contribution 5/50/95", [round(float(np.percentile(C, p))) for p in (5, 50, 95)])
