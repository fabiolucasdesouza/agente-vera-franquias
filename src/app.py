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
from vera import carregar_dados, filtrar_contratos, perguntar_vera, resumo_opex_capex

st.set_page_config(
    page_title="VERA | Brasa & Bloco Franchising S.A.",
    page_icon=":material/verified_user:",
    layout="wide",
)


@st.cache_data(ttl="10m")
def obter_base_auditada():
    """Carrega e audita a base de contratos em cache."""
    return carregar_dados()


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
resumo_fin = resumo_opex_capex(df)

total_contratado = float(df["valor_contratado"].sum())
total_gasto = float(df["valor_gasto"].sum())
saldo_total = float(df["saldo_restante"].sum())
qtd_criticos = int((df["status"] == "CRITICO").sum())
qtd_atencao = int((df["status"] == "ATENCAO").sum())
qtd_ok = int((df["status"] == "OK").sum())

# Cabecalho
st.title(":material/verified_user: VERA — Auditoria de contratos")
st.caption(
    "Brasa & Bloco Franchising S.A. · Elo ativo: Lojas_Operacao "
    "(pronta para integracao vertical) · Motor Python + Gemini API"
)

# Linha de KPIs principais
with st.container(horizontal=True):
    st.metric("Total contratado", formatar_brl(total_contratado), border=True)
    st.metric("Total gasto", formatar_brl(total_gasto), border=True)
    st.metric("Saldo disponivel", formatar_brl(saldo_total), border=True)
    st.metric("Contratos criticos", f"{qtd_criticos} de {len(df)}", border=True)
    st.metric("Em atencao / OK", f"{qtd_atencao} / {qtd_ok}", border=True)

# Navegacao principal da pagina
visao = st.segmented_control(
    "Navegacao",
    options=["Chat com a VERA", "Painel de contratos"],
    default="Chat com a VERA",
    label_visibility="collapsed",
)

if visao == "Chat com a VERA":
    st.subheader("Converse com a VERA")
    st.caption(
        "A VERA responde em DMAIC e Linguagem Simples usando apenas os numeros validados pelo Python."
    )

    # Botao para limpar conversa na barra lateral
    with st.sidebar:
        st.header(":material/tune: Controles da sessao")
        st.markdown(
            "**Escopo da VERA:** Analista de Dados de Contratos (`OPEX`/`CAPEX`, "
            "saldos, prazos, validacao fiscal e qualidade de cadastro)."
        )
        if st.button(":material/delete_sweep: Limpar conversa", width="stretch"):
            st.session_state.messages = []
            st.rerun()

    # Exibe historico
    for msg in st.session_state.messages:
        avatar = ":material/verified_user:" if msg["role"] == "assistant" else None
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Sugestoes clicaveis antes da primeira mensagem
    SUGESTOES = {
        ":red[:material/warning:] Quais contratos criticos priorizar hoje?": (
            "Quais contratos criticos devo priorizar hoje?"
        ),
        ":blue[:material/account_balance:] Resumo financeiro OPEX x CAPEX": (
            "Me mostre o resumo financeiro separado por OPEX e CAPEX."
        ),
        ":green[:material/local_shipping:] Contratos de Food_Truck": (
            "Como estao os contratos das lojas no formato Food_Truck?"
        ),
        ":orange[:material/shield:] Testar anti-alucinacao (fazenda de gado)": (
            "Como estao os contratos da fazenda de gado e da plantacao de trigo?"
        ),
    }

    prompt = st.chat_input(
        "Pergunte sobre contratos, saldos OPEX/CAPEX, prazos ou desvios...",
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
                resposta = perguntar_vera(prompt, df, api_key=obter_api_key())
                status.update(label="Analise concluida com dados validados", state="complete")
            st.markdown(resposta)

        st.session_state.messages.append({"role": "assistant", "content": resposta})

else:
    st.subheader("Painel deterministico de contratos")

    col_f1, col_f2 = st.columns(2)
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

    df_filtrado = df.copy()
    if filtro_status and filtro_status != "Todos":
        df_filtrado = filtrar_contratos(df_filtrado, "status", filtro_status)
    if filtro_canal and filtro_canal != "Todos":
        df_filtrado = filtrar_contratos(df_filtrado, "formato_loja", filtro_canal)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        with st.container(border=True):
            st.markdown("**Contratado x Gasto por modalidade (OPEX e CAPEX)**")
            st.bar_chart(
                resumo_fin[["valor_contratado", "valor_gasto"]],
                alt="Grafico de barras comparando valor contratado e gasto por OPEX e CAPEX",
            )
    with col_g2:
        with st.container(border=True):
            st.markdown("**Total gasto por tipo de servico**")
            gasto_servico = df.groupby("servico")["valor_gasto"].sum()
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
                    "formato_loja",
                    "modalidade",
                    "servico",
                    "valor_contratado",
                    "valor_gasto",
                    "saldo_restante",
                    "dias_para_vencer",
                    "validacao_fiscal",
                    "status",
                ]
            ],
            hide_index=True,
            alt="Tabela de contratos terceirizados das lojas com saldo calculado e status",
        )
