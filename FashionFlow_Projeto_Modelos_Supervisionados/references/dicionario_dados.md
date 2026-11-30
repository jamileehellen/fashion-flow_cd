# Dicionário de dados da amostra SHEIN

Descrição baseada em `data/schema.json` do repositório de origem. Tipos apresentados são lógicos; o parser do CSV pode inferir tipos distintos para IDs numéricos.

| Campo | Tipo | Significado | Tratamento no FashionFlow |
|---|---|---|---|
| `product_id` | identificador | ID único da listagem/produto na amostra | Controle; não é preditor |
| `sku` | identificador | Código da variante de cor | Não usado |
| `spu` | identificador de grupo | Código compartilhado por variantes do mesmo produto | Somente para agrupamento de partições |
| `title` | texto | Título mostrado ao comprador | Excluído; NLP não faz parte do escopo |
| `product_url` | URL | Página do produto no país | Excluído |
| `country` | categoria | País ISO da vitrine | Filtrado para FR; depois constante |
| `currency` | categoria | Moeda local | Verificada como EUR; depois constante |
| `price` | numérico (€) | Preço de venda local, com IVA na França | Preditor |
| `price_display` | texto | Preço formatado com símbolo | Redundante com `price`; excluído |
| `original_price` | numérico (€) | Preço de referência riscado | Excluído por redundância funcional com preço e desconto |
| `original_price_display` | texto | Preço de referência formatado | Excluído |
| `discount_pct` | proporção | `1 - price/original_price`, arredondado; 0 sem preço riscado | Preditor |
| `price_usd` | numérico (USD) | Conversão do preço local para USD | Excluído; redundante e moeda diferente do escopo |
| `top_category` | categoria | Categoria de nível superior | Filtro `Women Apparel`; não entra no modelo |
| `category` | categoria | Categoria-folha do produto | Preditor categórico |
| `category_path` | texto/categoria | Hierarquia completa da categoria | Excluído; bijeção com `category` neste recorte |
| `category_id` | identificador categorial | ID numérico da categoria-folha | Excluído como código identificador redundante |
| `in_stock` | booleano | Se a listagem aparece disponível | Excluído; sempre `True` no recorte |
| `stock_indicator` | inteiro censurado | Contagem exata abaixo de 10; 999 significa 10 ou mais | Excluído; 1.715 ausentes e interpretação censurada |
| `review_count` | inteiro censurado | Contagem de avaliações; 1.001 significa 1.000 ou mais | Usado só para criar o alvo, nunca como preditor |
| `rating` | numérico (1–5) | Nota média; ausente quando sem avaliações | Excluído; resultado de interação pós-listagem |
| `color_count` | inteiro | Número de variantes de cor | Preditor |
| `image_url` | URL | URL da imagem principal | Excluído |
| `image_urls` | lista/CSV | URLs de todas as imagens, separadas por `|` | Excluído; `image_count` resume quantidade |
| `image_count` | inteiro | Número de imagens da listagem | Preditor |
| `seller_store_id` | identificador | ID da loja vendedora | Excluído como identificador; possível uso futuro requer análise própria |
| `created_date` | data | Data de criação do produto | Transformado em `idade_produto_dias` |
| `collected_at` | timestamp com fuso | Momento de coleta do snapshot | Usado só como referência de data para idade |
| `alta_popularidade` | binária derivada | 1 quando `review_count >= 100`, caso contrário 0 | Alvo; 1 é a classe positiva |

## Justificativa para não aplicar PCA

O conjunto final usa cinco atributos numéricos e uma categoria-folha one-hot codificada; os campos desnecessários e duplicados foram removidos por semântica e auditoria. O pré-processamento não usa dezenas de atributos numéricos correlacionados, e a representação categórica é esparsa e diretamente interpretável. PCA reduziria a interpretabilidade e converteria a categoria em componentes sem significado comercial direto. Portanto, não foi aplicada redução; a decisão é baseada na estrutura final de atributos e não em uma alegação de que PCA sempre piora resultados.
