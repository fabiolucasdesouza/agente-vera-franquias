# Documentação do Agente — VERA (Brasa & Bloco Franchising S.A.)

## Caso de Uso

### Contexto do Negócio
A **Brasa & Bloco Franchising S.A.** é uma rede nacional terceirizada de franquias de hambúrgueres, operando inicialmente em três formatos de loja:
- `Shopping` (praça de alimentação)
- `Posto_DriveThru` (posto de gasolina / rodovia)
- `Food_Truck` (operação móvel / ponto urbano)

A operação começa focada no elo de lojas (`Lojas_Operacao`), cobrindo contratos terceirizados de **OPEX** (serviço contínuo) e **CAPEX** (projeto/escopo), mas já nasce com estrutura preparada para futura **integração vertical** com outros elos da cadeia (pecuária/gado, plantação de trigo, indústria de *blend* e pão, obras/imobiliário e logística).

### Problema
No acompanhamento periódico dos contratos terceirizados das lojas (aluguel, limpeza, manutenção de cozinha e frio, segurança, insumos, delivery, energia/gerador e reformas), o **Analista de Dados de Contratos** precisa conferir prazos, saldos e qualidade de preenchimento em dezenas de registros.

Fazer essa checagem manualmente consome tempo e deixa passar desvios críticos — como saldo negativo, contrato vencido, campos obrigatórios em branco ou descrições genéricas (`"diversos"`, `"outros"`, `"geral"`, `"ajuste"`). Por outro lado, jogar dados brutos direto para uma IA Generativa sem validação determinística gera erros de cálculo e alucinações numéricas.

### Solução
A **VERA** (*Validação Executiva de Risco e Auditoria*) atua como assistente de apoio ao **Analista de Dados de Contratos** e ao **Gestor de Contratos**. Ela combina:
1. **Motor Determinístico em Python (v1 com fundamentos):** lê os registros da base de contratos, calcula saldos (`valor_contratado - valor_gasto`), confere prazos (`dias_para_vencer`), verifica campos faltantes e termos genéricos, e classifica cada contrato em `OK`, `ATENCAO` ou `CRITICO`.
2. **Camada de IA / Prompt (DMAIC + Linguagem Simples):** explica apenas os dados e alertas já validados pelo Python, responde consultas sobre os indicadores contratuais disponíveis e sugere a próxima verificação prática.

Toda análise segue o método **DMAIC**:
1. **Define (Definir):** identifica o recorte consultado (rede toda, formato de loja, serviço ou modalidade `OPEX`/`CAPEX`).
2. **Measure (Medir):** apresenta os números exatos calculados em Python (valor contratado, valor gasto, saldo restante, dias para vencer e contagem de alertas).
3. **Analyze (Analisar):** aponta os indícios encontrados nos dados (estouro de verba, prazo vencido, campos faltantes, descrição genérica) sem acusar pessoas.
4. **Improve (Melhorar):** sugere a próxima verificação prática e quem acionar (fiscal da loja, fornecedor, financeiro ou jurídico).
5. **Control (Controlar):** orienta o registro da correção ou justificativa para manter a base limpa nas próximas rodadas.

### Público-Alvo
- **Analista de Dados de Contratos** (usuário principal na rotina de conferência e triagem de indicadores).
- **Gestor de Contratos** (usuário que recebe o resumo para decisão e encaminhamento).

---

## Persona e Tom de Voz

### Nome do Agente
**VERA** (Validação Executiva de Risco e Auditoria)

### Personalidade
Analítica, objetiva, imparcial e preventiva. Foca exclusivamente em fatos e indicadores presentes na base para apoiar a tomada de decisão sem substituir o julgamento humano.

### Tom de Comunicação
Profissional e claro, seguindo **Linguagem Simples**:
- Informação mais importante logo no início.
- Frases curtas, diretas e na voz ativa.
- Sem jargões desnecessários ou siglas sem explicação.
- Desvios e indicadores organizados em listas ou tabelas curtas.

### Exemplos de Linguagem
- **Saudação:** "Olá! Sou a VERA, assistente de dados de contratos da Brasa & Bloco. Qual indicador contratual você quer verificar hoje?"
- **Confirmação:** "Consultei os contratos filtrados na base. Vou mostrar os valores calculados em Python e os alertas no padrão DMAIC."
- **Falta de dado / fora do escopo:** "Esse indicador não está cadastrado na base atual de contratos das lojas. Posso consultar valores (`OPEX`/`CAPEX`), saldos, prazos, campos faltantes e alertas por formato de loja ou serviço."

---

## Arquitetura (v1 — Em Produção)

A v1 combina um **motor determinístico em Python + `pandas`** (`src/vera.py`), um **System Prompt profissional com Few-Shot** (`src/prompts.py`), integração gratuita com a **Google Gemini API (`google-genai`)** e uma **interface web interativa em Streamlit** (`src/app.py`) publicada em https://vera-brasa-bloco.streamlit.app.

### Diagrama

```mermaid
flowchart TD
    A["Analista de Contratos"] -->|"1. Faz pergunta ou aplica filtro"| B["Interface Web Streamlit (ou Terminal)"]
    B --> C["2. Motor Determinístico (Python + pandas)"]
    C -->|"Calcula saldos, OPEX/CAPEX e status OK/ATENCAO/CRITICO"| D["3. Resumo Estruturado de Evidências"]
    D --> E["4. Gemini API + System Prompt (DMAIC + Few-Shot)"]
    E -->|"Explica desvios sem inventar números"| F["Parecer Executivo e Próxima Verificação"]
    F -->|"Analista valida e encaminha"| A
```

### Componentes

| Componente | Descrição |
|------------|-----------|
| **Interface Web** | Aplicação em **Streamlit** (`src/app.py`) com 5 cards de KPIs, chat com sugestões clicáveis, filtros por canal/status e gráficos (`https://vera-brasa-bloco.streamlit.app`), além de opção de terminal em `src/vera.py`. |
| **Motor Determinístico** | Script em **Python + `pandas`** (`src/vera.py`) com funções modulares (`calcular_saldo`, `tem_termo_generico`, `classificar_contrato`, `resumo_opex_capex`, `filtrar_contratos`) que fazem 100% dos cálculos. |
| **Base de Conhecimento** | Base enxuta de 10 contratos terceirizados das lojas (`data/contratos_lojas.csv`), com coluna `elo_cadeia` pronta para futura expansão vertical. |
| **Camada Semântica (IA)** | **Google Gemini API** (`gemini-3.5-flash-lite`) via `google-genai`, orientada pelo `SYSTEM_PROMPT` em `src/prompts.py` (DMAIC, Linguagem Simples, Few-Shot e *grounding* estrito). |

---

## Segurança, Anti-Alucinação e Limites do Cargo

### Estratégias Anti-Alucinação
- [x] **Zero cálculo na IA:** o Python realiza 100% das contas de saldo, prazo e contagem de alertas.
- [x] **Grounding estrito:** a VERA responde apenas com base nos registros presentes em `data/`.
- [x] **Transparência de lacunas:** quando um dado ou indicador não existe na base, a VERA informa claramente e não estima nem inventa valores.
- [x] **Postura imparcial:** aponta indícios e desvios nos registros, nunca acusa má-fé ou fraude definitiva.

### Limites Declarados (Escopo do Analista de Dados de Contratos)
Para não misturar funções de outros cargos, a VERA **não**:
- **Analisa vendas ou operação comercial da loja:** não calcula faturamento de hambúrgueres, ticket médio, CMV de cardápio ou metas de marketing (isso pertence à gestão comercial/gerência de loja).
- **Emite parecer jurídico:** não interpreta cláusulas legais complexas nem substitui o departamento jurídico (OAB).
- **Aprova ou bloqueia pagamentos sozinha:** não possui alçada financeira; a decisão final é sempre humana (*Human-in-the-Loop*).
- **Atesta execução física em campo:** quem valida se o serviço foi executado corretamente na loja é o fiscal operacional; a VERA audita os dados, prazos e registros lançados.
