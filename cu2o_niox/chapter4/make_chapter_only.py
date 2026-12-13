import docx,copy,sys
from docx.oxml.ns import qn
d=docx.Document(sys.argv[1]); b=d.element.body; els=list(b)
txt=lambda e:''.join(x.text or '' for x in e.iter(qn('w:t')))
st=[i for i,e in enumerate(els) if txt(e).strip()=='فصل چهارم'][0]
en=[i for i,e in enumerate(els) if txt(e).strip()=='منابع و مراجع'][-1]
secs=[i for i,e in enumerate(els) if e.find('.//'+qn('w:sectPr')) is not None and i>en]
sp=copy.deepcopy(els[secs[0]].find('.//'+qn('w:sectPr')))
end=en-1
while not txt(els[end]).strip() and not els[end].findall('.//'+qn('w:drawing')): end-=1
for i,e in enumerate(els):
    if i<st or i>end: b.remove(e)
b.append(sp); d.save(sys.argv[2]); print(st,end)
