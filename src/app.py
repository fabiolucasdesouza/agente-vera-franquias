"""
Interface web da VERA em Streamlit (Brasa & Bloco Franchising S.A.).
Reaproveita o motor deterministico de src/vera.py e o prompt oficial de src/prompts.py.
"""

import os
import sys
from pathlib import Path

import streamlit as st

# Garante importacao dos modulos em src/ rodando localmente ou no Streamlit Community Cloud
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vera import (
    calcular_kpis_executivos,
    carregar_dados,
    carregar_historico,
    filtrar_contratos,
    perguntar_vera,
    resumo_anual_historico,
    resumo_opex_capex,
)

st.set_page_config(
    page_title="VERA | Brasa & Bloco Franchising S.A.",
    page_icon=":material/verified_user:",
    layout="wide",
)


@st.cache_data(ttl="10m")
def obter_base_auditada():
    """Carrega e audita a base atual de contratos (48 linhas) em cache."""
    return carregar_dados()


@st.cache_data(ttl="10m")
def obter_historico_mensal():
    """Carrega o historico mensal dos ultimos 5 anos (2022-2026) em cache."""
    return carregar_historico()


def obter_api_key():
    """Busca GEMINI_API_KEY nos Secrets do Streamlit Cloud ou no .env local."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY")


def formatar_brl(valor):
    """Formata numero float no padrao monetario brasileiro."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


# Inicializa historico do chat
if "messages" not in st.session_state:
    st.session_state.messages = []

df = obter_base_auditada()
df_hist = obter_historico_mensal()
resumo_fin = resumo_opex_capex(df)

total_contratado = float(df["valor_contratado"].sum())
total_gasto = float(df["valor_gasto"].sum())
saldo_total = float(df["saldo_restante"].sum())
qtd_criticos = int((df["status"] == "CRITICO").sum())
qtd_atencao = int((df["status"] == "ATENCAO").sum())
qtd_ok = int((df["status"] == "OK").sum())

kpis_macro = calcular_kpis_executivos(df)

# Cabecalho
st.title(":material/verified_user: VERA — Auditoria de contratos")
st.caption(
    "Brasa & Bloco Franchising S.A. · 48 contratos ativos (Lojas_Operacao) "
    "· Historico 5 anos (2022-2026) · Motor Python + Gemini API"
)

# Linha de KPIs principais
with st.container(horizontal=True):
    st.metric("Total contratado", formatar_brl(total_contratado), border=True)
    st.metric("Burn rate medio", f"{kpis_macro['burn_medio_pct']:.1f}%", border=True)
    st.metric("Exposicao critica", formatar_brl(kpis_macro["exposicao_critica_brl"]), border=True)
    st.metric("Validacao fiscal", f"{kpis_macro['validacao_fiscal_pct']:.1f}%", border=True)
    st.metric("Criticos / Atencao / OK", f"{qtd_criticos} / {qtd_atencao} / {qtd_ok}", border=True)

# Sidebar persistente em todas as abas
with st.sidebar:
    st.header(":material/tune: Controles da sessao")
    st.markdown(
        "**Escopo da VERA:** Analista de Dados de Contratos (`OPEX`/`CAPEX`, "
        "saldos, prazos, validacao fiscal, qualidade de cadastro e evolucao temporal 2022-2026)."
    )
    if st.button(":material/delete_sweep: Limpar conversa", width="stretch"):
        st.session_state.messages = []
        st.rerun()

# Navegacao principal da pagina
visao = st.segmented_control(
    "Navegacao",
    options=["Chat com a VERA", "Painel de contratos", "Evolucao 5 anos"],
    default="Chat com a VERA",
    label_visibility="collapsed",
)

if visao == "Chat com a VERA":
    st.subheader("Converse com a VERA")
    st.caption(
        "A VERA responde no padrao executivo (Piramide de Minto e Linguagem Simples) usando apenas os numeros validados pelo Python."
    )

    for msg in st.session_state.messages:
        avatar = ":material/verified_user:" if msg["role"] == "assistant" else None
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    SUGESTOES = {
        ":red[:material/warning:] Quais contratos criticos priorizar hoje?": (
            "Quais contratos criticos devo priorizar hoje?"
        ),
        ":blue[:material/account_balance:] Resumo financeiro OPEX x CAPEX": (
            "Me mostre o resumo financeiro separado por OPEX e CAPEX."
        ),
        ":violet[:material/trending_up:] Evolucao dos ultimos 5 anos (melhora/piora)": (
            "Analise a evolucao anual dos contratos de 2022 a 2026: em qual ano piorou e como melhoramos?"
        ),
        ":orange[:material/shield:] Testar anti-alucinacao (fazenda de gado)": (
            "Como estao os contratos da fazenda de gado e da plantacao de trigo?"
        ),
    }

    prompt = st.chat_input(
        "Pergunte sobre contratos, saldos OPEX/CAPEX, evolucao 2022-2026 ou desvios...",
        submit_mode="disable",
    )

    if not st.session_state.messages:
        slot_sugestoes = st.empty()
        selecionada = slot_sugestoes.pills(
            "Exemplos de perguntas",
            list(SUGESTOES.keys()),
            label_visibility="collapsed",
        )
        if selecionada:
            prompt = SUGESTOES[selecionada]
        if prompt:
            slot_sugestoes.empty()

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar=":material/verified_user:"):
            with st.status(":shimmer[Consultando dados validados em Python...]", type="compact") as status:
                resposta = perguntar_vera(
                    prompt, df, api_key=obter_api_key(), df_hist=df_hist
                )
                status.update(label="Analise concluida com dados validados", state="complete")
            st.markdown(resposta)

        st.session_state.messages.append({"role": "assistant", "content": resposta})

elif visao == "Painel de contratos":
    st.subheader("Painel deterministico de contratos (48 ativos)")

    col_f1, col_f2 = st.columns([1.2, 1.8])
    with col_f1:
        filtro_status = st.segmented_control(
            "Filtrar por status",
            options=["Todos", "CRITICO", "ATENCAO", "OK"],
            default="Todos",
        )
    with col_f2:
        filtro_canal = st.segmented_control(
            "Filtrar por formato de loja",
            options=["Todos", "Shopping", "Posto_DriveThru", "Food_Truck"],
            default="Todos",
        )

    col_f3, col_f4 = st.columns([1.2, 1.8], vertical_alignment="bottom")
    with col_f3:
        filtro_abc = st.segmented_control(
            "Curva ABC (Pareto)",
            options=["Todas", "A", "B", "C"],
            default="Todas",
        )
    with col_f4:
        apenas_excecoes = st.toggle("Matriz de excecao (so desvios)", value=False)

    limiar_risco = st.slider(
        "Limiar minimo de Score de Risco (0 = todos | mais baixo = maior Recall | mais alto = foco nos mais graves)",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
    )

    df_filtrado = df.copy()
    if apenas_excecoes:
        df_filtrado = df_filtrado[
            (df_filtrado["status"] != "OK")
            | (df_filtrado["validacao_fiscal"] == "Nao")
            | (df_filtrado["campos_faltantes"] > 0)
        ]
    if filtro_status and filtro_status != "Todos":
        df_filtrado = filtrar_contratos(df_filtrado, "status", filtro_status)
    if filtro_canal and filtro_canal != "Todos":
        df_filtrado = filtrar_contratos(df_filtrado, "formato_loja", filtro_canal)
    if filtro_abc and filtro_abc != "Todas":
        df_filtrado = filtrar_contratos(df_filtrado, "classe_abc", filtro_abc)
    if limiar_risco > 0:
        df_filtrado = df_filtrado[df_filtrado["score_risco"] >= limiar_risco]

    df_graficos = df_filtrado if len(df_filtrado) > 0 else df
    resumo_fin_filtrado = resumo_opex_capex(df_graficos)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        with st.container(border=True):
            st.markdown("**Contratado x Gasto por modalidade (OPEX e CAPEX)**")
            st.bar_chart(
                resumo_fin_filtrado[["valor_contratado", "valor_gasto"]],
                stack=False,
                alt="Grafico de barras lado a lado comparando valor contratado e gasto por OPEX e CAPEX",
            )
    with col_g2:
        with st.container(border=True):
            st.markdown("**Total gasto por tipo de servico**")
            gasto_servico = df_graficos.groupby("servico")["valor_gasto"].sum()
            st.bar_chart(
                gasto_servico,
                alt="Grafico de barras com o total gasto por tipo de servico terceirizado",
            )

    with st.container(border=True):
        st.markdown(f"**Contratos exibidos ({len(df_filtrado)} de {len(df)})**")
        st.dataframe(
            df_filtrado[
                [
                    "id_contrato",
                    "loja",
                    "fornecedor",
                    "formato_loja",
                    "modalidade",
                    "servico",
                    "valor_contratado",
                    "saldo_restante",
                    "burn_rate_pct",
                    "dias_para_vencer",
                    "campos_faltantes",
                    "validacao_fiscal",
                    "classe_abc",
                    "score_risco",
                    "status",
                ]
            ].sort_values("score_risco", ascending=False),
            hide_index=True,
            alt="Tabela de 48 contratos terceirizados das lojas com saldo calculado e status",
        )

else:
    st.subheader("Evolucao temporal dos contratos (2022 a 2026)")
    st.caption(
        "Acompanhe lancamentos mensais e consolidados anuais para identificar periodos de piora (2024) e melhora (2025-2026)."
    )

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        granularidade = st.segmented_control(
            "Visao temporal",
            options=["Anual (5 anos)", "Mensal (60 meses)"],
            default="Anual (5 anos)",
        )
    with col_t2:
        filtro_mod = st.segmented_control(
            "Modalidade",
            options=["Todas", "OPEX", "CAPEX"],
            default="Todas",
        )

    df_h = df_hist.copy()
    if filtro_mod and filtro_mod != "Todas":
        df_h = df_h[df_h["modalidade"] == filtro_mod]

    if granularidade == "Anual (5 anos)":
        serie = (
            df_h.groupby("ano")
            .agg(
                valor_orcado=("valor_orcado", "sum"),
                valor_realizado=("valor_realizado", "sum"),
                desvio_brl=("desvio_brl", "sum"),
                contratos_criticos=("contratos_criticos", "mean"),
                conformidade_pct=("conformidade_pct", "mean"),
            )
            .round(2)
        )
        serie.index = serie.index.astype(str)
    else:
        serie = (
            df_h.groupby("ano_mes")
            .agg(
                valor_orcado=("valor_orcado", "sum"),
                valor_realizado=("valor_realizado", "sum"),
                desvio_brl=("desvio_brl", "sum"),
                contratos_criticos=("contratos_criticos", "sum"),
                conformidade_pct=("conformidade_pct", "mean"),
            )
            .round(2)
        )

    col_e1, col_e2 = st.columns(2)
    with col_e1:
        with st.container(border=True):
            st.markdown("**Evolucao Financeira: Orcado x Realizado (R$)**")
            st.line_chart(
                serie[["valor_orcado", "valor_realizado"]],
                alt="Grafico de linha comparando valor orcado e realizado ao longo dos ultimos 5 anos",
            )
    with col_e2:
        with st.container(border=True):
            st.markdown("**Evolucao de Governanca: Taxa de Conformidade (%)**")
            st.line_chart(
                serie[["conformidade_pct"]],
                alt="Grafico de linha da taxa de conformidade contratual mostrando queda em 2024 e recuperacao em 2025-2026",
            )

    with st.container(border=True):
        st.markdown("**Consolidado Anual (2022-2026)**")
        st.dataframe(
            resumo_anual_historico(df_h).reset_index(),
            hide_index=True,
            column_config={
                "ano": st.column_config.NumberColumn("Ano", format="%d"),
                "valor_orcado": st.column_config.NumberColumn("Orcado (BRL)", format="localized"),
                "valor_realizado": st.column_config.NumberColumn("Realizado (BRL)", format="localized"),
                "desvio_brl": st.column_config.NumberColumn("Desvio (BRL)", format="localized"),
                "media_criticos_mes": st.column_config.NumberColumn("Media Criticos/Mes", format="%.2f"),
                "conformidade_media_pct": st.column_config.NumberColumn("Conformidade (%)", format="%.2f%%"),
                "desvio_pct": st.column_config.NumberColumn("Desvio (%)", format="%.2f%%"),
            },
            alt="Tabela consolidada anual de orcamento, realizado, desvio e conformidade de 2022 a 2026",
        )
