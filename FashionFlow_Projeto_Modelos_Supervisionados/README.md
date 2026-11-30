# FashionFlow

Projeto de classificação supervisionada de popularidade em produtos de vestuário feminino da SHEIN no mercado francês. Consulte `references/dataset_selection.md` para auditoria e escopo.

## Estrutura

- `notebooks/FashionFlow.ipynb`: auditoria, EDA no treino, pipelines, busca agrupada, avaliação e interpretação.
- `src/prepare_data.py`: extrai somente o CSV francês do ZIP original para uso local.
- `results/tables/`: comparação, hiperparâmetros, métricas por fold e manifesto de divisões.
- `results/figures/`: EDA, matrizes de confusão, ROC e comparação de ajuste.
- `reports/`: relatório analítico em Markdown e DOCX.
- `presentation/`: apresentação e roteiro oral.
- `docs/`: checklist e perguntas para defesa.
- `references/`: citação, origem e condições de uso.

O CSV bruto não é redistribuído. Baixe o ZIP da fonte citada e extraia apenas a amostra francesa:

```powershell
python src/prepare_data.py "C:\caminho\shein-dataset-main.zip"
```

## VS Code

1. Instale Python 3.11 ou posterior e crie um ambiente virtual.
2. Rode `python -m pip install -r requirements.txt`.
3. Extraia o CSV conforme o comando acima.
4. Abra `notebooks/FashionFlow.ipynb`, selecione o kernel do ambiente e execute as células em ordem.

## Google Colab

Envie a pasta sem o CSV bruto. No Colab, rode `!pip install -r requirements.txt`, envie o ZIP original para `/content/shein-dataset-main.zip`, execute `!python src/prepare_data.py /content/shein-dataset-main.zip` e então o notebook. Preserve a estrutura de pastas.

## Método

- Recorte: `top_category == "Women Apparel"`, França, coleta de 10/11/2026.
- Alvo: `review_count >= 100`; 1.380 positivos e 1.777 negativos.
- Positivo: alta popularidade (1); limiar definido antes do teste.
- Holdout: um fold de `StratifiedGroupKFold(5, shuffle=True, random_state=42)`; variantes com o mesmo `spu` ficam juntas.
- Seleção: F2 médio na validação agrupada; threshold 0,5.
- Modelos obrigatórios: KNN, Árvore de Decisão, Random Forest e MLP; baselines: Dummy majoritária e todos positivos.

O estudo é transversal e não sustenta afirmações sobre vendas, causalidade ou tendências futuras. Consulte as limitações no relatório e no notebook.
