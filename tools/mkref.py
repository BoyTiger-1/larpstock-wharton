import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
d=docx.Document('ref.docx')
S={s.name:s for s in d.styles}
for st in d.styles:
    if st.type!=1: continue
    st.font.name='Times New Roman'; st.font.size=Pt(12); st.font.color.rgb=RGBColor(0,0,0)
    rf=st.element.get_or_add_rPr().find(W+'rFonts')
    if rf is not None:
        for a in list(rf.attrib):
            if 'heme' in a: del rf.attrib[a]
        for k in ['ascii','hAnsi','cs','eastAsia']: rf.set(W+k,'Times New Roman')
for name in ['Normal','Body Text','First Paragraph','Compact','Bibliography']:
    pf=S[name].paragraph_format; pf.line_spacing_rule=WD_LINE_SPACING.DOUBLE; pf.space_before=Pt(0); pf.space_after=Pt(0)
for name in ['Body Text','First Paragraph']: S[name].paragraph_format.first_line_indent=Inches(0.5)
for name,c,b,i in [('Heading 1',1,True,False),('Heading 2',0,True,False),('Heading 3',0,True,True)]:
    st=S[name]; st.font.bold=b; st.font.italic=i
    pf=st.paragraph_format; pf.alignment=WD_ALIGN_PARAGRAPH.CENTER if c else WD_ALIGN_PARAGRAPH.LEFT
    pf.space_before=Pt(0); pf.space_after=Pt(0); pf.line_spacing_rule=WD_LINE_SPACING.DOUBLE; pf.keep_with_next=True
tb=d.styles.add_style('Title Block',WD_STYLE_TYPE.PARAGRAPH); tb.base_style=S['Normal']
tb.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
sec=d.sections[0]
for m in ['left_margin','right_margin','top_margin','bottom_margin']: setattr(sec,m,Inches(1))
sec.page_width=Inches(8.5); sec.page_height=Inches(11)
d.save('ref.docx')
