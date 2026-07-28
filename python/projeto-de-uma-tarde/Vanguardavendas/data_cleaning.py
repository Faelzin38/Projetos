# ==============================================================================
# PROJETO: DATA CLEANING - VANGUARDA VENDAS
# OBJETIVO: Descobrir o faturamento líquido real e vendas por cidade em Jan/2026
# ==============================================================================

# PASSO 1: Importar as bibliotecas necessárias
import pandas as pd

# PASSO 2: Carregar os 3 arquivos brutos (JSON, CSV e Excel)
df_clientes = pd.read_json('Vanguardavendas/cadastro/cadastro_clientes.json')
df_vendas = pd.read_csv('Vanguardavendas/vendas/transacoes_vendas.csv')
df_devolucoes = pd.read_excel('Vanguardavendas/devolucoes/devolucoes_logistica.xlsx')

# ==============================================================================
# PASSO 3: Limpeza e Padronização dos Dados de Clientes (JSON)
# ==============================================================================

# - Tratar nomes (remover underlines e corrigir maiúsculas)
df_clientes['nome_completo'] = df_clientes['nome_completo'].str.replace('_', ' ', regex=False).str.title()

# - Padronizar nomes das cidades e estados
df_clientes['localidade'] = df_clientes['localidade'].str.strip().str.title()

# Corrigir siglas de estados (garante maiúsculas e espaçamento padrão)
df_clientes['localidade'] = df_clientes['localidade'].str.replace(r'\s*-\s*([a-zA-Z]{2})', lambda m: f" - {m.group(1).upper()}", regex=True)

# CORREÇÃO DE FONTE (DATA CLEANING NA RAIZ): Correção ortográfica/acentuação de cidades
df_clientes['localidade'] = df_clientes['localidade'].replace({'Sao Paulo - SP': 'São Paulo - SP'})

# Validar/corrigir e-mails
df_clientes['email'] = df_clientes['email'].str.strip().str.lower()

# Padronizar formato das datas para YYYY-MM-DD
df_clientes['registro'] = pd.to_datetime(df_clientes['registro'], format='mixed', dayfirst=True).dt.strftime('%Y-%m-%d')
df_clientes['registro'] = df_clientes['registro'].fillna('2026-01-01')


# ==============================================================================
# PASSO 4: Limpeza e Tratamento dos Dados de Vendas (CSV)
# ==============================================================================

# - Remover transações totalmente duplicadas
df_vendas = df_vendas.drop_duplicates()

# - Limpar a coluna 'valor_total'
df_vendas['valor_total'] = df_vendas['valor_total'].astype(str).str.replace('R$', '', regex=False)
df_vendas['valor_total'] = df_vendas['valor_total'].str.replace('"', '', regex=False).str.strip()

# Tratar pontos de milhar e vírgulas decimais
df_vendas['valor_total'] = df_vendas['valor_total'].str.replace('.', '', regex=False)
df_vendas['valor_total'] = df_vendas['valor_total'].str.replace(',', '.', regex=False)

# Converter textos inválidos em 0.0
df_vendas['valor_total'] = pd.to_numeric(df_vendas['valor_total'], errors='coerce').fillna(0.0)

# Padronizar a coluna 'data_venda' para YYYY-MM-DD
df_vendas['data_venda'] = pd.to_datetime(df_vendas['data_venda'], format='mixed').dt.strftime('%Y-%m-%d')

# Garantir tipos inteiros para os IDs
df_vendas['id_transacao'] = pd.to_numeric(df_vendas['id_transacao'], errors='coerce').fillna(0).astype(int)
df_vendas['id_cliente'] = pd.to_numeric(df_vendas['id_cliente'], errors='coerce').fillna(0).astype(int)


# ==============================================================================
# PASSO 5: Cruzamento e Integração dos Dados (Merge/Join)
# ==============================================================================

# Juntar Vendas com Cadastro de Clientes
df_relatorio = pd.merge(
    df_vendas, 
    df_clientes[['id_cliente', 'nome_completo', 'localidade']], 
    on='id_cliente', 
    how='left'
)

# Tratar clientes não cadastrados imediatamente no tratamento
df_relatorio['localidade'] = df_relatorio['localidade'].fillna('Não Identificado')
df_relatorio['nome_completo'] = df_relatorio['nome_completo'].fillna('Não Identificado')

# Padronizar tabela de Devoluções
coluna_id_excel = df_devolucoes.columns[0]
df_devolucoes = df_devolucoes.rename(columns={coluna_id_excel: 'id_transacao'})
df_devolucoes['devolvido'] = 'Sim'

# Cruzar Vendas + Devoluções
df_relatorio = pd.merge(
    df_relatorio,
    df_devolucoes[['id_transacao', 'devolvido']],
    on='id_transacao',
    how='left'
)

df_relatorio['devolvido'] = df_relatorio['devolvido'].fillna('Não')


# ==============================================================================
# PASSO 6: Análise Final e Relatório de Resultados
# ==============================================================================
print("\n--- RESULTADOS FINAIS DO PROJETO ---")

# Indicadores Financeiros Gerais
faturamento_bruto = df_relatorio['valor_total'].sum()
vendas_validas = df_relatorio[df_relatorio['devolvido'] == 'Não']
faturamento_liquido = vendas_validas['valor_total'].sum()
total_devolucoes = faturamento_bruto - faturamento_liquido

print(f"Faturamento Bruto: R$ {faturamento_bruto:,.2f}")
print(f"Total em Devoluções: R$ {total_devolucoes:,.2f}")
print(f"Faturamento Líquido Real: R$ {faturamento_liquido:,.2f}")

# Agrupamento do Faturamento por Localidade Válida
faturamento_por_loc = vendas_validas.groupby('localidade')['valor_total'].sum().reset_index()

# Mapeamento Completo de Cidades (garantindo R$ 0,00 para cidades sem vendas líquidas)
todas_localidades = pd.DataFrame({'localidade': list(df_clientes['localidade'].unique()) + ['Não Identificado']})
todas_localidades = todas_localidades.drop_duplicates()

# Construção e Ordenação do Ranking Final
ranking_cidades = pd.merge(todas_localidades, faturamento_por_loc, on='localidade', how='left').fillna(0.0)

ranking_cidades = ranking_cidades.sort_values(
    by=['valor_total', 'localidade'], 
    ascending=[False, True]
)

ranking_cidades.columns = ['Localidade', 'Faturamento Líquido (R$)']

print("\n--- RANKING DE VENDAS POR CIDADE ---")
print(ranking_cidades.to_string(index=False))

# ==============================================================================
# PASSO 7: Exportação dos Relatórios Finais (CSV e Excel) (Descomente as linhas não numeradas abaixo para exportar os arquivos)
# ==============================================================================

# 1. Exportar o relatório completo tratado (Vendas + Clientes + Status)
#df_relatorio.to_csv('Vanguardavendas/relatorio_limpo_completo.csv', index=False, encoding='utf-8-sig')

# 2. Exportar o Ranking por Cidade para Excel (Requer openpyxl ou xlsxwriter)
#try:
   # ranking_cidades.to_excel('Vanguardavendas/ranking_vendas_por_cidade.xlsx', index=False)
   # print("\n[OK] Arquivos exportados com sucesso em 'Vanguardavendas/'!")
#except ModuleNotFoundError:
    # Caso a biblioteca openpyxl não esteja instalada, salva em CSV
   # ranking_cidades.to_csv('Vanguardavendas/ranking_vendas_por_cidade.csv', index=False, encoding='utf-8-sig')
   # print("\n[OK] Arquivos exportados em formato CSV com sucesso!")