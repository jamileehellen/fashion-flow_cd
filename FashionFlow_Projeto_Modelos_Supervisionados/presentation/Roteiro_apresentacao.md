# Roteiro de apresenta??o ? FashionFlow

Tempo sugerido: 6?8 minutos. Os t?tulos correspondem aos slides de `FashionFlow_apresentacao.pptx`.

1. **FashionFlow ? 20 s.** ?Este trabalho analisa se atributos dispon?veis no cat?logo est?o associados ? classifica??o de popularidade de produtos de vestu?rio feminino da SHEIN na Fran?a.?
2. **Problema e alvo ? 45 s.** ?Definimos alta popularidade como pelo menos 100 avalia??es. Isso cria 1.380 positivos e 1.777 negativos. Avalia??es s?o uma proxy de popularidade, n?o vendas.?
3. **Dados e auditoria ? 50 s.** ?A fonte fornece uma amostra francesa de 10 mil produtos; selecionamos 3.157 de Women Apparel. Verificamos aus?ncias, duplicatas e limita??es, inclusive o valor 1001 que representa mil ou mais avalia??es.?
4. **EDA no treino ? 45 s.** ?Depois de separar o teste, examinamos somente o treino. Comparamos pre?o, desconto, idade, cores e imagens entre classes. S?o rela??es descritivas, n?o causais.?
5. **Desenho experimental ? 50 s.** ?Reservamos um fold agrupado para teste; os demais ficaram para treino. A valida??o tamb?m ? agrupada por SPU, para n?o espalhar variantes do mesmo produto entre parti??es. Comparamos KNN, ?rvore, Random Forest e MLP, mais duas regras de refer?ncia.?
6. **Valida??o cruzada ? 45 s.** ?O crit?rio definido antes do teste foi F2. Random Forest obteve 0,903 ? 0,019, ? frente da ?rvore (0,871), MLP (0,867) e KNN (0,823).?
7. **Teste ? 60 s.** ?No conjunto reservado, Random Forest teve F2 0,900 e recall 0,928. MLP teve a maior acur?cia, 0,879, e maior AUC, 0,950. A escolha do Random Forest decorre do crit?rio F2, n?o de vencer todas as m?tricas.?
8. **Erros e trade-off ? 50 s.** ?O Random Forest deixou escapar 19 positivos e gerou 60 falsos positivos; a ?rvore teve 34 e 49, respectivamente. A floresta identifica mais produtos populares, mas sinaliza mais itens que n?o atingem o limite.?
9. **Conclus?o e limites ? 45 s.** ?O Random Forest ? o candidato neste recorte e crit?rio. N?o afirmamos causalidade, vendas ou previs?o de tend?ncias. O recorte ? transversal, ratings s?o proxy e a contagem ? limitada no topo.?

**Se perguntarem sobre execu??o:** o notebook reproduz auditoria, divis?o, pipelines, buscas e avalia??o. O ZIP bruto precisa ser obtido da fonte e extra?do localmente conforme o README; n?o acompanha a entrega.
