"""Gera a versão sem saídas do notebook FashionFlow."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = [
    nbf.v4.new_markdown_cell(r"""# FashionFlow — Da volatilidade à evidência.

**Jamile, Jaime e Joaquim**

**A velocidade virou o problema.** A circulação de referências entre luxo, redes sociais e varejo motivou a investigação. O catálogo permite observar um vestígio mensurável desse interesse: a quantidade acumulada de avaliações.

### Um estudo de caso sobre o vestuário feminino da SHEIN no mercado francês

**Universidade Estadual do Ceará (UECE) · Ciência da Computação · Ciência de Dados**  
**Projeto de Modelos Supervisionados e Avaliação · Professora Ana Luiza Bessa de P. Barros**

## Problema, objetivo e hipótese

O projeto investiga se características comerciais disponíveis em um recorte de catálogo estão associadas à classe de popularidade dos produtos. A classe é operacionalizada como `review_count >= 100`. O número de avaliações é um indicador indireto de popularidade, não equivale a vendas e não permite prever tendências futuras.

**Pergunta:** qual dos modelos supervisionados obrigatórios classifica melhor os produtos de alta popularidade, considerando as métricas e os tipos de erro?

**Hipótese investigada:** preço, desconto, categoria, variedade de cores, quantidade de imagens e idade do produto podem estar associados à popularidade. A relação será examinada, não presumida como verdadeira nem causal.

**Classe positiva:** 1 (alta popularidade). **Limiar fixado antes da avaliação:** 100 avaliações. **Métrica principal de seleção:** F2 médio na validação cruzada, como prioridade analítica de recall; não há dados de custos que demonstrem custo monetário maior para falsos negativos.

O estudo é transversal: o catálogo francês foi coletado em 10/11/2026. O objetivo é classificar o rótulo observado neste recorte, não prever demanda futura ou tendências temporais."""),
    nbf.v4.new_markdown_cell(r"""## 1. Bibliotecas, caminhos e leitura
O arquivo bruto não é redistribuído junto ao projeto. Extraia apenas o CSV francês para `data/raw/` conforme o README. O notebook usa caminhos relativos à pasta do projeto, também no Colab se a estrutura for preservada."""),
    nbf.v4.new_code_cell(r"""from pathlib import Path
import os, json, warnings, time
import numpy as np
import pandas as pd
os.environ.setdefault('MPLCONFIGDIR',str(Path.cwd()/'.matplotlib_cache'))
import matplotlib.pyplot as plt
from IPython.display import display
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
    fbeta_score, roc_auc_score, confusion_matrix, make_scorer, RocCurveDisplay, ConfusionMatrixDisplay)
from sklearn.model_selection import StratifiedGroupKFold, GridSearchCV, RandomizedSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning

SEED = 42
ROOT = Path.cwd()
if ROOT.name.lower() == 'notebooks': ROOT = ROOT.parent
DATA_PATH = ROOT / 'data' / 'raw' / 'shein_fr_sample_10k_2026-11-10.csv'
TABLES, FIGURES = ROOT/'results'/'tables', ROOT/'results'/'figures'
TABLES.mkdir(parents=True,exist_ok=True); FIGURES.mkdir(parents=True,exist_ok=True)
print('scikit-learn:',sklearn.__version__,'| arquivo relativo: data/raw/'+DATA_PATH.name)
if not DATA_PATH.exists(): raise FileNotFoundError('Extraia o CSV francês do ZIP original para data/raw/. Veja README.md.')
import sys
sys.path.insert(0,str(ROOT/'src'))
from particoes import ler_amostra, particoes_historicas
raw = ler_amostra(DATA_PATH)
print('Amostra francesa:',raw.shape)
assert len(raw)==10_000 and raw.country.eq('FR').all()
"""),
    nbf.v4.new_markdown_cell(r"""## 2. Auditoria e reprodução do recorte
A auditoria registra ausências, duplicatas e grupos. A exploração de relações entre atributos e alvo será feita depois da separação, somente no treino. O recorte por país/categoria e o limiar foram definidos na análise preliminar registrada em `references/dataset_selection.md`."""),
    nbf.v4.new_code_cell(r"""required={'product_id','spu','top_category','review_count','created_date','collected_at','price',
          'original_price','discount_pct','category','color_count','image_count','rating'}
assert required.issubset(raw.columns),f'Colunas ausentes: {required-set(raw.columns)}'
audit={'linhas_amostra_FR':len(raw),'colunas':raw.shape[1],
 'duplicatas_completas':int(raw.duplicated().sum()),
 'product_id_repetidos':int(raw.product_id.duplicated().sum()),
 'ausentes_por_coluna':raw.isna().sum().loc[lambda s:s.gt(0)].to_dict()}
print(json.dumps(audit,ensure_ascii=False,indent=2))
fr=raw.loc[raw.top_category.eq('Women Apparel')].copy()
fr['source_row_index']=fr.index
fr=fr.reset_index(drop=True)
fr['alta_popularidade']=(fr.review_count>=100).astype('int8')
y=fr.alta_popularidade
print('Registros Women Apparel:',len(fr))
display(y.value_counts().sort_index().rename(index={0:'Menor popularidade',1:'Alta popularidade'}).to_frame('n'))
print('Proporções:',y.value_counts(normalize=True).sort_index().round(4).to_dict())
assert len(fr)==3157 and int(y.sum())==1380 and int((y==0).sum())==1777
assert int(fr.review_count.eq(1001).sum())==631
"""),
    nbf.v4.new_markdown_cell(r"""## 3. Grupos e engenharia de atributos
`spu` agrupa variantes de um mesmo produto: serve somente para partições e é excluído dos preditores. `review_count` constrói o alvo; `rating` resulta da interação dos consumidores; ambos são excluídos. Identificadores, URLs, imagens, `stock_indicator` censurado e campos redundantes também não entram no modelo. `in_stock` é constante neste recorte. Notas ausentes ocorrem em produtos sem avaliações."""),
    nbf.v4.new_code_cell(r"""spu_audit=fr.groupby('spu').agg(linhas=('product_id','size'),classes=('alta_popularidade','nunique'))
repeated_spu=spu_audit.loc[spu_audit.linhas.gt(1)]
print('SPU únicos:',fr.spu.nunique(),'| grupos repetidos:',len(repeated_spu),
      '| linhas nesses grupos:',int(repeated_spu.linhas.sum()),
      '| grupos com rótulos mistos:',int(repeated_spu.classes.gt(1).sum()))
print('in_stock:',fr.in_stock.value_counts(dropna=False).to_dict(),
      '| rating ausente:',int(fr.rating.isna().sum()),
      '| rating ausente sem avaliações:',int((fr.rating.isna()&fr.review_count.eq(0)).sum()))
assert fr.product_id.is_unique and len(repeated_spu)==20 and int(repeated_spu.linhas.sum())==40
assert repeated_spu.classes.eq(1).all() and fr.in_stock.nunique(dropna=False)==1
assert fr.loc[fr.rating.isna(),'review_count'].eq(0).all()
snapshot_date=pd.to_datetime(fr.collected_at.str.slice(0,10),errors='coerce')
created=pd.to_datetime(fr.created_date,errors='coerce')
fr['idade_produto_dias']=(snapshot_date-created).dt.days
assert fr.idade_produto_dias.dropna().ge(0).all()
"""),
    nbf.v4.new_markdown_cell(r"""## 4. Holdout e validação cruzada agrupada
Um fold de `StratifiedGroupKFold` (5 divisões, semente 42) é reservado como teste; os outros quatro formam o treino. Dentro do treino, os mesmos 5 folds agrupados são usados para todos os modelos. Isso mantém as variantes do mesmo `spu` em apenas uma partição e preserva aproximadamente a proporção das classes. A execução lê o manifesto de linhas do CSV e o fold de validação de cada item de desenvolvimento. O código verifica a versão 1.6.1, o SHA-256 da fonte, os hashes dos manifestos, a ordem das linhas e os grupos antes do primeiro ajuste."""),
    nbf.v4.new_code_cell(r"""numeric_features=['price','discount_pct','color_count','image_count','idade_produto_dias']
categorical_features=['category']
feature_names=numeric_features+categorical_features
X=fr[feature_names].copy(); groups=fr.spu.copy()
train_idx,test_idx,cv_splits=particoes_historicas(TABLES,fr.source_row_index,groups)
X_train,X_test=X.iloc[train_idx].copy(),X.iloc[test_idx].copy()
y_train,y_test=y.iloc[train_idx].copy(),y.iloc[test_idx].copy()
groups_train,groups_test=groups.iloc[train_idx],groups.iloc[test_idx]
assert set(groups_train).isdisjoint(set(groups_test))
for fold,(tr,va) in enumerate(cv_splits,1):
    assert set(groups_train.iloc[tr]).isdisjoint(set(groups_train.iloc[va]))
    print(f'Fold {fold}: treino={len(tr)}, validação={len(va)}, positivos treino={y_train.iloc[tr].sum()}, val={y_train.iloc[va].sum()}')
print('Treino:',len(train_idx),'| teste:',len(test_idx),
      '| prevalência treino/teste:',round(y_train.mean(),4),round(y_test.mean(),4),
      '| grupos sobrepostos:',len(set(groups_train)&set(groups_test)))
"""),
    nbf.v4.new_markdown_cell(r"""## 5. EDA somente no treino
Preço, preço de referência e desconto contêm redundância matemática: `discount_pct = 1 - price/original_price`. Usamos `price` e `discount_pct`, não triplicando a informação. No recorte Women Apparel, `category_path`/`category_id` codificam a categoria-folha; usamos `category`. As estatísticas e gráficos seguintes vêm do treino, não do teste."""),
    nbf.v4.new_code_cell(r"""eda=fr.iloc[train_idx].copy()
eda['desconto_percentual']=100*eda.discount_pct
nomes={'price':'Preço (€)','desconto_percentual':'Desconto (%)','color_count':'Cores','image_count':'Imagens','idade_produto_dias':'Idade (dias)'}
fig,axes=plt.subplots(2,3,figsize=(14,8))
for col,ax,color,title in [
    ('review_count',axes[0,0],'#287D8E','Avaliações (limiar 100)'),
    ('price',axes[0,1],'#287D8E','Preço (€)'),
    ('desconto_percentual',axes[0,2],'#287D8E','Desconto (%)'),
    ('idade_produto_dias',axes[1,0],'#287D8E','Idade do produto (dias)'),
    ('color_count',axes[1,1],'#287D8E','Variedade de cores'),
    ('image_count',axes[1,2],'#287D8E','Quantidade de imagens')]:
    eda[col].dropna().hist(bins=30,ax=ax,color=color)
    ax.set_title(title); ax.set_ylabel('Produtos')
axes[0,0].axvline(100,color='#D46A45',ls='--')
fig.tight_layout(); fig.savefig(FIGURES/'eda_distribuicoes_treino.png',dpi=200,bbox_inches='tight'); plt.show()
cols=['price','desconto_percentual','color_count','image_count','idade_produto_dias']
fig,axes=plt.subplots(1,len(cols),figsize=(17,4))
for col,ax in zip(cols,axes):
    eda.boxplot(column=col,by='alta_popularidade',ax=ax,grid=False)
    ax.set_title(nomes[col]); ax.set_xlabel('Alta popularidade (0/1)')
fig.suptitle('Atributos comerciais e popularidade - treino'); fig.tight_layout()
fig.savefig(FIGURES/'eda_por_classe_treino.png',dpi=200,bbox_inches='tight'); plt.show()
display(eda[cols+['review_count']].corr(numeric_only=True).round(2))
cats=eda.groupby('category').agg(n=('alta_popularidade','size'),taxa_popular=('alta_popularidade','mean'))
display(cats.loc[cats.n.ge(15)].sort_values('taxa_popular',ascending=False).head(12).round(3))
print('As categorias com poucos itens têm taxas mais incertas.')
observacoes=[]
for escopo,recorte in [('Desenvolvimento',eda),('Amostra completa (descrição retrospectiva)',fr)]:
    for coluna in numeric_features+['review_count']:
        serie=recorte[coluna]
        observacoes.append(dict(escopo=escopo, atributo=coluna, n=serie.count(), minimo=serie.min(), q25=serie.quantile(.25),
            mediana=serie.median(), q75=serie.quantile(.75), maximo=serie.max(), r_com_avaliacoes=serie.corr(recorte.review_count),
            mediana_menor=serie[recorte.alta_popularidade==0].median(), mediana_alta=serie[recorte.alta_popularidade==1].median()))
descricao=pd.DataFrame(observacoes)
descricao.to_csv(TABLES/'descricao_recortes.csv',index=False)
cats.sort_values('n',ascending=False).to_csv(TABLES/'categorias_treino.csv')
display(descricao.round(3))

# Distribuição da contagem acumulada no desenvolvimento. O teto da fonte é 1.001.
faixas = pd.cut(eda.review_count, [-1,0,9,49,99,199,499,999,1001],
    labels=['0','1–9','10–49','50–99','100–199','200–499','500–999','1.000 ou mais'])
frequencias = faixas.value_counts(sort=False).rename('produtos').rename_axis('avaliacoes').reset_index()
frequencias['percentual'] = 100 * frequencias.produtos / len(eda)
frequencias.to_csv(TABLES/'faixas_avaliacoes_desenvolvimento.csv',index=False)
display(frequencias.round(2))
"""),
    nbf.v4.new_markdown_cell(r"""**Leitura dos gráficos.** No treino, metade dos preços está entre €12,24 e €22,58. O extremo de €155,88 é plausível e foi preservado. Nas classes menor e alta, as medianas são 16,2% e 3,0% de desconto, uma e cinco cores, seis e cinco imagens, e 108 e 519,5 dias. As 440 camisetas têm 22,3% de positivos e os 165 moletons, 10,9%. Cada taxa depende do mix de itens e do tempo de exposição. O acúmulo na última barra de avaliações reflete o código da fonte para mil ou mais. A fotografia completa é descrita separadamente para conferir a auditoria externa. Nenhuma escolha foi reaberta com essa descrição.

**Por que cem?** Em 2.527 itens de desenvolvimento, 717 ainda não receberam avaliações. Entre 50 e 99 há 129 itens, e entre 100 e 199 há 144. O corte predefinido separa 1.410 itens abaixo e 1.117 acima ou no limite (44,2%). Ele exige um histórico de interação maior que as primeiras avaliações, é legível comercialmente e fica abaixo da censura de mil. As faixas vizinhas têm observações dos dois lados: a distribuição sustenta uma convenção prática com exemplos suficientes em ambas as classes, sem estabelecer uma ruptura natural em cem."""),
    nbf.v4.new_markdown_cell(r"""## 6. Pipelines e modelos obrigatórios
Imputação mediana, padronização numérica e one-hot encoding são ajustados dentro de cada pipeline/fold. KNN e MLP requerem atenção à escala; árvores não dependem dela da mesma forma. Os quatro modelos usam os mesmos atributos, partições, threshold e métrica de seleção."""),
    nbf.v4.new_code_cell(r"""# A subclasse mantém o ajuste do sklearn e anota cada chamada serial da busca da MLP.
registros_mlp=[]
class MLPAuditada(MLPClassifier):
    def fit(self, X, y):
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter('always', ConvergenceWarning)
            super().fit(X,y)
        mensagens=[str(av.message) for av in avisos if issubclass(av.category,ConvergenceWarning)]
        registros_mlp.append(dict(ativacao=self.activation,camadas=str(self.hidden_layer_sizes),alpha=self.alpha,
            taxa=self.learning_rate_init,n_treino=len(y),iteracoes=self.n_iter_,avisos=len(mensagens),
            mensagem=' | '.join(mensagens)))
        for av in avisos:
            warnings.warn(av.message,av.category)
        return self

def preprocessor():
    num=Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())])
    cat=Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),
                  ('onehot',OneHotEncoder(handle_unknown='ignore'))])
    return ColumnTransformer([('num',num,numeric_features),('cat',cat,categorical_features)])

scoring={'accuracy':'accuracy','precision':make_scorer(precision_score,zero_division=0),
 'recall':make_scorer(recall_score,zero_division=0),'f1':make_scorer(f1_score,zero_division=0),
 'f2':make_scorer(fbeta_score,beta=2,zero_division=0),'auc':'roc_auc'}
models={
 'KNN':(KNeighborsClassifier(),{'model__n_neighbors':[3,5,7,11,15,21],
     'model__weights':['uniform','distance'],'model__metric':['euclidean','manhattan']}),
 'Árvore de Decisão':(DecisionTreeClassifier(random_state=SEED),{
     'model__criterion':['gini','entropy'],'model__max_depth':[3,5,10,None],
     'model__min_samples_split':[2,10,20],'model__min_samples_leaf':[1,5,10]}),
 'Random Forest':(RandomForestClassifier(random_state=SEED,n_jobs=1),{
     'model__n_estimators':[100,200],'model__max_depth':[5,10,None],
     'model__min_samples_leaf':[1,5,10],'model__max_features':['sqrt','log2'],
     'model__class_weight':[None,'balanced']}),
 'MLP':(MLPAuditada(solver='adam',max_iter=500,random_state=SEED),{
     'model__hidden_layer_sizes':[(32,),(64,),(64,32)],'model__activation':['relu','tanh'],
     'model__alpha':[0.0001,0.001,0.01],'model__learning_rate_init':[0.001,0.01]})}
print('Configurações por grade:',{n:int(np.prod([len(v) for v in g.values()])) for n,(_,g) in models.items()})
"""),
    nbf.v4.new_markdown_cell(r"""## 7. Busca e validação cruzada
F2 foi definido antes do experimento como critério primário para favorecer recall; precisão, F1, AUC, acurácia, especificidade e estabilidade também serão comparados. Os mesmos cinco folds agrupados são usados. O custo da grade MLP completa foi alto na primeira execução; a busca final testa 18 combinações amostradas reprodutivelmente de 36 possíveis, em série para capturar cada aviso de convergência. Os 3 modelos restantes usam GridSearchCV. Todos os candidatos testados ficam registrados."""),
    nbf.v4.new_code_cell(r"""searches={}; cv_rows=[]; all_search_rows=[]; warning_log=[]
for name,(estimator,grid) in models.items():
    pipe=Pipeline([('prep',preprocessor()),('model',estimator)])
    if name=='MLP':
        search=RandomizedSearchCV(pipe,grid,n_iter=18,random_state=SEED,scoring=scoring,
            refit='f2',cv=cv_splits,n_jobs=1,return_train_score=True,error_score='raise')
    else:
        search=GridSearchCV(pipe,grid,scoring=scoring,refit='f2',cv=cv_splits,
            n_jobs=-1,return_train_score=True,error_score='raise')
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always',ConvergenceWarning)
        start=time.time(); search.fit(X_train,y_train); elapsed=time.time()-start
    conv=[str(w.message) for w in caught if issubclass(w.category,ConvergenceWarning)]
    warning_log.append({'modelo':name,'avisos_convergencia':len(conv),'mensagens':sorted(set(conv)),'segundos_busca':elapsed})
    searches[name]=search; i=search.best_index_; c=search.cv_results_
    summary={'modelo':name,'hiperparametros_escolhidos':str(search.best_params_),
             'candidatos_avaliados':len(c['params']),'segundos_busca':elapsed}
    for metric in scoring:
        summary[f'{metric}_cv_medio']=c[f'mean_test_{metric}'][i]
        summary[f'{metric}_cv_dp']=c[f'std_test_{metric}'][i]
        summary[f'{metric}_treino_cv_medio']=c[f'mean_train_{metric}'][i]
        for fold in range(5): summary[f'{metric}_fold_{fold+1}']=c[f'split{fold}_test_{metric}'][i]
    cv_rows.append(summary)
    for j,params in enumerate(c['params']):
        row={'modelo':name,'rank_F2':c['rank_test_f2'][j]}
        for metric in scoring:
            row[f'{metric}_cv_medio']=c[f'mean_test_{metric}'][j]
            row[f'{metric}_cv_dp']=c[f'std_test_{metric}'][j]
            for fold in range(5): row[f'{metric}_fold_{fold+1}']=c[f'split{fold}_test_{metric}'][j]
        row.update({k.replace('model__',''):v for k,v in params.items()}); all_search_rows.append(row)
    print(f'{name}: melhor F2 CV={search.best_score_:.3f}; {elapsed:.1f}s; avisos MLP/estimador={len(conv)}')
cv_table=pd.DataFrame(cv_rows).sort_values(['f2_cv_medio','auc_cv_medio'],ascending=False).reset_index(drop=True)
display(cv_table)
display(pd.DataFrame(warning_log)[['modelo','avisos_convergencia','segundos_busca']])
for w in warning_log:
    if w['avisos_convergencia']: print('Mensagens registradas:',w)
cv_table.to_csv(TABLES/'model_comparison_cv.csv',index=False)
pd.DataFrame(all_search_rows).to_csv(TABLES/'hyperparameter_search.csv',index=False)
pd.DataFrame(warning_log).to_json(TABLES/'convergence_warnings.json',orient='records',force_ascii=False,indent=2)
 
log_mlp=pd.DataFrame(registros_mlp)
assert len(log_mlp)==18*5+1
log_mlp['etapa']=['fold '+str(i%5+1) for i in range(90)]+['reajuste no desenvolvimento']
log_mlp['candidato']=[i//5+1 for i in range(90)]+[searches['MLP'].best_index_+1]
log_mlp['selecionado']=log_mlp.candidato.eq(searches['MLP'].best_index_+1)
log_mlp.to_csv(TABLES/'mlp_convergencia_por_ajuste.csv',index=False)
display(log_mlp.loc[log_mlp.selecionado])
"""),
    nbf.v4.new_markdown_cell(r"""### O que mudou ao variar os hiperparâmetros?

A unidade da comparação é o **F2 médio de validação de cada configuração**. Nas grades completas, calculamos também a média, com peso igual, entre combinações que compartilham o parâmetro. O máximo por grupo é outra medida.

| k do KNN | 3 | 5 | 7 | 11 | 15 | 21 |
|---|---:|---:|---:|---:|---:|---:|
| F2 médio das quatro combinações de distância e pesos | 0,7931 | 0,8055 | 0,8149 | 0,8190 | 0,8179 | 0,8197 |

Vizinhanças maiores suavizaram a votação em relação a k=3. A média entra em um patamar depois de 11. A combinação vencedora em k=15 (0,82318) fica muito próxima do máximo em k=21 (0,82309).

| Profundidade máxima | Árvore (18 combinações por linha) | Floresta, 100 árvores (12) | Floresta, 200 árvores (12) |
|---|---:|---:|---:|
| 3 | 0,8468 | — | — |
| 5 | 0,8682 | 0,8211 | 0,8250 |
| 10 | 0,8555 | 0,8604 | 0,8618 |
| Sem limite | 0,8526 | 0,8642 | 0,8668 |

Na árvore individual, aprofundar de 3 para 5 melhorou a média. Permitir mais divisões depois disso reduziu o F2 médio. Na floresta, passar de 5 a 10 permitiu capturar mais estrutura. Aumentar de 100 para 200 árvores melhorou pouco as médias marginais. Fixando os demais parâmetros vencedores, o F2 passou de 0,90342 para 0,90007. Portanto, o efeito depende da configuração associada.

**MLP.** Com 32 neurônios, tanh e α=0,01, mudar a taxa de 0,001 para 0,01 reduziu o F2 de 0,8672 para 0,8407, enquanto os avisos nos cinco folds passaram de cinco para zero. Com 32 neurônios, ReLU e o mesmo α, o contraste foi 0,8534 contra 0,8525, também com cinco contra zero avisos. O critério de parada e o F2 de validação medem coisas diferentes. Os 18 candidatos amostrados não permitem isolar todos os efeitos principais e interações.

[Busca por candidato e fold](../results/tables/hyperparameter_search.csv) · [Convergência por ajuste](../results/tables/mlp_convergencia_por_ajuste.csv)
"""),
    nbf.v4.new_markdown_cell(r"""### Tempo disponível para acumular avaliações
Mantemos os parâmetros da floresta selecionada e os cinco folds. O contraste entre os três conjuntos de atributos mede a dependência preditiva nessa configuração. Nas validações de cada fold, permutamos dez vezes cada coluna da tabela original e calculamos a queda de F2. A média das repetições precede a média entre folds. Atributos associados podem compartilhar informação."""),
    nbf.v4.new_code_cell(r"""import sys
sys.path.insert(0,str(ROOT/'src'))
from analise_complementar import analisar_idade
ablacao, importancia=analisar_idade(X_train,y_train,cv_splits,searches['Random Forest'].best_estimator_['model'],TABLES)
display(ablacao.groupby('cenario')[['F2','recall','AUC']].agg(['mean','std']).round(3))
display(importancia.round(3))
print('Entradas antes/depois da transformação no desenvolvimento:',X_train.shape[1],
      len(searches['Random Forest'].best_estimator_['prep'].get_feature_names_out()))
"""),
    nbf.v4.new_markdown_cell(r"""## 8. Avaliação final no holdout
O candidato final é escolhido pelo maior F2 médio na validação cruzada (desempate por AUC CV). A escolha é registrada antes da avaliação do teste. Os quatro pipelines são avaliados uma vez no holdout, sem novo ajuste. Threshold padrão: 0,5. Baselines Dummy e “todos positivos” contextualizam a acurácia e o F2. A reprodução usa predict em validação e teste e registra diferenças em relação à antiga regra de incluir empates na classe 1. O holdout já foi consultado na primeira versão."""),
    nbf.v4.new_code_cell(r"""candidate_name=cv_table.iloc[0].modelo
print('Candidato definido antes de consultar o teste:',candidate_name)
test_results={}; test_rows=[]; empates=[]
def metric_row(name,truth,pred,score):
    tn,fp,fn,tp=confusion_matrix(truth,pred,labels=[0,1]).ravel()
    return {'modelo':name,'acuracia':accuracy_score(truth,pred),
      'precisao':precision_score(truth,pred,zero_division=0),'recall':recall_score(truth,pred,zero_division=0),
      'F1':f1_score(truth,pred,zero_division=0),'F2':fbeta_score(truth,pred,beta=2,zero_division=0),
      'AUC':roc_auc_score(truth,score),'especificidade':tn/(tn+fp) if tn+fp else np.nan,
      'TN':tn,'FP':fp,'FN':fn,'TP':tp}
for name,search in searches.items():
    prob=search.best_estimator_.predict_proba(X_test)[:,1]; pred=search.best_estimator_.predict(X_test)
    empates.append(dict(modelo=name,probabilidade_igual_a_meio=int((prob==0.5).sum()),
                        diferencas_da_regra_original=int(np.count_nonzero(pred!=(prob>=0.5)))))
    test_results[name]={'prob':prob,'pred':pred}; row=metric_row(name,y_test,pred,prob)
    row['F2_cv_medio']=search.best_score_; row['hiperparametros']=str(search.best_params_); test_rows.append(row)
dummy=DummyClassifier(strategy='most_frequent').fit(X_train,y_train)
dp=dummy.predict(X_test); ds=dummy.predict_proba(X_test)[:,1]
test_results['Dummy majoritária']={'prob':ds,'pred':dp}; test_rows.append(metric_row('Dummy majoritária',y_test,dp,ds))
ap=np.ones(len(y_test),dtype=int); ass=np.ones(len(y_test),dtype=float)
test_results['Todos positivos']={'prob':ass,'pred':ap}; test_rows.append(metric_row('Todos positivos',y_test,ap,ass))
test_table=pd.DataFrame(test_rows).sort_values('modelo').reset_index(drop=True)
display(test_table.round(3))
print('Matriz do candidato final:')
display(pd.DataFrame(confusion_matrix(y_test,test_results[candidate_name]['pred'],labels=[0,1]),
 index=['Real: menor popularidade','Real: alta popularidade'],columns=['Previsto: menor','Previsto: alta']))
assert set(groups_train).isdisjoint(set(groups_test))
test_table.to_csv(TABLES/'model_comparison_test.csv',index=False)
pd.DataFrame([{'modelo':n,'parametros':str(s.best_params_),'F2_cv':s.best_score_} for n,s in searches.items()]).to_csv(TABLES/'selected_hyperparameters.csv',index=False)

pd.DataFrame(empates).to_csv(TABLES/'auditoria_empates.csv',index=False)
display(pd.DataFrame(empates))"""),
    nbf.v4.new_markdown_cell(r"""## 9. Matrizes de confusão e curvas ROC
As matrizes mostram valores absolutos para os quatro modelos obrigatórios e dois baselines. FN é produto popular não identificado; FP é produto menos popular sinalizado como alto. A ROC usa probabilidades, não classes previstas."""),
    nbf.v4.new_code_cell(r"""plot_names=list(searches)+['Dummy majoritária','Todos positivos']
fig,axes=plt.subplots(2,3,figsize=(12,7))
for ax,name in zip(axes.ravel(),plot_names):
    cm=confusion_matrix(y_test,test_results[name]['pred'],labels=[0,1])
    ConfusionMatrixDisplay(cm,display_labels=['Menor pop.','Alta pop.']).plot(ax=ax,cmap='Blues',colorbar=False,values_format='d')
    ax.set_title(name,fontsize=10)
fig.suptitle('Matrizes de confusão — teste (threshold 0,5)'); fig.tight_layout()
fig.savefig(FIGURES/'matrizes_confusao_teste.png',dpi=220,bbox_inches='tight'); plt.show()
fig,ax=plt.subplots(figsize=(7,6))
from sklearn.metrics import roc_curve
pontos=[]
for name in searches:
    RocCurveDisplay.from_predictions(y_test,test_results[name]['prob'],name=name,ax=ax)
    fpr,tpr,limiares=roc_curve(y_test,test_results[name]['prob'])
    pontos.extend(dict(modelo=name,fpr=x,tpr=y,limiar=l) for x,y,l in zip(fpr,tpr,limiares))
pd.DataFrame(pontos).to_csv(TABLES/'roc_teste.csv',index=False)
ax.plot([0,1],[0,1],'k--',label='Aleatório (AUC=0,50)'); ax.set_title('Curvas ROC — teste reservado'); ax.grid(alpha=.2); ax.legend(loc='lower right')
fig.tight_layout(); fig.savefig(FIGURES/'curvas_roc_teste.png',dpi=220,bbox_inches='tight'); plt.show()
"""),
    nbf.v4.new_markdown_cell(r"""## 10. Ajuste, generalização e comparação final
O F2 médio no treino e na validação dos melhores parâmetros oferece um sinal de diferença de ajuste; a seleção entre configurações pode tornar o CV otimista, então a leitura é complementada pelo teste reservado. Não se reajusta o modelo com base no holdout."""),
    nbf.v4.new_code_cell(r"""generalization=cv_table[['modelo','f2_treino_cv_medio','f2_cv_medio','f2_cv_dp']].copy()
generalization['gap_treino_validacao']=generalization.f2_treino_cv_medio-generalization.f2_cv_medio
display(generalization.round(3))
ax=generalization.set_index('modelo')[['f2_treino_cv_medio','f2_cv_medio']].plot.bar(figsize=(9,4),color=['#7AB6A8','#287D8E'])
ax.set_ylabel('F2-score'); ax.set_title('F2 treino × validação'); ax.tick_params(axis='x',rotation=20)
plt.tight_layout(); plt.savefig(FIGURES/'f2_treino_validacao.png',dpi=200,bbox_inches='tight'); plt.show()
display(test_table.loc[test_table.modelo.isin(searches),['modelo','acuracia','precisao','recall','F1','F2','AUC','especificidade','FN','FP']].sort_values('F2',ascending=False).round(3))
"""),
    nbf.v4.new_markdown_cell(r"""## 11. Discussão, limitações e conclusão

A Random Forest obteve o maior F2 médio nos mesmos cinco folds (0,903 ± 0,019). Na avaliação dos 630 itens reservados, recuperou 244 dos 263 populares. Em relação à MLP, são 13 positivos encontrados a mais e 16 alertas falsos adicionais. A MLP lidera em acurácia e AUC; o KNN faz indicações mais precisas, mas deixa escapar 50 positivos. A floresta ganha em recall, F1 e F2 entre os quatro algoritmos. A regra de indicar todos obtém F2 de 0,782 e marca incorretamente os 367 negativos. A escolha da floresta decorre da prioridade de encontrar produtos populares, sob um custo de revisão de alertas que precisaria ser medido.

A idade resume oportunidade de exposição. O experimento de remoção de atributos e a permutação por fold acima quantificam quanto o modelo mobiliza esse sinal. Cores podem acompanhar a expansão de um produto já procurado. Preços e descontos são os observados na coleta e podem ter mudado durante a vida do item. A fotografia permite classificar avaliações acumuladas nesse catálogo. Investigar interesse recente exige coletas sucessivas e incrementos de avaliações em janelas comparáveis.

Com vizinhos ponderados pela distância, o próprio exemplo de treino tem distância zero: o F2 de treino do KNN chega a 1,000 e cai a 0,823 na validação. A árvore apresenta 0,891/0,871, a floresta 0,921/0,903 e a MLP 0,931/0,867. A estabilidade de um teste da mesma captura limita a generalização a outros mercados e períodos. A repetição computacional desta auditoria usa o teste histórico e não constitui nova validação independente.
    
**O peso da exposição.** Com a mesma floresta, o F2 médio no desenvolvimento foi 0,775 só com idade, 0,789 sem idade e 0,903 com as seis entradas. Na validação, embaralhar idade custou 0,212 de F2 em média, seguido de cores (0,116). A retirada permanente da idade tem efeito menor que a permutação porque permite que a floresta se reajuste com as demais entradas.

**A rede sob o orçamento avaliado.** O registro de 91 ajustes mostra 32 avisos em sete configurações. Todos os cinco folds e o reajuste da MLP escolhida atingiram 500 iterações com aviso. Em diagnóstico complementar no primeiro ajuste com aviso (candidato 3, fold 1), aumentar o limite de 500 para 1.000 manteve o aviso e reduziu F2 de 0,8275 para 0,8150. Reproduza esse contraste após a execução com `python src/sensibilidade_mlp.py`, na raiz do projeto.

![Efeito da idade e importância por permutação nos folds de desenvolvimento](../results/figures/tempo_e_atributos.png)


**Sensibilidade da configuração escolhida.** Nos cinco folds históricos, elevar o teto de 500 para 1.000 manteve o aviso em todos os ajustes. F2 médio passou de 0,8672 para 0,8606 e a AUC média de 0,9529 para 0,9512. O F2 caiu em quatro folds e se manteve no quarto. [Resultados pareados](../results/tables/mlp_selecionada_limite_cv.csv)."""),
]
notebook = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'display_name':'Python 3','language':'python','name':'python3'}})
nbf.write(notebook, ROOT/'notebooks'/'FashionFlow.ipynb')
