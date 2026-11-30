"""Create an editable PowerPoint using minimal Office Open XML parts."""
from pathlib import Path
import pandas as pd, zipfile, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation'/'FashionFlow_apresentacao.pptx'
CV=pd.read_csv(ROOT/'results'/'tables'/'model_comparison_cv.csv')
TEST=pd.read_csv(ROOT/'results'/'tables'/'model_comparison_test.csv')
candidate=CV.sort_values(['f2_cv_medio','auc_cv_medio'],ascending=False).iloc[0]
best=TEST.loc[TEST.modelo.eq(candidate.modelo)].iloc[0]
rf=TEST.loc[TEST.modelo.eq('Random Forest')].iloc[0]
tree=TEST.loc[TEST.modelo.eq('Árvore de Decisão')].iloc[0]
auc_best=TEST.sort_values('AUC',ascending=False).iloc[0]
cv_order=CV.sort_values('f2_cv_medio',ascending=False)
test_order=TEST[TEST.modelo.isin(CV.modelo)].sort_values('F2',ascending=False)

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
ET.register_namespace('p',P); ET.register_namespace('a',A); ET.register_namespace('r',R)
EMU=914400; W=13.333*EMU; H=7.5*EMU
NAVY='112A3B'; TEAL='1E8A8A'; CORAL='E88462'; WHITE='FFFFFF'; MIST='E9F1F2'; INK='183749'; PALE='B8CED4'

def el(parent,tag,attrs=None): return ET.SubElement(parent,tag,attrs or {})
def set_text(shape_id,name,text,x,y,w,h,size=18,color=WHITE,bold=False,align='l',valign='ctr',fill=None,bullet=False):
    global slide
    sp=el(tree,f'{{{P}}}sp')
    nv=el(sp,f'{{{P}}}nvSpPr'); el(nv,f'{{{P}}}cNvPr',{'id':str(shape_id),'name':name}); el(nv,f'{{{P}}}cNvSpPr',{'txBox':'1'}); el(nv,f'{{{P}}}nvPr')
    spr=el(sp,f'{{{P}}}spPr'); xf=el(spr,f'{{{A}}}xfrm'); el(xf,f'{{{A}}}off',{'x':str(int(x*EMU)),'y':str(int(y*EMU))}); el(xf,f'{{{A}}}ext',{'cx':str(int(w*EMU)),'cy':str(int(h*EMU))}); geom=el(spr,f'{{{A}}}prstGeom',{'prst':'rect'}); el(geom,f'{{{A}}}avLst')
    if fill:
        sf=el(spr,f'{{{A}}}solidFill'); el(sf,f'{{{A}}}srgbClr',{'val':fill})
    else: el(spr,f'{{{A}}}noFill')
    ln=el(spr,f'{{{A}}}ln'); el(ln,f'{{{A}}}noFill')
    tb=el(sp,f'{{{P}}}txBody'); bp=el(tb,f'{{{A}}}bodyPr',{'wrap':'square','anchor':valign,'lIns':'60000','rIns':'60000','tIns':'45000','bIns':'30000'}); el(bp,f'{{{A}}}spAutoFit'); el(tb,f'{{{A}}}lstStyle')
    lines=text.split('\n')
    for line in lines:
        p=el(tb,f'{{{A}}}p'); pp=el(p,f'{{{A}}}pPr',{'algn':{'l':'l','c':'ctr','r':'r'}[align],'marL':'0','indent':'0'})
        if bullet and line.strip(): el(pp,f'{{{A}}}buChar',{'char':'•'})
        if line:
            run=el(p,f'{{{A}}}r'); rp=el(run,f'{{{A}}}rPr',{'lang':'pt-BR','sz':str(int(size*100)),'b':'1' if bold else '0'}); sf=el(rp,f'{{{A}}}solidFill'); el(sf,f'{{{A}}}srgbClr',{'val':color}); lat=el(rp,f'{{{A}}}latin',{'typeface':'Aptos Display' if bold else 'Aptos'}); t=el(run,f'{{{A}}}t'); t.text=line
        el(p,f'{{{A}}}endParaRPr',{'lang':'pt-BR','sz':str(int(size*100))})
    return shape_id+1

def rectangle(shape_id,name,x,y,w,h,fill):
    sp=el(tree,f'{{{P}}}sp'); nv=el(sp,f'{{{P}}}nvSpPr'); el(nv,f'{{{P}}}cNvPr',{'id':str(shape_id),'name':name}); el(nv,f'{{{P}}}cNvSpPr'); el(nv,f'{{{P}}}nvPr')
    spr=el(sp,f'{{{P}}}spPr'); xf=el(spr,f'{{{A}}}xfrm'); el(xf,f'{{{A}}}off',{'x':str(int(x*EMU)),'y':str(int(y*EMU))}); el(xf,f'{{{A}}}ext',{'cx':str(int(w*EMU)),'cy':str(int(h*EMU))}); g=el(spr,f'{{{A}}}prstGeom',{'prst':'rect'}); el(g,f'{{{A}}}avLst'); f=el(spr,f'{{{A}}}solidFill'); el(f,f'{{{A}}}srgbClr',{'val':fill}); ln=el(spr,f'{{{A}}}ln'); el(ln,f'{{{A}}}noFill'); return shape_id+1

def picture(shape_id,name,path,x,y,w,h,rid):
    pic=el(tree,f'{{{P}}}pic'); nv=el(pic,f'{{{P}}}nvPicPr'); el(nv,f'{{{P}}}cNvPr',{'id':str(shape_id),'name':name}); el(nv,f'{{{P}}}cNvPicPr'); el(nv,f'{{{P}}}nvPr')
    bf=el(pic,f'{{{P}}}blipFill'); el(bf,f'{{{A}}}blip',{f'{{{R}}}embed':rid}); st=el(bf,f'{{{A}}}stretch'); el(st,f'{{{A}}}fillRect')
    pr=el(pic,f'{{{P}}}spPr'); xf=el(pr,f'{{{A}}}xfrm'); el(xf,f'{{{A}}}off',{'x':str(int(x*EMU)),'y':str(int(y*EMU))}); el(xf,f'{{{A}}}ext',{'cx':str(int(w*EMU)),'cy':str(int(h*EMU))}); g=el(pr,f'{{{A}}}prstGeom',{'prst':'rect'}); el(g,f'{{{A}}}avLst'); return shape_id+1

slides=[]
slides.append({'title':'FashionFlow','subtitle':'CLASSIFICAÇÃO DA POPULARIDADE DE PRODUTOS FAST FASHION','body':'Vestuário feminino da SHEIN\nMercado francês · snapshot de 10/11/2026\n\nCiência de Dados · Modelos Supervisionados','accent':TEAL})
slides.append({'title':'Problema e alvo','body':f"Qual modelo classifica melhor os produtos de alta popularidade?\n\nRótulo operacional: review_count ≥ 100\nPositivos: 1.380 ({1380/3157:.1%})\nNegativos: 1.777 ({1777/3157:.1%})\n\nA contagem de avaliações é uma proxy de popularidade; não mede vendas.",'accent':CORAL})
slides.append({'title':'Dados e auditoria','body':'França · 10.000 itens na amostra; 3.157 em Women Apparel\n\n• 11 datas de criação ausentes\n• 890 ratings ausentes, todos sem avaliações\n• 20 grupos spu com duas variantes\n• product_id único; in_stock constante\n• review_count=1.001 significa ≥1.000\n\nA base selecionada contém características comerciais e categorias.','accent':TEAL})
slides.append({'title':'EDA no conjunto de treino','body':'EDA descritiva somente nos 2.527 produtos de treino.\n\nComparamos pre?o, desconto, idade do produto, variedade de cores e quantidade de imagens entre as classes.\n\nAssocia??es n?o demonstram causalidade nem previs?o futura.','image':ROOT/'results'/'figures'/'eda_por_classe_treino.png','accent':TEAL})
slides.append({'title':'Desenho experimental','body':'Holdout: 2.527 treino · 630 teste\nStratifiedGroupKFold · 5 folds agrupados por spu\n\nKNN · Árvore · Random Forest · MLP\nBaselines: Dummy majoritária · todos positivos\n\nSeleção por F2 CV · threshold 0,5\nImputação, escala e one-hot dentro dos pipelines\nreview_count, rating e identificadores fora dos preditores','accent':CORAL})
body_cv='F2 médio (DP) na validação cruzada\n\n'+'\n'.join(f"{r.modelo:<19} {r.f2_cv_medio:.3f} ± {r.f2_cv_dp:.3f}" for _,r in cv_order.iterrows())+f"\n\nCandidato selecionado: {candidate.modelo}"
slides.append({'title':'Validação cruzada','body':body_cv,'accent':TEAL})
body_test='Resultados no teste reservado\n\n'+'Modelo               F2       Recall    AUC\n'+'\n'.join(f"{r.modelo:<20} {r.F2:.3f}    {r.recall:.3f}     {r.AUC:.3f}" for _,r in test_order.iterrows())+f"\n\nMaior AUC: {auc_best.modelo} ({auc_best.AUC:.3f})"
slides.append({'title':'Resultados no teste','body':body_test,'image':ROOT/'results'/'figures'/'curvas_roc_teste.png','accent':CORAL})
slides.append({'title':'Erros e trade-off','body':f"Random Forest: TN {int(rf.TN)} · FP {int(rf.FP)} · FN {int(rf.FN)} · TP {int(rf.TP)}\nÁrvore: TN {int(tree.TN)} · FP {int(tree.FP)} · FN {int(tree.FN)} · TP {int(tree.TP)}\n\nRF encontrou {int(tree.FN-rf.FN)} produtos populares a mais e teve {int(rf.FP-tree.FP)} falsos positivos adicionais neste holdout.\n\nAcurácia isolada não responde à pergunta; “todos positivos” tem recall 1, mas especificidade 0.",'image':ROOT/'results'/'figures'/'matrizes_confusao_teste.png','accent':TEAL})
slides.append({'title':'Conclusão e limites','body':f"Candidato pelo critério definido antes do teste: {candidate.modelo}\nF2 CV {candidate.f2_cv_medio:.3f} · F2 teste {best.F2:.3f} · recall teste {best.recall:.1%}\n\nA escolha é sustentada por F2/recall e pela matriz; MLP teve alertas de convergência e maior AUC no teste.\n\nRecorte transversal, avaliação é proxy, ratings truncados, sem evidência de vendas, causalidade ou tendência futura.\n\nFonte: Andrii Votiakov / Cartpie · amostra FR 2026.11 · uso com atribuição; não redistribuir o bruto.",'accent':CORAL})

def make_slide(index,data):
    global tree
    root=ET.Element(f'{{{P}}}sld',{'showMasterSp':'0'}); c=el(root,f'{{{P}}}cSld',{'name':f'Slide {index}'}); bg=el(c,f'{{{P}}}bg'); bp=el(bg,f'{{{P}}}bgPr'); sf=el(bp,f'{{{A}}}solidFill'); el(sf,f'{{{A}}}srgbClr',{'val':NAVY}); el(bp,f'{{{A}}}effectLst')
    sp=el(c,f'{{{P}}}spTree'); nv=el(sp,f'{{{P}}}nvGrpSpPr'); el(nv,f'{{{P}}}cNvPr',{'id':'1','name':''}); el(nv,f'{{{P}}}cNvGrpSpPr'); el(nv,f'{{{P}}}nvPr'); grp=el(sp,f'{{{P}}}grpSpPr'); xf=el(grp,f'{{{A}}}xfrm'); el(xf,f'{{{A}}}off',{'x':'0','y':'0'}); el(xf,f'{{{A}}}ext',{'cx':'0','cy':'0'}); el(xf,f'{{{A}}}chOff',{'x':'0','y':'0'}); el(xf,f'{{{A}}}chExt',{'cx':'0','cy':'0'}); tree=sp
    sid=2; sid=rectangle(sid,'Top accent',0,0,13.333,.12,data['accent'])
    if index==1:
        sid=set_text(sid,'Project name','FASHIONFLOW',.75,1.0,11.8,.55,17,data['accent'],True)
        sid=set_text(sid,'Title',data['title'],.75,1.85,11.8,1.0,38,WHITE,True)
        sid=set_text(sid,'Subtitle',data['subtitle'],.8,3.0,11.6,.8,18,PALE,True)
        sid=set_text(sid,'Intro',data['body'],.8,4.05,11.4,2.0,18,WHITE)
        sid=rectangle(sid,'Accent block',.8,6.65,2.3,.08,data['accent'])
    else:
        sid=set_text(sid,'Title',data['title'],.65,.35,12.0,.65,27,WHITE,True)
        if 'image' in data:
            if data['title']=='Resultados no teste':
                sid=set_text(sid,'Slide content',data['body'],.65,1.35,6.45,5.65,13,WHITE)
                sid=picture(sid,'Evidence graphic',data['image'],7.35,1.8,5.25,4.5,'rId2')
            else:
                sid=set_text(sid,'Slide content',data['body'],.65,1.35,5.4,5.65,13,WHITE)
                sid=picture(sid,'Evidence graphic',data['image'],6.1,2.05,6.65,3.8,'rId2')
        else:
            sz=17 if len(data['body'])<330 else 15
            sid=set_text(sid,'Slide content',data['body'],.8,1.35,11.75,5.65,sz,WHITE)
        sid=set_text(sid,'Footer',f'FASHIONFLOW  ·  {index:02d} / {len(slides):02d}',.7,7.13,11.8,.2,8,PALE)
    return root

def rels(items):
    root=ET.Element(f'{{{REL}}}Relationships')
    for rid,typ,target in items: el(root,f'{{{REL}}}Relationship',{'Id':rid,'Type':typ,'Target':target})
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)

def tx(tag,attrs=None): return ET.Element(f'{{{A}}}{tag}',attrs or {})
def part_xml(root): return ET.tostring(root,encoding='utf-8',xml_declaration=True)

def blank_tree(parent):
    sp=el(parent,f'{{{P}}}spTree'); nv=el(sp,f'{{{P}}}nvGrpSpPr'); el(nv,f'{{{P}}}cNvPr',{'id':'1','name':''}); el(nv,f'{{{P}}}cNvGrpSpPr'); el(nv,f'{{{P}}}nvPr'); gp=el(sp,f'{{{P}}}grpSpPr'); xf=el(gp,f'{{{A}}}xfrm'); el(xf,f'{{{A}}}off',{'x':'0','y':'0'}); el(xf,f'{{{A}}}ext',{'cx':'0','cy':'0'}); el(xf,f'{{{A}}}chOff',{'x':'0','y':'0'}); el(xf,f'{{{A}}}chExt',{'cx':'0','cy':'0'}); return sp

presentation=ET.Element(f'{{{P}}}presentation'); masterlist=el(presentation,f'{{{P}}}sldMasterIdLst'); el(masterlist,f'{{{P}}}sldMasterId',{'id':'2147483648',f'{{{R}}}id':'rId1'}); sl=el(presentation,f'{{{P}}}sldIdLst')
for i in range(len(slides)): el(sl,f'{{{P}}}sldId',{'id':str(256+i),f'{{{R}}}id':f'rId{i+2}'})
el(presentation,f'{{{P}}}sldSz',{'cx':str(int(W)),'cy':str(int(H)),'type':'wide'}); el(presentation,f'{{{P}}}notesSz',{'cx':'6858000','cy':'9144000'})
presentation_rels=[('rId1',R+'/slideMaster','slideMasters/slideMaster1.xml')]
for i in range(len(slides)): presentation_rels.append((f'rId{i+2}',R+'/slide','slides/slide'+str(i+1)+'.xml'))

master=ET.Element(f'{{{P}}}sldMaster'); mc=el(master,f'{{{P}}}cSld'); blank_tree(mc); cm=el(master,f'{{{P}}}clrMap',{'bg1':'lt1','tx1':'dk1','bg2':'lt2','tx2':'dk2','accent1':'accent1','accent2':'accent2','accent3':'accent3','accent4':'accent4','accent5':'accent5','accent6':'accent6','hlink':'hlink','folHlink':'folHlink'}); ll=el(master,f'{{{P}}}sldLayoutIdLst'); el(ll,f'{{{P}}}sldLayoutId',{'id':'1',f'{{{R}}}id':'rId1'})
layout=ET.Element(f'{{{P}}}sldLayout',{'type':'blank','preserve':'1'}); lc=el(layout,f'{{{P}}}cSld',{'name':'Blank'}); blank_tree(lc); ov=el(layout,f'{{{P}}}clrMapOvr'); el(ov,f'{{{A}}}masterClrMapping')
theme=ET.Element(f'{{{A}}}theme',{'name':'FashionFlow'}); te=el(theme,f'{{{A}}}themeElements'); colors=el(te,f'{{{A}}}clrScheme',{'name':'FashionFlow'})
for tag,val in [('dk1',NAVY),('lt1',WHITE),('dk2',INK),('lt2',MIST),('accent1',TEAL),('accent2',CORAL),('accent3','5685A0'),('accent4','D3A14C'),('accent5','6A7180'),('accent6','A9C8C0'),('hlink','54B5D2'),('folHlink','A883C6')]:
    node=el(colors,f'{{{A}}}{tag}'); el(node,f'{{{A}}}srgbClr',{'val':val})
fonts=el(te,f'{{{A}}}fontScheme',{'name':'FashionFlow'}); major=el(fonts,f'{{{A}}}majorFont'); el(major,f'{{{A}}}latin',{'typeface':'Aptos Display'}); minor=el(fonts,f'{{{A}}}minorFont'); el(minor,f'{{{A}}}latin',{'typeface':'Aptos'}); fmt=el(te,f'{{{A}}}fmtScheme',{'name':'FashionFlow'}); fs=el(fmt,f'{{{A}}}fillStyleLst'); solid=el(fs,f'{{{A}}}solidFill'); el(solid,f'{{{A}}}schemeClr',{'val':'phClr'}); ln=el(fmt,f'{{{A}}}lnStyleLst'); el(ln,f'{{{A}}}ln',{'w':'6350','cap':'flat','cmpd':'sng','algn':'ctr'}); effect=el(fmt,f'{{{A}}}effectStyleLst'); el(effect,f'{{{A}}}effectStyle'); bgfill=el(fmt,f'{{{A}}}bgFillStyleLst'); bgs=el(bgfill,f'{{{A}}}solidFill'); el(bgs,f'{{{A}}}schemeClr',{'val':'phClr'})

content=ET.Element(f'{{{CT}}}Types'); el(content,f'{{{CT}}}Default',{'Extension':'rels','ContentType':'application/vnd.openxmlformats-package.relationships+xml'}); el(content,f'{{{CT}}}Default',{'Extension':'xml','ContentType':'application/xml'}); el(content,f'{{{CT}}}Default',{'Extension':'png','ContentType':'image/png'})
for part,ctype in [('ppt/presentation.xml','application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml'),('ppt/slideMasters/slideMaster1.xml','application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml'),('ppt/slideLayouts/slideLayout1.xml','application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml'),('ppt/theme/theme1.xml','application/vnd.openxmlformats-officedocument.theme+xml')]: el(content,f'{{{CT}}}Override',{'PartName':'/'+part,'ContentType':ctype})
for i in range(len(slides)): el(content,f'{{{CT}}}Override',{'PartName':f'/ppt/slides/slide{i+1}.xml','ContentType':'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'})

package=ET.Element(f'{{{REL}}}Relationships'); el(package,f'{{{REL}}}Relationship',{'Id':'rId1','Type':R+'/officeDocument','Target':'ppt/presentation.xml'})
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',part_xml(content)); z.writestr('_rels/.rels',part_xml(package))
    z.writestr('ppt/presentation.xml',part_xml(presentation)); z.writestr('ppt/_rels/presentation.xml.rels',rels(presentation_rels))
    z.writestr('ppt/slideMasters/slideMaster1.xml',part_xml(master)); z.writestr('ppt/slideMasters/_rels/slideMaster1.xml.rels',rels([('rId1',R+'/slideLayout','../slideLayouts/slideLayout1.xml'),('rId2',R+'/theme','../theme/theme1.xml')]))
    z.writestr('ppt/slideLayouts/slideLayout1.xml',part_xml(layout)); z.writestr('ppt/slideLayouts/_rels/slideLayout1.xml.rels',rels([('rId1',R+'/slideMaster','../slideMasters/slideMaster1.xml')]))
    z.writestr('ppt/theme/theme1.xml',part_xml(theme))
    for i,spec in enumerate(slides,1):
        tree=make_slide(i,spec); z.writestr(f'ppt/slides/slide{i}.xml',part_xml(tree))
        targets=[('rId1',R+'/slideLayout','../slideLayouts/slideLayout1.xml')]
        if 'image' in spec:
            path=spec['image']; media_name=f'image{i}.png'; rid='rId2'
            z.write(path,'ppt/media/'+media_name); targets.append((rid,R+'/image','../media/'+media_name))
        z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels',rels(targets))
print(f'PowerPoint criado: {OUT} ({len(slides)} slides)')
