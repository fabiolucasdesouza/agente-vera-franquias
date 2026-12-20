# Manual de Telas e Storytelling de Dados — VERA

Guia prático para o **Analista / Gestor de Dados Júnior** usar a **VERA** tela a tela, investigar desvios em 2.000 contratos e transformar os achados em um relatório executivo claro com **Storytelling de Dados**.

---

## 0. Os Primeiros 10 Segundos: O Pulso da Rede (Topo da Tela)

Antes de clicar em qualquer aba, leia os **5 cartões de KPIs no topo** da esquerda para a direita. Eles respondem à pergunta *"Como está a saúde da rede hoje?"*:

| Cartão no Topo | O que significa na prática | O que observar primeiro |
| :--- | :--- | :--- |
| **Total contratado** | Volume total sob gestão nos 2.000 contratos ativos das lojas. | Tamanho da responsabilidade financeira da rede. |
| **Consumo médio (Burn Rate)** | Percentual médio já gasto em relação ao contratado. | Se estiver muito alto (ex.: > 85%), há risco de falta de verba antes do fim da vigência. |
| **Valor em risco crítico** | Soma do valor contratado apenas dos contratos com alarme `🔴 Crítico`. | É o **número de impacto** para abrir seu relatório executivo. |
| **Validação fiscal** | Percentual de contratos com nota/validação fiscal regular (`✅ Sim`). | Tudo que falta para 100% é risco direto de glosa ou auditoria. |
| **Críticos / Atenção / Em dia** | Distribuição dos alarmes (`🔴 / 🟡 / 🟢`). | Mostra o tamanho da sua fila de ação versus o que já está saudável. |

> **Dica de Júnior:** nunca leve 2.000 linhas para uma reunião. Seu trabalho começa separando o que está `🟢 Em dia` do que exige decisão hoje (`🔴 Crítico`).

---

## 1. Tela `1. Conversar com a VERA` — Descoberta Guiada

Use esta tela quando você quer **entender o cenário rápido** ou **testar uma hipótese** em português natural.

### Como usar em 4 passos graduais
1. **Panorama:** clique no chip `1. Panorama: quanto já gastamos em OPEX e CAPEX?` para entender a divisão entre rotina operacional (`🔵 OPEX`) e obras/equipamentos (`🟣 CAPEX`).
2. **Urgências:** clique no chip `2. Urgências: quais contratos críticos priorizar hoje?` — a VERA já aplica a **Pirâmide de Minto** (entrega a prioridade na 1ª frase) e organiza os desvios em *Financeiro*, *Vigência* e *Governança*.
3. **Aprofundamento dialético:** toda resposta termina com uma **pergunta-gancho** oferecendo 2 caminhos. Responda a ela para cavar mais fundo (ex.: *"Detalhe os contratos críticos do formato Posto / Drive-Thru"*).
4. **Zoom em 1 contrato específico:** se um código chamou atenção (ex.: `CT-BB-0784`), pergunte direto: *"Me dê o diagnóstico completo do contrato CT-BB-0784"*. O Python puxa exatamente aquela linha para a VERA analisar.

> **Limpeza de sessão:** sua conversa fica salva enquanto você navega nas outras telas. Só apaga se você clicar em **`Limpar conversa`** na barra lateral ou recarregar a página.

---

## 2. Tela `2. Explorar contratos` — Caça aos Desvios

Aqui você deixa a conversa e vai para a **evidência auditável**. É desta tela que saem as provas e os gráficos do seu relatório.

### Roteiro de 4 cliques para achar o que importa (sem se perder em 2.000 linhas)
1. **Corte o ruído:** ative o botão **`Mostrar apenas contratos com pendências`**. Isso já esconde os contratos `🟢 Em dia` que não precisam de ação agora.
2. **Siga o dinheiro (Pareto):** em **`Importância financeira (Curva ABC)`**, clique em **`🔥 Classe A (maior impacto)`**. São os contratos que concentram 80% do valor da rede.
3. **Isole a urgência:** selecione **`🔴 Crítico`** em *Situação do contrato* — ou arraste o controle **`Nível mínimo de risco`** para **`80+`** para ver apenas os casos de urgência máxima (score 80 a 100).
4. **Compare por canal:** clique alternadamente em `🏬 Shopping`, `⛽ Posto / Drive-Thru` e `🚚 Food Truck` e observe os **2 gráficos acima da tabela** se atualizarem na hora:
   - **Gráfico da esquerda (Azul x Laranja):** se a barra laranja (*Gasto*) passar da barra azul (*Contratado*), você acabou de achar um **estouro orçamentário** naquele recorte.
   - **Gráfico da direita (Roxo):** mostra qual **tipo de serviço** (ex.: *Reforma CAPEX*, *Aluguel*, *Insumos*) está puxando o gasto.

### Como ler a tabela em 5 segundos
- **Alarme (`🔴 / 🟡 / 🟢`) + Barra `Risco (0–100)`:** a tabela já vem ordenada do maior risco para o menor. Olhe primeiro para quem tem barra cheia (`80–100`).
- **Tipo (`🔵 OPEX` / `🟣 CAPEX`):** ajuda a saber *quem* acionar (Operações vs. Engenharia/Obras).
- **Barra `Consumo (%)` + `Saldo (R$)`:** barra acima de `100%` e saldo negativo = estouro de verba (conferir se existe aditivo).
- **`Dias p/ vencer` negativo:** contrato vencido que precisa de renovação ou encerramento formal.
- **`Fiscal OK? = ❌ Não` ou `Campos faltantes > 0`:** indício nos registros para conferência antes de liberar novos pagamentos.

---

## 3. Tela `3. Evolução 5 anos` — Contexto e Tendência

Um número isolado no mês atual não conta a história toda. Use esta tela para responder: **"Estamos piorando ou melhorando ao longo do tempo?"**

### Como investigar
1. Comece na visão **`Anual (5 anos)`** com Modalidade **`Todas`**:
   - Olhe o gráfico **Orçado (Azul) x Realizado (Vermelho)**: repare onde a linha vermelha descola para cima da azul (**2024** — pico de descontrole).
   - Olhe o gráfico **Taxa de Conformidade (Verde)**: veja como a queda de governança em 2024 veio acompanhada do estouro financeiro, e como a recuperação em **2025–2026** trouxe o realizado de volta para dentro do orçamento.
2. Mude para **`Mensal (60 meses)`** e alterne entre **`OPEX`** e **`CAPEX`** para identificar em qual modalidade a curva oscilou mais.
3. Use a tabela **`Consolidado Anual (2022–2026)`** no final da página para copiar os números exatos (`Orçado`, `Realizado`, `Desvio %`, `Conformidade %`) para o seu relatório.

---

## 4. Como Montar Seu Relatório com Storytelling de Dados

Um bom relatório de dados não é um "despejo de gráficos" — ele conta uma história em **4 atos curtos** (usando a **Pirâmide de Minto**: a resposta vem primeiro!).

### Estrutura de 4 Atos
1. **Ato 1 — A Manchete (Conclusão Primeiro):** 1 frase com o valor em risco e o que precisa ser decidido hoje. *(Fonte: KPIs do topo + Tela 1)*
2. **Ato 2 — Onde Está o Fogo (Evidência em 3 Pilares):** mostre apenas o recorte `🔥 Classe A` + `🔴 Crítico` dividido em *Financeiro*, *Vigência* e *Governança*. *(Fonte: Tela 2)*
3. **Ato 3 — A Virada no Tempo (Contexto 2022–2026):** mostre que a rede já melhorou muito desde a crise de 2024 e que agir agora evita regressão. *(Fonte: Tela 3)*
4. **Ato 4 — Próximo Passo (Dono + Ação):** diga exatamente quem acionar (Gestor de Contratos, Fiscais de Loja ou Jurídico) e o que conferir — sempre com linguagem imparcial (*"indício nos registros para conferência"*).

---

### Modelo Pronto de Mini-Relatório (Copie e Adapte)

> **Assunto:** Alerta Executivo de Contratos — Priorização de Risco Classe A (Brasa & Bloco)
>
> **1. Conclusão Direta**  
> Hoje temos **188 contratos críticos** que somam **BRL 18,75 milhões** em exposição dentro de um portfólio de **2.000 contratos (BRL 197,47 milhões)**. A ação imediata deve priorizar os contratos **Classe A** com score de risco **100** (como `CT-BB-0784`, `CT-BB-0024` e `CT-BB-0216`).
>
> **2. Principais Evidências (Tela 2 — Explorar Contratos)**  
> - **Financeiro:** concentração de estouros em `🟣 CAPEX` e `Aluguel e Condomínio`, com consumo acima de 100%.  
> - **Vigência:** contratos com prazo vencido (`Dias p/ vencer < 0`) exigindo regularização de renovação ou encerramento.  
> - **Governança:** `3,1%` da rede ainda sem validação fiscal (`❌ Não`), caracterizando indício nos registros para conferência.
>
> **3. Contexto Histórico (Tela 3 — Evolução 5 Anos)**  
> Após o pico de desvio em **2024** (conformidade em ~57%), a rede recuperou o controle em **2025–2026** (conformidade acima de 82%). Atuar nesses casos críticos de Classe A é essencial para sustentar esse ganho.
>
> **4. Próximos Passos Recomendados**  
> - **Gestor de Contratos:** conferir existência de aditivos formais nos contratos Classe A com saldo negativo.  
> - **Fiscais das Unidades:** regularizar as notas fiscais pendentes e campos faltantes antes da próxima rodada de pagamento.
