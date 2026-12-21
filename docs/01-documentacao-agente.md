# Documentação do Agente — VERA (Brasa & Bloco Franchising S.A.)

## Caso de Uso

### Contexto do Negócio
A **Brasa & Bloco Franchising S.A.** é uma rede nacional terceirizada de franquias de hambúrgueres, operando em 250 lojas divididas em três formatos:
- `Shopping` (100 unidades — alto volume financeiro)
- `Posto_DriveThru` (85 unidades — maior concentração de obras/CAPEX e riscos críticos)
- `Food_Truck` (65 unidades — operação enxuta em expansão)

A v1 cobre o elo **`Lojas_Operacao`** (**2.000 contratos ativos** em `OPEX` e `CAPEX` + série histórica mensal de 5 anos, 2022–2026), já estruturada com a coluna `elo_cadeia` para futura **integração vertical** (pecuária/gado, plantação de trigo, indústria de *blend* e pão, obras e logística).

### Problema
Gerenciar **2.000 contratos terceirizados** (~R\$ 202,6 milhões) em planilhas manuais esconde grandes estouros de verba, contratos vencidos em operação, notas sem validação fiscal e descrições genéricas (`"diversos"`, `"outros"`, `"geral"`, `"ajuste"`). Por outro lado, enviar dados brutos direto para uma IA Generativa sem validação determinística gera erros de cálculo e alucinações numéricas.

### Solução
A **VERA** (*Validação Executiva de Risco e Auditoria*) adota uma **arquitetura híbrida determinística**:
1. **Motor Determinístico em Python + `pandas` (`src/vera.py`):** realiza 100% dos cálculos (saldo, *burn rate*, Curva ABC financeira, score de risco 0–100, classificação `OK` / `ATENCAO` / `CRITICO`, ação sugerida, responsável, prazo e agregação de 5 anos).
2. **Camada Semântica com IA (`src/prompts.py` + Google Gemini API):** recebe apenas os resumos validados + Top 20 críticos + busca dinâmica por ID via regex, e responde em **Pirâmide de Minto (conclusão primeiro)**, pilares MECE (*Financeiro*, *Vigência*, *Governança*), raciocínio DMAIC interno invisível, **Linguagem Simples** e fechamento dialético.
3. **Interface Web Executiva (`src/app.py` em Streamlit):** 3 telas integradas (`1. Conversar com a VERA`, `2. Explorar contratos`, `3. Evolução 5 anos`) com filtros padronizados (incluindo seleção de 1 contrato único), semáforos coloridos, exportação de Plano de Ação em CSV e gerador de e-mail em tabela.

### Público-Alvo
- **Analista de Dados de Contratos:** triagem diária, investigação por contrato/canal, exportação de fila de ação e preparação de relatórios.
- **Gestor de Contratos:** leitura rápida de KPIs, priorização executiva (Curva ABC + Score) e tomada de decisão.

---

## Persona e Tom de Voz

- **Nome:** VERA (*Validação Executiva de Risco e Auditoria*)
- **Personalidade:** Analítica, objetiva, imparcial e preventiva. Nunca substitui o julgamento humano.
- **Comunicação:** Português do Brasil natural, **Pirâmide de Minto** (resposta direta na 1ª frase), frases curtas na voz ativa, tabelas padronizadas em `BRL` e pergunta-gancho dialética ao final.

---

## Arquitetura (v1 — Em Produção)

Publicada gratuitamente em **`https://vera-brasa-bloco.streamlit.app`** (Streamlit Community Cloud + Google Gemini API Free Tier).

```mermaid
flowchart TD
    A["Analista / Gestor de Contratos"] -->|"Pergunta ou aplica filtros"| B["Interface Web Streamlit (src/app.py)"]
    B --> C["Motor Determinístico (src/vera.py — Python + pandas)"]
    C -->|"Audita 2.000 contratos + 5 anos (KPIs, Curva ABC, Score, Plano de Ação)"| D["Contexto Enxuto + Top 20 + IDs Citados"]
    D --> E["Google Gemini API (retry/fallback) + System Prompt XML (src/prompts.py)"]
    E -->|"Pirâmide de Minto + MECE + Zero Alucinação"| F["Resposta Executiva, CSV e Rascunho de E-mail"]
    F -->|"Validação humana e encaminhamento"| A
```

### Componentes

| Componente | Arquivo | Papel |
| :--- | :--- | :--- |
| **Interface Web** | `src/app.py` | 5 KPIs, 3 telas integradas com filtros padronizados, dropdown de contrato único, semáforos, exportação CSV, e-mail em tabela e critérios na sidebar. |
| **Motor Determinístico** | `src/vera.py` | Carrega os CSVs, calcula saldo, *burn rate*, Curva ABC, score 0–100, status, plano de ação (`if/elif/else`) e gerencia a chamada à API Gemini com retry/fallback. |
| **Engenharia de Prompt** | `src/prompts.py` | `SYSTEM_PROMPT` em tags XML, DMAIC invisível, Pirâmide de Minto, blindagem Markdown/KaTeX (`BRL`) e Few-Shot com dados reais. |
| **Base de Conhecimento** | `data/*.csv` | `contratos_lojas.csv` (2.000 contratos ativos, 6 perfis contrastantes) + `historico_mensal.csv` (5 anos, 120 linhas mensais). |

---

## Segurança, Anti-Alucinação e Limites do Cargo

- **Zero cálculo na IA:** 100% das contas são executadas em Python (`pandas`).
- **Grounding estrito:** a VERA nunca inventa números, contratos ou elos ainda não carregados.
- **Postura imparcial:** trata pendências como *"indício nos registros para conferência"*, nunca acusa fraude.
- **Limites declarados:** não analisa vendas comerciais/CMV, não emite parecer jurídico (OAB), não aprova/bloqueia pagamentos sozinha (*Human-in-the-Loop*) e não atesta execução física em campo.

## Roadmap (v2 — Pós-Entrega)
- **Lead Time de Assinatura (CLM):** medição de dias parados por etapa (*Comercial → Jurídico → Fiscal → Assinatura*) para identificar gargalos.
- **Persistência em SQLite:** histórico de justificativas e retornos dos fiscais.
- **Expansão Vertical:** novos elos (`Pecuaria`, `Agricultura_Trigo`, `Industria_Blend_Pao`, `Logistica`).
