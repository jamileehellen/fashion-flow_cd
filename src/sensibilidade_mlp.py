"""Contraste diagnóstico pré-especificado no primeiro ajuste da MLP com aviso."""
from ast import literal_eval
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.metrics import fbeta_score, roc_auc_score
from particoes import ler_amostra, particoes_historicas
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def comparar_limite(raiz, selecionada=False):
    tabelas=raiz/'results/tables'
    logs=pd.read_csv(tabelas/'mlp_convergencia_por_ajuste.csv')
    registro=logs.loc[logs.avisos.gt(0) & logs.etapa.str.startswith('fold')].iloc[0]
    if selecionada:
        registro=logs[logs.selecionado].iloc[0]
    alvo_folds=range(1,6) if selecionada else [int(registro.etapa.split()[-1])]
    bruto=ler_amostra(raiz/'data/raw/shein_fr_sample_10k_2026-11-10.csv')
    recorte=bruto[bruto.top_category.eq('Women Apparel')]
    indices, _, folds=particoes_historicas(tabelas,recorte.index,recorte.spu)
    treino=recorte.iloc[indices].copy()
    treino['idade_produto_dias']=(pd.to_datetime(treino.collected_at.str[:10])-pd.to_datetime(treino.created_date)).dt.days
    cols=['price','discount_pct','color_count','image_count','idade_produto_dias']
    X=treino[cols+['category']]; y=treino.review_count.ge(100).astype(int)
    linhas=[]
    for fold in alvo_folds:
        tr,va=folds[fold-1]
        assert set(treino.spu.iloc[tr]).isdisjoint(treino.spu.iloc[va])
        prep=ColumnTransformer([('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),cols),
                                ('cat',Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),['category'])])
        xt=prep.fit_transform(X.iloc[tr]);xv=prep.transform(X.iloc[va])
        for limite in [500,1000]:
            modelo=MLPClassifier(hidden_layer_sizes=literal_eval(registro.camadas),activation=registro.ativacao,
                                 alpha=registro.alpha,learning_rate_init=registro.taxa,random_state=42,max_iter=limite)
            with warnings.catch_warnings(record=True) as avisos:
                warnings.simplefilter('always',ConvergenceWarning)
                modelo.fit(xt,y.iloc[tr])
            linhas.append(dict(candidato=registro.candidato,fold=fold,limite=limite,iteracoes=modelo.n_iter_,
                               avisos=sum(issubclass(w.category,ConvergenceWarning) for w in avisos),
                               F2=fbeta_score(y.iloc[va],modelo.predict(xv),beta=2),
                               AUC=roc_auc_score(y.iloc[va],modelo.predict_proba(xv)[:,1])))
    resultado=pd.DataFrame(linhas)
    busca=pd.read_csv(tabelas/'hyperparameter_search.csv')
    referencia=busca[busca.modelo.eq('MLP')].iloc[int(registro.candidato)-1]
    for linha in resultado[resultado.limite.eq(500)].itertuples():
        np.testing.assert_allclose(linha.F2,referencia[f'f2_fold_{linha.fold}'])
    nome='mlp_selecionada_limite_cv.csv' if selecionada else 'mlp_sensibilidade_limite.csv'
    resultado.to_csv(tabelas/nome,index=False)
    return resultado

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selecionada',action='store_true',help='Comparar 500 e 1.000 iterações nos cinco folds da configuração selecionada.')
    print(comparar_limite(Path(__file__).resolve().parents[1],parser.parse_args().selecionada).to_string(index=False))

