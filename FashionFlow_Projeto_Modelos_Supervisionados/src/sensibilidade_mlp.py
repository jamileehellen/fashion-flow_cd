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
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def comparar_limite(raiz):
    tabelas=raiz/'results/tables'
    logs=pd.read_csv(tabelas/'mlp_convergencia_por_ajuste.csv')
    registro=logs.loc[logs.avisos.gt(0) & logs.etapa.str.startswith('fold')].iloc[0]
    fold=int(registro.etapa.split()[-1])
    manifesto=pd.read_csv(tabelas/'split_manifest.csv')
    bruto=pd.read_csv(raiz/'data/raw/shein_fr_sample_10k_2026-11-10.csv')
    treino=bruto.loc[manifesto.loc[manifesto.split.eq('treino'),'source_row_index']].copy()
    treino['idade_produto_dias']=(pd.to_datetime(treino.collected_at.str[:10])-pd.to_datetime(treino.created_date)).dt.days
    cols=['price','discount_pct','color_count','image_count','idade_produto_dias']
    X=treino[cols+['category']]; y=treino.review_count.ge(100).astype(int)
    tr,va=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=42).split(X,y,treino.spu))[fold-1]
    assert set(treino.spu.iloc[tr]).isdisjoint(treino.spu.iloc[va])
    prep=ColumnTransformer([('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),cols),
                            ('cat',Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),['category'])])
    xt=prep.fit_transform(X.iloc[tr]);xv=prep.transform(X.iloc[va])
    linhas=[]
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
    np.testing.assert_allclose(resultado.iloc[0].F2,referencia[f'f2_fold_{fold}'])
    resultado.to_csv(tabelas/'mlp_sensibilidade_limite.csv',index=False)
    return resultado

if __name__=='__main__':
    print(comparar_limite(Path(__file__).resolve().parents[1]).to_string(index=False))

