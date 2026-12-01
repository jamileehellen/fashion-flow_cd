# Perguntas para a defesa de FashionFlow

**O que restou da ideia original?** A pergunta sobre a velocidade da moda e a circulação de referências. O método mudou após a orientação da professora. Escolhemos uma medida que o catálogo efetivamente registra, a avaliação acumulada de uma peça.

**Por que a base francesa? E por que cem?** A amostra francesa permite observar atributos e avaliações na mesma data, tem 3.157 peças do segmento e 43,71% de positivos. A planilha de evasão pertence ao exemplo autorizado a ser substituído. A base alternativa do Kaggle carece do campo necessário. Cem é uma convenção fixada na análise preliminar. Outra convenção definiria outro estudo.

**A idade torna a resposta óbvia?** Isolada, ela chega a 0,775 de F2 médio. Os atributos comerciais sozinhos chegam a 0,789 e o conjunto a 0,903. Há informação conjunta, mas a idade evidencia que estamos classificando interesse acumulado. Comparar itens na mesma faixa de tempo desde o lançamento seria uma próxima investigação.

**Podemos aumentar as cores para tornar uma peça popular?** A associação admite a direção inversa: uma loja pode adicionar cores depois que o produto ganha visibilidade. Não observamos a sequência das decisões. A queda de 0,116 de F2 na permutação mede dependência da floresta.

**Por que duas medianas diferentes para a classe alta?** São 510 dias no recorte completo e 519,5 no desenvolvimento. Para tomar decisões de modelagem usamos o desenvolvimento. A descrição retrospectiva do recorte completo atende à conferência dos números da auditoria.

**Qual a consequência da censura em 1.001?** A classe acima de cem permanece identificável. As 631 contagens censuradas impedem distinguir mil de várias dezenas de milhares de avaliações. Correlações com a contagem registrada também são afetadas.

**Por que usar SPU se há apenas vinte pares?** Identificadores de produto são únicos, mas as variantes do mesmo SPU podem compartilhar atributos e avaliações. Mesmo poucos pares justificam mantê-los juntos. O notebook verifica a interseção vazia no holdout e em cada fold.

**Como evitar vazamento?** Tiramos a contagem e a nota dos preditores, usamos data de coleta como referência para idade, e ajustamos imputação, escala e categorias aprendidas exclusivamente nas linhas de ajuste de cada fold. As 890 notas ausentes correspondem a produtos sem avaliações.

**Por que excluir preço original e por que dispensar PCA?** Preço atual, original e desconto têm relação aritmética até o arredondamento. Mantemos preço e desconto por sua interpretação. A codificação cria indicadores esparsos por categoria. A seleção de entradas atende à redução justificada e permite comparar idade e cores diretamente. Não se testou benefício adicional de PCA.

**O que o k altera?** Um k pequeno reage a vizinhos muito locais; um k maior suaviza a votação e pode misturar regiões. Foram testados 3, 5, 7, 11, 15 e 21. A melhor combinação foi 15, Manhattan e peso pela distância. No treino, o próprio ponto pode dominar o voto por estar a distância zero. F2 de treino 1,000 e de validação 0,823 sugerem memorização.

**Por que F2?** Buscamos alta cobertura na triagem. Para precisão P e recall R, F2 = 5PR/(4P+R). A escolha dá maior peso ao recall na média harmônica. Isso expressa uma preferência da equipe. Sem custos de revisão e de oportunidade conhecidos, não se pode converter o peso em dinheiro.

**Qual o custo observado dessa escolha?** Diante da MLP, a floresta localiza 13 positivos a mais e gera 16 indicações falsas adicionais. Diante da árvore, encontra 15 a mais e produz 11 falsos alertas adicionais. Uma equipe precisa decidir se tem capacidade para revisar esses alertas.

**Por que a maior AUC ou a maior acurácia não decidiu?** AUC resume a ordenação ao variar o limiar. Acurácia conta acertos de ambas as classes. A MLP liderou nessas duas métricas e a floresta liderou em F1 e F2. O KNN apresentou a maior precisão entre os quatro. Foram examinados os erros de cada modelo no ponto de decisão utilizado.

**Por que manter o baseline que indica tudo?** Uma medida com ênfase em recall poderia premiar uma regra trivial. Indicar todos atinge recall 1 e F2 0,782, mas revisaria os 367 negativos. A floresta chega a F2 0,900 e preserva 307 verdadeiros negativos.

**O que a busca desigual permite concluir?** Comparamos os melhores candidatos encontrados nas grades declaradas. Foram 24, 72, 72 e 18 configurações. Folds e métrica são iguais; custo, cobertura e sensibilidade ao ajuste variam. A MLP não teve as 36 combinações esgotadas. Aumentar o orçamento seria outro experimento de desenvolvimento.

**Um aviso da MLP significa previsão inválida?** O otimizador atingiu 500 iterações antes do critério de parada. O modelo continua produzindo escores, mas seu desempenho depende desse orçamento. O [registro individual](../results/tables/mlp_convergencia_por_ajuste.csv) contém iterações, avisos, parâmetros e a marca de configuração selecionada. A rede escolhida atingiu o limite nos cinco folds e no reajuste. No primeiro ajuste com aviso de outra configuração, o teste de sensibilidade no desenvolvimento elevou o teto de 500 para 1.000. O aviso persistiu e o F2 desse fold passou de 0,8275 para 0,8150. Esse caso não representa todos os candidatos.

**O teste repetido vale como nova validação?** É uma conferência computacional no mesmo holdout. Não reescolhemos atributos, parâmetros, arquitetura, modelo nem limiar a partir dele. A independência adicional viria de outra amostra ou captura posterior.

**O que falta para falar de tendências ou de vendas?** Coletas sucessivas com novas avaliações por intervalo, posição no catálogo e campanhas. Vendas exigiriam transações. A discussão sobre dupes exigiria vínculos entre peças de referência e reproduções. Esses são desdobramentos que preservam a pergunta cultural original.

**Quinze vizinhos foram sempre melhores?** O máximo individual foi 0,82318 com k=15, praticamente o mesmo que 0,82309 com k=21. A média entre métricas de distância e ponderações já estava perto de 0,819 a partir de k=11. O padrão mais nítido foi o ganho em relação à vizinhança de três.

**Cem é uma fronteira natural?** É uma convenção de interação acumulada, anterior à busca. No desenvolvimento, há 129 itens entre 50 e 99 e 144 entre 100 e 199. Isso dá exemplos próximos dos dois lados e ajuda a explicar por que uma peça com 99 e outra com 100 recebem rótulos diferentes.

**Mais iterações ajudaram a MLP escolhida?** Nos mesmos cinco folds, o F2 médio passou de 0,8672 para 0,8606 ao elevar o teto de 500 para 1.000. Cada ajuste continuou emitindo aviso. Isso descreve aquele orçamento e aquela configuração.
