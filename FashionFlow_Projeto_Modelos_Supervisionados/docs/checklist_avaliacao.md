# Checklist da atividade e evid?ncias

| Crit?rio | Evid?ncia no projeto | Estado |
|---|---|---|
| Problema, hip?tese e alvo operacional | Relat?rio, se??o 1; introdu??o do notebook | Conclu?do |
| Auditoria e justificativa do conjunto de dados | `references/dataset_selection.md`; notebook, se??es 1?3 | Conclu?do |
| Holdout separado antes da modelagem e manifesto | `results/tables/split_manifest.csv`; notebook, se??o 4 | Conclu?do |
| Valida??o cruzada estratificada e agrupada por `spu` | `StratifiedGroupKFold`, asserts e m?tricas por fold | Conclu?do |
| EDA sem uso do teste | Notebook, se??o 5; figuras em `results/figures/eda_*_treino.png` | Conclu?do |
| Quatro modelos obrigat?rios e pr?-processamento em pipeline | Notebook, se??es 6?8 | Conclu?do |
| Busca de hiperpar?metros reprodut?vel | `hyperparameter_search.csv`; `selected_hyperparameters.csv` | Conclu?do |
| Baselines e m?tricas relevantes | Tabelas CV e teste; notebook, se??es 9?11 | Conclu?do |
| Curvas ROC e matrizes de confus?o | `curvas_roc_teste.png`; `matrizes_confusao_teste.png` | Conclu?do |
| Trade-off de FP/FN, estabilidade e sobreajuste | Relat?rio, se??es 4?6; CV por fold | Conclu?do |
| Limita??es, validade e pr?ximos passos | Relat?rio, se??o 6; notebook, conclus?o | Conclu?do |
| Relat?rio e apresenta??o coerentes com resultados | `reports/`; `presentation/` | Conclu?do |
| Perguntas de defesa respondidas | `docs/perguntas_defesa.md` | Conclu?do |
| Fonte, atribui??o e condi??es de uso | `references/dataset_selection.md`; `references/CITATION.cff` | Conclu?do; bruto n?o inclu?do |
| Reprodutibilidade e instru??es de execu??o | `README.md`; `requirements.txt`; `src/prepare_data.py` | Conclu?do |

**Ponto a declarar na apresenta??o:** a classe popularidade ? definida por avalia??es acumuladas (com contagem limitada no topo), e o estudo ? transversal. O resultado n?o prev? vendas nem tend?ncias futuras.
