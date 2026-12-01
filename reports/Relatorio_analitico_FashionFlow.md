# FashionFlow — Da volatilidade à evidência.

Universidade Estadual do Ceará · Centro de Ciência e Tecnologia · Ciência da Computação · Ciência de Dados · Professora Ana Luiza Bessa de P. Barros

Popularidade observada no catálogo de vestuário feminino da SHEIN na França

Jamile, Jaime e Joaquim  ·  2026

### Resumo

Uma referência de moda pode circular depressa, enquanto os registros de interesse por um produto crescem durante meses. Investigamos essa diferença em 3.157 itens de vestuário feminino. A Random Forest obteve o maior F2 médio em validação agrupada (0,903) e identificou 244 de 263 itens populares no teste. Isolada, a idade já produz F2 de 0,775. Os atributos comerciais acrescentam informação, mas a relevância do tempo limita interpretações sobre atratividade ou interesse recente.

## Introdução e contextualização

A velocidade virou o problema. Redes sociais, referências de luxo e versões acessíveis da mesma estética motivaram o FashionFlow. No fast fashion, rapidez de resposta e decisões de design se articulam diante de demanda incerta (Cachon e Swinney, 2011). A orientação da disciplina deslocou a proposta inicial de agentes para uma pergunta que o catálogo permite investigar: quais características distinguem as peças que acumularam muitas avaliações?

## 1. Problema e variável-alvo

O objetivo geral é comparar quatro classificadores quanto à capacidade de identificar os itens que acumularam pelo menos cem avaliações e investigar quanto dessa classificação depende do tempo de exposição e dos atributos comerciais.

Cada linha descreve uma oferta observada na França em 10 de novembro de 2026. Definimos alta popularidade como pelo menos 100 avaliações. A regra identifica 1.380 itens, ou 43,71% da amostra. Os 1.777 restantes formam a classe menor. Uma avaliação pressupõe participação do consumidor. Vendas, alcance e exposição a campanhas permanecem desconhecidos. A referência para o rótulo é acumulada e o código 1.001 reúne todas as contagens de mil ou mais.

Cem avaliações definem um patamar legível de interação acumulada, abaixo da censura da fonte. No desenvolvimento, 717 itens têm zero avaliações, 564 têm de 1 a 49, 129 têm de 50 a 99, 144 têm de 100 a 199 e 973 têm 200 ou mais. O corte conserva 1.410 exemplos abaixo e 1.117 acima ou no limiar. As faixas dão contexto à convenção definida previamente. Não foi feita uma busca de limiar por desempenho.

## 2. Amostragem e validação

Das 10.000 linhas francesas da Cartpie, 3.157 pertencem a Women Apparel. A alternativa do Kaggle oferece preços e descrições, mas carece de contagem de avaliações. O recorte francês reúne um segmento reconhecível e a distribuição mais próxima do equilíbrio entre os quatro países examinados. Como a seleção preliminar considerou essas proporções, os resultados são condicionais a esse mercado.

Com semente 42, o primeiro de cinco folds estratificados por grupo tornou-se o teste (630 itens). Nos outros 2.527, cinco folds internos compartilhados orientaram a busca. O SPU manteve juntas as variantes de 20 produtos com duas linhas cada. Houve zero grupos em comum nos dois lados de cada partição. Imputação mediana, padronização e codificação de categoria foram ajustadas apenas na parcela de treino de cada fold.

Como a escolha do melhor entre muitos candidatos pode favorecer resultados fortuitos da validação, a busca foi restrita ao desenvolvimento (Cawley e Talbot, 2010). O manifesto histórico fixa o holdout e a validação de cada produto nos cinco folds.

### Leitura do catálogo

Nos itens de desenvolvimento, os preços centrais (quartis) vão de €12,24 a €22,58, com máximo de €155,88. Nas classes menor e alta, as medianas de desconto são 16,2% e 3,0%, as de cores são 1 e 5, e as de imagens, 6 e 5. Entre as categorias frequentes, camisetas têm 22,3% de positivos (440 itens) e moletons 10,9% (165). Mistura de categorias, decisões comerciais posteriores e tempo em catálogo podem explicar parte dessas diferenças.

Na descrição retrospectiva da amostra completa, a correlação de Pearson com avaliações é 0,639 para idade, 0,527 para cores, −0,180 para preço, −0,176 para desconto e −0,092 para imagens. A idade mediana passa de 108 para 510 dias entre as classes. No treino são 108 e 519,5 dias. A censura reduz a informação sobre os itens mais avaliados.

## 3. Modelos e hiperparâmetros

As seis entradas foram preço atual, desconto, número de cores, número de imagens, idade e categoria. O preço original é redundante com preço e desconto, salvo arredondamento. A idade tem 11 ausências no recorte. A nota média denunciaria indiretamente a ausência de avaliações. IDs, estoque constante e a própria contagem também foram excluídos. A codificação de 137 categorias do desenvolvimento gera 142 colunas incluindo os cinco atributos numéricos. Preservar as entradas facilita investigar o papel da exposição e dispensa uma projeção por PCA neste desenho.

**Tabela 1. Busca e generalização no desenvolvimento**

| Família (n) | Configuração final | F2 treino | F2 CV ± DP |
| --- | --- | --- | --- |
| KNN (24) | k 15, Manhattan, distância | 1,000 | 0,823 ± 0,037 |
| Árvore de Decisão (72) | entropia, prof. 5, divisão 2, folha 10 | 0,891 | 0,871 ± 0,017 |
| Random Forest (72) | 100 árvores, prof. 10, folha 5, sqrt, balanced | 0,921 | 0,903 ± 0,019 |
| MLP (18) | 32 neurônios, tanh, α 0,01, taxa 0,001 | 0,931 | 0,867 ± 0,018 |

Nas grades completas, a média de F2 entre configurações do KNN subiu de 0,793 com k=3 para 0,819 com k=11 e chegou a 0,820 com k=21. A árvore atingiu 0,868 com profundidade 5, contra 0,847 com 3 e 0,853 sem limite. Na floresta de 100 árvores, aprofundar de 5 para 10 elevou a média de 0,821 para 0,860. Duplicar o número de árvores, mantendo os demais parâmetros vencedores, reduziu F2 de 0,9034 para 0,9001.

A MLP amostrou 18 de 36 configurações por custo. Com 32 neurônios, tanh e α=0,01, elevar a taxa de aprendizado de 0,001 para 0,01 fez os avisos passarem de cinco para zero nos folds, enquanto o F2 caiu de 0,867 para 0,841. A parada do otimizador e a qualidade da regra de classificação são critérios distintos.

A MLP emitiu 32 avisos no limite de 500 iterações. Entre os cinco folds da configuração escolhida, 5 alcançaram o limite com aviso. O reajuste usou 500 iterações e também emitiu aviso. Os resultados descrevem a rede sob esse orçamento. Na configuração selecionada, elevar o teto para 1.000 nos mesmos cinco folds manteve os cinco avisos. O F2 médio passou de 0,8672 para 0,8606 e a AUC de 0,9529 para 0,9512. Mantivemos a avaliação histórica com 500 iterações.

### O quanto a floresta depende do tempo?

Com parâmetros fixos e os mesmos folds, o F2 médio foi 0,775 só com a idade, 0,789 só com os atributos comerciais e 0,903 combinando ambos. Retirar a idade custa 0,114 de F2. O modelo combina exposição e informação comercial. A comparação é condicional aos parâmetros escolhidos para as seis entradas.

Em cada validação, embaralhamos dez vezes uma coluna por vez. As quedas médias de F2 foram 0,212 (idade), 0,116 (cores), 0,034 (desconto), 0,019 (preço), 0,012 (categoria) e 0,001 (imagens). A troca enfraquece a informação usada pela floresta. Atributos correlacionados podem compensar uns aos outros, e o embaralhamento pode criar combinações raras. Esses valores não estimam efeitos causais.

## 4. Avaliação dos modelos

F₂ = 5PR / (4P + R), em que P é a precisão e R é a sensibilidade. Na triagem, deixar uma peça popular fora da lista impede sua revisão. Por isso escolhemos, antes do teste, dar à sensibilidade peso quatro na média harmônica, mantendo a precisão no critério.

Acurácia mede acertos entre todos os produtos. Precisão mede o aproveitamento da lista indicada e recall a cobertura dos itens populares. F1 equilibra precisão e recall.

**Tabela 2. Desempenho no teste histórico (n = 630)**

| Modelo | Acur. | Precisão | Sensib. | F1 | F2 | AUC | FN | FP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KNN | 0,865 | 0,859 | 0,810 | 0,834 | 0,819 | 0,938 | 50 | 35 |
| Árvore de Decisão | 0,868 | 0,824 | 0,871 | 0,847 | 0,861 | 0,933 | 34 | 49 |
| Random Forest | 0,875 | 0,803 | 0,928 | 0,861 | 0,900 | 0,947 | 19 | 60 |
| MLP | 0,879 | 0,840 | 0,878 | 0,859 | 0,870 | 0,950 | 32 | 44 |
| Dummy majoritária | 0,583 | 0,000 | 0,000 | 0,000 | 0,000 | 0,500 | 263 | 0 |
| Todos positivos | 0,417 | 0,417 | 1,000 | 0,589 | 0,782 | 0,500 | 0 | 367 |

O KNN lidera em precisão entre os quatro modelos, enquanto a MLP lidera em acurácia e AUC. A floresta tem maior recall, F1 e F2. A regra majoritária acerta 58,3% ao classificar tudo como menor. Indicar todos dá recall 1, mas produz 367 alertas falsos e F2 de 0,782.

![Figura 1. Matrizes no teste. Linhas representam a classe real e colunas a prevista. Fonte: cálculos da equipe sobre a amostra Cartpie.](../results/figures/matrizes_relatorio.png)

Figura 1. Matrizes no teste. Linhas representam a classe real e colunas a prevista. Fonte: cálculos da equipe sobre a amostra Cartpie.

Na floresta, os 307 verdadeiros negativos e 244 positivos corretos convivem com 60 alertas falsos e 19 populares perdidos. Ela encontra 15 populares a mais do que a árvore, ao preço de 11 alertas falsos adicionais. Em relação à MLP, os totais correspondentes são 13 e 16.

## 5. Discussão e escolha do modelo final

A Random Forest foi escolhida no desenvolvimento (F2 0,903). O teste apresentou F2 0,900, diferença de aproximadamente 0,004 a partir dos valores sem arredondamento. A estabilidade é compatível com generalização dentro da mesma captura. No KNN ponderado, o próprio exemplo de treino está a distância zero. O F2 de treino de 1,000 cai para 0,823 em validação, um sinal de memorização. A diferença é menor para árvore (0,020), floresta (0,018) e MLP (0,063).

![Figura 2. ROC no teste. AUC resume a ordenação dos escores ao percorrer os limiares. Fonte: cálculos da equipe.](../results/figures/roc_relatorio.png)

Figura 2. ROC no teste. AUC resume a ordenação dos escores ao percorrer os limiares. Fonte: cálculos da equipe.

A ROC confronta sensibilidade e taxa de falsos positivos. Uma AUC de 0,950 para a MLP e 0,947 para a floresta indica boa ordenação nas duas. A MLP lidera em AUC, enquanto a floresta recupera mais populares no ponto de decisão adotado.

## 6. Limitações e próximos passos

Avaliações refletem exposição acumulada, participação seletiva e permanência no catálogo. Cores, preços e descontos podem ser respostas comerciais à popularidade. O estudo observa uma captura e uma categoria. A repetição do teste já conhecido verifica reprodutibilidade. Uma avaliação externa requer outra captura ou mercado. Coletas seriadas permitiriam comparar novas avaliações em janelas iguais desde o lançamento. Dados de impressões, vendas e campanhas ajudariam a distinguir alcance de interesse.

### Conclusão

O FashionFlow nasceu de uma pergunta sobre a velocidade com que a moda circula. Nesta captura, a floresta identificou 244 dos 263 itens populares, com 60 alertas falsos. Idade e variedade de cores foram os sinais mais informativos em validação. A popularidade observada combina características comerciais e tempo de exposição. Medir uma tendência crescente exigiria observar quanto cada peça ganha de avaliações entre datas sucessivas.

### Referências

Cachon, G. P.; Swinney, R. (2011). The Value of Fast Fashion. Management Science, 57(4), 778–795. https://doi.org/10.1287/mnsc.1100.1303

Votiakov, A. / Cartpie (2026.11). SHEIN Product Catalogue. https://github.com/votiakov/shein-dataset

Cawley, G. C. e Talbot, N. L. C. (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. JMLR, 11, 2079–2107. https://www.jmlr.org/papers/v11/cawley10a.html

Scikit-learn. Model evaluation e Permutation feature importance. https://scikit-learn.org/stable/modules/model_evaluation.html · https://scikit-learn.org/stable/modules/permutation_importance.html
