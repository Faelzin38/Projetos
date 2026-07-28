# 📊 Data Cleaning & ETL - Vanguarda Vendas

Este projeto consiste em um pipeline de **Tratamento, Higienização e Integração de Dados (ETL)** desenvolvido em Python para consolidar e validar as vendas do mês de Janeiro/2026 da empresa Vanguarda Vendas.

O objetivo principal do projeto é apurar o **Faturamento Líquido Real**, identificando inconsistências, devoluções de produtos e registrando o faturamento auditado por localidade.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.12+
- **Manipulação de Dados:** Pandas
- **Leitura de arquivos xlsx(Excel)** openpyxl
- **Formatos de Entrada:** JSON, CSV e XLSX (Excel)
- **Formatos de Saída:** CSV e XLSX

---

## 📂 Arquitetura dos Dados Brutos

O pipeline realiza o consumo e cruzamento de 3 fontes de dados heterogêneas:

| Fonte | Formato | Informações Principais |
| :--- | :--- | :--- |
| **Cadastro** | `JSON` | Dados cadastrais dos clientes, e-mail, data de registro e localidade. |
| **Vendas** | `CSV` | Registros brutos de transações, datas e valores totais com ruídos de formatação. |
| **Devoluções** | `XLSX` | Registros logísticos de transações que foram devolvidas e canceladas. |

---

## ⚙️ Etapas de Tratamento Realizadas (Data Cleaning)

1. **Padronização de Clientes (JSON):**
   - Higienização de caracteres especiais (`_`) e formatação em *Title Case*.
   - Tratamento de expressões regulares (Regex) para formatação de siglas de estados (ex: `- CE`).
   - Normalização e correção ortográfica/acentuação de cidades (`Sao Paulo` -> `São Paulo`).
   - Validação de e-mails em caixa baixa e tratamento de datas para o padrão ISO (`YYYY-MM-DD`).

2. **Saneamento de Transações (CSV):**
   - Remoção de registros duplicados.
   - Limpeza e conversão financeira: eliminação de prefixos de moeda (`R$`), aspas e ajuste do separador decimal/milhar.
   - Tratamento de inconsistências de digitação/texto inválido (conversão coercitiva para `0.0`).

3. **Integração e Auditoria (Merge):**
   - Mapeamento de vendas para clientes cadastrados com imputação de `Não Identificado` para registros sem cadastro.
   - Cruzamento com devoluções para expurgo de transações canceladas.

4. **Agrupamento e Ranking do Faturamento:**
   - Cálculo de Faturamento Bruto vs. Líquido.
   - Inclusão de todas as cidades cadastradas (mesmo com faturamento líquido `R$ 0.00`).
   - Ordenação composta: Faturamento (decrescente) e Nome da Cidade (ordem alfabética).

---

## 📈 Resultados Financeiros do Projeto

Ao rodar a pipeline (`data_cleaning.py`), o relatório final apurado apresenta o seguinte resultado:

```text
--- RESULTADOS FINAIS DO PROJETO ---
Faturamento Bruto: R$ 10,670.50
Total em Devoluções: R$ 4,620.50
Faturamento Líquido Real: R$ 6,050.00

--- RANKING DE VENDAS POR CIDADE ---
         Localidade  Faturamento Líquido (R$)
Pires Ferreira - CE                   4850.0
   Não Identificado                   1200.0
     Fortaleza - CE                      0.0
     São Paulo - SP                      0.0   

```

## 🚀 Como Executar o Projeto

1. **Clone o repositório:**
2. **Crie e ative o ambiente virtual (opcional):**
3. **Instale as dependências:**
4. **Execute o script:**

```bash
# 1. Clonar o repositório
git clone [https://github.com/seu-usuario/projeto-de-uma-tarde.git](https://github.com/seu-usuario/projeto-de-uma-tarde.git)
cd projeto-de-uma-tarde

# 2. Criar e ativar o ambiente virtual (Windows PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Instalar dependências
pip install pandas openpyxl

# 4. Executar o script principal
python Vanguardavendas/data_cleaning.py

```
