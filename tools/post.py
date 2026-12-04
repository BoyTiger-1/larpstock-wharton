import docx, copy
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
d=docx.Document('draft.docx')
TOTAL=6.5
def border(el,tag,sides):
    b=el.find(qn(tag))
    if b is None: b=OxmlElement(tag); el.append(b)
    for side,val in sides.items():
        e=OxmlElement('w:'+side); e.set(qn('w:val'),val); e.set(qn('w:sz'),'8'); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
for t in d.tables:
    n=len(t.columns)
    L=[7]*n
    for r in t.rows:
        tx=[c.text.strip() for c in r.cells]
        if n>2 and tx[0] and not any(tx[1:]): continue
        for i,x in enumerate(tx): L[i]=max(L[i],min(len(x),48))
    L=[l+5 for l in L]; L=[max(l,12) if i>=n-2 else l for i,l in enumerate(L)]; s=sum(L); Wd=[TOTAL*l/s for l in L]
    tblPr=t._tbl.tblPr
    for e in tblPr.findall(qn('w:tblStyle'))+tblPr.findall(qn('w:tblLook')): pass
    lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
    for w in tblPr.findall(qn('w:tblW')): w.set(qn('w:type'),'dxa'); w.set(qn('w:w'),str(int(TOTAL*1440)))
    border(tblPr,'w:tblBorders',{'top':'single','bottom':'single'})
    grid=t._tbl.tblGrid
    for gc,w in zip(grid.findall(qn('w:gridCol')),Wd): gc.set(qn('w:w'),str(int(w*1440)))
    for ri,r in enumerate(t.rows):
        tx=[c.text.strip() for c in r.cells]
        if ri==0:
            for c in r.cells:
                tcPr=c._tc.get_or_add_tcPr(); border(tcPr,'w:tcBorders',{'bottom':'single'})
        if tx[0].startswith('Total'):
            for c in r.cells:
                tcPr=c._tc.get_or_add_tcPr(); border(tcPr,'w:tcBorders',{'top':'single'})
        for c,w in zip(r.cells,Wd):
            c.width=Inches(w)
            for p in c.paragraphs:
                pf=p.paragraph_format; pf.line_spacing_rule=WD_LINE_SPACING.SINGLE; pf.first_line_indent=Inches(0); pf.space_before=Pt(2); pf.space_after=Pt(2)
                for run in p.runs: run.font.size=Pt(11); run.font.name='Times New Roman'
        if n>2 and tx[0] and not any(tx[1:]):
            r.cells[0].merge(r.cells[-1])
# paragraphs
body=list(d.paragraphs)
inrefs=False
for p in body:
    t=p.text.strip()
    if p.style.name.startswith('Heading') and t=='References': inrefs=True; continue
    if p._p.findall('.//'+qn('w:drawing')):
        p.paragraph_format.first_line_indent=Inches(0); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE
    if t.startswith('Note.') :
        p.paragraph_format.first_line_indent=Inches(0); p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE; p.paragraph_format.space_after=Pt(12)
    if (t.startswith('Table ') or t.startswith('Figure ')) and len(t)<10 and p.runs and p.runs[0].bold:
        p.paragraph_format.first_line_indent=Inches(0); p.paragraph_format.keep_with_next=True
        nx=p._p.getnext()
    if p.style.name=='Block Text':
        p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE; p.paragraph_format.first_line_indent=Inches(0); p.paragraph_format.space_after=Pt(8)
    if inrefs and t:
        pf=p.paragraph_format; pf.first_line_indent=Inches(-0.5); pf.left_indent=Inches(0.5)
# caption title lines (italic line after Table N) no indent
ps=d.paragraphs
for i,p in enumerate(ps[:-1]):
    t=p.text.strip()
    if (t.startswith('Table ') or t.startswith('Figure ')) and len(t)<10:
        q=ps[i+1]; q.paragraph_format.first_line_indent=Inches(0); q.paragraph_format.keep_with_next=True
# title page spacing
for p in d.paragraphs:
    if p.style.name=='Title Block':
        p.paragraph_format.first_line_indent=Inches(0)
first=[p for p in d.paragraphs if p.style.name=='Title Block'][0]
first.paragraph_format.space_before=Pt(180)
# footer page number bottom-left
sec=d.sections[0]
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.LEFT
r=fp.add_run()
for typ,txt in [('begin',None),(None,' PAGE '),('end',None)]:
    if typ:
        fc=OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'),typ); r._r.append(fc)
    else:
        it=OxmlElement('w:instrText'); it.set(qn('xml:space'),'preserve'); it.text=txt; r._r.append(it)
r.font.name='Times New Roman'; r.font.size=Pt(12)
d.save('Larpstock_Final_Report.docx')
