# Pitch (3 minutos) — VERA (Brasa & Bloco Franchising S.A.)

## Roteiro Sugerido

### 1. O Problema (30 seg)
Na operação de uma rede de franquias de hambúrgueres como a **Brasa & Bloco Franchising S.A.** (com lojas em Shopping, Posto Drive-Thru e Food Truck), dezenas de contratos terceirizados — aluguel, limpeza, manutenção de cozinha e frio, segurança, energia, delivery e reformas — precisam ser conferidos todo mês. Fazer isso manualmente consome tempo e deixa passar estouros de verba, contratos vencidos e descrições vagas; por outro lado, jogar dados brutos direto para uma IA gera erros de conta e alucinações.

### 2. A Solução (1 min)
Criei a **VERA (Validação Executiva de Risco e Auditoria)**, um assistente virtual desenhado especificamente para o papel de **Analista de Dados de Contratos**, já publicado em https://vera-brasa-bloco.streamlit.app.
Ela usa uma arquitetura híbrida anti-alucinação:
- **Python + `pandas` (`src/vera.py`):** faz 100% dos cálculos (saldos `OPEX`/`CAPEX`, prazos, campos faltantes, termos genéricos) e classifica cada contrato em `OK`, `ATENCAO` ou `CRITICO`.
- **Gemini API + Prompt Few-Shot (`src/prompts.py`):** explica apenas os dados já validados pelo Python em **DMAIC** e **Linguagem Simples**, sem inventar números e respeitando os limites do cargo.

### 3. Demonstração (1 min)
Mostrar a aplicação web rodando ao vivo em **https://vera-brasa-bloco.streamlit.app**:
1. Exibir os **5 cards de KPIs** no topo e a aba **Painel de contratos** (gráficos `OPEX` x `CAPEX` e filtros por status/formato de loja).
2. No **Chat com a VERA**, perguntar *"Quais contratos críticos priorizar hoje?"* e mostrar a tabela DMAIC formatada.
3. Testar as travas de segurança perguntando sobre **vendas/CMV** e sobre a **fazenda de gado**, comprovando zero alucinação.

### 4. Diferencial e Impacto (30 seg)
Dois diferenciais tornam a VERA prática e escalável:
1. **Confiabilidade real:** zero cálculo na IA e limites de governança claros para o cargo de Analista de Dados de Contratos.
2. **Pronta para integração vertical:** a base começa enxuta em `Lojas_Operacao`, mas já traz a coluna `elo_cadeia` preparada para acoplar no futuro fazenda de gado, trigo, indústria de *blend*/pão e logística — evoluindo junto com o meu aprendizado em Python, SQL e Ciência de Dados.

---

## Checklist do Pitch

- [ ] Duração máxima de 3 minutos
- [ ] Problema claramente definido
- [ ] Solução demonstrada na prática
- [ ] Diferencial explicado (anti-alucinação + integração vertical)
- [ ] Áudio e vídeo com boa qualidade

---

## Link do Vídeo

> Cole aqui o link do seu pitch quando gravar (YouTube, Loom, Google Drive, etc.)

`[Link do vídeo]`
