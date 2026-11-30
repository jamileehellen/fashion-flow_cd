# Auditoria e escolha da base

## Dataset selecionado

Fonte: [repositório votiakov/shein-dataset](https://github.com/votiakov/shein-dataset), autor Andrii Votiakov, publicado como amostras por Cartpie. Arquivo escolhido: `data/shein_fr_sample_10k_2026-11-10.csv`, 10.000 linhas da amostra francesa, snapshot de 10/11/2026, moeda EUR.

O `README.md`/`CITATION.cff` contidos no ZIP indicam: uso gratuito para avaliação, pesquisa e jornalismo, com atribuição a Cartpie; proíbem revenda e redistribuição como dataset. O bruto é, portanto, excluído dos artefatos finais e ignorado pelo Git. Para usar, cada pessoa deve obter o ZIP na fonte e extrair localmente somente o arquivo francês.

**Citação da fonte:** Votiakov, Andrii. *SHEIN Product Catalogue: Free Samples for the US, UK, Germany and France (10,000 products each)*. versão 2026.11, released 11 Nov 2026. France snapshot: 10 Nov 2026. Cartpie. https://github.com/votiakov/shein-dataset (acesso aos arquivos locais em 30 Nov 2026).

## Reprodução da escolha por país

O filtro `top_category == "Women Apparel"` e limiar exploratório `review_count >= 100` foram aplicados separadamente às amostras de 10.000 produtos. As contagens foram reproduzidas diretamente nos quatro CSVs do ZIP:

| País | Snapshot | Women Apparel | >=100 avaliações | <100 avaliações | Proporção positiva |
|---|---|---:|---:|---:|---:|
| EUA | 11/11/2026 | 3.622 | 178 | 3.444 | 4,91% |
| Reino Unido | 17/10/2026 | 3.627 | 1.102 | 2.525 | 30,38% |
| Alemanha | 10/11/2026 | 2.654 | 1.128 | 1.526 | 42,50% |
| França | 10/11/2026 | 3.157 | 1.380 | 1.777 | 43,71% |

A França foi mantida por oferecer 3.157 observações femininas, classe menos desbalanceada entre os recortes examinados e preços em uma moeda local. Esta decisão de país/limiar é uma análise preliminar descrita pela orientação do projeto; os resultados de classificação são avaliados apenas após o holdout reservado.

## Auditoria do arquivo francês

Resultados confirmados no CSV, filtrando Women Apparel:

- 3.157 registros; 28 colunas na amostra integral.
- 11 `created_date` ausentes; 890 `rating` ausentes, todas em `review_count == 0`.
- `stock_indicator` ausente em 1.715 linhas; não usado como preditor.
- Nenhuma linha completamente duplicada; `product_id` único em todas as linhas.
- 20 grupos `spu` se repetem uma vez cada: 40 linhas em pares; nenhum par tem rótulos diferentes.
- `in_stock` é sempre `True` no recorte, portanto não informa separação de classes.
- `review_count` varia de 0 a 1.001; 631 registros têm 1.001, que o dicionário define como 1.000 ou mais.
- 147 categorias-folha; 11 datas de criação ausentes e nenhuma data futura em relação ao snapshot.

## Base do Kaggle examinada, mas não selecionada

`archive.zip` contém `shein_sample.csv`, delimitado por ponto e vírgula e codificado em Windows-1252: 111.189 linhas e oito campos (`url`, `name`, `sku`, `price`, `size`, `brand`, `description`, `images`). Foram verificados 5.513 `size` e 55.195 `brand` ausentes; 103.202 SKUs únicos (7.987 linhas além das primeiras ocorrências repetem SKU). Não há `review_count` nem `rating`, então ela não permite criar o alvo de popularidade definido sem inventar uma proxy não especificada. Não foi usada nem combinada com a fonte GitHub.

## Definição do alvo e limites

`alta_popularidade = 1` quando `review_count >= 100`; caso contrário, 0. A classe positiva tem 1.380/3.157 (43,71%) e a negativa 1.777/3.157 (56,29%). O limiar é uma regra operacional deste estudo, não um padrão oficial SHEIN.

O limiar é aplicado antes da separação porque ele define o alvo e foi fixado com antecedência. `review_count` não entra em `X`. `rating` também é excluído por ser derivado de avaliação pós-interação. `product_id` e `spu` são controle de identidade/agrupamento, nunca preditores.

O catálogo é um retrato transversal e `review_count` é truncado em 1.001. O estudo não mede vendas, não estabelece causalidade, não demonstra tendências futuras e se limita a Women Apparel no mercado francês.
