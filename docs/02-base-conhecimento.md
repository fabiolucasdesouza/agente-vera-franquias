# Base de Conhecimento — Brasa & Bloco Franchising S.A.

## Visão Geral dos Dados

A base da **VERA** cobre o elo **`Lojas_Operacao`** da rede **Brasa & Bloco Franchising S.A.** (250 lojas em 14 estados brasileiros × 8 serviços terceirizados), estruturada em arquivos CSV (`;`) lidos em Python com `pandas`.

| Arquivo | Volume | Resumo Atual |
| :--- | :---: | :--- |
| `data/contratos_lojas.csv` | **2.000 contratos** | Total contratado: **R\$ 202.621.700** · Consumo médio: **67,6%** · Exposição crítica: **R\$ 38.432.600** · Validação fiscal: **89,4%** · Status: **347 `CRITICO`**, **521 `ATENCAO`**, **1.132 `OK`** |
| `data/historico_mensal.csv` | **120 linhas** | Série mensal de **5 anos (2022–2026, 60 meses × OPEX/CAPEX)** evidenciando estabilidade em 2022, piora acentuada em **2024** (~57,5% conformidade) e recuperação em **2025–2026** (~82,7% conformidade) |

---

## Estrutura das Colunas (`contratos_lojas.csv`)

| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `id_contrato` | Texto | Identificador único (`CT-BB-0001` a `CT-BB-2000`) |
| `elo_cadeia` | Texto | Elo da cadeia (`Lojas_Operacao` na v1; preparado para integração vertical) |
| `loja` | Texto | Nome da unidade/franquia atendida |
| `formato_loja` | Texto | Canal: `Shopping` (800), `Posto_DriveThru` (680) ou `Food_Truck` (520) |
| `modalidade` | Texto | `OPEX` (serviço contínuo) ou `CAPEX` (reforma/equipamento) |
| `servico` | Texto | 8 categorias: `Aluguel_Condominio`, `Limpeza_Higienizacao`, `Manutencao_Cozinha_Frio`, `Seguranca_Patrimonial`, `Insumos_Loja`, `Delivery_Ultima_Milha`, `Energia_Gerador`, `Reforma_Equipamento_CAPEX` |
| `fornecedor` | Texto | Empresa terceirizada contratada |
| `valor_contratado` | Decimal | Valor previsto em contrato (R\$) |
| `valor_gasto` | Decimal | Valor acumulado já consumido/medido (R\$) |
| `dias_para_vencer` | Inteiro | Dias até o vencimento (negativo = contrato vencido) |
| `campos_faltantes` | Inteiro | Quantidade de campos obrigatórios ausentes |
| `validacao_fiscal` | Texto | Validação do fiscal da loja (`Sim` ou `Nao`) |
| `descricao` | Texto | Objeto do contrato (auditado para termos genéricos: `"diversos"`, `"outros"`, `"geral"`, `"ajuste"`) |

---

## 6 Perfis Contrastantes Plantados na Base

Para permitir análises visuais ricas e realistas de gestão contratual, os 2.000 contratos combinam 6 cenários reais:
1. **Projetos recém-iniciados:** consumo `5%–18%`, `300–365` dias para vencer (`🟢 Em dia`).
2. **Serviços exemplares:** consumo `45%–80%`, fiscal `Sim`, zero pendências (`🟢 Em dia`).
3. **Reta final / renovação:** consumo `88%–99%`, faltando `1–25` dias (`🟡 Atenção`).
4. **Contratos subutilizados (*saving*):** apenas `10%–25%` consumido faltando `< 30` dias (`🟡 Atenção`).
5. **Grandes estouros (CAPEX e Obras):** consumo **`125%–165%`** (ex.: `CT-BB-0224` com `-R$ 179.386` e `CT-BB-1392` com `-R$ 164.450`), concentrados em **`Posto_DriveThru`** (`🔴 Crítico`).
6. **Vencidos e falhas de governança:** `-10` a `-90` dias vencidos, `validacao_fiscal = Nao`, `2–4` campos faltantes e descrições genéricas (`🔴 Crítico`, score até `100`).

### Contraste entre Canais
- **`Posto_DriveThru`:** consumo médio **`78,1%`** e **`209`** críticos (foco principal de ação).
- **`Shopping`:** consumo médio **`63,4%`** e **`105`** críticos (maior volume financeiro, controlado).
- **`Food_Truck`:** consumo médio **`53,1%`** e **`33`** críticos (canal saudável em expansão).
