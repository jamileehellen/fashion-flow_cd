# FashionFlow — Roteiro de apresentação

Jamile, Jaime e Joaquim. Duração sugerida de 10 a 12 minutos. Divisão opcional: Jamile apresenta os slides 1 a 5, Jaime os slides 6 a 10 e Joaquim os slides 11 a 16.

## 1. FashionFlow

Comece com uma peça que alguém reconheceria no feed. Como distinguir a circulação de uma estética do interesse efetivamente registrado por um produto? Apresente a equipe e situe o estudo no catálogo francês.

## 2. A velocidade virou o problema

Use os óculos como exemplo conceitual. Uma semelhança visual pode motivar perguntas sobre reprodução e acesso. Para chamar um par de dupe precisaríamos documentar a relação entre os produtos. Cachon e Swinney estudam como o varejo de moda combina desenho e resposta rápida à demanda.

## 3. Da cultura ao dado

Explique a mudança orientada pela professora. Leia o exemplo hipotético: os dois itens terminam com 120. Só com observações sucessivas distinguiríamos o ritmo. A base contém uma fotografia, sem série temporal. O mecanismo cultural permanece como motivação. Operacionalizamos uma parte dele com um rótulo mensurável e investigamos a capacidade de reconhecer esse rótulo a partir do catálogo.

## 4. O laboratório de dados

A alternativa do Kaggle tem 111.189 linhas e oito campos, mas falta a contagem necessária para o alvo. Entre os quatro países disponíveis, a França combinou volume e proporções próximas entre classes. Cem é uma definição operacional fixada antes do teste. O código 1.001 significa mil avaliações ou mais.

## 5. O diagnóstico

Na classe menor, a peça mediana tinha 108 dias e uma cor. Na classe alta, 519,5 dias e cinco cores. Uma peça antiga teve mais tempo para acumular avaliações. O preço mediano dos grupos é próximo, enquanto idade e cores diferem bastante. O preço chega a €155,88 e há até 38 cores. Conservamos extremos plausíveis. A correlação com as avaliações é descritiva e sensível à censura da contagem.

## 6. O tempo também importa

Ablacionar é retirar ou isolar uma parte do conjunto de atributos. Reajustamos a mesma configuração por fold. A floresta completa ganha em relação aos dois cenários. A idade pode representar tempo disponível para receber avaliações e também diferenças entre safras do catálogo.

## 7. Quais sinais sustentam o F2?

Primeiro medimos o F2 com os dados de validação tal como observados. Depois embaralhamos uma coluna. A idade custa aproximadamente 0,212 de F2 e cores 0,116. A correlação entre atributos pode repartir importância ou gerar combinações incomuns. Isso mede dependência do modelo, e não o efeito de mudar uma peça.

## 8. Preservar o sinal. Reduzir o ruído

Explique que holdout separa o conjunto usado no desenvolvimento do teste final. Na validação cruzada, cada parte do desenvolvimento é validação uma vez. Aprendemos transformações apenas na parcela de ajuste. A divisão por SPU impede reconhecer uma variante quase igual. A classe é aproximadamente estratificada.

## 9. Quatro caminhos para a mesma pergunta

KNN vota por vizinhança, a árvore divide o espaço por regras, a floresta combina árvores aleatorizadas e a MLP aprende pesos em camadas. A floresta usa pesos de classe balanced e sqrt para os atributos por divisão. A MLP sorteou 18 configurações com semente 42 por custo computacional. Cada família teve uma oportunidade de busca diferente.

## 10. Aprender ou memorizar?

Com pesos pela distância, o próprio ponto tem distância zero no treino do KNN. Isso explica o F2 perfeito e o grande desnível em validação. A floresta tem a maior média e pequena diferença entre treino e validação. Na MLP, 6 dos seis ajustes da configuração escolhida emitiram aviso, contando o reajuste final.

## 11. Nem todo acerto tem o mesmo valor

Precisão responde quantos dos indicados são populares. Recall responde quantos dos populares foram encontrados. F1 equilibra os dois e F2 dá quatro vezes o peso ao recall na média harmônica. A regra de indicar todos tem recall 1 e F2 0,782. O KNN tem precisão de 85,9%, com mais populares perdidos.

## 12. O custo de não identificar

Leia a matriz pela linha real e coluna prevista. A floresta tem 307 verdadeiros negativos, 60 falsos positivos, 19 falsos negativos e 244 verdadeiros positivos. Um alerta falso gera trabalho de revisão; um item perdido pode ficar fora da triagem. Os números medem frequências, sem atribuir valores monetários.

## 13. Além da acurácia

Mostre a diagonal de referência. Aproximar-se do canto superior esquerdo significa encontrar muitos positivos com poucos alarmes naquela faixa de limiares. AUC resume a ordenação por escore. Até 5% de falsos positivos, a MLP alcança recall 0,726 e a floresta 0,654. Até 20%, a floresta alcança 0,954 e a MLP 0,932. Isso ilustra como a comparação varia ao longo da curva. O ponto de decisão do estudo já estava fixado.

## 14. Por que Random Forest?

A seleção ocorreu no desenvolvimento. O holdout confirmou um F2 próximo e mostrou o custo em falsos positivos. Se revisar indicações fosse muito caro, a preferência precisaria ser redefinida antes de outro estudo. Nesta investigação, a escolha corresponde ao critério declarado.

## 15. O que a fotografia deixa em aberto

Precisaríamos de registros externos e datados de redes sociais e de correspondências estéticas para estudar difusão de referências ou dupes. Há censura após mil avaliações e não temos vendas, impressões nem custos. A repetição deste notebook usa o mesmo holdout já examinado.

## 16. Da volatilidade à evidência

Retome a ideia inicial. O ganho do FashionFlow é mostrar que uma medida de popularidade mistura sinais comerciais e oportunidade de exposição. A floresta atende à prioridade definida. Para acompanhar a velocidade da moda, a próxima medida precisa ser a mudança do interesse ao longo do tempo.
