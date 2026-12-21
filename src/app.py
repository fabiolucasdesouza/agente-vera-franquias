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

ROTULOS_STATUS = {
    "Todos": "Todos",
    "CRITICO": "🔴 Crítico",
    "ATENCAO": "🟡 Atenção",
    "OK": "🟢 Em dia",
}

ROTULOS_MODALIDADE = {
    "OPEX": "🔵 OPEX",
    "CAPEX": "🟣 CAPEX",
}

ROTULOS_FORMATO = {
    "Todos": "Todos",
    "Shopping": "🏬 Shopping",
    "Posto_DriveThru": "⛽ Posto / Drive-Thru",
    "Food_Truck": "🚚 Food Truck",
}

ROTULOS_FORMATO_FILTRO = {
    "Todos": "Todos",
    "Shopping": "🏬 Shopping",
    "Posto_DriveThru": "⛽ Drive-Thru",
    "Food_Truck": "🚚 Truck",
}

ROTULOS_ABC = {
    "Todas": "Todas",
    "A": "🔥 A",
    "B": "B",
    "C": "C",
}


@st.cache_data(ttl="10m")
def obter_base_auditada():
    """Carrega e audita a base atual de contratos em cache."""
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
    """Formata numero no padrao monetario brasileiro sem centavos para leitura executiva."""
    texto = f"{round(valor):,}".replace(",", ".")
    return f"R$ {texto}"


def limpar_nome_servico(nome):
    """Transforma nomes tecnicos com underline em rotulos legiveis."""
    mapa = {
        "Aluguel_Condominio": "Aluguel e Condomínio",
        "Limpeza_Higienizacao": "Limpeza e Higienização",
        "Limpeza_Dedetizacao": "Limpeza e Dedetização",
        "Manutencao_Cozinha_Frio": "Manutenção Cozinha/Frio",
        "Seguranca_Patrimonial": "Segurança Patrimonial",
        "Insumos_Loja": "Insumos e Embalagens",
        "Insumos_Embalagens": "Insumos e Embalagens",
        "Delivery_Ultima_Milha": "Delivery (Última Milha)",
        "Energia_Gerador": "Energia e Gerador",
        "TI_PDV_Conectividade": "TI, PDV e Conectividade",
        "Reforma_Equipamento_CAPEX": "Reforma e Equipamentos (CAPEX)",
    }
    return mapa.get(nome, str(nome).replace("_", " "))


# Inicializa historico do chat
if "messages" not in st.session_state:
    st.session_state.messages = []

df = obter_base_auditada()
df_hist = obter_historico_mensal()

total_contratado = float(df["valor_contratado"].sum())
qtd_criticos = int((df["status"] == "CRITICO").sum())
qtd_atencao = int((df["status"] == "ATENCAO").sum())
qtd_ok = int((df["status"] == "OK").sum())

kpis_macro = calcular_kpis_executivos(df)

# Cabecalho
qtd_total_fmt = f"{len(df):,}".replace(",", ".")
st.title(":material/verified_user: VERA — Auditoria de Contratos")
st.caption(
    f"Brasa & Bloco Franchising S.A. · {qtd_total_fmt} contratos ativos das lojas · Histórico 2022–2026 · "
    "Cálculos auditados em Python + Assistente IA"
)

# Linha de KPIs principais (visao geral imediata)
with st.container(horizontal=True):
    st.metric("Total contratado", formatar_brl(total_contratado), border=True)
    st.metric("Consumo médio (Burn Rate)", f"{kpis_macro['burn_medio_pct']:.1f}%", border=True)
    st.metric("Valor em risco crítico", formatar_brl(kpis_macro["exposicao_critica_brl"]), border=True)
    st.metric("Validação fiscal", f"{kpis_macro['validacao_fiscal_pct']:.1f}%", border=True)
    st.metric("Críticos / Atenção / Em dia", f"{qtd_criticos} / {qtd_atencao} / {qtd_ok}", border=True)

# Sidebar persistente em todas as abas
with st.sidebar:
    st.header(":material/tune: Controles da sessão")
    st.markdown(
        "**Auditoria — Brasa & Bloco**  \n"
        f"Monitora **{qtd_total_fmt} contratos** (`OPEX` e `CAPEX`) para detectar "
        "estouros, vencimentos e falhas fiscais antes do pagamento."
    )
    if st.button(":material/delete_sweep: Limpar conversa", width="stretch"):
        st.session_state.messages = []
        st.rerun()

    with st.expander(":material/menu_book: Como investigar (3 passos)"):
        st.markdown(
            """
**1. Chat (`1. Conversar`)**  
Use um chip pronto ou escolha **1 contrato** na lista (ex.: `CT-BB-0224`) para diagnóstico imediato.

**2. Detalhe (`2. Explorar contratos`)**  
Filtre **Pendências + 🔥 A + 🔴 Crítico**, baixe o CSV para o Excel e copie o e-mail pronto em tabela.

**3. Tendência (`3. Evolução 5 anos`)**  
Aplique os mesmos filtros para ver a evolução **2022–2026**, baixar o histórico e gerar o e-mail executivo.
"""
        )

    with st.expander(":material/rule: Critérios e regras de cálculo"):
        st.markdown(
            """
**Alarmes de situação**
- 🔴 **Crítico:** estouro de verba (`saldo < 0`), vencido (`< 0` dias), fiscal pendente (`❌ Não`) ou descrição genérica (*"diversos", "geral", "ajuste"*).
- 🟡 **Atenção:** vence em `≤ 30 dias`, campos cadastrais faltantes ou saldo restante `< 10%`.
- 🟢 **Em dia:** sem desvios financeiros, de prazo ou fiscais.

**Curva ABC (Critério Financeiro)**  
Classificação Pareto pelo **valor contratado (R$)**:
- 🔥 **Classe A:** contratos que somam **80%** do orçamento total.
- **Classe B:** faixa de **80% a 95%**.
- **Classe C:** últimos **5%**.

**Score de Risco (0–100)**  
`+40` estouro · `+35` vencido · `+25` sem fiscal · `+20` descrição genérica · `+15` vence ≤30d · `+10` cadastro incompleto · `+10` saldo <10%.

**Conformidade (%) e Prazos**  
- **Conformidade:** % de contratos com validação fiscal e cadastro regulares no mês.
- **Prazos de ação:** `48h úteis` (Crítico) · `7 dias` (Atenção).
"""
        )

# Navegacao principal em jornada gradual (1 -> 2 -> 3)
visao = st.segmented_control(
    "Navegação",
    options=[
        "1. Conversar com a VERA",
        "2. Explorar contratos",
        "3. Evolução 5 anos",
    ],
    default="1. Conversar com a VERA",
    label_visibility="collapsed",
)

if visao == "1. Conversar com a VERA":
    st.subheader("Converse com a VERA")
    st.caption(
        "Comece por uma pergunta sugerida abaixo ou escreva sua dúvida. "
        "Todas as respostas usam apenas dados validados pelo Python."
    )

    for msg in st.session_state.messages:
        avatar = ":material/verified_user:" if msg["role"] == "assistant" else None
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Jornada gradual de perguntas: Panorama -> Risco atual -> Historico -> Limite da base
    SUGESTOES = {
        ":blue[:material/account_balance:] 1. Panorama: quanto já gastamos em OPEX e CAPEX?": (
            "Me mostre o resumo financeiro separado por OPEX e CAPEX."
        ),
        ":red[:material/warning:] 2. Urgências: quais contratos críticos priorizar hoje?": (
            "Quais contratos críticos devo priorizar hoje?"
        ),
        ":violet[:material/trending_up:] 3. Histórico: como evoluímos de 2022 a 2026?": (
            "Analise a evolução anual dos contratos de 2022 a 2026: em qual ano piorou e como melhoramos?"
        ),
        ":orange[:material/shield:] 4. Escopo: consigo ver os contratos da fazenda de gado?": (
            "Como estão os contratos da fazenda de gado e da plantação de trigo?"
        ),
    }

    prompt = st.chat_input(
        "Pergunte sobre contratos, saldos, vencimentos ou evolução de 2022 a 2026...",
        submit_mode="disable",
    )

    # Filtro rapido para focar a conversa em 1 contrato especifico (opcional)
    col_c1, col_c2 = st.columns([3, 1], vertical_alignment="bottom")
    with col_c1:
        lista_contratos = ["Todos os contratos (visão geral)"] + (
            df.sort_values("score_risco", ascending=False)["id_contrato"]
            + " — "
            + df.sort_values("score_risco", ascending=False)["loja"]
        ).tolist()
        contrato_escolhido = st.selectbox(
            "Investigar 1 contrato específico (digite código ou loja)",
            options=lista_contratos,
            index=0,
        )
    with col_c2:
        analisar_unico = st.button(
            ":material/search: Analisar contrato",
            disabled=(contrato_escolhido == "Todos os contratos (visão geral)"),
            width="stretch",
        )

    selecionada = st.pills(
        "Perguntas prontas",
        list(SUGESTOES.keys()),
        key=f"sugestoes_{len(st.session_state.messages)}",
    )
    if analisar_unico and contrato_escolhido != "Todos os contratos (visão geral)":
        id_unico = contrato_escolhido.split(" — ")[0]
        prompt = (
            f"Me dê o diagnóstico completo do contrato {id_unico}: "
            "valores, consumo (burn rate), prazo, validação fiscal, riscos e ação recomendada."
        )
    elif selecionada and not prompt:
        prompt = SUGESTOES[selecionada]

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar=":material/verified_user:"):
            with st.status(":shimmer[Consultando dados validados em Python...]", type="compact") as status:
                resposta = perguntar_vera(
                    prompt, df, api_key=obter_api_key(), df_hist=df_hist
                )
                status.update(label="Análise concluída com dados validados", state="complete")
            st.markdown(resposta)

        st.session_state.messages.append({"role": "assistant", "content": resposta})
        st.rerun()

elif visao == "2. Explorar contratos":
    st.subheader(f"Explorar contratos das lojas ({qtd_total_fmt} ativos)")
    st.caption(
        "Use os filtros abaixo para ir do geral ao detalhe e isolar rapidamente os contratos que precisam de ação."
    )

    lista_contratos_t2 = ["Todos os contratos"] + (
        df.sort_values("score_risco", ascending=False)["id_contrato"]
        + " — "
        + df.sort_values("score_risco", ascending=False)["loja"]
    ).tolist()
    contrato_t2 = st.selectbox(
        "Filtrar 1 contrato específico (escolha na lista ou digite código/loja)",
        options=lista_contratos_t2,
        index=0,
        key="filtro_contrato_t2",
    )

    col_f1, col_f2 = st.columns([1, 1])
    with col_f1:
        filtro_status = st.segmented_control(
            "Situação do contrato",
            options=["Todos", "CRITICO", "ATENCAO", "OK"],
            format_func=lambda x: ROTULOS_STATUS[x],
            default="Todos",
        )
    with col_f2:
        filtro_canal = st.segmented_control(
            "Formato de loja",
            options=["Todos", "Shopping", "Posto_DriveThru", "Food_Truck"],
            format_func=lambda x: ROTULOS_FORMATO_FILTRO[x],
            default="Todos",
        )

    col_f3, col_f4 = st.columns([1, 1], vertical_alignment="bottom")
    with col_f3:
        filtro_abc = st.segmented_control(
            "Peso financeiro (Curva ABC · % do valor em R$)",
            options=["Todas", "A", "B", "C"],
            format_func=lambda x: ROTULOS_ABC[x],
            default="Todas",
            help="Critério financeiro (Pareto): Classe A = top 80% do valor contratado | B = 80% a 95% | C = últimos 5%.",
        )
    with col_f4:
        apenas_excecoes = st.toggle("Somente pendências (desvios)", value=False)

    limiar_risco = st.slider(
        "Nível mínimo de risco para exibir (0 = todos · 40+ = críticos · 80+ = urgência máxima)",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
    )

    df_filtrado = df.copy()
    if contrato_t2 != "Todos os contratos":
        id_t2 = contrato_t2.split(" — ")[0]
        df_filtrado = df_filtrado[df_filtrado["id_contrato"] == id_t2]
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
    resumo_fin_filtrado = resumo_opex_capex(df_graficos)[
        ["valor_contratado", "valor_gasto"]
    ].rename(columns={"valor_contratado": "Contratado", "valor_gasto": "Gasto"})

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        with st.container(border=True):
            st.markdown("**Contratado x Gasto por modalidade (`OPEX` e `CAPEX`)**")
            st.bar_chart(
                resumo_fin_filtrado,
                stack=False,
                color=["#3B82F6", "#F97316"],
                alt="Gráfico de barras lado a lado comparando valor contratado (azul) e gasto (laranja) por OPEX e CAPEX",
            )
    with col_g2:
        with st.container(border=True):
            st.markdown("**Total gasto por tipo de serviço**")
            gasto_servico = (
                df_graficos.assign(servico_legivel=df_graficos["servico"].map(limpar_nome_servico))
                .groupby("servico_legivel")["valor_gasto"]
                .sum()
                .rename("Total gasto (R$)")
            )
            st.bar_chart(
                gasto_servico,
                color="#8B5CF6",
                alt="Gráfico de barras com o total gasto por tipo de serviço terceirizado",
            )

    df_tabela = df_filtrado[
        [
            "id_contrato",
            "status",
            "score_risco",
            "acao_sugerida",
            "responsavel",
            "prazo_sugerido",
            "modalidade",
            "classe_abc",
            "loja",
            "fornecedor",
            "formato_loja",
            "servico",
            "valor_contratado",
            "saldo_restante",
            "burn_rate_pct",
            "dias_para_vencer",
            "campos_faltantes",
            "validacao_fiscal",
        ]
    ].sort_values(["score_risco", "saldo_restante"], ascending=[False, True]).copy()

    df_tabela["formato_loja"] = df_tabela["formato_loja"].map(lambda x: ROTULOS_FORMATO.get(x, x))
    df_tabela["modalidade"] = df_tabela["modalidade"].map(lambda x: ROTULOS_MODALIDADE.get(x, x))
    df_tabela["servico"] = df_tabela["servico"].map(limpar_nome_servico)
    df_tabela["status"] = df_tabela["status"].map(lambda x: ROTULOS_STATUS.get(x, x))
    df_tabela["validacao_fiscal"] = df_tabela["validacao_fiscal"].replace({"Sim": "✅ Sim", "Nao": "❌ Não"})
    df_tabela["valor_contratado"] = df_tabela["valor_contratado"].round(0).astype(int)
    df_tabela["saldo_restante"] = df_tabela["saldo_restante"].round(0).astype(int)

    f_crit = int((df_filtrado["status"] == "CRITICO").sum())
    f_aten = int((df_filtrado["status"] == "ATENCAO").sum())
    f_ok = int((df_filtrado["status"] == "OK").sum())

    qtd_exibidos_fmt = f"{len(df_filtrado):,}".replace(",", ".")
    with st.container(border=True):
        st.markdown(
            f"**Contratos exibidos ({qtd_exibidos_fmt} de {qtd_total_fmt})** — "
            f":red[🔴 Críticos: **{f_crit}**] · "
            f":orange[🟡 Atenção: **{f_aten}**] · "
            f":green[🟢 Em dia: **{f_ok}**]"
        )
        st.dataframe(
            df_tabela,
            hide_index=True,
            column_config={
                "id_contrato": st.column_config.TextColumn("Contrato", pinned=True),
                "status": st.column_config.TextColumn("Alarme", pinned=True),
                "score_risco": st.column_config.ProgressColumn(
                    "Risco (0–100)",
                    min_value=0,
                    max_value=100,
                    format="%d",
                ),
                "acao_sugerida": st.column_config.TextColumn("Ação sugerida"),
                "responsavel": st.column_config.TextColumn("Responsável"),
                "prazo_sugerido": st.column_config.TextColumn("Prazo"),
                "modalidade": st.column_config.TextColumn("Tipo"),
                "classe_abc": st.column_config.TextColumn("Curva ABC"),
                "loja": st.column_config.TextColumn("Unidade"),
                "fornecedor": st.column_config.TextColumn("Fornecedor"),
                "formato_loja": st.column_config.TextColumn("Formato"),
                "servico": st.column_config.TextColumn("Serviço"),
                "valor_contratado": st.column_config.NumberColumn("Contratado (R$)", format="localized"),
                "saldo_restante": st.column_config.NumberColumn("Saldo (R$)", format="localized"),
                "burn_rate_pct": st.column_config.ProgressColumn(
                    "Consumo (%)",
                    min_value=0,
                    max_value=165,
                    format="%.1f%%",
                ),
                "dias_para_vencer": st.column_config.NumberColumn("Dias p/ vencer", format="%d"),
                "campos_faltantes": st.column_config.NumberColumn("Campos faltantes", format="%d"),
                "validacao_fiscal": st.column_config.TextColumn("Fiscal OK?"),
            },
            alt="Tabela de contratos terceirizados das lojas com alarmes coloridos, barra de risco, tipo e consumo",
        )

    # Passo 5 dentro da VERA: exportar plano de acao (CSV) e gerar rascunho de cobranca
    df_export = df_filtrado[
        [
            "id_contrato",
            "loja",
            "fornecedor",
            "modalidade",
            "classe_abc",
            "valor_contratado",
            "saldo_restante",
            "score_risco",
            "status",
            "acao_sugerida",
            "responsavel",
            "prazo_sugerido",
        ]
    ].sort_values(["score_risco", "saldo_restante"], ascending=[False, True]).copy()
    df_export["status_retorno"] = ""
    csv_plano = df_export.to_csv(sep=";", index=False).encode("utf-8-sig")

    col_p1, col_p2 = st.columns([1, 2])
    with col_p1:
        st.download_button(
            label=":material/download: Baixar Plano de Ação (CSV p/ Excel)",
            data=csv_plano,
            file_name="plano_acao_vera.csv",
            mime="text/csv",
            width="stretch",
        )
    with col_p2:
        with st.expander(":material/mail: Gerar rascunho de e-mail de cobrança"):
            top_email = df_export.head(5)
            cabecalho_tab = (
                "| Contrato | Unidade | Saldo (BRL) | Score | Ação Sugerida | Responsável | Prazo |\n"
                "| :--- | :--- | ---: | :---: | :--- | :--- | :---: |"
            )
            linhas_email = []
            for _, row in top_email.iterrows():
                saldo_fmt = f"{round(row['saldo_restante']):,}".replace(",", ".")
                linhas_email.append(
                    f"| {row['id_contrato']} | {row['loja']} | {saldo_fmt} | {row['score_risco']} "
                    f"| {row['acao_sugerida']} | {row['responsavel']} | {row['prazo_sugerido']} |"
                )
            tabela_txt = (
                cabecalho_tab + "\n" + "\n".join(linhas_email)
                if linhas_email
                else "Nenhum contrato no filtro atual."
            )
            exposicao_recorte = formatar_brl(float(df_filtrado["valor_contratado"].sum()))
            resumo_5a = resumo_anual_historico(df_hist)
            conf_2024 = resumo_5a.loc[2024, "conformidade_media_pct"] if 2024 in resumo_5a.index else 0.0
            conf_2026 = resumo_5a.loc[2026, "conformidade_media_pct"] if 2026 in resumo_5a.index else 0.0
            desvio_2026 = resumo_5a.loc[2026, "desvio_pct"] if 2026 in resumo_5a.index else 0.0

            st.caption("Dica: copie o assunto no botão à direita e selecione o corpo abaixo (Ctrl+C) para colar no Gmail/Outlook com a tabela formatada!")
            assunto_t2 = f"Alinhamento de Contratos ({len(df_filtrado)} itens · {f_crit} críticos) — Indícios para Conferência"
            st.markdown("**Assunto:**")
            st.code(assunto_t2, language=None)
            with st.container(border=True):
                st.markdown(
                    "Olá, time!\n\n"
                    f"No acompanhamento semanal da VERA, isolamos **{len(df_filtrado)} contratos** neste recorte "
                    f"(exposição total de **{exposicao_recorte.replace('$', '&#36;')}**), com **{f_crit}** em nível crítico.\n\n"
                    f"**Contexto histórico (5 anos):** a conformidade da rede evoluiu de **{conf_2024:.1f}% (2024)** "
                    f"para **{conf_2026:.1f}% (2026)**, com desvio orçamentário atual em **{desvio_2026:+.2f}%**. "
                    "Atuar nos casos prioritários abaixo garante a manutenção dessa melhoria.\n\n"
                    "**Principais itens prioritários para conferência antes da próxima medição:**\n\n"
                    f"{tabela_txt}\n\n"
                    "Reforçamos que os pontos acima representam *indícios nos registros para conferência* "
                    "documental/fiscal. Em anexo segue a planilha `plano_acao_vera.csv` para registro do retorno.\n\n"
                    "Obrigado!",
                    unsafe_allow_html=True,
                )

else:
    st.subheader("Evolução histórica dos contratos (2022 a 2026)")
    st.caption(
        "Compare a visão anual (tendência geral) com a visão mensal (detalhe de 60 meses) "
        "para acompanhar a queda de controle em 2024 e a recuperação em 2025–2026."
    )

    lista_contratos_t3 = ["Todos os contratos"] + (
        df.sort_values("score_risco", ascending=False)["id_contrato"]
        + " — "
        + df.sort_values("score_risco", ascending=False)["loja"]
    ).tolist()
    contrato_t3 = st.selectbox(
        "Filtrar 1 contrato específico (escolha na lista ou digite código/loja)",
        options=lista_contratos_t3,
        index=0,
        key="filtro_contrato_t3",
    )

    col_t3_f1, col_t3_f2 = st.columns([1, 1])
    with col_t3_f1:
        filtro_status_t3 = st.segmented_control(
            "Situação do contrato",
            options=["Todos", "CRITICO", "ATENCAO", "OK"],
            format_func=lambda x: ROTULOS_STATUS[x],
            default="Todos",
            key="status_t3",
        )
    with col_t3_f2:
        filtro_canal_t3 = st.segmented_control(
            "Formato de loja",
            options=["Todos", "Shopping", "Posto_DriveThru", "Food_Truck"],
            format_func=lambda x: ROTULOS_FORMATO_FILTRO[x],
            default="Todos",
            key="canal_t3",
        )

    col_t3_f3, col_t3_f4 = st.columns([1, 1], vertical_alignment="bottom")
    with col_t3_f3:
        filtro_abc_t3 = st.segmented_control(
            "Peso financeiro (Curva ABC · % do valor em R$)",
            options=["Todas", "A", "B", "C"],
            format_func=lambda x: ROTULOS_ABC[x],
            default="Todas",
            key="abc_t3",
            help="Critério financeiro (Pareto): Classe A = top 80% do valor contratado | B = 80% a 95% | C = últimos 5%.",
        )
    with col_t3_f4:
        apenas_excecoes_t3 = st.toggle(
            "Somente pendências (desvios)",
            value=False,
            key="excecoes_t3",
        )

    col_t1, col_t2, col_t3 = st.columns([1.2, 1.0, 1.3])
    with col_t1:
        granularidade = st.segmented_control(
            "Visão do período",
            options=["Anual (5 anos)", "Mensal (60 meses)"],
            default="Anual (5 anos)",
        )
    with col_t2:
        filtro_mod = st.segmented_control(
            "Modalidade",
            options=["Todas", "OPEX", "CAPEX"],
            default="Todas",
        )
    with col_t3:
        anos_disp = sorted(df_hist["ano"].unique().tolist())
        ano_ini, ano_fim = st.select_slider(
            "Filtrar intervalo de anos",
            options=anos_disp,
            value=(anos_disp[0], anos_disp[-1]),
        )

    # Aplica os mesmos filtros da Tela 2 sobre os contratos para estimar a curva do recorte
    df_recorte_t3 = df.copy()
    if contrato_t3 != "Todos os contratos":
        id_t3 = contrato_t3.split(" — ")[0]
        df_recorte_t3 = df_recorte_t3[df_recorte_t3["id_contrato"] == id_t3]
    if apenas_excecoes_t3:
        df_recorte_t3 = df_recorte_t3[
            (df_recorte_t3["status"] != "OK")
            | (df_recorte_t3["validacao_fiscal"] == "Nao")
            | (df_recorte_t3["campos_faltantes"] > 0)
        ]
    if filtro_status_t3 and filtro_status_t3 != "Todos":
        df_recorte_t3 = filtrar_contratos(df_recorte_t3, "status", filtro_status_t3)
    if filtro_canal_t3 and filtro_canal_t3 != "Todos":
        df_recorte_t3 = filtrar_contratos(df_recorte_t3, "formato_loja", filtro_canal_t3)
    if filtro_abc_t3 and filtro_abc_t3 != "Todas":
        df_recorte_t3 = filtrar_contratos(df_recorte_t3, "classe_abc", filtro_abc_t3)
    if filtro_mod and filtro_mod != "Todas":
        df_recorte_t3 = df_recorte_t3[df_recorte_t3["modalidade"] == filtro_mod]

    df_h = df_hist[(df_hist["ano"] >= ano_ini) & (df_hist["ano"] <= ano_fim)].copy()
    if filtro_mod and filtro_mod != "Todas":
        df_h = df_h[df_h["modalidade"] == filtro_mod]

    # Ajusta a serie historica proporcionalmente ao recorte selecionado nos filtros acima
    df_base_mod = df if (not filtro_mod or filtro_mod == "Todas") else df[df["modalidade"] == filtro_mod]
    total_base_mod = float(df_base_mod["valor_contratado"].sum())
    total_recorte_t3 = float(df_recorte_t3["valor_contratado"].sum())
    peso_recorte = (total_recorte_t3 / total_base_mod) if total_base_mod > 0 else 0.0
    usando_recorte = len(df_recorte_t3) < len(df_base_mod)

    if usando_recorte:
        df_h["valor_orcado"] = (df_h["valor_orcado"] * peso_recorte).round(2)
        if len(df_recorte_t3) > 0:
            burn_recorte = float(df_recorte_t3["burn_rate_pct"].mean())
            burn_base = float(df_base_mod["burn_rate_pct"].mean()) or 1.0
            fator_burn = burn_recorte / burn_base
            taxa_ok_recorte = float((df_recorte_t3["validacao_fiscal"] == "Sim").mean())
            taxa_ok_base = float((df_base_mod["validacao_fiscal"] == "Sim").mean()) or 1.0
            fator_conf = taxa_ok_recorte / taxa_ok_base
            df_h["valor_realizado"] = (df_h["valor_realizado"] * peso_recorte * fator_burn).round(2)
            df_h["conformidade_pct"] = (df_h["conformidade_pct"] * fator_conf).clip(0, 100).round(1)
        else:
            df_h["valor_realizado"] = 0.0
            df_h["conformidade_pct"] = 0.0
        df_h["desvio_brl"] = (df_h["valor_realizado"] - df_h["valor_orcado"]).round(2)
        peso_qtd = len(df_recorte_t3) / len(df_base_mod) if len(df_base_mod) else 0.0
        df_h["contratos_criticos"] = (df_h["contratos_criticos"] * peso_qtd).round(2)
        st.caption(
            f"📌 Recorte ativo: **{len(df_recorte_t3):,} contratos** "
            f"({peso_recorte * 100:.2f}% do valor da modalidade) — curva ajustada ao perfil real de consumo e conformidade do filtro.".replace(",", ".")
        )

    resumo_anual_filtrado = resumo_anual_historico(df_h).reset_index()

    # Alertas e KPIs do periodo filtrado (mesma logica visual da Tela 2)
    orcado_per = float(df_h["valor_orcado"].sum())
    realizado_per = float(df_h["valor_realizado"].sum())
    desvio_per_brl = realizado_per - orcado_per
    desvio_per_pct = ((desvio_per_brl / orcado_per) * 100) if orcado_per else 0.0
    pior_linha = resumo_anual_filtrado.loc[resumo_anual_filtrado["conformidade_media_pct"].idxmin()]
    melhor_linha = resumo_anual_filtrado.loc[resumo_anual_filtrado["conformidade_media_pct"].idxmax()]

    with st.container(horizontal=True):
        st.metric("Orçado no período", formatar_brl(orcado_per), border=True)
        st.metric("Realizado no período", formatar_brl(realizado_per), border=True)
        st.metric("Desvio acumulado", f"{desvio_per_pct:+.2f}%", border=True)
        st.metric(
            "Pior conformidade",
            f"{pior_linha['conformidade_media_pct']:.1f}% ({int(pior_linha['ano'])})",
            border=True,
        )
        st.metric(
            "Melhor conformidade",
            f"{melhor_linha['conformidade_media_pct']:.1f}% ({int(melhor_linha['ano'])})",
            border=True,
        )

    if desvio_per_brl > 0:
        st.warning(
            f"🔴 **Alerta no recorte ({ano_ini}–{ano_fim} · {filtro_mod}):** "
            f"estouro acumulado de **{formatar_brl(desvio_per_brl)} ({desvio_per_pct:+.2f}%)**, "
            f"com ponto crítico de governança em **{int(pior_linha['ano'])}** "
            f"({pior_linha['conformidade_media_pct']:.1f}% de conformidade)."
        )
    else:
        st.success(
            f"🟢 **Período sob controle ({ano_ini}–{ano_fim} · {filtro_mod}):** "
            f"economia acumulada de **{formatar_brl(abs(desvio_per_brl))} ({desvio_per_pct:+.2f}%)** "
            f"e pico de conformidade em **{int(melhor_linha['ano'])}** "
            f"({melhor_linha['conformidade_media_pct']:.1f}%)."
        )

    if granularidade == "Anual (5 anos)":
        serie = (
            df_h.groupby("ano")
            .agg(
                Orçado=("valor_orcado", "sum"),
                Realizado=("valor_realizado", "sum"),
                Conformidade=("conformidade_pct", "mean"),
            )
            .round(2)
        )
        serie.index = serie.index.astype(str)
    else:
        serie = (
            df_h.groupby("ano_mes")
            .agg(
                Orçado=("valor_orcado", "sum"),
                Realizado=("valor_realizado", "sum"),
                Conformidade=("conformidade_pct", "mean"),
            )
            .round(2)
        )

    col_e1, col_e2 = st.columns(2)
    with col_e1:
        with st.container(border=True):
            st.markdown("**Evolução Financeira: Orçado x Realizado (R$)**")
            st.line_chart(
                serie[["Orçado", "Realizado"]],
                color=["#3B82F6", "#EF4444"],
                alt="Gráfico de linha comparando valor orçado (azul) e realizado (vermelho) ao longo dos últimos 5 anos",
            )
    with col_e2:
        with st.container(border=True):
            st.markdown("**Evolução de Governança: Taxa de Conformidade (%)**")
            st.line_chart(
                serie[["Conformidade"]],
                color=["#10B981"],
                alt="Gráfico de linha verde da taxa de conformidade contratual mostrando queda em 2024 e recuperação em 2025-2026",
            )

    resumo_anual_exib = resumo_anual_filtrado.copy()
    for col_val in ("valor_orcado", "valor_realizado", "desvio_brl"):
        resumo_anual_exib[col_val] = resumo_anual_exib[col_val].round(0).astype(int)

    with st.container(border=True):
        st.markdown(f"**Consolidado Anual ({ano_ini}–{ano_fim})**")
        st.dataframe(
            resumo_anual_exib,
            hide_index=True,
            column_config={
                "ano": st.column_config.NumberColumn("Ano", format="%d", pinned=True),
                "valor_orcado": st.column_config.NumberColumn("Orçado (R$)", format="localized"),
                "valor_realizado": st.column_config.NumberColumn("Realizado (R$)", format="localized"),
                "desvio_brl": st.column_config.NumberColumn("Desvio (R$)", format="localized"),
                "media_criticos_mes": st.column_config.NumberColumn("Média Críticos/Mês", format="%.1f"),
                "conformidade_media_pct": st.column_config.NumberColumn("Conformidade (%)", format="%.1f%%"),
                "desvio_pct": st.column_config.NumberColumn("Desvio (%)", format="%.2f%%"),
            },
            alt="Tabela consolidada anual de orçamento, realizado, desvio e conformidade no período filtrado",
        )

    csv_hist = df_h.to_csv(sep=";", index=False).encode("utf-8-sig")
    col_ht1, col_ht2 = st.columns([1, 2])
    with col_ht1:
        st.download_button(
            label=":material/download: Baixar Histórico Filtrado (CSV p/ Excel)",
            data=csv_hist,
            file_name=f"historico_vera_{ano_ini}_{ano_fim}.csv",
            mime="text/csv",
            width="stretch",
        )
    with col_ht2:
        with st.expander(":material/mail: Gerar rascunho de e-mail executivo (Visão Temporal)"):
            cab_t = (
                "| Ano | Orçado (BRL) | Realizado (BRL) | Desvio (BRL) | Desvio (%) | Críticos/Mês | Conformidade (%) |\n"
                "| :---: | ---: | ---: | ---: | ---: | ---: | ---: |"
            )
            linhas_t = []
            for _, row in resumo_anual_filtrado.iterrows():
                orc_f = f"{round(row['valor_orcado']):,}".replace(",", ".")
                real_f = f"{round(row['valor_realizado']):,}".replace(",", ".")
                desv_f = f"{round(row['desvio_brl']):,}".replace(",", ".")
                linhas_t.append(
                    f"| {int(row['ano'])} | {orc_f} | {real_f} | {desv_f} | "
                    f"{row['desvio_pct']:+.2f}% | {row['media_criticos_mes']:.1f} | {row['conformidade_media_pct']:.2f}% |"
                )
            tab_temporal = cab_t + "\n" + "\n".join(linhas_t)
            mod_label = filtro_mod if filtro_mod else "Todas"
            crit_hoje_mod = int((df_recorte_t3["status"] == "CRITICO").sum())
            exp_hoje_mod = formatar_brl(
                float(df_recorte_t3.loc[df_recorte_t3["status"] == "CRITICO", "valor_contratado"].sum())
            )
            recorte_titulo = contrato_t3 if contrato_t3 != "Todos os contratos" else f"{len(df_recorte_t3)} contratos ({mod_label})"
            st.caption("Dica: copie o assunto no botão à direita e selecione o corpo abaixo (Ctrl+C) para colar no Gmail/Outlook com a tabela formatada!")
            assunto_t3 = f"Panorama Histórico ({ano_ini}–{ano_fim}) — {recorte_titulo}"
            st.markdown("**Assunto:**")
            st.code(assunto_t3, language=None)
            with st.container(border=True):
                st.markdown(
                    "Olá, time!\n\n"
                    f"No recorte **{recorte_titulo}** de **{ano_ini} a {ano_fim}**, o desvio acumulado foi de "
                    f"**{formatar_brl(desvio_per_brl).replace('$', '&#36;')} ({desvio_per_pct:+.2f}%)**. "
                    f"O pior nível de governança ocorreu em **{int(pior_linha['ano'])}** ({pior_linha['conformidade_media_pct']:.1f}% de conformidade) "
                    f"e o melhor em **{int(melhor_linha['ano'])}** ({melhor_linha['conformidade_media_pct']:.1f}%).\n\n"
                    "**Resumo consolidado por ano:**\n\n"
                    f"{tab_temporal}\n\n"
                    f"**Conexão com a fila atual do recorte:** hoje temos **{crit_hoje_mod} contratos** em nível crítico "
                    f"(**{exp_hoje_mod.replace('$', '&#36;')}** em exposição) sinalizados como *indício nos registros para conferência*.\n\n"
                    "**Próximo passo recomendado:** priorizar a conferência dos contratos críticos de maior peso financeiro (Classe A) "
                    "junto aos gestores e fiscais das unidades, sustentando o patamar de conformidade atual e evitando regressão aos desvios registrados em 2024.\n\n"
                    f"Em anexo: `historico_vera_{ano_ini}_{ano_fim}.csv` e os gráficos de evolução.\n\n"
                    "Obrigado!",
                    unsafe_allow_html=True,
                )
