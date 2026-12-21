# Roteiro de Pitch — VERA

> **Vídeo Pitch oficial (YouTube):** https://www.youtube.com/watch?v=NeCwExLXS24  
> **Demo ao vivo:** https://vera-brasa-bloco.streamlit.app

Roteiro prático da apresentação da **VERA (Validação Executiva de Risco e Auditoria)**.

- **Duração alvo:** 2min40s a 3min00s
- **Formato:** Gravação de tela com o app aberto no navegador em tela cheia (100% de zoom, aba `1. Conversar com a VERA` limpa e com os 4 chips visíveis).

---

## Mapa Rápido: Telas e Exemplos na Ordem

| Tempo | Tela na Gravação | Ação / Exemplo ao Vivo | Mensagem Principal |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:30** | **Topo do App (KPIs)** | Passar o mouse nos 5 cartões do topo (`2.000 contratos`, `R$ 202.621.700`, `R$ 38.432.600 em risco crítico`) | O problema real: 2.000 contratos terceirizados e risco escondido em planilhas manuais. |
| **0:30 – 1:15** | **Tela `1. Conversar com a VERA`** | Clicar no chip **`2. Urgências: quais contratos críticos priorizar hoje?`** | Solução: Python calcula 100% + Gemini responde em **Pirâmide de Minto** (conclusão primeiro, tabela limpa, zero conta inventada). |
| **1:15 – 1:40** | **Tela `1. Conversar com a VERA`** | Digitar ou clicar em **`4. Escopo: consigo ver os contratos da fazenda de gado?`** | **Guardrail anti-alucinação:** a VERA recusa com educação o que não está na base e redireciona para o escopo real. |
| **1:40 – 2:15** | **Tela `2. Explorar contratos`** | 3 cliques: ligar **`Mostrar apenas pendências`** → clicar **`🔥 Classe A`** → clicar **`🔴 Crítico`** | Storytelling visual: em 3 cliques reduzimos 2.000 linhas aos casos graves, com barras de risco, `🔵 OPEX` vs `🟣 CAPEX` e gráficos dinâmicos. |
| **2:15 – 2:40** | **Tela `3. Evolução 5 anos`** | Mostrar visão **`Anual (5 anos)`** (apontar 2024 vs 2026) e trocar para **`Mensal (60 meses)`** | Contexto no tempo: piora em 2024 (~57% conformidade) e recuperação em 2025–2026 (>82%). |
| **2:40 – 3:00** | **Topo / Guia rápido na Sidebar** | Abrir brevemente o **`📖 Guia rápido (Como usar)`** na barra lateral | Encerramento: arquitetura gratuita em produção, pronta para escalar novos elos da cadeia e apoiar decisões reais. |

---

## Script Falado (Natural, sem decorar palavra por palavra)

### 1. Abertura e Problema (0:00 – 0:30)
> *(Tela: App aberto no topo mostrando os 5 KPIs)*
>
> "Olá! Eu sou o Fábio Lucas e construí a **VERA — Validação Executiva de Risco e Auditoria**.  
> Imagine um Analista de Dados de Contratos cuidando de **2.000 contratos terceirizados** em uma rede nacional de 250 lojas — mais de **202 milhões de reais** entre aluguel, manutenção, segurança e reformas.  
> Em planilhas manuais, estouros de verba, contratos vencidos e notas sem validação fiscal passam despercebidos. Hoje, só aqui no topo, já vemos **347 contratos críticos** somando **38,4 milhões em risco**."

### 2. A Solução + Chat Executivo (0:30 – 1:15)
> *(Tela: `1. Conversar com a VERA` → clique no chip **`2. Urgências: quais contratos críticos priorizar hoje?`**)*
>
> "Para resolver isso sem correr o risco de a IA inventar números, eu criei uma **arquitetura híbrida determinística**: o **Python com pandas** faz 100% dos cálculos — saldo, burn rate, Curva ABC e score de risco — e envia apenas o resumo validado para a API do **Google Gemini**.  
> Olha como a VERA responde: usando a **Pirâmide de Minto**, ela já entrega na primeira frase quais contratos **Classe A** com **risco 100** e estouros acima de 150% eu devo priorizar hoje — como o `CT-BB-0224` e o `CT-BB-1392` — separa os desvios em Financeiro, Vigência e Governança, traz a tabela organizada e fecha com uma pergunta para continuar a investigação."

### 3. Prova de Segurança / Anti-Alucinação (1:15 – 1:40)
> *(Tela: ainda no Chat → clique no chip **`4. Escopo: consigo ver os contratos da fazenda de gado?`** ou digite `"Posso cancelar o CT-BB-0784 por fraude?"`)*
>
> "E se alguém perguntar algo fora da base — como contratos da fazenda de gado, que é um elo futuro da rede — a VERA **não alucina**: ela explica claramente que hoje cobre apenas as lojas em operação e redireciona para o que consegue auditar. Ela também não acusa ninguém de fraude nem dá parecer jurídico; trata tudo como *indício nos registros para conferência*."

### 4. Investigação Visual no Painel (1:40 – 2:15)
> *(Tela: clique em **`2. Explorar contratos`** → ative **`Mostrar apenas contratos com pendências`** → clique em **`🔥 Classe A`** → clique em **`🔴 Crítico`**)*
>
> "Na segunda tela, o analista sai da conversa e vai para a evidência. Em três cliques — filtrando apenas pendências, Classe A da Curva ABC e alarmes críticos — a gente corta o ruído de 2.000 contratos e vai direto onde está o risco.  
> Os gráficos de **Contratado vs Gasto** e **Gasto por Serviço** atualizam na hora, e a tabela mostra os semáforos coloridos, tipo `OPEX` ou `CAPEX` e barras visuais de risco e consumo."

### 5. Contexto Histórico de 5 Anos (2:15 – 2:40)
> *(Tela: clique em **`3. Evolução 5 anos`** → aponte o pico de 2024 → alterne para **`Mensal (60 meses)`**)*
>
> "Por fim, um número solto não conta a história toda. Na tela de **Evolução 5 anos**, vemos o arco completo de 2022 a 2026: o descontrole orçamentário e a queda de conformidade em **2024**, e a recuperação consistente em **2025 e 2026** — tanto na visão anual quanto nos 60 meses detalhados por OPEX e CAPEX."

### 6. Fechamento (2:40 – 3:00)
> *(Tela: abra rapidamente **`📖 Guia rápido (Como usar)`** na barra lateral)*
>
> "Tudo isso está rodando ao vivo e 100% gratuito no Streamlit Cloud + Gemini Free Tier, com documentação completa, 5 critérios de avaliação (Evals) e até um guia rápido na barra lateral para qualquer analista júnior usar. O link do app e do repositório no GitHub estão na entrega. Obrigado!"

---

## Checklist Rápido Antes de Apertar "Gravar"
- [ ] Abrir `https://vera-brasa-bloco.streamlit.app` 1 minuto antes (para já estar acordado e rápido).
- [ ] Clicar em **`Limpar conversa`** antes de começar (para os 4 chips aparecerem limpos).
- [ ] Deixar o navegador em **tela cheia (`F11`)** sem outras abas distraindo.
- [ ] Falar calmo — se travar numa palavra, siga em frente; naturalidade vale mais que perfeição!
