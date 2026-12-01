# FashionFlow — Da volatilidade à evidência.

![Banner autoral do FashionFlow em forma de molde de vestuário](presentation/visuais/fashionflow_banner.svg)

**A velocidade virou o problema.** Uma armação de óculos aparece em uma coleção de luxo, circula pelas redes sociais e reaparece em versões acessíveis. O desenho pode chegar ao varejo antes que se compreenda quem se interessou por ele, por quanto tempo e por quê. Foi dessa observação sobre referências, *dupes* e consumo que nasceu o FashionFlow. A resposta rápida à demanda e o desenho de produtos são duas dimensões estudadas na economia do fast fashion. [Cachon e Swinney, 2011](https://doi.org/10.1287/mnsc.1100.1303)

A primeira proposta da equipe envolvia agentes de inteligência artificial. A orientação da disciplina nos levou a escolher uma medida observável e perguntar o que ela permite inferir. Uma avaliação é um vestígio de interação. Mil avaliações em uma peça antiga e cem numa peça recém-lançada contam histórias diferentes. Uma fotografia do catálogo registra o total acumulado em cada uma.

**Nossa pergunta** é qual modelo consegue identificar os produtos que já chegaram a 100 avaliações, considerando tanto os populares que passam despercebidos quanto as indicações equivocadas. Investigamos três questões: como as classes diferem, quanto o tempo em catálogo contribui para distingui-las e qual algoritmo atende melhor à prioridade de recuperar itens populares.

[Relatório analítico em PDF](reports/Relatorio_analitico_FashionFlow.pdf) · [Apresentação em PDF](presentation/FashionFlow_apresentacao.pdf) · [Notebook com resultados](notebooks/FashionFlow.ipynb)

## O catálogo como laboratório

A [amostra da Cartpie](https://github.com/votiakov/shein-dataset) contém 10.000 registros franceses de 10 de novembro de 2026. Selecionamos os **3.157 produtos** de vestuário feminino (`top_category == "Women Apparel"`). Entre os quatro países examinados, a França combinou volume e classes relativamente próximas em tamanho. A base alternativa do Kaggle tinha 111.189 registros e carecia da contagem de avaliações necessária à pergunta. [Comparação das fontes](references/dataset_selection.md)

A classe positiva contém **1.380 itens com pelo menos 100 avaliações** (43,71%). Os outros 1.777 pertencem à classe menor. Cem é uma convenção do estudo. A fonte registra mil ou mais avaliações com o código 1.001, presente em 631 linhas. O corte de cem continua identificável mesmo quando a contagem no extremo superior é desconhecida.

No desenvolvimento, 717 itens não receberam avaliações, 693 receberam de 1 a 99 e 1.117 chegaram a cem ou mais. O corte é legível, anterior à modelagem e inferior ao teto de contagem da fonte. [Distribuição por oito faixas](results/tables/faixas_avaliacoes_desenvolvimento.csv)

## Do registro ao experimento

1. Auditamos integridade, ausências e variantes. Cada ID identifica uma linha. Vinte SPUs agrupam duas variantes cada.
2. Reservamos um dos cinco folds estratificados por SPU para teste. Restaram 2.527 itens de desenvolvimento, com outros cinco folds internos. O teste reúne 630 itens, dos quais 263 positivos.
3. Representamos cada peça por preço, desconto, categoria, cores, imagens e idade. Ajustamos mediana, padronização e codificação da categoria dentro de cada fold. O ajuste no desenvolvimento transforma seis entradas em 142 colunas. As 890 notas ausentes pertencem a itens sem avaliações, por isso a nota revelaria informação sobre o alvo.
4. Comparamos KNN, Árvore de Decisão, Random Forest e MLP nos mesmos folds. A seleção usa F2 médio. Acurácia, precisão, recall, F1, AUC, dispersão entre folds e tipos de erro informam a interpretação.
5. Com a configuração da floresta fixada, repetimos o ajuste por fold usando só idade, só atributos comerciais e as seis entradas. Medimos também a queda de F2 ao permutar cada atributo na validação.

## O que se observa no desenvolvimento

Na classe menor, a peça mediana tem **108 dias** e uma cor. Na classe alta, **519,5 dias** e cinco cores. O preço mediano cai de €16,50 para €15,08, o desconto de 16,2% para 3,0% e a quantidade de imagens de seis para cinco. Metade dos preços está entre €12,24 e €22,58. A cauda chega a €155,88, um valor plausível que foi preservado. Das 440 camisetas, 22,3% atingem o limiar. Nos 165 moletons, a proporção é 10,9%. Essas taxas misturam categoria, exposição e composição do catálogo.

![Distribuições de avaliações, preço em euros, desconto em porcentagem, idade, cores e imagens no treino](results/figures/eda_distribuicoes_treino.png)

A concentração à direita no painel das avaliações inclui o agrupamento de mil ou mais pela fonte. Na **amostra completa**, descrita retrospectivamente, as medianas de idade são 108 e 510 dias. As correlações com a contagem de avaliações são 0,639 para idade, 0,527 para cores, −0,180 para preço, −0,176 para desconto e −0,092 para imagens. [Estatísticas dos dois recortes](results/tables/descricao_recortes.csv)

### Quanto da classificação depende do tempo?

**A popularidade observada combina características comerciais e tempo de exposição.** A comparação abaixo mede o que cada conjunto de entradas acrescenta ao F2 nos mesmos cinco folds.

| Entradas da floresta | F2 médio | Recall médio | AUC média |
|---|---:|---:|---:|
| Somente idade | 0,775 | 0,775 | 0,868 |
| Comerciais sem idade | 0,789 | 0,793 | 0,891 |
| Comerciais e idade | **0,903** | **0,923** | **0,953** |

![F2 nos cinco folds e queda de F2 por atributo permutado](results/figures/tempo_e_atributos.png)

O acréscimo de idade ao conjunto comercial vale 0,114 de F2. O acréscimo dos atributos comerciais ao modelo de idade vale 0,128. Na floresta completa, embaralhar idade na validação reduz o F2 em média em 0,212, seguido de cores (0,116), desconto (0,034), preço (0,019), categoria (0,012) e imagens (0,001). A remoção reajusta o modelo e permite compensações. A permutação mantém o modelo fixo e mede sua dependência daquela informação. Os dois valores respondem a perguntas diferentes. [Ablação por fold](results/tables/ablacao_idade_cv.csv) · [Permutações individuais](results/tables/permutacao_cv.csv)

## Quatro modelos, seis formas de ler o resultado

| Modelo | F2 CV | Acurácia no teste | Precisão | Recall | F1 | F2 | AUC | FN / FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| KNN | 0,823 | 0,865 | **0,859** | 0,810 | 0,834 | 0,819 | 0,938 | 50 / 35 |
| Árvore | 0,871 | 0,868 | 0,824 | 0,871 | 0,847 | 0,861 | 0,933 | 34 / 49 |
| Random Forest | **0,903** | 0,875 | 0,803 | **0,928** | **0,861** | **0,900** | 0,947 | **19** / 60 |
| MLP | 0,867 | **0,879** | 0,840 | 0,878 | 0,859 | 0,870 | **0,950** | 32 / 44 |
| Dummy majoritária | — | 0,583 | 0,000 | 0,000 | 0,000 | 0,000 | 0,500 | 263 / 0 |
| Todos positivos | — | 0,417 | 0,417 | 1,000 | 0,589 | 0,782 | 0,500 | 0 / 367 |

A floresta foi escolhida **antes da consulta ao teste**. Seu F2 médio foi 0,903 ± 0,019 entre os folds. Na triagem dos 630 itens, recuperou 244 dos 263 populares. Frente à MLP, encontrou 13 populares a mais e gerou 16 alertas falsos adicionais. A MLP ordena ligeiramente melhor os itens pela AUC, e o KNN tem a maior precisão entre os quatro. Para uma equipe que prioriza a cobertura e aceita revisar alertas adicionais, o F2 da floresta resume esse compromisso. O estudo não mediu custos monetários.

![Matrizes de confusão dos modelos e das referências no teste](results/figures/matrizes_confusao_teste.png)

Na matriz, linhas são classes reais e colunas, indicações do modelo. A ROC percorre os possíveis limiares e compara recall com a proporção de negativos indicados por engano. A ordenação agregada pela AUC e a qualidade da decisão no limiar usado são critérios distintos. [Curvas ROC](results/figures/curvas_roc_teste.png) · [Resultados sem arredondamento](results/tables/model_comparison_test.csv)

A busca da MLP registrou **32 avisos em sete configurações**. A configuração escolhida atingiu 500 iterações nos cinco folds e no reajuste final. Na configuração selecionada, ampliar o limite de 500 para 1.000 nos cinco folds manteve os avisos e reduziu o F2 médio de 0,8672 para 0,8606. [Contraste pareado da configuração selecionada](results/tables/mlp_selecionada_limite_cv.csv). [Registro individual](results/tables/mlp_convergencia_por_ajuste.csv) · [Sensibilidade ao limite](results/tables/mlp_sensibilidade_limite.csv)

## O que ainda falta observar

As avaliações se acumulam durante a vida da peça. Preço, desconto e número de cores foram observados na data da coleta e podem refletir decisões posteriores ao sucesso de um produto. O desenho transversal limita a interpretação a associações nesse mercado. A influência de redes sociais e a identificação de dupes exigiriam fontes próprias e correspondências documentadas. Um próximo estudo poderia acompanhar lançamentos em datas sucessivas, comparar novas avaliações em janelas iguais e validar em uma captura posterior. Impressões, vendas e custos de revisão permitiriam formular outra decisão comercial.

## Como navegar e reproduzir

| Pasta | Conteúdo |
|---|---|
| `notebooks/` e `src/` | Notebook executado, preparação da amostra, experimentos e geradores |
| `results/tables/` e `results/figures/` | Busca completa, folds, ablação, permutação, convergência e gráficos |
| `reports/` e `presentation/` | Relatório, slides editáveis, PDFs e roteiro oral |
| `docs/` e `references/` | Auditoria, matriz da atividade, perguntas de defesa, dicionário e atribuição |

Na raiz do projeto, use o ambiente descrito em [requirements.txt](requirements.txt). A execução de referência usa Python 3.13.5. Obtenha o ZIP da fonte e extraia a amostra francesa localmente. A entrega contém agregados e resultados. As condições da Cartpie reservam a redistribuição da base bruta.

```powershell
python -m pip install -r requirements.txt
python src/prepare_data.py "C:\caminho\shein-dataset-main.zip"
```

A reprodução histórica exige scikit-learn 1.6.1. O notebook verifica a versão, o hash do CSV e as assinaturas do [holdout](results/tables/split_manifest.csv) e dos [cinco folds internos](results/tables/folds_internos.csv) antes do ajuste. A versão 1.8.0 produziu 2.525/632 na revisão externa ao gerar a divisão novamente. Por isso, o notebook lê os índices preservados (2.527/630).

Abra o notebook no VS Code ou Jupyter, selecione esse ambiente, reinicie o kernel e execute todas as células em ordem. No Colab, mantenha a pasta completa no Drive, mude o diretório de trabalho para a raiz dela e prepare o ZIP antes da primeira célula. A versão executada inclui as saídas para leitura. A reprodução do holdout histórico serve para conferir os resultados. [Auditoria científica](docs/auditoria_cientifica.md) · [Matriz de rastreabilidade](docs/checklist_avaliacao.md)

Para recriar os materiais editáveis depois do notebook, execute `python src/generate_report.py` e `python src/generate_presentation.py`. A exportação direta de ambos para PDF usa `python src/exportar_pdfs.py --soffice "caminho/para/soffice"`. Para repetir o contraste diagnóstico de 500 e 1.000 iterações, execute `python src/sensibilidade_mlp.py` depois do notebook. Com a opção `--selecionada`, o mesmo script compara os dois limites em todos os folds da configuração escolhida. A auditoria computacional pode ser repetida com `python src/verificar_auditoria.py`. Para comparar também com a versão preservada, acrescente `--historico "../FashionFlow_antes_da_auditoria.zip"`.

## Referências e autoria

- **Votiakov, Andrii / Cartpie** (2026.11). *SHEIN Product Catalogue*. [Fonte e condições de uso](https://github.com/votiakov/shein-dataset).
- **Cachon, Gérard P. e Swinney, Robert** (2011). *The Value of Fast Fashion*. Management Science, 57(4), 778–795. [Artigo](https://doi.org/10.1287/mnsc.1100.1303).
- **Scikit-learn**. [Avaliação de classificadores](https://scikit-learn.org/stable/modules/model_evaluation.html) e [importância por permutação](https://scikit-learn.org/stable/modules/permutation_importance.html).
- **Cawley e Talbot** (2010). Viés de seleção na avaliação de modelos. [Artigo no JMLR](https://www.jmlr.org/papers/v11/cawley10a.html).
- **Jamile, Jaime e Joaquim**. Universidade Estadual do Ceará, Centro de Ciência e Tecnologia, Ciência da Computação. Disciplina de Ciência de Dados. Professora Ana Luiza Bessa de P. Barros. 2026.


O banner do README foi desenhado para esta edição com tipografia e traços de modelagem de vestuário. As duas fotografias da apresentação provêm do ODP da equipe. A licença externa para publicação dessas fotos permanece sem comprovação nos arquivos fornecidos.
