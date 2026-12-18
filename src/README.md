# Código da Aplicação — VERA (Brasa & Bloco Franchising S.A.)

Esta pasta contém o código modular da **VERA**:

```text
src/
├── prompts.py   # System Prompt profissional (DMAIC, Linguagem Simples, Few-Shot e Guardrails)
├── vera.py      # Motor determinístico em Python + pandas + integração Gemini API (também roda no terminal)
└── app.py       # Interface web interativa em Streamlit (KPIs, gráficos, filtros e chat)
```

## Como Rodar Localmente

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Crie um arquivo `.env` na raiz do repositório baseado em `.env.example`:
   ```env
   GEMINI_API_KEY=sua_chave_gratuita_do_google_ai_studio
   ```
3. Execute a interface web no navegador (recomendado):
   ```bash
   streamlit run src/app.py
   ```
   *(Ou rode a versão de terminal com `python src/vera.py`.)*

## Como Publicar Grátis na Internet (Streamlit Community Cloud)

1. Faça commit e push do repositório no GitHub (o `.env` fica protegido pelo `.gitignore`).
2. Acesse [share.streamlit.io](https://share.streamlit.io), conecte sua conta do GitHub e selecione o repositório `agente-vera-franquias` com arquivo principal `src/app.py`.
3. Em **Advanced settings → Secrets**, adicione:
   ```toml
   GEMINI_API_KEY = "sua_chave_gratuita_do_google_ai_studio"
   ```
4. Clique em **Deploy**!
