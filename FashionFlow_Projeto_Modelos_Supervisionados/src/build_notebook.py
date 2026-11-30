from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = [
nbf.v4.new_markdown_cell("""# FashionFlow: análise e classificação da popularidade de produtos de fast fashion

### Um estudo de caso sobre o vestuário feminino da SHEIN no mercado francês

**Universidade Estadual do Ceará (UECE) · Ciência da Computação · Ciência de Dados**  
**Projeto de Modelos Supervisionados e Avaliação · Professora Ana Luiza Bessa de P. Barros**

## Problema, objetivo e hipótese

O projeto investiga se características comerciais disponíveis em um recorte de catálogo estão associadas à classe de popularidade dos produtos. A classe é operacionalizada como `review_count >= 100`. O número de avaliações é um indicador indireto de popularidade, não equivale a vendas e não permite prever tendências futuras.

**Pergunta:** qual dos modelos supervisionados obrigatórios classifica melhor os produtos de alta popularidade, considerando as métricas e os tipos de erro?

**Hipótese investigada:** preço, desconto, categoria, variedade de cores, quantidade de imagens e idade do produto podem estar associados à popularidade. A relação será examinada, não presumida como verdadeira nem causal.

**Classe positiva:** 1 (alta popularidade). **Limiar fixado antes da avaliação:** 100 avaliações. **Métrica principal de seleção:** F2 médio na validação cruzada, como prioridade analítica de recall; não há dados de custos que demonstrem custo monetário maior para falsos negativos.

O estudo é transversal: o catálogo francês foi coletado em 10/11/2026. O objetivo é classificar o rótulo observado neste recorte, não prever demanda futura ou tendências temporais."""),
nbf.v4.new_markdown_cell("## 1. Bibliotecas, caminhos e leitura\nO arquivo bruto não é redistribuído junto ao projeto. Extraia apenas o CSV francês para `data/raw/` conforme o README. O notebook usa caminhos relativos à pasta do projeto, também no Colab se a estrutura for preservada."""),
nbf.v4.new_code_cell("""from pathlib import Path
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
raw = pd.read_csv(DATA_PATH)
print('Amostra francesa:',raw.shape)
assert len(raw)==10_000 and raw.country.eq('FR').all()
"""),
nbf.v4.new_markdown_cell("## 2. Auditoria e reprodução do recorte\nA auditoria registra ausências, duplicatas e grupos. A exploração de relações entre atributos e alvo será feita depois da separação, somente no treino. O recorte por país/categoria e o limiar foram definidos na análise preliminar registrada em `references/dataset_selection.md`."""),
nbf.v4.new_code_cell("""required={'product_id','spu','top_category','review_count','created_date','collected_at','price',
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
nbf.v4.new_markdown_cell("## 3. Grupos e engenharia de atributos\n`spu` agrupa variantes de um mesmo produto: serve somente para partições e é excluído dos preditores. `review_count` constrói o alvo; `rating` resulta da interação dos consumidores; ambos são excluídos. Identificadores, URLs, imagens, `stock_indicator` censurado e campos redundantes também não entram no modelo. `in_stock` é constante neste recorte. Notas ausentes ocorrem em produtos sem avaliações."""),
nbf.v4.new_code_cell("""spu_audit=fr.groupby('spu').agg(linhas=('product_id','size'),classes=('alta_popularidade','nunique'))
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
nbf.v4.new_markdown_cell("## 4. Holdout e validação cruzada agrupada\nUm fold de `StratifiedGroupKFold` (5 divisões, semente 42) é reservado como teste; os outros quatro formam o treino. Dentro do treino, os mesmos 5 folds agrupados são usados para todos os modelos. Isso mantém as variantes do mesmo `spu` em apenas uma partição e preserva aproximadamente a proporção das classes."""),
nbf.v4.new_code_cell("""numeric_features=['price','discount_pct','color_count','image_count','idade_produto_dias']
categorical_features=['category']
feature_names=numeric_features+categorical_features
X=fr[feature_names].copy(); groups=fr.spu.copy()
outer=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
outer_splits=list(outer.split(X,y,groups))
train_idx,test_idx=outer_splits[0]
X_train,X_test=X.iloc[train_idx].copy(),X.iloc[test_idx].copy()
y_train,y_test=y.iloc[train_idx].copy(),y.iloc[test_idx].copy()
groups_train,groups_test=groups.iloc[train_idx],groups.iloc[test_idx]
assert set(groups_train).isdisjoint(set(groups_test))
inner=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
cv_splits=list(inner.split(X_train,y_train,groups_train))
for fold,(tr,va) in enumerate(cv_splits,1):
    assert set(groups_train.iloc[tr]).isdisjoint(set(groups_train.iloc[va]))
    print(f'Fold {fold}: treino={len(tr)}, validação={len(va)}, positivos treino={y_train.iloc[tr].sum()}, val={y_train.iloc[va].sum()}')
print('Treino:',len(train_idx),'| teste:',len(test_idx),
      '| prevalência treino/teste:',round(y_train.mean(),4),round(y_test.mean(),4),
      '| grupos sobrepostos:',len(set(groups_train)&set(groups_test)))
train_set=set(train_idx)
pd.DataFrame({'source_row_index':fr.source_row_index,
              'split':['treino' if i in train_set else 'teste' for i in range(len(fr))]}).to_csv(TABLES/'split_manifest.csv',index=False)
"""),
nbf.v4.new_markdown_cell("## 5. EDA somente no treino\nPreço, preço de referência e desconto contêm redundância matemática: `discount_pct = 1 - price/original_price`. Usamos `price` e `discount_pct`, não triplicando a informação. No recorte Women Apparel, `category_path`/`category_id` codificam a categoria-folha; usamos `category`. As estatísticas e gráficos seguintes vêm do treino, não do teste."""),
nbf.v4.new_code_cell("""eda=fr.iloc[train_idx].copy()
fig,axes=plt.subplots(2,3,figsize=(14,8))
for col,ax,color,title in [
    ('review_count',axes[0,0],'#287D8E','Avaliações (limiar 100)'),
    ('price',axes[0,1],'#287D8E','Preço (€)'),
    ('discount_pct',axes[0,2],'#287D8E','Desconto (%)'),
    ('idade_produto_dias',axes[1,0],'#287D8E','Idade do produto (dias)'),
    ('color_count',axes[1,1],'#287D8E','Variedade de cores'),
    ('image_count',axes[1,2],'#287D8E','Quantidade de imagens')]:
    eda[col].dropna().hist(bins=30,ax=ax,color=color)
    ax.set_title(title); ax.set_ylabel('Produtos')
axes[0,0].axvline(100,color='#D46A45',ls='--')
fig.tight_layout(); fig.savefig(FIGURES/'eda_distribuicoes_treino.png',dpi=200,bbox_inches='tight'); plt.show()
cols=['price','discount_pct','color_count','image_count','idade_produto_dias']
fig,axes=plt.subplots(1,len(cols),figsize=(17,4))
for col,ax in zip(cols,axes):
    eda.boxplot(column=col,by='alta_popularidade',ax=ax,grid=False)
    ax.set_title(col.replace('_',' ').title()); ax.set_xlabel('Alta popularidade (0/1)')
fig.suptitle('Atributos comerciais e popularidade ? treino'); fig.tight_layout()
fig.savefig(FIGURES/'eda_por_classe_treino.png',dpi=200,bbox_inches='tight'); plt.show()
display(eda[cols+['review_count']].corr(numeric_only=True).round(2))
cats=eda.groupby('category').agg(n=('alta_popularidade','size'),taxa_popular=('alta_popularidade','mean'))
display(cats.loc[cats.n.ge(15)].sort_values('taxa_popular',ascending=False).head(12).round(3))
print('Distribui??es e associa??es s?o descritivas, calculadas no treino; n?o demonstram causalidade. Categorias pequenas t?m maior incerteza.')"""),
nbf.v4.new_markdown_cell("## 6. Pipelines e modelos obrigatórios\nImputação mediana, padronização numérica e one-hot encoding são ajustados dentro de cada pipeline/fold. KNN e MLP requerem atenção à escala; árvores não dependem dela da mesma forma. Os quatro modelos usam os mesmos atributos, partições, threshold e métrica de seleção."""),
nbf.v4.new_code_cell("""def preprocessor():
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
 'MLP':(MLPClassifier(solver='adam',max_iter=500,random_state=SEED),{
     'model__hidden_layer_sizes':[(32,),(64,),(64,32)],'model__activation':['relu','tanh'],
     'model__alpha':[0.0001,0.001,0.01],'model__learning_rate_init':[0.001,0.01]})}
print('Configurações por grade:',{n:int(np.prod([len(v) for v in g.values()])) for n,(_,g) in models.items()})
"""),
nbf.v4.new_markdown_cell("## 7. Busca e validação cruzada\nF2 foi definido antes do experimento como critério primário para favorecer recall; precisão, F1, AUC, acurácia, especificidade e estabilidade também serão comparados. Os mesmos cinco folds agrupados são usados. O custo da grade MLP completa foi alto na primeira execução; a busca final testa 18 combinações amostradas reprodutivelmente de 36 possíveis, em série para capturar cada aviso de convergência. Os 3 modelos restantes usam GridSearchCV. Todos os candidatos testados ficam registrados."""),
nbf.v4.new_code_cell("""searches={}; cv_rows=[]; all_search_rows=[]; warning_log=[]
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
"""),
nbf.v4.new_markdown_cell("## 8. Avaliação final no holdout\nO candidato final é escolhido pelo maior F2 médio na validação cruzada (desempate por AUC CV). A escolha é registrada antes da avaliação do teste. Os quatro pipelines são avaliados uma vez no holdout, sem novo ajuste. Threshold padrão: 0,5. Baselines Dummy e “todos positivos” contextualizam a acurácia e o F2."""),
nbf.v4.new_code_cell("""candidate_name=cv_table.iloc[0].modelo
print('Candidato definido antes de consultar o teste:',candidate_name)
test_results={}; test_rows=[]
def metric_row(name,truth,pred,score):
    tn,fp,fn,tp=confusion_matrix(truth,pred,labels=[0,1]).ravel()
    return {'modelo':name,'acuracia':accuracy_score(truth,pred),
      'precisao':precision_score(truth,pred,zero_division=0),'recall':recall_score(truth,pred,zero_division=0),
      'F1':f1_score(truth,pred,zero_division=0),'F2':fbeta_score(truth,pred,beta=2,zero_division=0),
      'AUC':roc_auc_score(truth,score),'especificidade':tn/(tn+fp) if tn+fp else np.nan,
      'TN':tn,'FP':fp,'FN':fn,'TP':tp}
for name,search in searches.items():
    prob=search.best_estimator_.predict_proba(X_test)[:,1]; pred=(prob>=0.5).astype(int)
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
"""),
nbf.v4.new_markdown_cell("## 9. Matrizes de confusão e curvas ROC\nAs matrizes mostram valores absolutos para os quatro modelos obrigatórios e dois baselines. FN é produto popular não identificado; FP é produto menos popular sinalizado como alto. A ROC usa probabilidades, não classes previstas."""),
nbf.v4.new_code_cell("""plot_names=list(searches)+['Dummy majoritária','Todos positivos']
fig,axes=plt.subplots(2,3,figsize=(12,7))
for ax,name in zip(axes.ravel(),plot_names):
    cm=confusion_matrix(y_test,test_results[name]['pred'],labels=[0,1])
    ConfusionMatrixDisplay(cm,display_labels=['Menor pop.','Alta pop.']).plot(ax=ax,cmap='Blues',colorbar=False,values_format='d')
    ax.set_title(name,fontsize=10)
fig.suptitle('Matrizes de confusão — teste (threshold 0,5)'); fig.tight_layout()
fig.savefig(FIGURES/'matrizes_confusao_teste.png',dpi=220,bbox_inches='tight'); plt.show()
fig,ax=plt.subplots(figsize=(7,6))
for name in searches: RocCurveDisplay.from_predictions(y_test,test_results[name]['prob'],name=name,ax=ax)
ax.plot([0,1],[0,1],'k--',label='Aleatório (AUC=0,50)'); ax.set_title('Curvas ROC — teste reservado'); ax.grid(alpha=.2); ax.legend(loc='lower right')
fig.tight_layout(); fig.savefig(FIGURES/'curvas_roc_teste.png',dpi=220,bbox_inches='tight'); plt.show()
"""),
nbf.v4.new_markdown_cell("## 10. Ajuste, generalização e comparação final\nO F2 médio no treino e na validação dos melhores parâmetros oferece um sinal de diferença de ajuste; a seleção entre configurações pode tornar o CV otimista, então a leitura é complementada pelo teste reservado. Não se reajusta o modelo com base no holdout."""),
nbf.v4.new_code_cell("""generalization=cv_table[['modelo','f2_treino_cv_medio','f2_cv_medio','f2_cv_dp']].copy()
generalization['gap_treino_validacao']=generalization.f2_treino_cv_medio-generalization.f2_cv_medio
display(generalization.round(3))
ax=generalization.set_index('modelo')[['f2_treino_cv_medio','f2_cv_medio']].plot.bar(figsize=(9,4),color=['#7AB6A8','#287D8E'])
ax.set_ylabel('F2-score'); ax.set_title('F2 treino × validação'); ax.tick_params(axis='x',rotation=20)
plt.tight_layout(); plt.savefig(FIGURES/'f2_treino_validacao.png',dpi=200,bbox_inches='tight'); plt.show()
display(test_table.loc[test_table.modelo.isin(searches),['modelo','acuracia','precisao','recall','F1','F2','AUC','especificidade','FN','FP']].sort_values('F2',ascending=False).round(3))
"""),
nbf.v4.new_markdown_cell("""## 11. Discussão, limitações e conclusão

Interprete os valores das tabelas antes de concluir. Compare o candidato selecionado por F2 CV com seus resultados no teste; verifique se a maior acurácia também reduz FN; compare Árvore e Random Forest; e avalie quanto o modelo “Todos positivos” ganha em recall/F2 e perde em especificidade. A divergência entre CV e teste deve ser reportada sem reajustar com o holdout.

- `review_count=1001` significa 1.000 ou mais: permite o rótulo binário de 100, mas não a análise da contagem exata acima de mil.
- Avaliações são proxy de popularidade, não vendas nem demanda.
- Produtos mais antigos tiveram mais tempo para acumular avaliações; preço/desconto podem ter mudado após a popularidade.
- A fotografia transversal não demonstra causalidade nem tendência futura.
- O recorte é somente Women Apparel na França; não se generaliza automaticamente a outros segmentos ou países.
- O holdout vem do mesmo recorte, não de uma coleta temporal futura; custos comerciais de erros são desconhecidos.

**Conclusão a preencher com os resultados desta execução:** informe o modelo escolhido por F2 CV e as evidências no teste; reconheça trade-offs e limite a recomendação à amostra. Não afirme causalidade nem previsão de tendências."""),
]
nb=nbf.v4.new_notebook(cells=cells)
nb.metadata.kernelspec={'display_name':'Python 3','language':'python','name':'python3'}
nb.metadata.language_info={'name':'python','version':'3'}
nbf.write(nb,ROOT/'notebooks'/'FashionFlow.ipynb')
print('Notebook criado:',ROOT/'notebooks'/'FashionFlow.ipynb')
