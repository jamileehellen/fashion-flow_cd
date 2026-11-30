"""Experimentos descritivos e de validação para o notebook FashionFlow."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.inspection import permutation_importance
from sklearn.impute import SimpleImputer
from sklearn.metrics import fbeta_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.base import clone

def analisar_idade(X, y, folds, floresta, destino):
    cenarios = {
        'Somente idade': ['idade_produto_dias'],
        'Comerciais sem idade': [c for c in X if c != 'idade_produto_dias'],
        'Completo': list(X),
    }
    resultados, importancias = [], []
    for nome, colunas in cenarios.items():
        numericas = [c for c in colunas if c != 'category']
        transformacoes = [('num', Pipeline([('imputer', SimpleImputer(strategy='median')),
                                             ('scale', StandardScaler())]), numericas)]
        if 'category' in colunas:
            categoria = Pipeline([('imputer', SimpleImputer(strategy='most_frequent')),
                                  ('onehot', OneHotEncoder(handle_unknown='ignore'))])
            transformacoes.append(('cat', categoria, ['category']))
        for fold, (treino, validacao) in enumerate(folds, 1):
            modelo = Pipeline([('prep', ColumnTransformer(transformacoes)), ('model', clone(floresta))])
            modelo.fit(X.iloc[treino][colunas], y.iloc[treino])
            xv, yv = X.iloc[validacao][colunas], y.iloc[validacao]
            pred = modelo.predict(xv)
            resultados.append(dict(cenario=nome, fold=fold, F2=fbeta_score(yv,pred,beta=2),
                                   recall=recall_score(yv,pred), AUC=roc_auc_score(yv,modelo.predict_proba(xv)[:,1]),
                                   n_colunas=len(modelo['prep'].get_feature_names_out())))
            if nome == 'Completo':
                from sklearn.metrics import make_scorer
                perm = permutation_importance(modelo,xv,yv,scoring=make_scorer(fbeta_score,beta=2),
                                              n_repeats=10,random_state=42+fold)
                for atributo, valores in zip(colunas, perm.importances):
                    importancias.extend(dict(atributo=atributo,fold=fold,repeticao=i+1,queda_F2=v)
                                        for i,v in enumerate(valores))
    ablacao = pd.DataFrame(resultados)
    importancia = pd.DataFrame(importancias)
    ablacao.to_csv(destino/'ablacao_idade_cv.csv', index=False)
    importancia.to_csv(destino/'permutacao_cv.csv', index=False)
    medias = importancia.groupby(['atributo','fold']).queda_F2.mean()
    resumo = medias.groupby('atributo').agg(['mean','std']).sort_values('mean',ascending=False)
    desenhar_exposicao(ablacao, resumo, destino.parent/'figures'/'tempo_e_atributos.png')
    return ablacao, resumo


def desenhar_exposicao(ablacao, importancia, arquivo):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from matplotlib.lines import Line2D
    import numpy as np

    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6), layout='constrained')
    grupos = ['Somente idade','Comerciais sem idade','Completo']
    for i, grupo in enumerate(grupos):
        valores = ablacao.loc[ablacao.cenario == grupo, 'F2']
        a.scatter(valores, i+np.linspace(-.10,.10,len(valores)), s=28, color='#BDAEA1')
        a.scatter(valores.mean(), i, marker='D', color='#78473E', s=42, zorder=4)
    a.set_yticks(range(3), grupos)
    a.invert_yaxis()
    a.set_xlim(.68,.96)
    a.set_xlabel('F2 na validação')
    a.set_title('A mesma floresta, três conjuntos de atributos',fontsize=12)
    a.legend(handles=[Line2D([],[],marker='o',ls='',color='#BDAEA1',label='Fold'),
                      Line2D([],[],marker='D',ls='',color='#78473E',label='Média')],loc='lower left',frameon=False)
    nomes={'idade_produto_dias':'Idade','color_count':'Cores','discount_pct':'Desconto','price':'Preço','category':'Categoria','image_count':'Imagens'}
    b.errorbar(importancia['mean'],range(len(importancia)),xerr=importancia['std'],fmt='o',color='#78473E',capsize=3)
    b.set_yticks(range(len(importancia)),[nomes[x] for x in importancia.index])
    b.invert_yaxis()
    b.set_xlabel('Queda de F2 (média ± desvio entre folds)')
    b.set_title('Quanto custa embaralhar cada atributo?',fontsize=12)
    b.axvline(0,color='#AAA49F',lw=.8)
    for ax in [a,b]:
        ax.spines[['right','top']].set_visible(False)
        ax.grid(axis='x',alpha=.18)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'{x:.2f}'.replace('.',',')))
    fig.savefig(arquivo,dpi=175,bbox_inches='tight')
    plt.close(fig)
