# FashionFlow: classificação da popularidade de produtos de fast fashion
### Vestuário feminino SHEIN — mercado francês
**UECE · Ciência da Computação · Ciência de Dados · Projeto de Modelos Supervisionados e Avaliação**

## 1. Problema e variável-alvo
O estudo classifica produtos do recorte francês de vestuário feminino segundo um limiar operacional de popularidade: `alta_popularidade = 1` quando `review_count >= 100`. O número de avaliações é um indicador indireto de popularidade, não representa vendas ou demanda. A amostra é transversal; o projeto não prevê tendências futuras.

## 2. Amostragem, atributos e validação
A amostra selecionada contém 3.157 produtos Women Apparel: 1.380 positivos (43,71%) e 1.777 negativos (56,29%). A amostra francesa veio de um snapshot de 10/11/2026 e foi selecionada após comparar as proporções por país; a auditoria e a base alternativa estão documentadas em `references/dataset_selection.md`.
O teste corresponde a um fold de `StratifiedGroupKFold` com cinco folds (630 linhas; 263 positivas). Os demais quatro folds formam o treino (2.527 linhas). Validação cruzada interna também usa cinco folds agrupados. Em todas as partições, variantes do mesmo `spu` ficam juntas. A validação é estratificada para manter a proporção das classes. As transformações são ajustadas dentro dos pipelines/folds.
Preditores: preço, desconto percentual, número de cores, número de imagens, idade do produto em dias e categoria. Foram excluídos `review_count` (define o alvo), `rating` (informação pós-interação), `spu`/IDs/URLs, campos de estoque não informativos ou censurados, e variáveis de preço redundantes. `original_price` não entrou porque o desconto é derivado de `price` e `original_price`.

## 3. Modelos e critério de seleção
Foram comparados KNN, Árvore de Decisão, Random Forest e MLP. F2-score médio foi definido previamente como métrica principal de seleção: ele atribui maior peso ao recall por priorizar a identificação de produtos populares. Essa prioridade é uma hipótese analítica, pois a base não contém custos financeiros de falsos negativos e falsos positivos. Threshold 0,5 foi mantido. A MLP foi buscada com 18 combinações reprodutíveis de 36 devido ao tempo de execução da grade completa; os demais modelos usaram GridSearch. Todos os candidatos estão em `results/tables/hyperparameter_search.csv`.

### Validação cruzada — melhor configuração por modelo
| Modelo | F2 médio ± DP | Recall médio ± DP | Precisão média | F1 médio | AUC média | F2 treino médio |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.903 ± 0.019 | 0.923 ± 0.026 | 0.834 | 0.876 | 0.953 | 0.921 |
| Árvore de Decisão | 0.871 ± 0.017 | 0.871 ± 0.019 | 0.868 | 0.870 | 0.946 | 0.891 |
| MLP | 0.867 ± 0.018 | 0.864 ± 0.019 | 0.880 | 0.872 | 0.953 | 0.931 |
| KNN | 0.823 ± 0.037 | 0.811 ± 0.042 | 0.879 | 0.843 | 0.945 | 1.000 |

**Hiperparâmetros escolhidos:**
- KNN: `metric` = `manhattan`, `n_neighbors` = `15`, `weights` = `distance`
- Árvore de Decisão: `criterion` = `entropy`, `max_depth` = `5`, `min_samples_leaf` = `10`, `min_samples_split` = `2`
- Random Forest: `class_weight` = `balanced`, `max_depth` = `10`, `max_features` = `sqrt`, `min_samples_leaf` = `5`, `n_estimators` = `100`
- MLP: `learning_rate_init` = `0.001`, `hidden_layer_sizes` = `(32,)`, `alpha` = `0.01`, `activation` = `tanh`

## 4. Avaliação no teste reservado
| Modelo | Acurácia | Precisão | Recall | F1 | F2 | AUC | Especificidade | FN | FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.875 | 0.803 | 0.928 | 0.861 | 0.900 | 0.947 | 0.837 | 19 | 60 |
| MLP | 0.879 | 0.840 | 0.878 | 0.859 | 0.870 | 0.950 | 0.880 | 32 | 44 |
| Árvore de Decisão | 0.868 | 0.824 | 0.871 | 0.847 | 0.861 | 0.933 | 0.866 | 34 | 49 |
| KNN | 0.865 | 0.859 | 0.810 | 0.834 | 0.819 | 0.938 | 0.905 | 50 | 35 |

A seleção pela validação cruzada escolheu **Random Forest** (F2 CV 0.903 ± 0.019). No teste, esse modelo obteve acurácia 87.5%, precisão 80.3%, recall 92.8%, F1 86.1%, F2 90.0% e AUC 0.947. A matriz de confusão tem TN=307, FP=60, FN=19, TP=244.
A maior acurácia no teste foi de **MLP** (87.9%); a maior AUC foi de **MLP** (0.950). Assim, o modelo de maior acurácia não é automaticamente o melhor em todos os critérios. O Random Forest teve maior F2 e recall no teste: 90.0% e 92.8%, com 19 falsos negativos e 60 falsos positivos. A Árvore teve recall 87.1%, 34 FN e 49 FP: reduzir FN aumentou FP no RF.
O baseline `DummyClassifier` prevê a classe majoritária, tem acurácia de 58,3% e recall zero. O baseline “todos positivos” alcança recall 100% e F2 de 0,782, mas especificidade zero e 367 falsos positivos. O Random Forest supera o baseline de todos positivos em F2 (0,900), mostrando ganho que não vem apenas de marcar todos como populares.

## 5. Overfitting, estabilidade e decisão
O Random Forest teve diferença F2 treino-CV de 0.018; o notebook apresenta os gaps para cada família. KNN mostra gap de treino alto e merece atenção a overfitting. Os desvios e valores por fold estão exportados em `model_comparison_cv.csv`.
A MLP teve 32 avisos de não convergência na busca serial; as mensagens ficam em `convergence_warnings.json`. O limite de 500 iterações foi atingido nos ajustes sinalizados. Esse comportamento é considerado na interpretação; não se afirma que MLP convergiu em todas as configurações.
Pelo critério previamente definido, **Random Forest** é o candidato final. No holdout seu F2 foi 0.900, em linha com o F2 CV 0.903. O resultado descreve este recorte e esta partição, sem garantir desempenho futuro.

## 6. Limitações e próximos passos
- `review_count` é proxy de popularidade, não medida direta de vendas; 1.001 significa 1.000 ou mais, limitando a análise da contagem exata acima desse ponto.
- Produtos antigos tiveram mais oportunidade de acumular avaliações; preço e desconto podem ter mudado depois de interações.
- Snapshot transversal, sem histórico temporal: não valida previsão futura ou tendência de moda.
- Recorte apenas de Women Apparel na França; não generalizar automaticamente para outros países/categorias.
- Custos financeiros de FP/FN, calibração e capacidade de ação comercial não estão na base.
- Próximos passos: nova coleta longitudinal, validação temporal, revisão de custos com negócio, calibração do threshold no treino e reavaliação independente.

## Fonte e condições de uso
Votiakov, Andrii. *SHEIN Product Catalogue: Free Samples for the US, UK, Germany and France (10,000 products each)*, versão 2026.11, Cartpie. https://github.com/votiakov/shein-dataset. O autor permite avaliação/pesquisa com atribuição; o dataset bruto não deve ser revendido ou redistribuído. O arquivo bruto foi excluído dos artefatos finais.

## Artefatos de evidência
Notebook: `notebooks/FashionFlow.ipynb`. Métricas: `results/tables/model_comparison_cv.csv` e `model_comparison_test.csv`. Matrizes: `results/figures/matrizes_confusao_teste.png`. ROC: `results/figures/curvas_roc_teste.png`. Hiperparâmetros: `results/tables/selected_hyperparameters.csv` e `hyperparameter_search.csv`.
