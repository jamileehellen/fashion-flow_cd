"""Apresentação editorial e roteiro a partir das tabelas produzidas pelo notebook."""
from pathlib import Path
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation'
from figuras_editoriais import figuras_editoriais
figuras_editoriais(ROOT)
T=ROOT/'results/tables'
F=ROOT/'results/figures'
df=pd.read_csv(T/'model_comparison_test.csv').set_index('modelo')
cv=pd.read_csv(T/'model_comparison_cv.csv').set_index('modelo')
abl=pd.read_csv(T/'ablacao_idade_cv.csv').groupby('cenario').F2.mean()
perm=pd.read_csv(T/'permutacao_cv.csv').groupby('atributo').queda_F2.mean()
mlp=pd.read_csv(T/'mlp_convergencia_por_ajuste.csv')
sel=mlp.loc[mlp.selecionado]
fmt=lambda x: f'{x:.3f}'.replace('.',',')
deck=Presentation()
deck.slide_width=Inches(13.333)
deck.slide_height=Inches(7.5)
deck.core_properties.author='Jamile, Jaime e Joaquim'
deck.core_properties.title='FashionFlow — Da volatilidade à evidência.'
paper='FAF9F7'; ink='1D1D1D'; gray='58534D'; wine='80493E'; fog='E8E3DD'; white='FFFFFF'
def rgb(c): return RGBColor.from_string(c)
def cor_do_slide(s,c):
    if str(s.background.fill.fore_color.rgb) == ink:
        return {ink:paper,gray:'D5CFC7',wine:'E5BCA8','B9B0A5':'655F59'}.get(c,c)
    return c
def rect(s,x,y,w,h,c):
    c=cor_do_slide(s,c)
    a=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid();a.fill.fore_color.rgb=rgb(c);a.line.fill.background()
def txt(s,x,y,w,h,t,sz=18,font='Arial',color=ink,bold=False,italic=False):
    color=cor_do_slide(s,color)
    a=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=a.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.01)
    tf.margin_top=tf.margin_bottom=Inches(.005)
    for i,line in enumerate(str(t).split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.space_after=Pt(0);p.space_before=Pt(0)
        r=p.add_run();r.text=line;r.font.name=font;r.font.size=Pt(sz);r.font.bold=bold;r.font.italic=italic;r.font.color.rgb=rgb(color)
    return a
def pic(s,path,x,y,w,h,crop=False):
    iw,ih=Image.open(path).size
    if not crop:
        scale=min(w/iw,h/ih);rw,rh=iw*scale,ih*scale;x+=(w-rw)/2;y+=(h-rh)/2;w,h=rw,rh
    shape=s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if crop:
        ratio=iw/ih; target=w/h
        if ratio>target: shape.crop_left=shape.crop_right=(1-target/ratio)/2
        else: shape.crop_top=shape.crop_bottom=(1-ratio/target)/2
def new(title,section,lead=None):
    s=deck.slides.add_slide(deck.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(ink if len(deck.slides) in (2,6,14,16) else paper)
    txt(s,.64,.36,12,.28,section.upper(),12,color=wine,bold=True)
    txt(s,.63,.94,12.15,.95,title,39,'Georgia')
    if lead:txt(s,.67,1.97,11.9,.83,lead,19,color=gray)
    rect(s,.66,6.9,12.0,.014,'B9B0A5')
    txt(s,.66,7.01,11,.26,'FASHIONFLOW   /   CIÊNCIA DE DADOS   ·   UECE',10,color=gray)
    txt(s,12.08,7.00,.56,.30,f'{len(deck.slides):02}',12,color=gray)
    return s
def row(s,y,head,body):
    txt(s,.69,y,3.45,.55,head,23,'Georgia',color=wine);txt(s,4.24,y+.02,8,.72,body,17)
def cols(s,items,y=3.12):
    w=12/len(items)
    for i,(big,label,detail) in enumerate(items):
        x=.66+i*w;rect(s,x,y,w-.35,.025,wine);txt(s,x,y+.25,w-.33,.88,big,35,'Georgia',wine)
        txt(s,x,y+1.23,w-.35,.56,label,18,bold=True);txt(s,x,y+1.88,w-.39,1.14,detail,16,color=gray)
def table(s,headers,rows,widths,x=.68,y=2.86,rowh=.63):
    for j,record in enumerate([headers]+rows):
        xx=x; yy=y+j*rowh
        rect(s,x,yy,sum(widths),rowh-.025,ink if j==0 else (fog if j%2 else paper))
        for value,w in zip(record,widths):
            txt(s,xx+.105,yy+.12,w-.19,rowh-.14,value,14 if j==0 else 16,color=white if j==0 else ink,bold=j==0)
            xx+=w
notes=[]
def voice(title,body):notes.append((title,body))
s=new('FashionFlow.','Estudo de catálogo  /  França  /  2026')
pic(s,OUT/'visuais/editorial.jpg',8.25,0,5.08,7.5,True)
txt(s,.68,2.15,7.35,1.8,'Da volatilidade\nà evidência.',43,'Georgia',wine,italic=True)
txt(s,.70,4.62,7.0,.85,'Popularidade observada no vestuário feminino da SHEIN',22)
txt(s,.71,5.83,7.25,.65,'Jamile, Jaime e Joaquim  ·  Ciência de Dados',15,color=gray)
voice('FashionFlow','Comece com uma peça que alguém reconheceria no feed. Como distinguir a circulação de uma estética do interesse efetivamente registrado por um produto? Apresente a equipe e situe o estudo no catálogo francês.')
s=new('A velocidade virou o problema.','Origem da investigação')
pic(s,OUT/'visuais/oculos.jpg',.66,2.0,4.38,4.48,True)
txt(s,5.45,2.20,6.7,1.25,'Do luxo ao feed, do feed ao varejo.',31,'Georgia',wine)
txt(s,5.47,3.83,6.55,2.1,'Um mesmo desenho pode circular como referência, reaparecer como dupe e chegar a públicos distintos. Como observar um vestígio dessa circulação?',22)
voice('A velocidade virou o problema','Use os óculos como exemplo conceitual. Uma semelhança visual pode motivar perguntas sobre reprodução e acesso. Para chamar um par de dupe precisaríamos documentar a relação entre os produtos. Cachon e Swinney estudam como o varejo de moda combina desenho e resposta rápida à demanda.')
s=new('Da cultura ao dado.','Pergunta de pesquisa','A proposta inicial de agentes deu lugar a uma investigação supervisionada de uma dimensão observável do fenômeno.')
txt(s,.7,2.86,6.05,.57,'Acumulado ou tendência crescente?',23,'Georgia',wine)
txt(s,7.56,2.91,4.78,.43,'Exemplo conceitual · valores fictícios',15,color=gray)
table(s,['Peça','Dia 1','Dia 2','Dia 3'],[['A','20','60','120'],['B','110','115','120']],[2.55,1.34,1.34,1.34],x=.70,y=3.64,rowh=.60)
txt(s,7.55,3.59,4.65,1.99,'A ganha 40 e depois 60 avaliações. B ganha 5 em cada intervalo. No último dia, ambas somam 120. O catálogo tem uma única data de coleta.',18)
txt(s,.72,5.90,12,.76,'Pergunta do estudo: qual modelo identifica os itens com pelo menos 100 avaliações e que erros comete?',18,bold=True)
voice('Da cultura ao dado','Explique a mudança orientada pela professora. Leia o exemplo hipotético: os dois itens terminam com 120. Só com observações sucessivas distinguiríamos o ritmo. A base contém uma fotografia, sem série temporal. O mecanismo cultural permanece como motivação. Operacionalizamos uma parte dele com um rótulo mensurável e investigamos a capacidade de reconhecer esse rótulo a partir do catálogo.')
s=new('O laboratório de dados.','Fonte e alvo','A amostra Cartpie reúne categoria, data de criação, atributos comerciais e contagem de avaliações na mesma linha.')
cols(s,[('10.000','itens na França','Captura do catálogo em 10 de novembro de 2026.'),('3.157','itens de vestuário feminino','Filtro da categoria Women Apparel.'),('1.380','com ≥ 100 avaliações','43,71% da amostra. Outros 1.777 pertencem à classe menor.')])
voice('O laboratório de dados','A alternativa do Kaggle tem 111.189 linhas e oito campos, mas falta a contagem necessária para o alvo. Entre os quatro países disponíveis, a França combinou volume e proporções próximas entre classes. Cem é uma definição operacional fixada antes do teste. O código 1.001 significa mil avaliações ou mais.')
s=new('O diagnóstico.','Análise exploratória  /  desenvolvimento','Medianas dos 2.527 itens usados no desenvolvimento, separadas pela classe de popularidade.')
table(s,['Atributo','Menor popularidade','Alta popularidade'],[['Preço (€)','16,50','15,08'],['Desconto','16,2%','3,0%'],['Variedade de cores','1','5'],['Imagens','6','5'],['Idade em dias','108','519,5']],[4.1,3.9,3.97],y=2.75,rowh=.58)
voice('O diagnóstico','Compare as distribuições. O preço mediano dos grupos é próximo, enquanto idade e cores diferem bastante. O preço chega a €155,88 e há até 38 cores. Conservamos extremos plausíveis. A correlação com as avaliações é descritiva e sensível à censura da contagem.')
s=new('O tempo também importa.','Experimento complementar  /  validação','F2 médio da mesma floresta nos mesmos cinco folds, mantendo os hiperparâmetros fixos.')
cols(s,[(fmt(abl['Somente idade']),'Somente idade','O tempo de exposição já contém informação.'),(fmt(abl['Comerciais sem idade']),'Comerciais sem idade','Preço, desconto, cores, imagens e categoria.'),(fmt(abl['Completo']),'Atributos combinados','A idade acrescenta 0,114 de F2 ao conjunto comercial.')])
voice('O tempo também importa','Ablacionar é retirar ou isolar uma parte do conjunto de atributos. Reajustamos a mesma configuração por fold. A floresta completa ganha em relação aos dois cenários. A idade pode representar tempo disponível para receber avaliações e também diferenças entre safras do catálogo.')
s=new('Quais sinais sustentam o F2?','Importância por permutação','Queda média de F2 ao embaralhar cada atributo nas validações. Dez repetições por atributo e fold.')
for i,(key,label) in enumerate([('idade_produto_dias','Idade'),('color_count','Cores'),('discount_pct','Desconto'),('price','Preço'),('category','Categoria'),('image_count','Imagens')]):
    yy=2.85+i*.54; v=perm[key];txt(s,.78,yy,2.05,.40,label,18);rect(s,3.0,yy+.08,max(.04,v*34),.23,wine if i<2 else 'A79C92');txt(s,10.62,yy-.02,1.48,.43,fmt(v),18)
voice('Quais sinais sustentam o F2?','Primeiro medimos o F2 com os dados de validação tal como observados. Depois embaralhamos uma coluna. A idade custa aproximadamente 0,212 de F2 e cores 0,116. A correlação entre atributos pode repartir importância ou gerar combinações incomuns. Isso mede dependência do modelo, e não o efeito de mudar uma peça.')
s=new('Preservar o sinal. Reduzir o ruído.','Preparação e validação')
txt(s,.70,1.94,5.63,.55,'Divisão por SPU',23,'Georgia',wine)
txt(s,7.13,1.94,5.60,.55,'Pré-processamento por fold',23,'Georgia',wine)
rect(s,.72,2.70,4.26,.4,wine)
rect(s,5.00,2.70,1.07,.4,'524A45')
txt(s,.71,3.23,5.99,.47,'2.527 desenvolvimento   /   630 teste reservado',15,bold=True)
txt(s,.71,3.93,5.85,.48,'Validação interna em cinco rodadas',17)
for rodada in range(5):
    for bloco in range(5):
        rect(s,.73+bloco*.95,4.63+rodada*.25,.89,.19,wine if rodada==bloco else 'D6CFC7')
txt(s,.71,6.04,6.04,.50,'Vinho = validação da rodada. Cinza = ajuste.',14,color=gray)
for y,rotulo,detalhe in [(2.75,'1   Cinco numéricas','Mediana e padronização'),(3.73,'2   Uma categoria','Moda e codificação one-hot'),(4.71,'3   Colunas reunidas','142 no ajuste com todo o desenvolvimento')]:
    rect(s,7.14,y,.055,.70,wine)
    txt(s,7.37,y-.06,5.18,.49,rotulo,17,bold=True)
    txt(s,7.37,y+.37,5.19,.53,detalhe,15,color=gray)
txt(s,7.17,6.04,5.47,.55,'A validação recebe as transformações já ajustadas.',14,color=gray)
voice('Preservar o sinal. Reduzir o ruído','Explique que holdout separa o conjunto usado no desenvolvimento do teste final. Na validação cruzada, cada parte do desenvolvimento é validação uma vez. Aprendemos transformações apenas na parcela de ajuste. A divisão por SPU impede reconhecer uma variante quase igual. A classe é aproximadamente estratificada.')
s=new('Quatro caminhos para a mesma pergunta.','Busca de hiperparâmetros','Mesmos dados, folds e critério de seleção. Cada família explora um espaço de busca próprio.')
table(s,['Modelo','Configurações','Ajuste escolhido'],[['KNN','24','15 vizinhos · Manhattan · peso pela distância'],['Árvore','72','Entropia · profundidade 5 · folha ≥ 10'],['Random Forest','72','100 árvores · profundidade 10 · folha ≥ 5'],['MLP','18 de 36','32 neurônios · tanh · α 0,01 · taxa 0,001']],[2.45,2.38,7.1],rowh=.66)
voice('Quatro caminhos para a mesma pergunta','KNN vota por vizinhança, a árvore divide o espaço por regras, a floresta combina árvores aleatorizadas e a MLP aprende pesos em camadas. A floresta usa pesos de classe balanced e sqrt para os atributos por divisão. A MLP sorteou 18 configurações com semente 42 por custo computacional. Cada família teve uma oportunidade de busca diferente.')
s=new('Aprender ou memorizar?','F2 em desenvolvimento','F2 de treino e validação para a configuração escolhida de cada modelo. O desvio é calculado entre cinco folds.')
order=['KNN','Árvore de Decisão','Random Forest','MLP']
table(s,['Modelo','Treino','Validação','Desvio'],[[k,fmt(cv.loc[k,'f2_treino_cv_medio']),fmt(cv.loc[k,'f2_cv_medio']),fmt(cv.loc[k,'f2_cv_dp'])] for k in order],[4.35,2.34,2.80,2.46],rowh=.61)
txt(s,.72,6.14,12,.4,f'MLP · {int(mlp.avisos.sum())} avisos no limite de 500 iterações. Diagnóstico individual nos registros de ajuste.',15,color=gray)
voice('Aprender ou memorizar?',f'Com pesos pela distância, o próprio ponto tem distância zero no treino do KNN. Isso explica o F2 perfeito e o grande desnível em validação. A floresta tem a maior média e pequena diferença entre treino e validação. Na MLP, {int(sel.avisos.sum())} dos seis ajustes da configuração escolhida emitiram aviso, contando o reajuste final.')
s=new('Nem todo acerto tem o mesmo valor.','Teste histórico  /  630 itens','A MLP lidera em acurácia e AUC. A floresta recupera mais populares e lidera em F1 e F2 entre os quatro classificadores.')
table(s,['Modelo','Acurácia','Precisão','Recall','F1','F2','AUC'],[[k]+[fmt(df.loc[k,m]) for m in ['acuracia','precisao','recall','F1','F2','AUC']] for k in order+['Dummy majoritária','Todos positivos']],[3.01,1.58,1.56,1.45,1.44,1.44,1.45],y=2.66,rowh=.55)
voice('Nem todo acerto tem o mesmo valor','Precisão responde quantos dos indicados são populares. Recall responde quantos dos populares foram encontrados. F1 equilibra os dois e F2 dá quatro vezes o peso ao recall na média harmônica. A regra de indicar todos tem recall 1 e F2 0,782. O KNN tem precisão de 85,9%, com mais populares perdidos.')
s=new('O custo de não identificar.','Matrizes de confusão  /  teste')
pic(s,F/'matrizes_editorial.png',.55,1.88,8.35,4.87)
txt(s,9.1,2.28,3.68,1.13,'244 de 263',29,'Georgia',wine)
txt(s,9.10,3.32,3.6,2.98,'A floresta deixou passar 19 populares e sinalizou 60 itens da classe menor. Em relação à MLP, são 13 populares a mais e 16 alertas falsos adicionais.',17)
voice('O custo de não identificar','Leia a matriz pela linha real e coluna prevista. A floresta tem 307 verdadeiros negativos, 60 falsos positivos, 19 falsos negativos e 244 verdadeiros positivos. Um alerta falso gera trabalho de revisão; um item perdido pode ficar fora da triagem. Os números medem frequências, sem atribuir valores monetários.')
s=new('Além da acurácia.','Ordenação e ponto de decisão')
pic(s,F/'roc_editorial.png',.65,1.76,6.84,4.99)
txt(s,7.75,2.12,4.75,.95,'0,950  /  0,947',28,'Georgia',wine)
txt(s,7.76,3.18,4.65,2.8,'AUC da MLP e da floresta. A curva percorre limiares e relaciona recall à taxa de falsos positivos. O F2 avalia as decisões no ponto de operação adotado.',19)
voice('Além da acurácia','Mostre a diagonal de referência. Aproximar-se do canto superior esquerdo significa encontrar muitos positivos com poucos alarmes naquela faixa de limiares. AUC resume a ordenação por escore. Até 5% de falsos positivos, a MLP alcança recall 0,726 e a floresta 0,654. Até 20%, a floresta alcança 0,954 e a MLP 0,932. Isso ilustra como a comparação varia ao longo da curva. O ponto de decisão do estudo já estava fixado.')
s=new('Por que Random Forest?','Escolha anterior ao teste','A prioridade da equipe foi recuperar itens populares mantendo utilidade na lista de indicações.')
cols(s,[(fmt(cv.loc['Random Forest','f2_cv_medio']),'F2 na validação','Melhor média entre as quatro configurações finais.'),(fmt(df.loc['Random Forest','F2']),'F2 no teste','Diferença de aproximadamente 0,004.'),('19','populares perdidos','A MLP perdeu 32, a árvore 34 e o KNN 50.')])
voice('Por que Random Forest?','A seleção ocorreu no desenvolvimento. O holdout confirmou um F2 próximo e mostrou o custo em falsos positivos. Se revisar indicações fosse muito caro, a preferência precisaria ser redefinida antes de outro estudo. Nesta investigação, a escolha corresponde ao critério declarado.')
s=new('O que a fotografia deixa em aberto.','Limitações e próximos passos')
row(s,2.32,'Exposição','Avaliações se acumulam. A idade pode distinguir tempo disponível, safras e permanência no catálogo.')
row(s,3.52,'Mercado','Amostra de um segmento e de um país. Preço, desconto e cores podem ter mudado durante a vida do produto.')
row(s,4.72,'Próxima coleta','Acompanhar os mesmos itens em datas sucessivas, medir novas avaliações em janelas iguais e validar em uma captura posterior.')
voice('O que a fotografia deixa em aberto','Precisaríamos de registros externos e datados de redes sociais e de correspondências estéticas para estudar difusão de referências ou dupes. Há censura após mil avaliações e não temos vendas, impressões nem custos. A repetição deste notebook usa o mesmo holdout já examinado.')
s=new('Da volatilidade à evidência.','Conclusão')
txt(s,.69,2.18,11.90,1.85,'O catálogo guarda tanto sinais de interesse\nquanto o tempo que cada peça teve para recebê-los.',30,'Georgia',wine)
txt(s,.71,4.55,11.65,.88,'Jamile, Jaime e Joaquim  ·  UECE  ·  Ciência de Dados',18,bold=True)
txt(s,.71,5.68,11.75,.93,'Dados: Andrii Votiakov / Cartpie, 2026.11. Contexto: Cachon e Swinney (2011). Fotografias da apresentação conceitual FashionFlow da equipe.',14,color=gray)
voice('Da volatilidade à evidência','Retome a ideia inicial. O ganho do FashionFlow é mostrar que uma medida de popularidade mistura sinais comerciais e oportunidade de exposição. A floresta atende à prioridade definida. Para acompanhar a velocidade da moda, a próxima medida precisa ser a mudança do interesse ao longo do tempo.')
deck.save(OUT/'FashionFlow_apresentacao.pptx')
roteiro=['# FashionFlow — Roteiro de apresentação','Jamile, Jaime e Joaquim. Duração sugerida de 10 a 12 minutos. Divisão opcional: Jamile apresenta os slides 1 a 5, Jaime os slides 6 a 10 e Joaquim os slides 11 a 16.']
for i,(title,speech) in enumerate(notes,1):roteiro.extend([f'## {i}. {title}',speech])
(OUT/'Roteiro_apresentacao.md').write_text('\n\n'.join(roteiro)+'\n',encoding='utf-8')

