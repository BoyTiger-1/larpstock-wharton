"""Rebuild docs/report_text.md and exports/Larpstock_Final_Report.docx from report/main.tex.
Run from the repo root: python tools/make_copies.py  (needs pandoc, pdflatex, pdftoppm, python-docx)."""
import os, re, subprocess, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
W=os.path.join(ROOT,'tools','_build'); os.makedirs(W,exist_ok=True); os.makedirs(os.path.join(W,'eq'),exist_ok=True)
s=open(os.path.join(ROOT,'report','main.tex')).read()
def ncols(spec):
    spec=re.sub(r'\{[^{}]*\}','',spec).replace('@',''); return len(re.findall(r'[A-Za-z]',spec))
s=re.sub(r'\\begin\{tabularx\}\{\\textwidth\}\{((?:[^{}]|\{[^{}]*\})*)\}',lambda m:r'\begin{tabular}{'+'l'*ncols(m.group(1))+'}',s)
s=s.replace(r'\end{tabularx}',r'\end{tabular}')
s=re.sub(r'\\begin\{tabular\*\}\{\\textwidth\}\{@\{\\extracolsep\{\\fill\}\}lll@\{\}\}',r'\\begin{tabular}{lll}',s).replace(r'\end{tabular*}',r'\end{tabular}')
s=re.sub(r'\\grp\{(\d+)\}\{([^{}]*)\}',lambda m:'\\textit{'+m.group(2)+'}'+' &'*(int(m.group(1))-1)+r' \\',s)
s=s.replace(r'\newline','')
s=re.sub(r'\\addlinespace\[[^\]]*\]','',s)
s=re.sub(r'\\multicolumn\{(\d+)\}\{@\{\}l\}\{((?:[^{}]|\{[^{}]*\})*)\}',lambda m:m.group(2)+' &'*(int(m.group(1))-1),s)
s=s.replace('\\tnote{','\\par\\textit{Note.} \\textnormal{')
s=s.replace(r'$-$\$',r'−\$').replace('$-$','−')
s=re.sub(r'\\caption\*\{\\textbf\{([^}]*)\}\\\\ \\textit\{([^}]*)\}\}',lambda m:'\\par\\textbf{'+m.group(1)+'}\\par\\textit{'+m.group(2)+'}\\par',s)
s=s.replace(r'\frac{\$50{,}000}',r'\frac{50{,}000}').replace(r'\sum_{k}\$50{,}000',r'\sum_{k}50{,}000').replace(r'\mathrm{FR}_t','FR_t')
s=s.replace('figures/fig1.pdf','fig1.png').replace('figures/fig2.pdf','fig2.png')
open(os.path.join(W,'pre.tex'),'w').write(s)
for f in ('fig1','fig2'):
    subprocess.run(['pdftoppm','-r','300','-png','-singlefile',os.path.join(ROOT,'report','figures',f+'.pdf'),os.path.join(W,f)],check=True)
subprocess.run(['pandoc','pre.tex','-t','markdown-simple_tables-multiline_tables-grid_tables-raw_html-native_divs-native_spans-bracketed_spans','--wrap=none','-o','body.md'],cwd=W,check=True)
b=open(os.path.join(W,'body.md')).read()
b=re.sub(r'\[([^]]*)\]\{\.nodecor\}',r'\1',b); b='\n'.join(l for l in b.split('\n') if not l.startswith(':::')); b=re.sub(r'\{#[^}]*\.unnumbered\}','',b)
i=b.index('# Portfolio Implementation')
title="""::: {custom-style="Title Block"}
Final Report

**Operating Reserve & No Gambles**

*Laura Gao's operating reserve, facility contribution and recommended range for co-sponsors in 2031*

Team: Larpstock

Members: Ronit Agarwal, Rayan Alam, Vyom Joshi, Shaurya Sahdev, Sujan Saravanan, Nishad Satghare

Advisor: Matthew Edgar

Team WInS username: Edgar2-10477625

2026–2027 Wharton Global High School Investment Competition

December 2026
:::

"""
PB='```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'
b=title+PB+b[i:]
b=re.sub(r'\s*\$\$(.+?)\$\$\s*',lambda m:'\n\n$$'+m.group(1).replace('\n',' ')+'$$\n\n',b,flags=re.S)
b='\n'.join(l if re.match(r'^\|[:\-| ]+\|$',l) else l.replace('--','–') for l in b.split('\n'))
for h in ['# Integrated Recommendation','# References']: b=b.replace(h,PB+h)
for a,c in [('$Q_{0.9}$','*Q*~0.9~'),('$R_{2033}$','*R*~2033~'),('$S_t$','*S*~t~'),('$L_t$','*L*~t~'),('$T$','*T*'),('$\\sim$','~'),('$\\theta_t$','θ~t~'),('$y_T$','*y*~T~')]: b=b.replace(a,c)
open(os.path.join(ROOT,'docs','report_text.md'),'w').write(re.sub(r'```\{=openxml\}.*?```\n\n','',b,flags=re.S).replace('::: {custom-style="Title Block"}\n','').replace('\n:::\n','\n'))
eqs=re.findall(r'^\$\$(.+?)\$\$$',b,flags=re.M)
from PIL import Image
for k,e in enumerate(eqs,1):
    open(os.path.join(W,'eq',f'e{k}.tex'),'w').write(r"\documentclass[border=2pt,12pt]{standalone}\usepackage{amsmath,mathptmx}\begin{document}$\displaystyle %s$\end{document}"%e.rstrip('.'))
    subprocess.run(['pdflatex','-interaction=nonstopmode','-output-directory','eq',f'eq/e{k}.tex'],cwd=W,capture_output=True)
    subprocess.run(['pdftoppm','-r','300','-png','-singlefile',f'eq/e{k}.pdf',f'eq/e{k}'],cwd=W)
    wd=Image.open(os.path.join(W,'eq',f'e{k}.png')).size[0]/300
    b=b.replace('$$'+e+'$$',f'![Equation {k}](eq/e{k}.png){{width="{wd:.2f}in"}}\u2003({k})',1)
open(os.path.join(W,'final2.md'),'w').write(b)
shutil.copy(os.path.join(ROOT,'tools','mkref.py'),W); shutil.copy(os.path.join(ROOT,'tools','post.py'),W)
subprocess.run(['pandoc','-o','ref.docx','--print-default-data-file','reference.docx'],cwd=W,check=True)
subprocess.run(['python3','mkref.py'],cwd=W,check=True)
subprocess.run(['pandoc','final2.md','--reference-doc=ref.docx','-o','draft.docx'],cwd=W,check=True)
subprocess.run(['python3','post.py'],cwd=W,check=True)
shutil.copy(os.path.join(W,'Larpstock_Final_Report.docx'),os.path.join(ROOT,'exports','Larpstock_Final_Report.docx'))
print('ok')
