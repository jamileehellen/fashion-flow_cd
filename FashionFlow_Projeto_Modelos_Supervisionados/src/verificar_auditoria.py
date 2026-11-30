"""Confere as saídas do notebook e opcionalmente compara com o ZIP pré-auditoria."""
from pathlib import Path
import argparse
import hashlib
from io import BytesIO
import json
import re
import zipfile
import numpy as np
import pandas as pd
import nbformat
from sklearn.metrics import auc

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'results/tables'

def verificar(historico):
    teste=pd.read_csv(T/'model_comparison_test.csv').set_index('modelo').sort_index()
    cv=pd.read_csv(T/'model_comparison_cv.csv').set_index('modelo').sort_index()
    busca=pd.read_csv(T/'hyperparameter_search.csv')
    part=pd.read_csv(T/'split_manifest.csv')
    roc=pd.read_csv(T/'roc_teste.csv')
    empate=pd.read_csv(T/'auditoria_empates.csv').set_index('modelo')
    mlp=pd.read_csv(T/'mlp_convergencia_por_ajuste.csv')
    perm=pd.read_csv(T/'permutacao_cv.csv')
    ab=pd.read_csv(T/'ablacao_idade_cv.csv')
    assert part.split.value_counts().to_dict()=={'treino':2527,'teste':630}
    assert part.source_row_index.is_unique
    assert len(perm)==5*6*10 and len(ab)==5*3 and len(mlp)==18*5+1
    for k,row in teste.iterrows():
        tn,fp,fn,tp=(int(row[v]) for v in ['TN','FP','FN','TP'])
        assert tn+fp==367 and fn+tp==263
        p=tp/(tp+fp) if tp+fp else 0; r=tp/(tp+fn)
        esperado=[(tn+tp)/630,p,r,2*p*r/(p+r) if p+r else 0,5*p*r/(4*p+r) if p+r else 0,tn/(tn+fp)]
        np.testing.assert_allclose(row[['acuracia','precisao','recall','F1','F2','especificidade']].astype(float),esperado)
        if k in cv.index:
            curva=roc[roc.modelo==k]
            np.testing.assert_allclose(auc(curva.fpr,curva.tpr),row.AUC)
    for k,row in cv.iterrows():
        escolhidas=busca[busca.modelo==k]
        np.testing.assert_allclose(escolhidas.f2_cv_medio.max(),row.f2_cv_medio)
        vals=np.array([row[f'f2_fold_{i}'] for i in range(1,6)])
        np.testing.assert_allclose([vals.mean(),vals.std()],[row.f2_cv_medio,row.f2_cv_dp])
    np.testing.assert_allclose(ab.query("cenario=='Completo'").F2,[cv.loc['Random Forest',f'f2_fold_{i}'] for i in range(1,6)])
    nb=nbformat.read(ROOT/'notebooks/FashionFlow.ipynb',4)
    codigo=[c for c in nb.cells if c.cell_type=='code']
    assert [c.execution_count for c in codigo]==list(range(1,len(codigo)+1))
    assert not any(o.output_type=='error' for c in codigo for o in c.outputs)
    info={'celulas_executadas_em_ordem':len(codigo),'candidato_cv':cv.f2_cv_medio.idxmax(),
          'contagens_e_metricas_reconstruidas':True,'auc_reconstruida_das_curvas':True,
          'diferencas_de_classe_por_empate':empate.diferencas_da_regra_original.to_dict(),
          'convergencia_mlp':{'ajustes':len(mlp),'avisos':int(mlp.avisos.sum()),
          'configuracoes_com_aviso':int(mlp.loc[mlp.avisos.gt(0),'candidato'].nunique()),
          'escolhida':mlp[mlp.selecionado][['etapa','iteracoes','avisos']].to_dict('records')}}
    if historico:
        with zipfile.ZipFile(historico) as z:
            def antigo(nome):
                return pd.read_csv(BytesIO(z.read('results/tables/'+nome+'.csv')))
            orig=antigo('model_comparison_test').set_index('modelo').sort_index()
            dif=(teste.select_dtypes('number')-orig.select_dtypes('number')).abs().max().max()
            oldcv=antigo('model_comparison_cv').set_index('modelo').sort_index()
            metricas=[k for k in cv if '_fold_' in k or '_cv_' in k]
            cvdif=(cv[metricas]-oldcv[metricas]).abs().max().max()
            grade=antigo('hyperparameter_search'); col=[c for c in grade if '_fold_' in c or '_cv_' in c]
            assert list(busca.modelo)==list(grade.modelo) and len(busca)==len(grade)
            gradedif=(grade[col]-busca[col]).abs().max().max()
            assert part.equals(antigo('split_manifest'))
            assert cv.hiperparametros_escolhidos.equals(oldcv.hiperparametros_escolhidos)
            info['comparacao_historica']={'sha256_zip':hashlib.sha256(Path(historico).read_bytes()).hexdigest(),
              'manifesto_e_parametros_identicos':True,'maior_diferenca_metricas_teste':float(dif),
              'maior_diferenca_resumo_cv':float(cvdif),'maior_diferenca_metricas_grade':float(gradedif)}
    print(json.dumps(info,ensure_ascii=False,indent=2))
    (T/'verificacao_reproducao.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--historico',type=Path)
    verificar(parser.parse_args().historico)

