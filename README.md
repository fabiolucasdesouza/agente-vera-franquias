# 🤖 VERA — Assistente Virtual de Dados de Contratos (Brasa & Bloco Franchising S.A.)

> **Demo online funcionando:** https://vera-brasa-bloco.streamlit.app  
> Projeto desenvolvido para o Lab **"Construa Seu Assistente Virtual Com Inteligência Artificial"** da [DIO](https://dio.me), baseado na estrutura do repositório oficial [`dio-lab-bia-do-futuro`](https://github.com/digitalinnovationone/dio-lab-bia-do-futuro).

## 🎯 Sobre o Projeto

A **VERA** (*Validação Executiva de Risco e Auditoria*) é um assistente virtual focado no papel de **Analista de Dados de Contratos** da **Brasa & Bloco Franchising S.A.** — uma rede nacional terceirizada de franquias de hambúrgueres com lojas nos formatos `Shopping`, `Posto_DriveThru` e `Food_Truck`.

A v1 começa focada na operação de contratos terceirizados das lojas (`Lojas_Operacao`, divididos em **OPEX** e **CAPEX**), mas já nasce com a estrutura (`elo_cadeia`) preparada para futura **integração vertical** com outros elos da cadeia (pecuária/gado, plantação de trigo, indústria de *blend* e pão, obras e logística).

### Princípio Anti-Alucinação
- **Python (Fundamentos):** faz 100% dos cálculos (saldos, prazos, campos faltantes, termos genéricos e classificação `OK` / `ATENCAO` / `CRITICO`).
- **IA / Prompts (DMAIC + Linguagem Simples):** explica apenas os indicadores validados pelo Python, sem inventar números e respeitando os limites do cargo de Analista de Dados de Contratos (não analisa vendas/CMV, não emite parecer jurídico e não aprova pagamentos sozinha).

---

## 📂 Estrutura do Repositório

Seguindo exatamente os 6 passos do desafio da DIO:

```text
agente-vera-franquias/
├── README.md                           # Visão geral do projeto
├── data/
│   ├── contratos_lojas.csv             # Base atual de 48 contratos (6 lojas x 8 serviços - Lojas_Operacao)
│   └── historico_mensal.csv            # Histórico temporal de 5 anos (2022-2026, 60 meses x OPEX/CAPEX)
├── docs/
│   ├── 01-documentacao-agente.md       # Passo 1: Caso de uso, persona, arquitetura e limites
│   ├── 02-base-conhecimento.md         # Passo 2: Dicionário de dados e cenários de teste
│   ├── 03-prompts.md                   # Passo 3: System Prompt (DMAIC), Few-Shot e Edge Cases
│   ├── 04-metricas.md                  # Passo 4: Avaliação, métricas e roteiro de testes
│   └── 05-pitch.md                     # Passo 5: Roteiro do Pitch de 3 minutos
├── src/
│   ├── README.md                       # Passo 6: Como rodar local e publicar na nuvem
│   ├── prompts.py                      # System Prompt profissional (DMAIC + Few-Shot + Guardrails)
│   ├── vera.py                         # Motor determinístico (Python + pandas + Gemini API)
│   └── app.py                          # Interface web em Streamlit (KPIs, gráficos e chat)
├── .env.example                        # Modelo seguro de variável de ambiente
├── .gitignore                          # Bloqueia .env e arquivos temporários
├── requirements.txt                    # Dependências (pandas, google-genai, python-dotenv, streamlit)
└── assets/
    └── README.md                       # Diagramas e capturas de tela
```

---

## 🚀 Como Rodar

```bash
pip install -r requirements.txt
streamlit run src/app.py
```

*(Crie um arquivo `.env` na raiz com `GEMINI_API_KEY=sua_chave` ou configure em **Secrets** no Streamlit Community Cloud. Para rodar no terminal, use `python src/vera.py`.)*

---

## 📊 Indicadores e Alertas Cobertos (v1)

- **Financeiro (`OPEX` e `CAPEX`):** valor contratado, valor gasto, saldo restante e alerta de estouro (`saldo < 0`) ou reserva baixa.
- **Prazos:** `dias_para_vencer`, alerta de vencimento próximo (`<= 30 dias`) e contrato vencido (`< 0`).
- **Qualidade e Conformidade:** `campos_faltantes > 0`, falta de validação fiscal (`validacao_fiscal == "Nao"`) e descrições genéricas (`"diversos"`, `"outros"`, `"geral"`, `"ajuste"`).
- **Recortes de consulta:** rede completa, por formato de loja (`Shopping`, `Posto_DriveThru`, `Food_Truck`), por serviço, por modalidade (`OPEX`/`CAPEX`) ou por severidade (`OK`, `ATENCAO`, `CRITICO`).

---

## 🛠️ Evolução Técnica Alinhada ao Bootcamp

A v1 utiliza **apenas os fundamentos de Python já concluídos no bootcamp** (variáveis, operadores, `if`/`elif`/`else`, `for`/`while`, manipulação de strings e `input()`), permitindo evoluir o mesmo repositório passo a passo conforme os próximos módulos forem concluídos (estruturas de dados, POO, bibliotecas de análise, SQLite e novos elos da integração vertical).
