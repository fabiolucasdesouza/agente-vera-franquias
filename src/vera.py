"""
VERA - Validacao Executiva de Risco e Auditoria (v1)
Motor deterministico + analise temporal (5 anos) + integracao Gemini API
Brasa & Bloco Franchising S.A. (elo inicial: Lojas_Operacao)
"""

import os
import sys
import webbrowser
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Garante importacao de src/prompts.py rodando tanto via python src/vera.py quanto via streamlit
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompts import SYSTEM_PROMPT

load_dotenv()  # carrega GEMINI_API_KEY do arquivo .env (ambiente local)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CAMINHO_BASE = DATA_DIR / "contratos_lojas.csv"
CAMINHO_HISTORICO = DATA_DIR / "historico_mensal.csv"


def carregar_dados(caminho_arquivo=CAMINHO_BASE):
    """Le o CSV de contratos, calcula saldo, Curva ABC, status e score de risco."""
    df = pd.read_csv(caminho_arquivo, sep=";")
    df = calcular_saldo(df)
    df = classificar_curva_abc(df)
    df["status"] = df.apply(classificar_contrato, axis=1)
    df["score_risco"] = df.apply(calcular_score_risco, axis=1)
    return df


def carregar_historico(caminho_arquivo=CAMINHO_HISTORICO):
    """Le o CSV de historico mensal (ultimos 5 anos: 2022 a 2026)."""
    return pd.read_csv(caminho_arquivo, sep=";")


def resumo_anual_historico(df_hist):
    """Consolida o historico mensal em indicadores anuais de evolucao (melhora/piora)."""
    anual = (
        df_hist.groupby("ano")
        .agg(
            valor_orcado=("valor_orcado", "sum"),
            valor_realizado=("valor_realizado", "sum"),
            desvio_brl=("desvio_brl", "sum"),
            media_criticos_mes=("contratos_criticos", "mean"),
            conformidade_media_pct=("conformidade_pct", "mean"),
        )
        .round(2)
    )
    anual["desvio_pct"] = (
        (anual["desvio_brl"] / anual["valor_orcado"]) * 100
    ).round(2)
    return anual


def calcular_saldo(df):
    """Calcula o saldo restante (contratado - gasto) e o burn rate (%) de cada contrato."""
    df["saldo_restante"] = df["valor_contratado"] - df["valor_gasto"]
    df["burn_rate_pct"] = ((df["valor_gasto"] / df["valor_contratado"]) * 100).round(1)
    return df


def calcular_kpis_executivos(df):
    """Retorna indicadores macro de governanca contratual (sem alterar os CSVs)."""
    total_contratado = float(df["valor_contratado"].sum())
    total_gasto = float(df["valor_gasto"].sum())
    burn_medio_pct = round((total_gasto / total_contratado) * 100, 1) if total_contratado else 0.0
    validacao_fiscal_pct = round((df["validacao_fiscal"] == "Sim").mean() * 100, 1)
    exposicao_critica_brl = float(df.loc[df["status"] == "CRITICO", "valor_contratado"].sum())
    return {
        "burn_medio_pct": burn_medio_pct,
        "validacao_fiscal_pct": validacao_fiscal_pct,
        "exposicao_critica_brl": exposicao_critica_brl,
    }


def classificar_curva_abc(df):
    """Aplica Curva ABC (Pareto 80/20) sobre o valor contratado: A (ate 80%), B (80-95%), C (>95%)."""
    ordenado = df.sort_values("valor_contratado", ascending=False).copy()
    total = ordenado["valor_contratado"].sum()
    pct_acum = (ordenado["valor_contratado"].cumsum() / total) * 100

    def faixa(p):
        if p <= 80:
            return "A"
        elif p <= 95:
            return "B"
        return "C"

    ordenado["classe_abc"] = pct_acum.apply(faixa)
    return ordenado.sort_values("id_contrato").reset_index(drop=True)


def calcular_score_risco(linha):
    """Calcula score deterministico de risco (0 a 100) para ajuste de limiar."""
    pontos = 0
    if linha["saldo_restante"] < 0:
        pontos += 40
    if linha["dias_para_vencer"] < 0:
        pontos += 35
    if linha["validacao_fiscal"] == "Nao":
        pontos += 25
    if tem_termo_generico(linha["descricao"]):
        pontos += 20
    if 0 <= linha["dias_para_vencer"] <= 30:
        pontos += 15
    if linha["campos_faltantes"] > 0:
        pontos += 10
    if 0 <= linha["saldo_restante"] < (linha["valor_contratado"] * 0.10):
        pontos += 10
    return min(pontos, 100)


def abrir_tabela(df):
    """Gera uma pagina HTML temporaria com a tabela e abre no navegador."""
    df.to_html("tabela_vera.html", index=False)
    webbrowser.open("tabela_vera.html")


def tem_termo_generico(descricao):
    """Retorna True se a descricao contiver termos genericos."""
    texto = str(descricao).lower()
    return (
        "diversos" in texto
        or "outros" in texto
        or "geral" in texto
        or "ajuste" in texto
    )


def classificar_contrato(linha):
    """Classifica um contrato em CRITICO, ATENCAO ou OK."""
    if (
        linha["saldo_restante"] < 0
        or linha["dias_para_vencer"] < 0
        or linha["validacao_fiscal"] == "Nao"
        or tem_termo_generico(linha["descricao"])
    ):
        return "CRITICO"
    elif (
        linha["dias_para_vencer"] <= 30
        or linha["campos_faltantes"] > 0
        or linha["saldo_restante"] < (linha["valor_contratado"] * 0.10)
    ):
        return "ATENCAO"
    else:
        return "OK"


def resumo_opex_capex(df):
    """Agrupa e soma contratado, gasto e saldo por modalidade (OPEX e CAPEX)."""
    return df.groupby("modalidade")[
        ["valor_contratado", "valor_gasto", "saldo_restante"]
    ].sum()


def filtrar_contratos(df, coluna, valor):
    """Retorna apenas as linhas da tabela onde a coluna tem o valor informado."""
    return df[df[coluna] == valor]


def montar_contexto_ia(df, df_hist=None):
    """Transforma os dados ja calculados pelo Python em texto enxuto para a IA."""
    resumo_fin = resumo_opex_capex(df).to_string()
    contagem_status = df["status"].value_counts().to_string()
    tabela = df[
        [
            "id_contrato",
            "loja",
            "formato_loja",
            "modalidade",
            "servico",
            "valor_contratado",
            "valor_gasto",
            "saldo_restante",
            "burn_rate_pct",
            "dias_para_vencer",
            "campos_faltantes",
            "validacao_fiscal",
            "classe_abc",
            "score_risco",
            "status",
            "descricao",
        ]
    ].to_string(index=False)

    bloco_hist = ""
    if df_hist is not None:
        bloco_hist = (
            "\n\nEVOLUCAO ANUAL (ULTIMOS 5 ANOS - 2022 A 2026):\n"
            + resumo_anual_historico(df_hist).to_string()
        )

    return (
        f"RESUMO OPEX x CAPEX (48 CONTRATOS ATIVOS - ELO Lojas_Operacao):\n{resumo_fin}\n\n"
        f"CONTAGEM POR STATUS:\n{contagem_status}"
        f"{bloco_hist}\n\n"
        f"DETALHE DOS CONTRATOS CALCULADOS:\n{tabela}"
    )


def perguntar_vera(pergunta, df, api_key=None, df_hist=None):
    """Envia a pergunta e os dados validados para o Gemini com try/except."""
    try:
        chave = api_key or os.getenv("GEMINI_API_KEY")
        if not chave:
            return "Chave GEMINI_API_KEY nao encontrada. Configure o arquivo .env (local) ou Secrets (na nuvem)."

        client = genai.Client(api_key=chave)
        contexto = montar_contexto_ia(df, df_hist=df_hist)
        prompt_usuario = (
            f"DADOS VALIDADOS PELO PYTHON:\n{contexto}\n\n"
            f"PERGUNTA DO ANALISTA:\n{pergunta}"
        )

        resposta = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt_usuario,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
            ),
        )
        return resposta.text
    except Exception as erro:
        return f"Erro ao consultar a IA (confira a chave ou sua internet): {erro}"


def executar_menu(df, df_hist):
    """Menu interativo da VERA no terminal para o Analista de Dados de Contratos."""
    while True:
        print("\n=== VERA | Brasa & Bloco Franchising S.A. (Lojas_Operacao) ===")
        print("1 - Resumo financeiro OPEX x CAPEX")
        print("2 - Ver contratos CRITICOS")
        print("3 - Filtrar por formato de loja (Shopping / Posto_DriveThru / Food_Truck)")
        print("4 - Total gasto por tipo de servico")
        print("5 - Evolucao anual (ultimos 5 anos: 2022-2026)")
        print("6 - Conversar com a VERA (IA Gemini)")
        print("7 - Abrir tabela completa no navegador")
        print("0 - Sair")

        opcao = input("\nEscolha uma opcao: ").strip()

        if opcao == "1":
            print("\n--- RESUMO OPEX x CAPEX ---")
            print(resumo_opex_capex(df))

        elif opcao == "2":
            criticos = filtrar_contratos(df, "status", "CRITICO")
            print(f"\n--- CONTRATOS CRITICOS ({len(criticos)} encontrados) ---")
            print(
                criticos[
                    [
                        "id_contrato",
                        "loja",
                        "modalidade",
                        "saldo_restante",
                        "dias_para_vencer",
                        "validacao_fiscal",
                    ]
                ]
            )

        elif opcao == "3":
            canal = input("Digite o formato (Shopping, Posto_DriveThru ou Food_Truck): ").strip()
            filtrado = filtrar_contratos(df, "formato_loja", canal)
            if len(filtrado) == 0:
                print(
                    f"\nVERA: Nao encontrei contratos para '{canal}'. "
                    "Verifique a grafia ou consulte apenas o elo Lojas_Operacao."
                )
            else:
                print(filtrado[["id_contrato", "loja", "servico", "saldo_restante", "status"]])

        elif opcao == "4":
            print("\n--- TOTAL GASTO POR SERVICO ---")
            print(df.groupby("servico")["valor_gasto"].sum())

        elif opcao == "5":
            print("\n--- EVOLUCAO ANUAL (2022-2026) ---")
            print(resumo_anual_historico(df_hist))

        elif opcao == "6":
            pergunta = input("\nPergunte algo para a VERA: ").strip()
            print("\n--- RESPOSTA DA VERA (IA) ---")
            print(perguntar_vera(pergunta, df, df_hist=df_hist))

        elif opcao == "7":
            abrir_tabela(df)
            print("\nTabela aberta no navegador!")

        elif opcao == "0":
            print("\nVERA encerrada. Ate a proxima conferencia!")
            break

        else:
            print(
                "\nVERA: Opcao fora do escopo. "
                "Posso consultar apenas indicadores contratuais cadastrados (opcoes 0 a 7)."
            )


if __name__ == "__main__":
    df_contratos = carregar_dados()
    df_historico = carregar_historico()
    executar_menu(df_contratos, df_historico)
