"""
VERA - Validacao Executiva de Risco e Auditoria (v1)
Motor deterministico + analise temporal (5 anos) + integracao Gemini API
Brasa & Bloco Franchising S.A. (elo inicial: Lojas_Operacao)
"""

import os
import re
import sys
import time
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
    df["acao_sugerida"] = df.apply(definir_acao, axis=1)
    df["responsavel"] = df.apply(definir_responsavel, axis=1)
    df["prazo_sugerido"] = df.apply(definir_prazo, axis=1)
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


def definir_acao(linha):
    """Define a proxima verificacao pratica com if/elif/else deterministico."""
    if linha["saldo_restante"] < 0:
        return "Conferir aditivo formal"
    elif linha["dias_para_vencer"] < 0:
        return "Renovar ou encerrar vigencia"
    elif linha["validacao_fiscal"] == "Nao":
        return "Regularizar fiscal (indicio p/ conferencia)"
    elif tem_termo_generico(linha["descricao"]) or linha["campos_faltantes"] > 0:
        return "Detalhar escopo e completar cadastro"
    elif linha["status"] == "ATENCAO":
        return "Monitorar prazo ou saldo"
    return "Sem acao imediata"


def definir_responsavel(linha):
    """Indica quem acionar primeiro conforme o tipo de desvio."""
    if linha["dias_para_vencer"] < 0:
        return "Juridico + Gestor"
    elif linha["validacao_fiscal"] == "Nao" or linha["campos_faltantes"] > 0:
        return "Fiscal da Unidade"
    elif linha["status"] in ("CRITICO", "ATENCAO"):
        return "Gestor de Contratos"
    return "-"


def definir_prazo(linha):
    """Define o prazo sugerido de retorno conforme a severidade."""
    if linha["status"] == "CRITICO":
        return "48h uteis"
    elif linha["status"] == "ATENCAO":
        return "7 dias"
    return "-"


def resumo_opex_capex(df):
    """Agrupa e soma contratado, gasto e saldo por modalidade (OPEX e CAPEX)."""
    return df.groupby("modalidade")[
        ["valor_contratado", "valor_gasto", "saldo_restante"]
    ].sum()


def filtrar_contratos(df, coluna, valor):
    """Retorna apenas as linhas da tabela onde a coluna tem o valor informado."""
    return df[df[coluna] == valor]


def montar_contexto_ia(df, df_hist=None, pergunta=""):
    """Monta contexto enxuto e escalavel (agregacoes + Top 20 criticos + IDs citados)."""
    kpis = calcular_kpis_executivos(df)
    total_contratado = float(df["valor_contratado"].sum())
    total_gasto = float(df["valor_gasto"].sum())
    saldo_total = float(df["saldo_restante"].sum())
    qtd_estourados = int((df["saldo_restante"] < 0).sum())
    qtd_vencidos = int((df["dias_para_vencer"] < 0).sum())
    qtd_sem_fiscal = int((df["validacao_fiscal"] == "Nao").sum())

    resumo_fin = resumo_opex_capex(df).round(2).to_string()
    resumo_formato = (
        df.groupby("formato_loja")
        .agg(
            qtd=("id_contrato", "count"),
            contratado=("valor_contratado", "sum"),
            gasto=("valor_gasto", "sum"),
            saldo=("saldo_restante", "sum"),
            burn_medio_pct=("burn_rate_pct", "mean"),
        )
        .round(2)
        .to_string()
    )
    resumo_abc = (
        df.groupby("classe_abc")
        .agg(
            qtd=("id_contrato", "count"),
            contratado=("valor_contratado", "sum"),
            criticos=("status", lambda s: int((s == "CRITICO").sum())),
        )
        .round(2)
        .to_string()
    )
    resumo_servico = (
        df.groupby("servico")[["valor_contratado", "valor_gasto", "saldo_restante"]]
        .sum()
        .round(2)
        .to_string()
    )
    contagem_status = df["status"].value_counts().to_string()

    colunas_detalhe = [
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
    ]
    top_criticos = (
        df.sort_values(["score_risco", "valor_contratado"], ascending=False)
        .head(20)[colunas_detalhe]
        .to_string(index=False)
    )

    bloco_citados = ""
    ids_citados = re.findall(r"CT-BB-\d+", str(pergunta).upper())
    if ids_citados:
        df_citados = df[df["id_contrato"].isin(ids_citados)]
        if len(df_citados) > 0:
            bloco_citados = (
                "\n\nCONTRATOS CITADOS NA PERGUNTA:\n"
                + df_citados[colunas_detalhe + ["descricao"]].to_string(index=False)
            )

    bloco_hist = ""
    if df_hist is not None:
        bloco_hist = (
            "\n\nEVOLUCAO ANUAL (ULTIMOS 5 ANOS - 2022 A 2026):\n"
            + resumo_anual_historico(df_hist).to_string()
        )

    return (
        f"KPIS MACRO ({len(df)} CONTRATOS ATIVOS - ELO Lojas_Operacao):\n"
        f"- Total contratado: BRL {total_contratado:,.2f}\n"
        f"- Total gasto: BRL {total_gasto:,.2f}\n"
        f"- Saldo restante: BRL {saldo_total:,.2f}\n"
        f"- Burn rate medio: {kpis['burn_medio_pct']:.1f}%\n"
        f"- Validacao fiscal OK: {kpis['validacao_fiscal_pct']:.1f}%\n"
        f"- Exposicao em contratos criticos: BRL {kpis['exposicao_critica_brl']:,.2f}\n"
        f"- Contratos com saldo negativo (estouro): {qtd_estourados}\n"
        f"- Contratos vencidos: {qtd_vencidos}\n"
        f"- Contratos sem validacao fiscal: {qtd_sem_fiscal}\n\n"
        f"CONTAGEM POR STATUS:\n{contagem_status}\n\n"
        f"RESUMO OPEX x CAPEX:\n{resumo_fin}\n\n"
        f"RESUMO POR FORMATO DE LOJA:\n{resumo_formato}\n\n"
        f"RESUMO POR CURVA ABC:\n{resumo_abc}\n\n"
        f"RESUMO POR SERVICO:\n{resumo_servico}"
        f"{bloco_hist}\n\n"
        f"TOP 20 CONTRATOS MAIS CRITICOS (ORDENADOS POR SCORE DE RISCO E VALOR):\n{top_criticos}"
        f"{bloco_citados}"
    )


MODELOS_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3-flash-preview",
    "gemini-2.5-flash-lite",
]


def perguntar_vera(pergunta, df, api_key=None, df_hist=None):
    """Envia a pergunta e os dados validados para o Gemini com retry e fallback."""
    chave = api_key or os.getenv("GEMINI_API_KEY")
    if not chave:
        return "Chave GEMINI_API_KEY nao encontrada. Configure o arquivo .env (local) ou Secrets (na nuvem)."

    client = genai.Client(api_key=chave)
    contexto = montar_contexto_ia(df, df_hist=df_hist, pergunta=pergunta)
    prompt_usuario = (
        f"DADOS VALIDADOS PELO PYTHON:\n{contexto}\n\n"
        f"PERGUNTA DO ANALISTA:\n{pergunta}"
    )

    ultimo_erro = None
    for modelo in MODELOS_GEMINI:
        for tentativa in range(2):
            try:
                resposta = client.models.generate_content(
                    model=modelo,
                    contents=prompt_usuario,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        temperature=0.2,
                    ),
                )
                return resposta.text
            except Exception as erro:
                ultimo_erro = erro
                msg = str(erro)
                if "503" in msg or "UNAVAILABLE" in msg or "429" in msg:
                    if tentativa == 0:
                        time.sleep(2)
                        continue
                    break  # tenta o proximo modelo da lista de fallback
                if "404" in msg or "NOT_FOUND" in msg:
                    break  # tenta o proximo modelo da lista de fallback
                return f"Erro ao consultar a IA (confira a chave ou sua internet): {erro}"

    return (
        "Os servidores gratuitos da API do Google Gemini estao com pico temporario de demanda (503). "
        "Aguarde alguns segundos e envie sua pergunta novamente."
    )


if __name__ == "__main__":
    df_contratos = carregar_dados()
    df_historico = carregar_historico()
    print("VERA - Resumo executivo (teste rapido via terminal):")
    print(calcular_kpis_executivos(df_contratos))
    print("\nResumo OPEX x CAPEX:")
    print(resumo_opex_capex(df_contratos))
    print("\nEvolucao Anual (2022-2026):")
    print(resumo_anual_historico(df_historico))
