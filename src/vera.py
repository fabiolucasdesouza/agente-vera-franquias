"""
VERA - Validacao Executiva de Risco e Auditoria (v1)
Motor deterministico + integracao Gemini API para Analise de Contratos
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

CAMINHO_BASE = Path(__file__).resolve().parent.parent / "data" / "contratos_lojas.csv"


def carregar_dados(caminho_arquivo=CAMINHO_BASE):
    """Le o CSV de contratos, calcula saldo restante e classifica o status."""
    df = pd.read_csv(caminho_arquivo, sep=";")
    df = calcular_saldo(df)
    df["status"] = df.apply(classificar_contrato, axis=1)
    return df


def calcular_saldo(df):
    """Calcula o saldo restante (contratado - gasto) de cada contrato."""
    df["saldo_restante"] = df["valor_contratado"] - df["valor_gasto"]
    return df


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


def montar_contexto_ia(df):
    """Transforma os dados ja calculados pelo Python em texto enxuto para a IA."""
    resumo_fin = resumo_opex_capex(df).to_string()
    tabela = df[
        [
            "id_contrato",
            "elo_cadeia",
            "loja",
            "formato_loja",
            "modalidade",
            "servico",
            "valor_contratado",
            "valor_gasto",
            "saldo_restante",
            "dias_para_vencer",
            "campos_faltantes",
            "validacao_fiscal",
            "status",
            "descricao",
        ]
    ].to_string(index=False)
    return f"RESUMO OPEX x CAPEX:\n{resumo_fin}\n\nCONTRATOS CALCULADOS:\n{tabela}"


def perguntar_vera(pergunta, df, api_key=None):
    """Envia a pergunta e os dados validados para o Gemini com try/except."""
    try:
        chave = api_key or os.getenv("GEMINI_API_KEY")
        if not chave:
            return "Chave GEMINI_API_KEY nao encontrada. Configure o arquivo .env (local) ou Secrets (na nuvem)."

        client = genai.Client(api_key=chave)
        contexto = montar_contexto_ia(df)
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


def executar_menu(df):
    """Menu interativo da VERA no terminal para o Analista de Dados de Contratos."""
    while True:
        print("\n=== VERA | Brasa & Bloco Franchising S.A. (Lojas_Operacao) ===")
        print("1 - Resumo financeiro OPEX x CAPEX")
        print("2 - Ver contratos CRITICOS")
        print("3 - Filtrar por formato de loja (Shopping / Posto_DriveThru / Food_Truck)")
        print("4 - Total gasto por tipo de servico")
        print("5 - Abrir tabela completa no navegador")
        print("6 - Conversar com a VERA (IA Gemini)")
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
            abrir_tabela(df)
            print("\nTabela aberta no navegador!")

        elif opcao == "6":
            pergunta = input("\nPergunte algo para a VERA: ").strip()
            print("\n--- RESPOSTA DA VERA (IA) ---")
            print(perguntar_vera(pergunta, df))

        elif opcao == "0":
            print("\nVERA encerrada. Ate a proxima conferencia!")
            break

        else:
            print(
                "\nVERA: Opcao fora do escopo. "
                "Posso consultar apenas indicadores contratuais cadastrados (opcoes 0 a 6)."
            )


if __name__ == "__main__":
    df_contratos = carregar_dados()
    executar_menu(df_contratos)
