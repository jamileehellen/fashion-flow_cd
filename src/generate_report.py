"""Produz o relatório curto em DOCX e Markdown com as tabelas do notebook."""
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'results/tables'; F=ROOT/'results/figures'; OUT=ROOT/'reports'
cv=pd.read_csv(T/'model_comparison_cv.csv').set_index('modelo')
test=pd.read_csv(T/'model_comparison_test.csv').set_index('modelo')
mlp=pd.read_csv(T/'mlp_convergencia_por_ajuste.csv')
sel=mlp[mlp.selecionado]
abl=pd.read_csv(T/'ablacao_idade_cv.csv').groupby('cenario').F2
imp=pd.read_csv(T/'permutacao_cv.csv').groupby('atributo').queda_F2.mean()
fmt=lambda v:f'{v:.3f}'.replace('.',',')
integrantes=(ROOT/'references/integrantes.txt').read_text('utf-8').splitlines()
autoria=', '.join(integrantes[:-1])+' e '+integrantes[-1]
doc=Document(); doc.core_properties.author=autoria; doc.core_properties.title='FashionFlow — Da volatilidade à evidência.'
sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.15);sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8)
styles=doc.styles
for name,font,size,color in [('Normal','Arial',10.5,'252525'),('Title','Georgia',34,'1D1D1D'),('Heading 1','Georgia',19,'693F36'),('Heading 2','Georgia',14,'37322F')]:
 st=styles[name];st.font.name=font;st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string(color)
 st.paragraph_format.space_before=Pt(6);st.paragraph_format.space_after=Pt(4)
styles['Normal'].paragraph_format.line_spacing=1.13
styles['Normal'].paragraph_format.space_before=Pt(3)
head=sec.header.paragraphs[0];head.text='FASHIONFLOW    /    CIÊNCIA DE DADOS';head.runs[0].font.size=Pt(8)
foot=sec.footer.paragraphs[0];foot.alignment=2;foot.add_run('UECE   ·   FASHIONFLOW     /     ').font.size=Pt(8)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
md=[]
quebra_pendente=False
def h(t,level=1):
 global quebra_pendente
 titulo=doc.add_heading(t,level)
 if quebra_pendente:
  titulo.paragraph_format.page_break_before=True
  quebra_pendente=False
 md.append('#'*(level+1)+' '+t)
def p(t):
 doc.add_paragraph(t);md.append(t)
def table(caption,headers,rows):
 doc.add_paragraph(caption).runs[0].bold=True
 tab=doc.add_table(rows=0, cols=len(headers));tab.style='Normal Table'
 tab.autofit=False
 larguras=[4.05,6.05,2.45,4.15] if len(headers)==4 else [3.24,1.79,1.93,1.76,1.57,1.57,1.65,1.60,1.59]
 for coluna,largura in zip(tab.columns,larguras): coluna.width=Cm(largura)
 for j,values in enumerate([headers]+rows):
  for cell,val,largura in zip(tab.add_row().cells,values,larguras):
   cell.width=Cm(largura)
   shade=OxmlElement('w:shd')
   shade.set(qn('w:fill'),'37322F' if j==0 else ('EFECE8' if j%2 else 'FFFFFF'))
   cell._tc.get_or_add_tcPr().append(shade)
   par=cell.paragraphs[0];par.paragraph_format.space_after=Pt(2);par.paragraph_format.space_before=Pt(2)
   run=par.add_run(str(val));run.font.size=Pt(9.0);run.bold=(j==0)
   if j==0: run.font.color.rgb=RGBColor.from_string('FFFFFF')
 md.append('**'+caption+'**\n\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers)]+rows))
def fig(caption,name,width):
 doc.add_picture(str(F/name),width=Cm(width));doc.paragraphs[-1].alignment=1
 par=doc.add_paragraph(caption);par.runs[0].italic=True;par.runs[0].font.size=Pt(9)
 md.append('!['+caption+'](../results/figures/'+name+')\n\n'+caption)
def page():
 global quebra_pendente
 quebra_pendente=True
def capa(texto,tamanho,cor='252525',fonte='Arial',antes=0,depois=0):
 par=doc.add_paragraph()
 par.paragraph_format.space_before=Pt(antes)
 par.paragraph_format.space_after=Pt(depois)
 run=par.add_run(texto);run.font.name=fonte;run.font.size=Pt(tamanho);run.font.color.rgb=RGBColor.from_string(cor)
 return par
capa('UNIVERSIDADE ESTADUAL DO CEARÁ',11,'80493E')
capa('Centro de Ciência e Tecnologia  ·  Ciência da Computação',10)
capa('Ciência de Dados  ·  Professora Ana Luiza Bessa de P. Barros',10)
capa('FashionFlow.',46,fonte='Georgia',antes=19)
capa('Da volatilidade à evidência.',26,'80493E','Georgia',depois=12)
tab=doc.add_table(rows=1,cols=2);tab.autofit=False
for col,cell,w in zip(tab.columns,tab.rows[0].cells,[8.4,8.2]):
 col.width=cell.width=Cm(w)
esq,dir=tab.rows[0].cells
esq.paragraphs[0].add_run('ESTUDO DE CATÁLOGO  /  FRANÇA').bold=True
esq.add_paragraph('Popularidade observada no vestuário feminino da SHEIN')
esq.add_paragraph('Equipe  ·  2026')
for nome in integrantes: esq.add_paragraph(nome)
dir.paragraphs[0].add_run().add_picture(str(ROOT/'presentation/visuais/molde_capa.png'),width=Cm(7.9))
md.append('# FashionFlow — Da volatilidade à evidência.\n\nUniversidade Estadual do Ceará · Centro de Ciência e Tecnologia · Ciência da Computação · Ciência de Dados · Professora Ana Luiza Bessa de P. Barros')
md.append('Popularidade observada no catálogo de vestuário feminino da SHEIN na França')
md.append(autoria+'  ·  2026')
h('Resumo',2)
p('Uma referência de moda pode circular depressa, enquanto os registros de interesse por um produto crescem durante meses. Investigamos essa diferença em 3.157 itens de vestuário feminino. A Random Forest obteve o maior F2 médio em validação agrupada (0,903) e identificou 244 de 263 itens populares no teste. Isolada, a idade já produz F2 de 0,775. Os atributos comerciais acrescentam informação, mas a relevância do tempo limita interpretações sobre atratividade ou interesse recente.')
page()
h('Introdução e contextualização')
p('A velocidade virou o problema. Redes sociais, referências de luxo e versões acessíveis da mesma estética motivaram o FashionFlow. No fast fashion, rapidez de resposta e decisões de design se articulam diante de demanda incerta (Cachon e Swinney, 2011). A orientação da disciplina deslocou a proposta inicial de agentes para uma pergunta que o catálogo permite investigar: quais características distinguem as peças que acumularam muitas avaliações?')
h('1. Problema e variável-alvo')
p('O objetivo geral é comparar quatro classificadores quanto à capacidade de identificar os itens que acumularam pelo menos cem avaliações e investigar quanto dessa classificação depende do tempo de exposição e dos atributos comerciais.')
p('Cada linha descreve uma oferta observada na França em 10 de novembro de 2026. Definimos alta popularidade como pelo menos 100 avaliações. A regra identifica 1.380 itens, ou 43,71% da amostra. Os 1.777 restantes formam a classe menor. Uma avaliação pressupõe participação do consumidor. Vendas, alcance e exposição a campanhas permanecem desconhecidos. A referência para o rótulo é acumulada e o código 1.001 reúne todas as contagens de mil ou mais.')
p('Cem avaliações definem um patamar legível de interação acumulada, abaixo da censura da fonte. No desenvolvimento, 717 itens têm zero avaliações, 564 têm de 1 a 49, 129 têm de 50 a 99, 144 têm de 100 a 199 e 973 têm 200 ou mais. O corte conserva 1.410 exemplos abaixo e 1.117 acima ou no limiar. As faixas dão contexto à convenção definida previamente. Não foi feita uma busca de limiar por desempenho.')
h('2. Amostragem e validação')
p('Das 10.000 linhas francesas da Cartpie, 3.157 pertencem a Women Apparel. A alternativa do Kaggle oferece preços e descrições, mas carece de contagem de avaliações. O recorte francês reúne um segmento reconhecível e a distribuição mais próxima do equilíbrio entre os quatro países examinados. Como a seleção preliminar considerou essas proporções, os resultados são condicionais a esse mercado.')
p('Com semente 42, o primeiro de cinco folds estratificados por grupo tornou-se o teste (630 itens). Nos outros 2.527, cinco folds internos compartilhados orientaram a busca. O SPU manteve juntas as variantes de 20 produtos com duas linhas cada. Houve zero grupos em comum nos dois lados de cada partição. Imputação mediana, padronização e codificação de categoria foram ajustadas apenas na parcela de treino de cada fold.')
p('Como a escolha do melhor entre muitos candidatos pode favorecer resultados fortuitos da validação, a busca foi restrita ao desenvolvimento (Cawley e Talbot, 2010). O manifesto histórico fixa o holdout e a validação de cada produto nos cinco folds.')
h('Leitura do catálogo',2)
p('Nos itens de desenvolvimento, os preços centrais (quartis) vão de €12,24 a €22,58, com máximo de €155,88. Nas classes menor e alta, as medianas de desconto são 16,2% e 3,0%, as de cores são 1 e 5, e as de imagens, 6 e 5. Entre as categorias frequentes, camisetas têm 22,3% de positivos (440 itens) e moletons 10,9% (165). Mistura de categorias, decisões comerciais posteriores e tempo em catálogo podem explicar parte dessas diferenças.')
p('Na descrição retrospectiva da amostra completa, a correlação de Pearson com avaliações é 0,639 para idade, 0,527 para cores, −0,180 para preço, −0,176 para desconto e −0,092 para imagens. A idade mediana passa de 108 para 510 dias entre as classes. No treino são 108 e 519,5 dias. A censura reduz a informação sobre os itens mais avaliados.')
page()
h('3. Modelos e hiperparâmetros')
p('As seis entradas foram preço atual, desconto, número de cores, número de imagens, idade e categoria. O preço original é redundante com preço e desconto, salvo arredondamento. A idade tem 11 ausências no recorte. A nota média denunciaria indiretamente a ausência de avaliações. IDs, estoque constante e a própria contagem também foram excluídos. A codificação de 137 categorias do desenvolvimento gera 142 colunas incluindo os cinco atributos numéricos. Preservar as entradas facilita investigar o papel da exposição e dispensa uma projeção por PCA neste desenho.')
table('Tabela 1. Busca e generalização no desenvolvimento',['Família (n)','Configuração final','F2 treino','F2 CV ± DP'],[[k+' ('+str(int(cv.loc[k,'candidatos_avaliados']))+')',hp,fmt(cv.loc[k,'f2_treino_cv_medio']),fmt(cv.loc[k,'f2_cv_medio'])+' ± '+fmt(cv.loc[k,'f2_cv_dp'])] for k,hp in [('KNN','k 15, Manhattan, distância'),('Árvore de Decisão','entropia, prof. 5, divisão 2, folha 10'),('Random Forest','100 árvores, prof. 10, folha 5, sqrt, balanced'),('MLP','32 neurônios, tanh, α 0,01, taxa 0,001')]])
p('Nas grades completas, a média de F2 entre configurações do KNN subiu de 0,793 com k=3 para 0,819 com k=11 e chegou a 0,820 com k=21. A árvore atingiu 0,868 com profundidade 5, contra 0,847 com 3 e 0,853 sem limite. Na floresta de 100 árvores, aprofundar de 5 para 10 elevou a média de 0,821 para 0,860. Duplicar o número de árvores, mantendo os demais parâmetros vencedores, reduziu F2 de 0,9034 para 0,9001.')
p('A MLP amostrou 18 de 36 configurações por custo. Com 32 neurônios, tanh e α=0,01, elevar a taxa de aprendizado de 0,001 para 0,01 fez os avisos passarem de cinco para zero nos folds, enquanto o F2 caiu de 0,867 para 0,841. A parada do otimizador e a qualidade da regra de classificação são critérios distintos.')
p(f'A MLP emitiu {int(mlp.avisos.sum())} avisos no limite de 500 iterações. Entre os cinco folds da configuração escolhida, {int(sel.iloc[:5].avisos.sum())} alcançaram o limite com aviso. O reajuste usou {int(sel.iloc[-1].iteracoes)} iterações e também emitiu aviso. Os resultados descrevem a rede sob esse orçamento. Na configuração selecionada, elevar o teto para 1.000 nos mesmos cinco folds manteve os cinco avisos. O F2 médio passou de 0,8672 para 0,8606 e a AUC de 0,9529 para 0,9512. Mantivemos a avaliação histórica com 500 iterações.')
h('O quanto a floresta depende do tempo?',2)
p('Com parâmetros fixos e os mesmos folds, o F2 médio foi '+fmt(abl.mean()['Somente idade'])+' só com a idade, '+fmt(abl.mean()['Comerciais sem idade'])+' só com os atributos comerciais e '+fmt(abl.mean()['Completo'])+' combinando ambos. Retirar a idade custa 0,114 de F2. O modelo combina exposição e informação comercial. A comparação é condicional aos parâmetros escolhidos para as seis entradas.')
p('Em cada validação, embaralhamos dez vezes uma coluna por vez. As quedas médias de F2 foram 0,212 (idade), 0,116 (cores), 0,034 (desconto), 0,019 (preço), 0,012 (categoria) e 0,001 (imagens). A troca enfraquece a informação usada pela floresta. Atributos correlacionados podem compensar uns aos outros, e o embaralhamento pode criar combinações raras. Esses valores não estimam efeitos causais.')
page()
h('4. Avaliação dos modelos')
p('F₂ = 5PR / (4P + R), em que P é a precisão e R é a sensibilidade. Na triagem, deixar uma peça popular fora da lista impede sua revisão. Por isso escolhemos, antes do teste, dar à sensibilidade peso quatro na média harmônica, mantendo a precisão no critério.')
p('Acurácia mede acertos entre todos os produtos. Precisão mede o aproveitamento da lista indicada e recall a cobertura dos itens populares. F1 equilibra precisão e recall.')
order=['KNN','Árvore de Decisão','Random Forest','MLP','Dummy majoritária','Todos positivos']
table('Tabela 2. Desempenho no teste histórico (n = 630)',['Modelo','Acur.','Precisão','Sensib.','F1','F2','AUC','FN','FP'],[[k]+[fmt(test.loc[k,m]) for m in ['acuracia','precisao','recall','F1','F2','AUC']]+[str(int(test.loc[k,m])) for m in ['FN','FP']] for k in order])
p('O KNN lidera em precisão entre os quatro modelos, enquanto a MLP lidera em acurácia e AUC. A floresta tem maior recall, F1 e F2. A regra majoritária acerta 58,3% ao classificar tudo como menor. Indicar todos dá recall 1, mas produz 367 alertas falsos e F2 de 0,782.')
fig('Figura 1. Matrizes no teste. Linhas representam a classe real e colunas a prevista. Fonte: cálculos da equipe sobre a amostra Cartpie.','matrizes_relatorio.png',16.7)
p('Na floresta, os 307 verdadeiros negativos e 244 positivos corretos convivem com 60 alertas falsos e 19 populares perdidos. Ela encontra 15 populares a mais do que a árvore, ao preço de 11 alertas falsos adicionais. Em relação à MLP, os totais correspondentes são 13 e 16.')
page()
h('5. Discussão e escolha do modelo final')
p('A Random Forest foi escolhida no desenvolvimento (F2 0,903). O teste apresentou F2 0,900, diferença de aproximadamente 0,004 a partir dos valores sem arredondamento. A estabilidade é compatível com generalização dentro da mesma captura. No KNN ponderado, o próprio exemplo de treino está a distância zero. O F2 de treino de 1,000 cai para 0,823 em validação, um sinal de memorização. A diferença é menor para árvore (0,020), floresta (0,018) e MLP (0,063).')
fig('Figura 2. ROC no teste. AUC resume a ordenação dos escores ao percorrer os limiares. Fonte: cálculos da equipe.','roc_relatorio.png',16.7)
p('A ROC confronta sensibilidade e taxa de falsos positivos. Uma AUC de 0,950 para a MLP e 0,947 para a floresta indica boa ordenação nas duas. A MLP lidera em AUC, enquanto a floresta recupera mais populares no ponto de decisão adotado.')
h('6. Limitações e próximos passos')
p('Avaliações refletem exposição acumulada, participação seletiva e permanência no catálogo. Cores, preços e descontos podem ser respostas comerciais à popularidade. O estudo observa uma captura e uma categoria. A repetição do teste já conhecido verifica reprodutibilidade. Uma avaliação externa requer outra captura ou mercado. Coletas seriadas permitiriam comparar novas avaliações em janelas iguais desde o lançamento. Dados de impressões, vendas e campanhas ajudariam a distinguir alcance de interesse.')
h('Conclusão',2)
p('O FashionFlow nasceu de uma pergunta sobre a velocidade com que a moda circula. Nesta captura, a floresta identificou 244 dos 263 itens populares, com 60 alertas falsos. Idade e variedade de cores foram os sinais mais informativos em validação. A popularidade observada combina características comerciais e tempo de exposição. Medir uma tendência crescente exigiria observar quanto cada peça ganha de avaliações entre datas sucessivas.')
h('Referências',2)
p('Cachon, G. P.; Swinney, R. (2011). The Value of Fast Fashion. Management Science, 57(4), 778–795. https://doi.org/10.1287/mnsc.1100.1303')
p('Votiakov, A. / Cartpie (2026.11). SHEIN Product Catalogue. https://github.com/votiakov/shein-dataset')
p('Cawley, G. C. e Talbot, N. L. C. (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. JMLR, 11, 2079–2107. https://www.jmlr.org/papers/v11/cawley10a.html')
p('Scikit-learn. Model evaluation e Permutation feature importance. https://scikit-learn.org/stable/modules/model_evaluation.html · https://scikit-learn.org/stable/modules/permutation_importance.html')
for referencia in doc.paragraphs[-4:]:
    referencia.paragraph_format.space_before=Pt(1)
    referencia.paragraph_format.space_after=Pt(1)
    referencia.paragraph_format.line_spacing=1.0
    for run in referencia.runs:
        run.font.size=Pt(9)
doc.save(OUT/'Relatorio_analitico_FashionFlow.docx')
(OUT/'Relatorio_analitico_FashionFlow.md').write_text('\n\n'.join(md)+'\n',encoding='utf-8')

