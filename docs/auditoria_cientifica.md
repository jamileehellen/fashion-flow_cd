# FashionFlow — Auditoria científica e computacional

## Fontes, versão histórica e protocolo

A versão recebida foi preservada integralmente em `FashionFlow_antes_da_auditoria.zip`, na pasta superior do projeto, antes dos ajustes. O arquivo contém o notebook com saídas, os CSVs e os materiais de entrega de referência. O CSV bruto ficou fora dessa cópia. O SHA-256 da amostra francesa usada na reprodução é `791308f02f4d74740990447b03e0751510aef8fcf3e183fb430b72d375ef8d2a`.

A leitura das cinco páginas da atividade confirmou a permissão para trocar o tema e a exigência de justificar a escolha por contexto, erros e generalização. O ODP tem oito lâminas, usa tipografia Montserrat e Arial, preto suave (#1D1D1D), cinzas e fundo quase branco (#FAF9F7). Títulos grandes, margens largas, regras finas, folios e fotografias de óculos ligam o caso visual ao argumento sobre reprodução de estilos. A versão revista conserva essa linguagem, usa Georgia nos títulos e Arial nas legendas e incorpora o tom castanho da fotografia. As imagens de contexto vieram do ODP fornecido pela equipe. A procedência/licença externa dessas fotografias não consta do arquivo. Para publicar as fotografias em um portfólio, é preciso confirmar os direitos ou substituí-las por material autorizado.

Foram examinados os scripts, as tabelas e figuras, as saídas do notebook, as fontes dos documentos, DOCX, PPTX, README, dependências e dicionário. A seleção do país e do corte já havia considerado proporções gerais. O conjunto de teste foi consultado na entrega original. As novas análises comparativas reutilizam exclusivamente as partições de desenvolvimento. A reexecução do teste apenas reproduz a decisão anterior.

## Diagnóstico da primeira versão e intervenções

| Item | Constatação direta | Correção ou decisão |
|---|---|---|
| Conclusão | A última célula pedia preenchimento manual mesmo com os resultados gravados. | Conclusão escrita com comparação de erros e limites do desenho. |
| EDA | Havia distribuições e correlações, mas pouca leitura substantiva. O eixo de desconto indicava % para valores entre 0 e 0,8. | Desconto multiplicado por cem só nas figuras. Preço em €. Estatísticas exportadas em colunas com escopo explícito. |
| Português e identidade | Arquivos de defesa e roteiro continham interrogações dentro de palavras. A apresentação anterior usava fundo azul e concentrava-se na modelagem. | Textos refeitos em UTF-8. Relatório, README e slides retomam o caminho das referências culturais às avaliações acumuladas. |
| Regra de decisão | As buscas pontuavam com `predict`. O teste utilizava `probabilidade >= 0.5`, potencialmente diferente em empates. | Aplicada a regra nativa de cada estimador em ambas as fases, registrando contagem de empates e diferenças. ROC e AUC continuam usando escores contínuos. |
| Tempo de exposição | O alvo é contagem acumulada, mas o papel da idade não fora medido. | Três conjuntos de atributos e permutação por fold, com parâmetros da floresta principal fixados. |
| MLP | O JSON original registra 32 avisos. A contagem agregada não permitia rastrear parâmetros, folds ou o reajuste. | Instrumentação que conserva o ajuste original e associa cada aviso às 90 estimativas de validação e ao reajuste. |
| Dependências | Requisitos com limites inferiores e sem pacote do kernel. | Versões da execução e instruções para reconstituir o ambiente. |
| Saídas originais | A ordem numérica das dez células de código salvas era crescente. Atualizações parciais anteriores não provavam execução integral da versão revista. | Execução sequencial em kernel novo e comparação das tabelas com a cópia histórica. |

## Dados, atributos e partições

- O arquivo francês contém 10.000 linhas e 28 campos, sem duplicatas completas. O filtro feminino produz 3.157 linhas, 1.380 positivas e 1.777 negativas. Os IDs das linhas são distintos. Há 3.137 SPUs, incluindo vinte grupos de duas variantes, todos com rótulos consistentes dentro dos pares.
- Em 11 itens falta a data de criação. Nas datas disponíveis, a diferença até a captura é não negativa. A mediana utilizada na imputação é a da parcela de ajuste. As 890 notas ausentes pertencem a itens sem avaliações. O estoque binário é constante e o indicador de estoque falta em 1.715 linhas.
- Preço atual e desconto preservam a informação do preço de referência até arredondamento. O erro absoluto máximo entre o desconto registrado e a expressão calculada é inferior a 0,00005 na escala de proporção. Categorias hierárquicas e URLs de imagem foram deixadas de fora. Mantivemos extremos plausíveis e as categorias raras; categorias inéditas usam o comportamento documentado do codificador.
- O primeiro fold do particionador externo, com semente 42, fixa o teste. A prevalência é de 44,20% em desenvolvimento (1.117/2.527) e 41,75% em teste (263/630). Os cinco folds internos validam 505, 506, 505, 505 e 506 observações, respectivamente. A interseção de SPUs é vazia em cada divisão.
- São cinco variáveis numéricas e uma categórica. O ajuste sobre todo o desenvolvimento observa 137 categorias e gera 142 colunas. Em cada parcela interna de ajuste, a dimensão completa é 131, 138, 137, 133 e 136. A flutuação é esperada quando algumas categorias aparecem apenas em validação. A PCA não fez parte do desenho fixado. A seleção explícita preserva o significado comercial das entradas.

## Exposição, redundância e validade da medida

No treino, o intervalo interquartil de preço é €12,24–€22,58, mediana €15,99 e máximo €155,88. Aplicar uma regra de remoção automática eliminaria itens plausíveis. Entre classes, a idade tem medianas de 108 e 519,5 dias, e cores de 1 e 5. Os descontos medianos são 16,2% e 3,0%. A quantidade mediana de imagens muda de seis para cinco. A correlação com avaliações no treino é 0,644 para idade, 0,517 para cores, −0,166 para preço, −0,181 para desconto e −0,105 para imagens. Os números da revisão externa referem-se ao recorte completo e foram reproduzidos separadamente (0,639, 0,527, −0,180, −0,176 e −0,092). [Descrição por escopo](../results/tables/descricao_recortes.csv)

A floresta com seis atributos obteve F2 médio de 0,903, contra 0,775 com a idade e 0,789 com o restante. O modelo comercial recupera informação mesmo sem a data. O ganho de 0,114 com a adição da idade evidencia dependência de exposição. As três estimativas são condicionais à configuração já selecionada no desenvolvimento. Sua comparação é pareada pelos folds. [Resultados de cada cenário e fold](../results/tables/ablacao_idade_cv.csv)

As quedas médias de F2 por permutação são 0,2120 para idade, 0,1160 para cores, 0,0339 para desconto, 0,0188 para preço, 0,0124 para categoria e 0,0014 para imagens. Os desvios amostrais entre as cinco médias de fold são, respectivamente, 0,0393, 0,0276, 0,0121, 0,0063, 0,0048 e 0,0041. Os desvios descrevem variação e não são intervalos de confiança. A permutação foi aplicada às seis colunas originais em dados de validação, com dez repetições cada. A queda perto de zero de imagens tem magnitude menor que a variação entre folds. Correlações e mudanças de sortimento impedem inferir causalidade. [300 permutações registradas](../results/tables/permutacao_cv.csv)

## Modelo, orçamento e leitura do teste

A busca produziu 24 configurações de KNN, 72 de árvore, 72 de floresta e 18 das 36 possíveis de MLP. O critério e as partições comuns permitem comparar as configurações efetivamente avaliadas. Orçamento desigual e escolha dentre múltiplas configurações podem favorecer algumas famílias; o F2 do melhor candidato em CV também carrega viés de seleção. O teste histórico contextualiza essa seleção. O experimento não estimou variabilidade entre múltiplas coletas ou sementes.

O gap treino–validação é 0,177 no KNN, 0,020 na árvore, 0,018 na floresta e 0,063 na MLP. No KNN escolhido (Manhattan, k=15, distância), incluir o próprio exemplo na consulta de treino permite voto dominante a distância zero. A pontuação perfeita não é estimativa de generalização. As flutuações entre folds são maiores no KNN. Os indicadores não isolam subajuste da MLP: orçamento, convergência e composição dos folds também interferem.

O teste contém 367 negativos e 263 positivos. As quatro matrizes e os dois baselines somam 630 observações cada. A floresta reduz FN de 32 (MLP) para 19 e aumenta FP de 44 para 60. Sua precisão é menor que a do KNN e sua AUC é ligeiramente inferior à da MLP. Sua escolha é sustentada pelo F2 previamente definido, pela cobertura de 244 positivos e pelo contraste com F2 de 0,782 da regra “todos positivos”. A diferença de F2 entre validação e teste é 0,00371. AUC descreve ordenação e a diferença entre 0,950 e 0,947 não foi submetida a um teste de significância.

Os detalhes da reprodução e dos ajustes da rede estão no quadro final deste documento. [Convergência por ajuste](../results/tables/mlp_convergencia_por_ajuste.csv) · [Métricas completas](../results/tables/model_comparison_test.csv) · [Exigências do PDF](checklist_avaliacao.md)



## Conferência final e sensibilidade ao limite de iterações

O kernel novo executou **11 células de código em ordem**. O manifesto e os melhores parâmetros foram idênticos aos históricos. A diferença absoluta máxima foi zero nas métricas do teste, no resumo de CV e nas métricas por candidato e fold. As matrizes reproduziram as métricas de classe e a integral das coordenadas da ROC reproduziu as quatro AUCs. Nenhum modelo produziu probabilidade exatamente 0,5 no teste e nenhuma decisão mudou ao uniformizar a aplicação de `predict`. [Verificação numérica e hash da cópia histórica](../results/tables/verificacao_reproducao.json)

Foram **32 avisos em sete configurações**, contando 31 nos 90 ajustes dos folds e um no reajuste final. Os candidatos 3, 4, 8, 9, 12 e 13 tiveram aviso em todos os seus folds. O candidato 17 teve um. A configuração selecionada foi a 4 (tanh, 32 neurônios, α 0,01 e taxa 0,001). Os cinco ajustes de validação e o reajuste final chegaram a 500 iterações com aviso. O arquivo por ajuste identifica cada arquitetura, taxa, fold e número de iterações.

Como análise de sensibilidade, escolhemos o primeiro candidato/fold com aviso pela ordem da busca, sem consultar seu desempenho. Repetimos esse único ajuste de desenvolvimento com limite 500 e 1.000. No candidato 3, fold 1 (tanh, 64 neurônios, α 0,001, taxa 0,001), o F2 caiu de 0,8275 para 0,8150 e a AUC de 0,9374 para 0,9353. O aviso persistiu. Mais iterações não garantiram maior F2 nessa validação. A experiência não reabriu a escolha da MLP ou do modelo final. [Resultado pareado](../results/tables/mlp_sensibilidade_limite.csv) · [Script reproduzível](../src/sensibilidade_mlp.py)

As curvas também trocam de posição em faixas de interesse. A uma taxa de falsos positivos de no máximo 5%, os melhores recalls observados na ROC são 0,726 na MLP e 0,654 na floresta. Até 20%, são 0,932 e 0,954, respectivamente. Essa é uma leitura descritiva da curva histórica, sem ajuste de ponto de operação.

## Entrega acadêmica

O relatório final tem cinco páginas, incluindo capa e resumo. A apresentação tem 16 slides. Ambos os PDFs foram exportados dos editáveis no LibreOffice. Conferimos as páginas renderizadas, os textos dos slides, as tabelas e a presença dos parágrafos do relatório. A equipe figura como Jamile, Jaime e Joaquim. A duração de 10 a 12 minutos é uma proposta de ensaio.

## Revisão final de reprodutibilidade

O manifesto externo foi confrontado linha a linha com o primeiro split do scikit-learn 1.6.1 (semente 42). Os índices dos cinco folds internos foram recuperados no mesmo ambiente, na ordem histórica do desenvolvimento. O notebook agora lê os dois manifestos, confere seus hashes e o hash do CSV e exige a versão 1.6.1 antes de ajustar estimadores. A divergência 2.525/632 em 1.8.0 provém da verificação externa relatada pela equipe. O holdout adotado continua com 2.527/630. O CSV da avaliação histórica tem SHA-256 `b380e767a0fb85397a54b3a9b943140ec90e8a09431e976ace2e48e8ae16f5ee`.

Na última revisão foram reexecutadas as células iniciais de leitura, partição e EDA. A comparação de hiperparâmetros usa os 186 registros da busca preservada. O único treinamento adicional foi o contraste da MLP selecionada: 500 e 1.000 iterações em cinco folds de desenvolvimento, com verificação do F2 original de cada fold. A média caiu de 0,8672 para 0,8606 e todos os dez ajustes atingiram o teto com aviso. A interpretação é condicional à arquitetura e às sementes usadas. [Resultado por fold](../results/tables/mlp_selecionada_limite_cv.csv).

A conferência final incluiu a reconstrução das métricas com as matrizes e as curvas salvas, a simulação de versão divergente e a alteração de uma cópia temporária do manifesto. As duas condições interromperam o fluxo antes de qualquer ajuste. Os textos do DOCX e do PPTX foram confrontados com os PDFs. As cinco páginas do relatório e cada um dos 16 slides foram inspecionados após a exportação. O banner é uma ilustração vetorial original. As duas fotografias foram identificadas por correspondência de conteúdo com o ODP fornecido, que não contém comprovação de licença externa.
