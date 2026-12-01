# Matriz de rastreabilidade da atividade

Referência primária: **Projeto de Modelos Supervisionados e Avaliação**, professora Ana Luiza Bessa de P. Barros, UECE, cinco páginas. As páginas 1 e 3 autorizam e contextualizam o tema alternativo. A descrição do arquivo de evasão nas páginas 3–4 pertence ao exemplo original. Aplicamos sua lógica de excluir identificadores aos IDs e SPUs do catálogo.

| Natureza | Exigência e localização no PDF | Onde conferir a implementação e a interpretação |
|---|---|---|
| Obrigatória | Tema coerente e resposta à pergunta central com mais de uma métrica (§§1–2, pp. 1–2; §§7, 12, pp. 3 e 5) | [Notebook, abertura e §11](../notebooks/FashionFlow.ipynb), [relatório, §§1 e 5](../reports/Relatorio_analitico_FashionFlow.pdf) |
| Obrigatória | Construir, ajustar e comparar KNN, árvore, ensemble e MLP (§3, pp. 1–2) | Notebook §§6–8; relatório §§3–4; [configurações testadas](../results/tables/hyperparameter_search.csv) |
| Obrigatória | Separar treino e teste, restringir ajuste e escolha ao treino (§§3, 7, 11, pp. 2–4) | Notebook §§4, 7–8; relatório §2; [manifesto do holdout](../results/tables/split_manifest.csv) |
| Obrigatória | K-fold interno e condições comparáveis (§§3, 7, 11) | Notebook §4 e §§6–7, asserções de disjunção; cinco colunas por métrica na [tabela de CV](../results/tables/model_comparison_cv.csv) |
| Obrigatória | Notebook executável de preparação, treinamento, ajuste, validação e avaliação (§5, p. 2) | [Notebook executado](../notebooks/FashionFlow.ipynb), [dependências](../requirements.txt) e [instruções](../README.md) |
| Obrigatória | Relatório curto com comparação e escolha fundamentada (§5, p. 2) | [Relatório PDF](../reports/Relatorio_analitico_FashionFlow.pdf) e [editável](../reports/Relatorio_analitico_FashionFlow.docx) |
| Sugerida no PDF, adotada | Seis seções centrais (§6, p. 3) | §§1–6 do relatório, entre introdução e conclusão |
| Obrigatória | Tabela com acurácia, precisão, recall, F1 e AUC (§5, p. 2; §§10–11, p. 4) | Relatório tabela 2; notebook §8; [CSV com F2, especificidade e contagens](../results/tables/model_comparison_test.csv) |
| Obrigatória | Matrizes do final e dos principais modelos, erros contextualizados (§§3, 5, 7, 10–11) | Relatório figura 1 e §§4–5; notebook §§8–9; [seis matrizes](../results/figures/matrizes_confusao_teste.png) |
| Obrigatória | Curvas ROC e AUC (§§3, 5, 10–11, pp. 2–5) | Relatório figura 2; notebook §9; [pontos da ROC](../results/tables/roc_teste.csv) |
| Obrigatória | Principais hiperparâmetros avaliados e escolhidos (§5, p. 3) | Notebook §§6–7; relatório tabela 1; [seleção final](../results/tables/selected_hyperparameters.csv) |
| Obrigatória | Trade-off precisão/recall, escolha contextual e generalização (§§2, 7, 11–12) | Relatório §§4–6; notebook §§10–11; slides 10–16 |
| Obrigatória | Vantagens, limitações e clareza dos materiais (§§3, 5, 11–12) | Relatório §§3–6, roteiro e notebook; [auditoria](auditoria_cientifica.md) |
| Orientadora | Estratificação, efeito de k, profundidade, configurações MLP, árvore × ensemble, acurácia × AUC, estabilidade e overfitting (§4, p. 2) | Notebook §§4, 6–11; relatório §§2–5; [perguntas de defesa](perguntas_defesa.md) |
| Complementar | F2, dois baselines, controle por SPU, EDA de exposição e importância | Notebook §§3–8; [ablação](../results/tables/ablacao_idade_cv.csv), [permutações](../results/tables/permutacao_cv.csv) |
| Complementar | Auditoria de empates, convergência e limites do orçamento | [Empates por modelo](../results/tables/auditoria_empates.csv), [ajustes da MLP](../results/tables/mlp_convergencia_por_ajuste.csv) |
| Complementar | Identidade editorial, oito tópicos do ODP retomados, autoria e preparação oral | [Slides editáveis](../presentation/FashionFlow_apresentacao.pptx), [roteiro](../presentation/Roteiro_apresentacao.md), [defesa](perguntas_defesa.md) |

A apresentação usa o tema substituto permitido no §1 do PDF. As referências a clientes, 90 dias, 900 registros e 21 campos descrevem o exercício de evasão; suas quantidades não se aplicam ao recorte de moda.

### Evidências da revisão final

| Natureza | Questão da atividade | Evidência |
|---|---|---|
| Orientadora (§4) | Efeito de k, profundidade, número de árvores e configurações da rede | Notebook §7, “O que mudou ao variar os hiperparâmetros?”, relatório §3 e [busca original](../results/tables/hyperparameter_search.csv). As comparações usam F2 nos folds internos. |
| Obrigatória (§§1, 5–6) | Definição e justificativa do alvo | Relatório §1, notebook §5 e [oito faixas exclusivamente no desenvolvimento](../results/tables/faixas_avaliacoes_desenvolvimento.csv). |
| Obrigatória (§§3, 7) | Reproduzir a separação e preservar o teste | Notebook §§1 e 4, [verificação de integridade](../src/particoes.py), [índices do holdout](../results/tables/split_manifest.csv) e [folds de validação por linha](../results/tables/folds_internos.csv). |
| Complementar | Sensibilidade da MLP selecionada ao orçamento | [Comparação pareada de 500 e 1.000 iterações](../results/tables/mlp_selecionada_limite_cv.csv), nos cinco folds do desenvolvimento. |
| Complementar | Apoio visual à comunicação dos limites e métodos | Slides 3 e 8, [roteiro](../presentation/Roteiro_apresentacao.md) e [banner original](../presentation/visuais/fashionflow_banner.svg). |
