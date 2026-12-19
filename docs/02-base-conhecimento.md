# Base de Conhecimento — Brasa & Bloco Franchising S.A.

## Visão Geral dos Dados

A base inicial da **VERA** representa os contratos terceirizados do elo **`Lojas_Operacao`** da rede **Brasa & Bloco Franchising S.A.** (franquias de hambúrgueres), estruturada em um arquivo CSV simples separado por ponto e vírgula (`;`) lido diretamente em Python com `pandas` (`pd.read_csv(..., sep=";")`).

| Arquivo | Formato | Utilização na VERA |
|---------|---------|--------------------|
| `data/contratos_lojas.csv` | CSV (`;`) | Cadastro consolidado de **48 contratos ativos** (6 lojas × 8 serviços, `OPEX` e `CAPEX`, totalizando R\$ 4.039.200,00 contratados: 31 `OK`, 10 `ATENCAO` e 7 `CRITICO`) |
| `data/historico_mensal.csv` | CSV (`;`) | Série temporal mensal dos últimos **5 anos (2022 a 2026 — 60 meses × 2 modalidades = 120 linhas)** com orçado, realizado, desvio, contratos críticos e taxa de conformidade (mostrando piora em 2024 com desvio de +12,31% e melhora em 2026 com -0,84% e 82,2% de conformidade) |

---

## Estrutura das Colunas (`contratos_lojas.csv`)

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `id_contrato` | Texto | Identificador único do contrato (ex.: `CT-BB-01`) |
| `elo_cadeia` | Texto | Elo da cadeia de valor (`Lojas_Operacao` na v1; pronto para `Pecuaria`, `Agricultura_Trigo`, `Industria_Blend_Pao`, `Obras_Imobiliario` e `Logistica` na expansão vertical) |
| `loja` | Texto | Nome da unidade/franquia atendida |
| `formato_loja` | Texto | Canal da loja: `Shopping`, `Posto_DriveThru` ou `Food_Truck` |
| `modalidade` | Texto | Classificação financeira: `OPEX` (serviço contínuo) ou `CAPEX` (projeto/reforma/equipamento) |
| `servico` | Texto | Categoria do contrato terceirizado (`Aluguel_Condominio`, `Limpeza_Higienizacao`, `Manutencao_Cozinha_Frio`, `Seguranca_Patrimonial`, `Insumos_Loja`, `Delivery_Ultima_Milha`, `Energia_Gerador`, `Reforma_Equipamento_CAPEX`) |
| `fornecedor` | Texto | Empresa terceirizada contratada |
| `valor_contratado` | Decimal | Valor total previsto no contrato (R$) |
| `valor_gasto` | Decimal | Valor acumulado já consumido/medido (R$) |
| `dias_para_vencer` | Inteiro | Dias restantes até o fim da vigência (valores negativos indicam contrato vencido) |
| `campos_faltantes` | Inteiro | Quantidade de campos ou documentos obrigatórios ausentes no cadastro |
| `validacao_fiscal` | Texto | Indica se o fiscal da unidade validou a medição (`Sim` ou `Nao`) |
| `descricao` | Texto | Descrição registrada do objeto/lançamento (verificada quanto a termos genéricos como `"diversos"`, `"outros"`, `"geral"` e `"ajuste"`) |

---

## Cenários Plantados na Base (para Teste e Validação)

Os 10 contratos cobrem propositalmente os três níveis de alerta (`OK`, `ATENCAO` e `CRITICO`):

- **Contratos saudáveis (`OK`):** `CT-BB-01`, `CT-BB-05`, `CT-BB-09` e `CT-BB-10` (saldo positivo, prazo confortável, documentação completa e validação fiscal em dia).
- **Alertas de `ATENCAO`:**
  - `CT-BB-02`: prazo próximo do vencimento (`25 dias`) e saldo restante baixo (`R$ 3.500,00`, menos de 10% do contratado).
  - `CT-BB-06`: prazo próximo do vencimento (`18 dias`) e `1` campo obrigatório faltante.
- **Alertas `CRITICO`:**
  - `CT-BB-03`: estouro de verba (`valor_gasto` acima do `valor_contratado`, saldo negativo de `-R$ 8.500,00`).
  - `CT-BB-04`: contrato vencido (`-12 dias`) com 100% da verba consumida.
  - `CT-BB-07`: falta de validação fiscal (`Nao`) e descrição genérica (`"Servicos diversos..."`).
  - `CT-BB-08`: múltiplos desvios combinados em `CAPEX` — estouro de verba (`-R$ 12.000,00`), `2` campos faltantes, sem validação fiscal (`Nao`) e descrição genérica (`"Ajuste geral..."`).

---

## Preparação para Integração Vertical

A coluna `elo_cadeia` foi incluída desde a v1 para que, nas próximas evoluções do projeto, a mesma estrutura de auditoria possa incorporar contratos de outros elos da cadeia da **Brasa & Bloco** — como fazenda de gado, plantação de trigo, indústria de *blend* e pães e logística refrigerada — sem quebrar o modelo inicial.

---

## Estratégia de Uso pela VERA

1. O script `src/vera.py` carrega `data/contratos_lojas.csv` com `pandas` (`pd.read_csv(..., sep=";")`).
2. As funções determinísticas calculam `saldo_restante = valor_contratado - valor_gasto`, checam termos genéricos (`tem_termo_generico`), classificam `OK` / `ATENCAO` / `CRITICO` (`classificar_contrato`) e consolidam `OPEX` x `CAPEX` (`resumo_opex_capex`).
3. Apenas o resumo e os registros já calculados pelo Python são enviados à **Gemini API** (via `src/prompts.py`) para explicação no padrão **DMAIC** e **Linguagem Simples**, garantindo zero alucinação numérica.
