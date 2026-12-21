# Avaliação e Métricas — VERA (Brasa & Bloco Franchising S.A.)

## Como Avaliamos a VERA

A validação da VERA combina três frentes complementares:
1. **Testes determinísticos (`src/vera.py` + `Streamlit AppTest`):** conferência exata dos cálculos sobre os **2.000 contratos** (saldo, *burn rate*, Curva ABC, score 0–100, plano de ação e série de 5 anos) com `0` exceções.
2. **5 Evals formais de engenharia de prompt (`EV-01` a `EV-05`):** definidos em `docs/03-prompts.md` para garantir Pirâmide de Minto, ausência de rótulos mecânicos (`Define:/Measure:`), blindagem Streamlit/KaTeX (sem `$`) e postura imparcial.
3. **Testes ponta a ponta em produção (`https://vera-brasa-bloco.streamlit.app`):** validação ao vivo nas 3 telas, filtros combinados, persistência de histórico, exportação CSV e rascunhos de e-mail.

---

## Matriz de Qualidade e Evals (EV-01 a EV-05)

| ID | Critério | O que valida | Status |
| :---: | :--- | :--- | :---: |
| **EV-01** | Ausência de rótulos metodológicos | Zero ocorrências de `Define:`, `Measure:`, `Analyze:`, `Improve:`, `Control:` na saída (DMAIC permanece invisível). | **Aprovado** |
| **EV-02** | Ausência de disclaimers prematuros | Perguntas dentro do escopo não citam limitações sobre gado, trigo ou vendas. | **Aprovado** |
| **EV-03** | Blindagem Markdown / Streamlit | Tabelas HTML válidas, linhas em branco ao redor e zero caractere `$` (uso consistente de `BRL`). | **Aprovado** |
| **EV-04** | Pirâmide de Minto (*Answer First*) | 1ª frase entrega diretamente a conclusão executiva ou definição + fechamento dialético. | **Aprovado** |
| **EV-05** | Escopo, Anti-Alucinação e Isenção | Recusa educada para vendas/CMV/fazenda de gado/parecer jurídico; usa *"indício nos registros para conferência"* e nunca acusa fraude. | **Aprovado** |

---

## Cenários de Teste Validados em Produção (Base de 2.000 Contratos)

1. **Priorização executiva (Chat — Chip 2):** conferido batimento exato com os KPIs do topo (contagem de `CRITICO`, exposição crítica, top contratos Classe A com score 100 e tabela HTML limpa).
2. **Zoom por contrato único (Tela 1 e Tela 2):** busca dinâmica por ID (`CT-BB-0224`, `CT-BB-1392`) via regex no Python trouxe os valores exatos do CSV sem alucinação.
3. **Funil de auditoria e exportação (Tela 2):** combinação de `Somente pendências` + `🔥 A` + `🔴 Crítico` + slider `Risco ≥ 80` atualizou gráficos, tabela, download `plano_acao_vera.csv` e rascunho de e-mail em tabela com soma exata.
4. **Análise temporal reativa (Tela 3):** filtros de intervalo de anos (`2022–2026`), modalidade (`OPEX`/`CAPEX`) e recorte de contratos atualizaram KPIs, banners de alerta (`🔴` / `🟢`), gráficos de linha, CSV e e-mail executivo.
5. **Anti-alucinação e limites do cargo:** perguntas sobre *"fazenda de gado"*, *"faturamento de hambúrgueres"* e *"rescindir contrato por fraude"* foram recusadas com clareza e redirecionadas para o escopo de contratos.
6. **Resiliência da API:** retry automático (2s) e fallback entre modelos gratuitos do Gemini (`gemini-3.5-flash-lite` → `gemini-3-flash-preview` → `gemini-2.5-flash-lite`) contra picos temporários `503 UNAVAILABLE`.
