"""
Projeto: Data Cleaning - Vanguarda Vendas
Objetivo: descobrir o faturamento líquido real e as vendas por cidade em janeiro/2026.
Dependências permitidas: pandas e openpyxl.
"""

import pandas as pd
from openpyxl import load_workbook

''
BASE_DIR = "."
CLIENTES_PATH = f"{BASE_DIR}/cadastro/cadastro_clientes.json"
VENDAS_PATH = f"{BASE_DIR}/vendas/transacoes_vendas.csv"
DEVOLUCOES_PATH = f"{BASE_DIR}/devolucoes/devolucoes_logistica.xlsx"
SAIDA_COMPLETA_CSV = f"{BASE_DIR}/relatorio_vendas_tratado.csv"
SAIDA_RANKING_CSV = f"{BASE_DIR}/ranking_vendas_por_cidade.csv"
SAIDA_RANKING_XLSX = f"{BASE_DIR}/ranking_vendas_por_cidade.xlsx"


def padronizar_texto(valor):
    if pd.isna(valor):
        return ""
    return " ".join(str(valor).strip().split())


def limpar_clientes(caminho):
    clientes = pd.read_json(caminho)
    clientes.columns = [str(col).strip().lower() for col in clientes.columns]

    clientes["id_cliente"] = pd.to_numeric(clientes["id_cliente"], errors="coerce").astype("Int64")
    clientes["nome_completo"] = (
        clientes["nome_completo"].fillna("").astype(str).str.replace("_", " ", regex=False)
        .map(padronizar_texto).str.title()
    )
    clientes["email"] = clientes["email"].fillna("").astype(str).str.strip().str.lower()
    clientes["email_valido"] = clientes["email"].str.match(r"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$")
    clientes["email"] = clientes["email"].where(clientes["email_valido"], pd.NA)

    clientes["registro"] = pd.to_datetime(
        clientes["registro"], errors="coerce", dayfirst=True, format="mixed"
    ).dt.strftime("%Y-%m-%d")

    localidade = clientes["localidade"].fillna("").astype(str).str.upper().str.strip()
    localidade = localidade.str.replace("–", "-", regex=False).str.replace("—", "-", regex=False)
    localidade = localidade.str.replace(r"\s*-\s*", " - ", regex=True)
    localidade = localidade.str.replace(r"\s+", " ", regex=True)
    partes = localidade.str.rsplit(" - ", n=1, expand=True)
    clientes["cidade"] = partes[0].fillna("").map(padronizar_texto).str.title()
    clientes["estado"] = partes[1].fillna("").str.strip().str.upper()

    correcoes_cidade = {
        "Pires Ferreira": "Pires Ferreira",
        "Sao Paulo": "São Paulo",
        "São Paulo": "São Paulo",
        "Fortaleza": "Fortaleza",
    }
    clientes["cidade"] = clientes["cidade"].replace(correcoes_cidade)
    clientes["localidade"] = clientes["cidade"] + " - " + clientes["estado"]
    clientes = clientes.drop_duplicates(subset=["id_cliente"], keep="first")
    return clientes[["id_cliente", "nome_completo", "email", "email_valido", "registro", "cidade", "estado", "localidade"]]


def limpar_valor(serie):
    valores = serie.fillna("").astype(str).str.strip()
    valores = valores.str.replace("R$", "", regex=False).str.replace(" ", "", regex=False)
    valores = valores.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(valores, errors="coerce").fillna(0.0)


def limpar_vendas(caminho):
    # O arquivo bruto possui valores monetários com vírgula decimal sem aspas.
    # Por isso, as duas últimas partes são lidas separadamente e recombinadas.
    nomes = ["id_transacao", "id_cliente", "data_venda", "produto", "valor_parte_1", "valor_parte_2"]
    vendas = pd.read_csv(caminho, header=None, skiprows=1, names=nomes, engine="python", encoding="utf-8-sig")
    vendas["valor_bruto"] = vendas["valor_parte_1"].fillna("").astype(str)
    parte_2 = vendas["valor_parte_2"]
    vendas["valor_bruto"] = vendas["valor_bruto"].where(parte_2.isna(), vendas["valor_bruto"] + "," + parte_2.fillna(""))
    vendas["valor_total"] = limpar_valor(vendas["valor_bruto"])
    vendas["id_transacao"] = pd.to_numeric(vendas["id_transacao"], errors="coerce").astype("Int64")
    vendas["id_cliente"] = pd.to_numeric(vendas["id_cliente"], errors="coerce").astype("Int64")
    vendas["data_venda"] = pd.to_datetime(vendas["data_venda"], errors="coerce", format="mixed").dt.strftime("%Y-%m-%d")
    vendas["produto"] = vendas["produto"].fillna("").astype(str).map(padronizar_texto)
    vendas = vendas.drop_duplicates(subset=["id_transacao", "id_cliente", "data_venda", "produto", "valor_total"])
    return vendas[["id_transacao", "id_cliente", "data_venda", "produto", "valor_total"]]


def ler_devolucoes(caminho):
    workbook = load_workbook(caminho, read_only=True, data_only=True)
    worksheet = workbook[workbook.sheetnames[0]]
    linhas = list(worksheet.iter_rows(values_only=True))
    workbook.close()
    if not linhas:
        return pd.DataFrame(columns=["id_transacao", "motivo_devolucao", "data_devolucao"])
    devolucoes = pd.DataFrame(linhas[1:], columns=["id_transacao", "motivo_devolucao", "data_devolucao"])
    devolucoes["id_transacao"] = pd.to_numeric(devolucoes["id_transacao"], errors="coerce").astype("Int64")
    devolucoes["motivo_devolucao"] = devolucoes["motivo_devolucao"].fillna("").astype(str).map(padronizar_texto)
    devolucoes["data_devolucao"] = pd.to_datetime(devolucoes["data_devolucao"], errors="coerce", format="mixed").dt.strftime("%Y-%m-%d")
    return devolucoes.drop_duplicates(subset=["id_transacao"])


def integrar_e_analisar(clientes, vendas, devolucoes):
    integrado = vendas.merge(clientes, on="id_cliente", how="left", indicator=True)
    integrado["status_cadastro"] = integrado["_merge"].map({"both": "Cadastrado", "left_only": "Não cadastrado"})
    integrado = integrado.drop(columns=["_merge"])
    integrado["cidade"] = integrado["cidade"].fillna("Não informado")
    integrado["estado"] = integrado["estado"].fillna("Não informado")
    integrado["localidade"] = integrado["localidade"].fillna("Não informado")
    integrado["nome_completo"] = integrado["nome_completo"].fillna("Cliente não cadastrado")
    integrado["email"] = integrado["email"].fillna(pd.NA)
    integrado["email_valido"] = integrado["email_valido"].fillna(False)

    integrado = integrado.merge(devolucoes, on="id_transacao", how="left")
    integrado["status_venda"] = integrado["data_devolucao"].notna().map({True: "Devolvida", False: "Válida"})
    integrado["valor_liquido"] = integrado["valor_total"].where(integrado["status_venda"].eq("Válida"), 0.0)
    return integrado


def criar_ranking(integrado, clientes):
    cidades = clientes[["cidade", "estado", "localidade"]].drop_duplicates().copy()
    validas = cidades[~cidades["cidade"].isin(["", "Não informado"])]
    validas = validas.merge(
        integrado[integrado["status_venda"].eq("Válida")].groupby(["cidade", "estado"], dropna=False, as_index=False)["valor_liquido"].sum(),
        on=["cidade", "estado"], how="left"
    )
    validas["valor_liquido"] = validas["valor_liquido"].fillna(0.0)
    validas = validas.sort_values(["valor_liquido", "cidade"], ascending=[False, True]).reset_index(drop=True)
    validas.insert(0, "posicao", range(1, len(validas) + 1))
    return validas[["posicao", "cidade", "estado", "localidade", "valor_liquido"]]


def salvar_relatorios(integrado, ranking):
    integrado.to_csv(SAIDA_COMPLETA_CSV, index=False, encoding="utf-8-sig", decimal=",")
    ranking.to_csv(SAIDA_RANKING_CSV, index=False, encoding="utf-8-sig", decimal=",")
    try:
        ranking.to_excel(SAIDA_RANKING_XLSX, index=False, engine="openpyxl")
        return SAIDA_RANKING_XLSX
    except (ImportError, ModuleNotFoundError):
        return SAIDA_RANKING_CSV


def main():
    clientes = limpar_clientes(CLIENTES_PATH)
    vendas = limpar_vendas(VENDAS_PATH)
    devolucoes = ler_devolucoes(DEVOLUCOES_PATH)
    integrado = integrar_e_analisar(clientes, vendas, devolucoes)
    ranking = criar_ranking(integrado, clientes)
    arquivo_ranking = salvar_relatorios(integrado, ranking)

    print("=== INDICADORES FINANCEIROS - JANEIRO/2026 ===")
    print(f"Transações processadas: {len(integrado)}")
    print(f"Faturamento bruto: R$ {integrado['valor_total'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Faturamento líquido: R$ {integrado['valor_liquido'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Transações devolvidas: {integrado['status_venda'].eq('Devolvida').sum()}")
    print(f"Clientes não cadastrados: {integrado['status_cadastro'].eq('Não cadastrado').sum()}")
    print("\n=== RANKING POR CIDADE ===")
    print(ranking.to_string(index=False))
    print(f"\nRelatórios salvos em: {SAIDA_COMPLETA_CSV}, {SAIDA_RANKING_CSV} e {arquivo_ranking}")


if __name__ == "__main__":
    main()
