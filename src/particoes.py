"""Partições imutáveis do FashionFlow. Índices referem-se às linhas do CSV de origem."""
import hashlib
from io import BytesIO
import numpy as np
import pandas as pd
import sklearn

CSV_SHA = '791308f02f4d74740990447b03e0751510aef8fcf3e183fb430b72d375ef8d2a'
MANIFESTOS = {
    'split_manifest.csv':'a04f44d1b24f3858c97fc3cd5fabdc3fa070b785406d13733dda199b0735d745',
    'folds_internos.csv':'1abe1f4438cb6696bed6557e8e34dc96fe90e7aecb2e4da1c86a72d26e671c36',
}

def ler_amostra(arquivo):
    if sklearn.__version__ != '1.6.1':
        raise RuntimeError(f'A reprodução histórica exige scikit-learn 1.6.1. Versão presente: {sklearn.__version__}. Instale requirements.txt no kernel antes de treinar.')
    dados = arquivo.read_bytes()
    if hashlib.sha256(dados).hexdigest() != CSV_SHA:
        raise ValueError('O conteúdo do CSV diverge da amostra francesa de referência.')
    return pd.read_csv(BytesIO(dados))

def particoes_historicas(tabelas, indices_origem, grupos):
    registros = {}
    for nome, esperado in MANIFESTOS.items():
        dados = (tabelas/nome).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(dados).hexdigest() != esperado:
            raise ValueError(f'Manifesto histórico divergente: {nome}. Interrompido antes do ajuste.')
        registros[nome] = pd.read_csv(BytesIO(dados)).set_index('source_row_index')
    externo = registros['split_manifest.csv']
    interno = registros['folds_internos.csv']
    if not np.array_equal(indices_origem, externo.index):
        raise ValueError('Identidade ou ordem das linhas diferente do recorte histórico.')
    treino = np.flatnonzero(externo.split.eq('treino'))
    teste = np.flatnonzero(externo.split.eq('teste'))
    if not np.array_equal(externo.index[treino],interno.index):
        raise ValueError('Os folds internos não correspondem ao desenvolvimento.')
    grupos = np.asarray(grupos)
    def separar(a,b):
        if not set(a).isdisjoint(b):
            raise ValueError('SPU presente nas duas partições.')
    separar(grupos[treino],grupos[teste])
    folds = []
    for fold in range(1,6):
        ajuste = np.flatnonzero(interno.fold_validacao.ne(fold))
        validacao = np.flatnonzero(interno.fold_validacao.eq(fold))
        separar(grupos[treino][ajuste],grupos[treino][validacao])
        folds.append((ajuste,validacao))
    return treino,teste,folds
