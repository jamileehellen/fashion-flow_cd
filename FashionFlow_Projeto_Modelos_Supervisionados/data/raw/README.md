# Dados brutos

O CSV de trabalho não é versionado nem redistribuído. Baixe `shein-dataset-main.zip` da fonte citada em `references/dataset_selection.md` e extraia somente o CSV francês:

```powershell
python src/prepare_data.py "C:\caminho\shein-dataset-main.zip"
```

O arquivo esperado pelo notebook é `shein_fr_sample_10k_2026-11-10.csv` nesta pasta. Não publique nem revenda o arquivo bruto; mantenha a atribuição ao Cartpie.
