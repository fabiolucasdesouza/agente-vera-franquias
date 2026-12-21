# Código da Aplicação — VERA (Brasa & Bloco Franchising S.A.)

Esta pasta contém o código modular da **VERA**:

```text
src/
├── prompts.py   # System Prompt de produção (Tags XML, Pirâmide de Minto, Few-Shot real e Guardrails)
├── vera.py      # Motor determinístico (2.000 contratos + 5 anos) + Gemini API com retry/fallback
└── app.py       # Interface web em Streamlit (3 telas integradas, filtros, semáforos, CSV e e-mail)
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
3. Execute a interface web no navegador:
   ```bash
   streamlit run src/app.py
   ```

## Como Publicar Grátis na Internet (Streamlit Community Cloud)

1. Faça commit e push do repositório no GitHub (o `.env` fica protegido pelo `.gitignore`).
2. Acesse [share.streamlit.io](https://share.streamlit.io), conecte sua conta do GitHub e selecione o repositório `agente-vera-franquias` com arquivo principal `src/app.py`.
3. Em **Advanced settings → Secrets**, adicione:
   ```toml
   GEMINI_API_KEY = "sua_chave_gratuita_do_google_ai_studio"
   ```
4. Clique em **Deploy**!
