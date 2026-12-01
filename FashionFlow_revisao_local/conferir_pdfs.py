from pathlib import Path
import sys, re, zipfile, unicodedata
from PIL import Image, ImageOps, ImageDraw
root=Path.cwd()
sys.path.append(str(root.parent/'FashionFlow_ferramentas_locais'))
import pymupdf
from pptx import Presentation
from docx import Document
out=root.parent/'FashionFlow_revisao_local'
norm=lambda s:re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
docs=[('slides',root/'presentation/FashionFlow_apresentacao.pdf'),('relatorio',root/'reports/Relatorio_analitico_FashionFlow.pdf')]
for tipo,arq in docs:
    doc=pymupdf.open(arq); print(tipo,len(doc),'páginas',flush=True)
    imgs=[]; todo=''
    for i,page in enumerate(doc):
        txt=page.get_text();todo+=txt
        print(i+1,len(txt),txt.splitlines()[0][:60],txt.splitlines()[-1][:65])
        if tipo=='slides':
            if i==0: ppt=Presentation(str(arq.with_suffix('.pptx')))
            shapes=ppt.slides[i].shapes
            for shape in shapes:
                if shape.has_text_frame and norm(shape.text) and norm(shape.text) not in norm(txt):
                    print('REVISAR:',i+1,shape.text)
        for b in page.get_text('blocks'):
            if b[6]==0 and (b[0]<-1 or b[1]<-1 or b[2]>page.rect.width+1 or b[3]>page.rect.height+1):
                print('TEXTO ALÉM DA PÁGINA',i+1,b[:5])
        pix=page.get_pixmap(matrix=pymupdf.Matrix(.75,.75),alpha=False)
        im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);imgs.append(im)
    if tipo=='relatorio':
        editavel=Document(str(arq.with_suffix('.docx')))
        for p in editavel.paragraphs:
            if norm(p.text) and norm(p.text) not in norm(todo):
                print('REVISAR PARÁGRAFO',p.text[:120])
        for tb in editavel.tables:
            for row in tb.rows:
                assert all(norm(c.text) in norm(todo) for c in row.cells)
    por_folha=4 if tipo=='slides' else 3
    for inicio in range(0,len(imgs),por_folha):
        lote=imgs[inicio:inicio+por_folha]
        w,h=(560,315) if tipo=='slides' else (360,510)
        col=2 if tipo=='slides' else 3
        sheet=Image.new('RGB',(col*(w+8),((len(lote)+col-1)//col)*(h+8)),'#bbbbbb')
        for j,im in enumerate(lote):
            im.thumbnail((w,h));sheet.paste(im,((j%col)*(w+8)+4,(j//col)*(h+8)+4))
        sheet.save(out/f'{tipo}-{inicio+1}.jpg',quality=93)

