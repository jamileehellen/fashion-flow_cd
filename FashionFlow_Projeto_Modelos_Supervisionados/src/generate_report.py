from pathlib import Path
import ast, json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT=Path(__file__).resolve().parents[1]
TABLE=ROOT/'results'/'tables'
FIG=ROOT/'results'/'figures'
cv=pd.read_csv(TABLE/'model_comparison_cv.csv')
test=pd.read_csv(TABLE/'model_comparison_test.csv')
hp=pd.read_csv(TABLE/'selected_hyperparameters.csv')
warnings=json.loads((TABLE/'convergence_warnings.json').read_text(encoding='utf-8'))
candidate=cv.sort_values(['f2_cv_medio','auc_cv_medio'],ascending=False).iloc[0]
name=candidate.modelo
winner=test.loc[test.modelo.eq(name)].iloc[0]
rf=test.loc[test.modelo.eq('Random Forest')].iloc[0]
tree=test.loc[test.modelo.eq('Árvore de Decisão')].iloc[0]
mlp=test.loc[test.modelo.eq('MLP')].iloc[0]
best_auc=test.sort_values('AUC',ascending=False).iloc[0]
best_acc=test.sort_values('acuracia',ascending=False).iloc[0]

def p(x): return f'{x:.1%}'
def n(x): return f'{x:.3f}'
def fmt_params(text):
    try:
        d=ast.literal_eval(text)
        return ', '.join(f"`{k.replace('model__','')}` = `{v}`" for k,v in d.items())
    except Exception: return str(text)

def make_markdown():
    lines=[
        '# FashionFlow: classificação da popularidade de produtos de fast fashion',
        '### Vestuário feminino SHEIN — mercado francês',
        '**UECE · Ciência da Computação · Ciência de Dados · Projeto de Modelos Supervisionados e Avaliação**',
        '',
        '## 1. Problema e variável-alvo',
        'O estudo classifica produtos do recorte francês de vestuário feminino segundo um limiar operacional de popularidade: `alta_popularidade = 1` quando `review_count >= 100`. O número de avaliações é um indicador indireto de popularidade, não representa vendas ou demanda. A amostra é transversal; o projeto não prevê tendências futuras.',
        '',
        '## 2. Amostragem, atributos e validação',
        'A amostra selecionada contém 3.157 produtos Women Apparel: 1.380 positivos (43,71%) e 1.777 negativos (56,29%). A amostra francesa veio de um snapshot de 10/11/2026 e foi selecionada após comparar as proporções por país; a auditoria e a base alternativa estão documentadas em `references/dataset_selection.md`.',
        'O teste corresponde a um fold de `StratifiedGroupKFold` com cinco folds (630 linhas; 263 positivas). Os demais quatro folds formam o treino (2.527 linhas). Validação cruzada interna também usa cinco folds agrupados. Em todas as partições, variantes do mesmo `spu` ficam juntas. A validação é estratificada para manter a proporção das classes. As transformações são ajustadas dentro dos pipelines/folds.',
        'Preditores: preço, desconto percentual, número de cores, número de imagens, idade do produto em dias e categoria. Foram excluídos `review_count` (define o alvo), `rating` (informação pós-interação), `spu`/IDs/URLs, campos de estoque não informativos ou censurados, e variáveis de preço redundantes. `original_price` não entrou porque o desconto é derivado de `price` e `original_price`.',
        '',
        '## 3. Modelos e critério de seleção',
        'Foram comparados KNN, Árvore de Decisão, Random Forest e MLP. F2-score médio foi definido previamente como métrica principal de seleção: ele atribui maior peso ao recall por priorizar a identificação de produtos populares. Essa prioridade é uma hipótese analítica, pois a base não contém custos financeiros de falsos negativos e falsos positivos. Threshold 0,5 foi mantido. A MLP foi buscada com 18 combinações reprodutíveis de 36 devido ao tempo de execução da grade completa; os demais modelos usaram GridSearch. Todos os candidatos estão em `results/tables/hyperparameter_search.csv`.',
        '',
        '### Validação cruzada — melhor configuração por modelo',
        '| Modelo | F2 médio ± DP | Recall médio ± DP | Precisão média | F1 médio | AUC média | F2 treino médio |',
        '|---|---:|---:|---:|---:|---:|---:|'
    ]
    for _,r in cv.sort_values('f2_cv_medio',ascending=False).iterrows():
        lines.append(f"| {r.modelo} | {n(r.f2_cv_medio)} ± {n(r.f2_cv_dp)} | {n(r.recall_cv_medio)} ± {n(r.recall_cv_dp)} | {n(r.precision_cv_medio)} | {n(r.f1_cv_medio)} | {n(r.auc_cv_medio)} | {n(r.f2_treino_cv_medio)} |")
    lines += ['', '**Hiperparâmetros escolhidos:**']
    for _,r in hp.iterrows(): lines.append(f"- {r.modelo}: {fmt_params(r.parametros)}")
    lines += ['', '## 4. Avaliação no teste reservado',
        '| Modelo | Acurácia | Precisão | Recall | F1 | F2 | AUC | Especificidade | FN | FP |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for _,r in test[test.modelo.isin(cv.modelo)].sort_values('F2',ascending=False).iterrows():
        lines.append(f"| {r.modelo} | {n(r.acuracia)} | {n(r.precisao)} | {n(r.recall)} | {n(r.F1)} | {n(r.F2)} | {n(r.AUC)} | {n(r.especificidade)} | {int(r.FN)} | {int(r.FP)} |")
    lines += ['', f"A seleção pela validação cruzada escolheu **{name}** (F2 CV {n(candidate.f2_cv_medio)} ± {n(candidate.f2_cv_dp)}). No teste, esse modelo obteve acurácia {p(winner.acuracia)}, precisão {p(winner.precisao)}, recall {p(winner.recall)}, F1 {p(winner.F1)}, F2 {p(winner.F2)} e AUC {n(winner.AUC)}. A matriz de confusão tem TN={int(winner.TN)}, FP={int(winner.FP)}, FN={int(winner.FN)}, TP={int(winner.TP)}.",
        f"A maior acurácia no teste foi de **{best_acc.modelo}** ({p(best_acc.acuracia)}); a maior AUC foi de **{best_auc.modelo}** ({n(best_auc.AUC)}). Assim, o modelo de maior acurácia não é automaticamente o melhor em todos os critérios. O Random Forest teve maior F2 e recall no teste: {p(rf.F2)} e {p(rf.recall)}, com 19 falsos negativos e 60 falsos positivos. A Árvore teve recall {p(tree.recall)}, 34 FN e 49 FP: reduzir FN aumentou FP no RF.",
        'O baseline `DummyClassifier` prevê a classe majoritária, tem acurácia de 58,3% e recall zero. O baseline “todos positivos” alcança recall 100% e F2 de 0,782, mas especificidade zero e 367 falsos positivos. O Random Forest supera o baseline de todos positivos em F2 (0,900), mostrando ganho que não vem apenas de marcar todos como populares.',
        '',
        '## 5. Overfitting, estabilidade e decisão',
        f"O Random Forest teve diferença F2 treino-CV de {n(rf.get('F2_treino_cv_medio',candidate.get('F2_treino_cv_medio',0))-candidate.f2_cv_medio) if 'F2_treino_cv_medio' in rf else n(candidate.f2_treino_cv_medio-candidate.f2_cv_medio)}; o notebook apresenta os gaps para cada família. KNN mostra gap de treino alto e merece atenção a overfitting. Os desvios e valores por fold estão exportados em `model_comparison_cv.csv`.",
        f"A MLP teve {next((w['avisos_convergencia'] for w in warnings if w['modelo']=='MLP'),0)} avisos de não convergência na busca serial; as mensagens ficam em `convergence_warnings.json`. O limite de 500 iterações foi atingido nos ajustes sinalizados. Esse comportamento é considerado na interpretação; não se afirma que MLP convergiu em todas as configurações.",
        f"Pelo critério previamente definido, **{name}** é o candidato final. No holdout seu F2 foi {n(winner.F2)}, em linha com o F2 CV {n(candidate.f2_cv_medio)}. O resultado descreve este recorte e esta partição, sem garantir desempenho futuro.",
        '',
        '## 6. Limitações e próximos passos',
        '- `review_count` é proxy de popularidade, não medida direta de vendas; 1.001 significa 1.000 ou mais, limitando a análise da contagem exata acima desse ponto.',
        '- Produtos antigos tiveram mais oportunidade de acumular avaliações; preço e desconto podem ter mudado depois de interações.',
        '- Snapshot transversal, sem histórico temporal: não valida previsão futura ou tendência de moda.',
        '- Recorte apenas de Women Apparel na França; não generalizar automaticamente para outros países/categorias.',
        '- Custos financeiros de FP/FN, calibração e capacidade de ação comercial não estão na base.',
        '- Próximos passos: nova coleta longitudinal, validação temporal, revisão de custos com negócio, calibração do threshold no treino e reavaliação independente.',
        '',
        '## Fonte e condições de uso',
        'Votiakov, Andrii. *SHEIN Product Catalogue: Free Samples for the US, UK, Germany and France (10,000 products each)*, versão 2026.11, Cartpie. https://github.com/votiakov/shein-dataset. O autor permite avaliação/pesquisa com atribuição; o dataset bruto não deve ser revendido ou redistribuído. O arquivo bruto foi excluído dos artefatos finais.',
        '',
        '## Artefatos de evidência',
        'Notebook: `notebooks/FashionFlow.ipynb`. Métricas: `results/tables/model_comparison_cv.csv` e `model_comparison_test.csv`. Matrizes: `results/figures/matrizes_confusao_teste.png`. ROC: `results/figures/curvas_roc_teste.png`. Hiperparâmetros: `results/tables/selected_hyperparameters.csv` e `hyperparameter_search.csv`.'
    ]
    return '\n'.join(lines)+'\n'

md=make_markdown()
(ROOT/'reports'/'Relatorio_analitico_FashionFlow.md').write_text(md,encoding='utf-8')

doc=Document(); sec=doc.sections[0]
sec.top_margin=Inches(.6); sec.bottom_margin=Inches(.6); sec.left_margin=Inches(.7); sec.right_margin=Inches(.7)
normal=doc.styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(9)
doc.styles['Title'].font.name='Aptos Display'; doc.styles['Title'].font.size=Pt(23); doc.styles['Title'].font.color.rgb=RGBColor(15,54,70)
for h in ['Heading 1','Heading 2']:
    doc.styles[h].font.name='Aptos Display'; doc.styles[h].font.color.rgb=RGBColor(25,119,126)
doc.styles['Heading 1'].font.size=Pt(14); doc.styles['Heading 2'].font.size=Pt(11)
p0=doc.add_paragraph(); p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
r0=p0.add_run('FASHIONFLOW'); r0.bold=True; r0.font.color.rgb=RGBColor(25,119,126); r0.font.size=Pt(12)
p0=doc.add_paragraph(style='Title'); p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
p0.add_run('Classificação da popularidade de produtos\nde fast fashion')
p0=doc.add_paragraph(); p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
p0.add_run('Vestuário feminino SHEIN · mercado francês · snapshot 10/11/2026').italic=True

doc.add_heading('1. Problema e variável-alvo',1)
doc.add_paragraph('O objetivo é classificar produtos Women Apparel por popularidade usando review_count >= 100. O rótulo é um indicador indireto de popularidade, não representa vendas. O conjunto é um retrato transversal, portanto não prevê tendências futuras.')
doc.add_paragraph('A amostra final tem 3.157 produtos, com 1.380 positivos (43,71%) e 1.777 negativos (56,29%). A classe positiva é alta popularidade. O limiar foi fixado antes do teste.')
doc.add_heading('2. Amostragem, atributos e validação',1)
doc.add_paragraph('O teste é um fold de StratifiedGroupKFold com 5 folds (630 linhas; 263 positivas), e os outros quatro folds formam o treino (2.527 linhas). A validação cruzada interna também tem cinco folds agrupados. Variantes que compartilham spu permanecem na mesma partição. Os pipelines ajustam imputação, escala e one-hot encoding dentro de cada fold.')
doc.add_paragraph('Atributos: preço, desconto, cores, imagens, idade do produto e categoria. Excluíram-se review_count (alvo), rating (pós-interação), identificadores/URLs, in_stock constante, estoque censurado e campos redundantes. A idade é calculada entre a data de coleta e a data de criação; as datas ausentes são imputadas dentro do pipeline.')
doc.add_heading('3. Modelos e hiperparâmetros',1)
doc.add_paragraph('Compararam-se KNN, Árvore de Decisão, Random Forest e MLP. O critério primário, fixado antes do teste, é F2 médio na validação cruzada, favorecendo recall como hipótese de decisão comercial; não há custos financeiros para confirmar que FN custa mais. Threshold inicial: 0,5. A MLP utilizou 18 combinações reprodutíveis de 36 pela duração da grade completa; os demais modelos usaram GridSearch.')
t=doc.add_table(rows=1,cols=7); t.style='Light Shading Accent 1'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
for c,v in zip(t.rows[0].cells,['Modelo','F2 CV ± DP','Recall CV ± DP','Precisão','F1','AUC','F2 treino']): c.text=v
for _,r in cv.sort_values('f2_cv_medio',ascending=False).iterrows():
    row=t.add_row().cells
    vals=[r.modelo,f"{n(r.f2_cv_medio)} ± {n(r.f2_cv_dp)}",f"{n(r.recall_cv_medio)} ± {n(r.recall_cv_dp)}",n(r.precision_cv_medio),n(r.f1_cv_medio),n(r.auc_cv_medio),n(r.f2_treino_cv_medio)]
    for c,v in zip(row,vals): c.text=str(v)
doc.add_heading('Hiperparâmetros escolhidos',2)
for _,r in hp.iterrows(): doc.add_paragraph(f"{r.modelo}: {fmt_params(r.parametros)}",style='List Bullet')
doc.add_heading('4. Avaliação no teste reservado',1)
t=doc.add_table(rows=1,cols=10); t.style='Light Shading Accent 1'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
for c,v in zip(t.rows[0].cells,['Modelo','Acc.','Precisão','Recall','F1','F2','AUC','Esp.','FN','FP']): c.text=v
for _,r in test[test.modelo.isin(cv.modelo)].sort_values('F2',ascending=False).iterrows():
    row=t.add_row().cells; vals=[r.modelo,n(r.acuracia),n(r.precisao),n(r.recall),n(r.F1),n(r.F2),n(r.AUC),n(r.especificidade),int(r.FN),int(r.FP)]
    for c,v in zip(row,vals): c.text=str(v)
doc.add_paragraph(f"A seleção CV escolheu {name} (F2 {n(candidate.f2_cv_medio)} ± {n(candidate.f2_cv_dp)}). No teste: acurácia {p(winner.acuracia)}, precisão {p(winner.precisao)}, recall {p(winner.recall)}, F1 {p(winner.F1)}, F2 {p(winner.F2)}, AUC {n(winner.AUC)}. Matriz: TN {int(winner.TN)}, FP {int(winner.FP)}, FN {int(winner.FN)}, TP {int(winner.TP)}.")
doc.add_paragraph(f"Maior acurácia no teste: {best_acc.modelo} ({p(best_acc.acuracia)}). Maior AUC: {best_auc.modelo} ({n(best_auc.AUC)}). O Random Forest teve F2 {p(rf.F2)}, recall {p(rf.recall)}, 19 FN e 60 FP; a Árvore teve recall {p(tree.recall)}, 34 FN e 49 FP. Houve trade-off: o RF encontrou mais produtos populares e também sinalizou mais itens de menor popularidade.")
doc.add_paragraph('O Dummy majoritário obteve acurácia 58,3% e recall zero. “Todos positivos” obteve recall 100%, mas especificidade zero e 367 falsos positivos. O F2 do Random Forest supera o baseline “todos positivos”, mostrando que o resultado não decorre apenas de prever a classe positiva em todos os casos.')
doc.add_heading('5. Ajuste, limitações e próximos passos',1)
doc.add_paragraph(f"F2 treino médio do candidato {n(candidate.f2_treino_cv_medio)} versus F2 CV {n(candidate.f2_cv_medio)}. A MLP registrou {next((w['avisos_convergencia'] for w in warnings if w['modelo']=='MLP'),0)} avisos de não convergência na busca serial (limite de 500 iterações); mensagens detalhadas estão no JSON e a limitação é considerada na comparação. Tabelas exportam médias, desvios e resultados por fold.")
for bullet in [
    'review_count é proxy, não vendas; 1.001 significa 1.000 ou mais.',
    'Produtos antigos acumularam avaliações por mais tempo; preço/desconto podem ser posteriores às avaliações.',
    'Snapshot sem série temporal: não demonstra causalidade ou tendência futura.',
    'Resultados limitados a Women Apparel na França; não generalizar automaticamente.',
    'Custos de FP/FN e capacidade de ação comercial não estão na base.',
    'Próximo passo: nova coleta longitudinal, validação temporal e definição de threshold com custos reais.'
]: doc.add_paragraph(bullet,style='List Bullet')
doc.add_paragraph(f"Conclusão: {name} é o candidato final pelo critério previamente fixado de F2 CV; a evidência no holdout é F2 {n(winner.F2)} e recall {p(winner.recall)}. A recomendação limita-se a esta amostra e não equivale a prever vendas ou tendências.")
doc.add_heading('Fonte e licença de uso',1)
doc.add_paragraph('Votiakov, Andrii. SHEIN Product Catalogue: Free Samples for the US, UK, Germany and France (10,000 products each), versão 2026.11. Cartpie. https://github.com/votiakov/shein-dataset. Uso para avaliação/pesquisa com atribuição; sem revenda ou redistribuição do dataset bruto. O arquivo bruto não acompanha estes artefatos.')
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs: run.font.size=Pt(7.5)
doc.save(ROOT/'reports'/'Relatorio_analitico_FashionFlow.docx')
print('Relatórios gerados. Candidato:',name,'F2 CV:',candidate.f2_cv_medio,'F2 teste:',winner.F2)
