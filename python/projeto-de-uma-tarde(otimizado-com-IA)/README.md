# Projeto Data Cleaning — Vanguarda Vendas

Este projeto contém o script `data_clean.py`, responsável por limpar e padronizar o cadastro de clientes, tratar vendas em CSV, ler devoluções em Excel, integrar as tabelas, calcular o faturamento líquido e gerar o ranking de vendas por cidade.

## Como executar

Instale somente as bibliotecas previstas no enunciado:

```bash
pip install pandas openpyxl
```

Depois, a partir da pasta raiz do projeto, execute:

```bash
python data_clean.py
```

O script espera encontrar os arquivos brutos nos caminhos `cadastro/cadastro_clientes.json`, `vendas/transacoes_vendas.csv` e `devolucoes/devolucoes_logistica.xlsx`. Ao final, ele gera `relatorio_vendas_tratado.csv`, `ranking_vendas_por_cidade.csv` e `ranking_vendas_por_cidade.xlsx`.

## Regras aplicadas

O processamento corrige nomes com underscores, capitalização, cidades e estados, incluindo a acentuação de “São Paulo”; valida e-mails; converte datas para `YYYY-MM-DD`; remove transações duplicadas; interpreta valores monetários brasileiros; converte valores inválidos para `0.0`; garante IDs inteiros; identifica clientes não cadastrados; marca devoluções; e calcula o valor líquido considerando vendas devolvidas como valor líquido zero.

## Validação realizada

Com os arquivos brutos fornecidos, o script processou seis transações após remover uma duplicata. O faturamento bruto foi de **R$ 10.670,50**, o faturamento líquido foi de **R$ 6.050,00**, foram identificadas duas devoluções e um cliente não cadastrado. O ranking líquido por cidade foi liderado por **Pires Ferreira — R$ 4.850,00**, seguido por **Fortaleza — R$ 0,00** e **São Paulo — R$ 0,00**.
