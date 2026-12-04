# Larpstock: Wharton Global High School Investment Competition 2026–2027

Team Larpstock's work on the Laura Gao case. The Final Report is due **Friday, December 4, 2026, 5:00 pm ET (2:00 pm PT)**.

- Team: Ronit Agarwal, Rayan Alam, Vyom Joshi, Shaurya Sahdev, Sujan Saravanan, Nishad Satghare
- Advisor: Matthew Edgar
- WInS username: Edgar2-10477625

## What's in here

| Folder | What it holds |
| --- | --- |
| `report/` | The report source. `main.tex` is the file to edit. `figures/` has Figures 1 and 2. |
| `exports/` | The finished `Larpstock_Final_Report.pdf` (the file we submit) and a Word copy. |
| `docs/report_text.md` | The whole report as plain Markdown, easy to read and copy from. |
| `docs/deliverables/` | What we already submitted: the IPS and the Trading Notes Analysis. |
| `docs/competition/` | Wharton's case study, the Final Report requirements and the IPS instructions. |
| `data/` | WInS data: every transaction, the trading notes, and the final account summary. |
| `analysis/` | The simulation (`model.py`, 200,000 paths, seed 2026) that produced every simulated number, `sens.py` for the sensitivity checks, and `make_figures.py` for Figures 1 and 2. |
| `tools/` | `make_copies.py` rebuilds `docs/report_text.md` and the Word export from `main.tex`. |
| `CHECKLIST.md` | Every competition requirement and where the report meets it. |
| `EDITING.md` | How to change the report without breaking the rules or the page limit. |

## How to edit and rebuild the PDF

**Easiest (no install):**
1. Go to overleaf.com and make a free account.
2. Click New Project, then Upload Project, and upload the `report` folder as a zip.
3. Edit `main.tex`, click Recompile, then Download PDF.

**On your own computer** (needs a LaTeX install such as MiKTeX, MacTeX or TeX Live):

```bash
cd report
pdflatex main.tex
pdflatex main.tex
```

Run it twice so the page numbers settle. Then copy `report/main.pdf` to `exports/Larpstock_Final_Report.pdf`.

**Rerunning the model and figures:**

```bash
cd analysis
python model.py        # writes out2.json, fan.json, C.npy, C0.npy
python sens.py         # 5% / 7.5% returns and 70% / 90% gift shares
python make_figures.py # draws an alternate version of Figures 1 and 2 (the report uses the PNGs in report/figures)
```

## Before you push a change

1. The page before "References" must still be page 12 (title page + 3 pages Portfolio Implementation + 8 pages Recommendation).
2. Numbers must match `data/`. Don't round or change them.
3. No em dashes, and no WInS gains mixed into the long-term projections.
4. Commit the rebuilt PDF in `exports/` along with `main.tex`.

See `EDITING.md` for details.
