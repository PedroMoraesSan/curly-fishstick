# 🚀 Guia de Início Rápido

Este guia te ajudará a rodar o LangGraph Chatbot em menos de 5 minutos!

## Pré-requisitos
- Python 3.10+ instalado
- Conta no Groq (gratuita): https://console.groq.com/

---

## Passo 1: Obter API Key do Groq

1. Acesse: https://console.groq.com/
2. Crie uma conta (grátis)
3. Vá em "API Keys"
4. Copie sua chave API

---

## Passo 2: Configurar o Ambiente

### Criar arquivo .env
```bash
cd lang-graph/backend
cp .env.example .env
```

Edite o arquivo `.env` e cole sua Groq API Key:
```env
GROQ_API_KEY=sua_chave_aqui
```

---

## Passo 3: Ativar Ambiente Virtual

```bash
cd lang-graph/backend
source venv/bin/activate
```

**Nota**: Se o `venv` não existir ou estiver corrompido, crie um novo:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Passo 4: Rodar o Backend

```bash
python -m app.main
```

Você verá algo assim:
```
==================================================
🚀 LangGraph Chatbot API iniciada!
   Environment: development
   Model: llama3-70b-8192
   VectorStore: ./data/vectorstore
==================================================
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ **Backend rodando!**

---

## Passo 5: Abrir o Frontend

Abra o arquivo `lang-graph/frontend/index.html` no seu navegador.

Ou use um servidor local:
```bash
cd lang-graph/frontend
python3 -m http.server 8080
```

Depois acesse: http://localhost:8080

✅ **Frontend rodando!**

---

## Passo 6: Testar o Chat

1. Abra a interface no navegador
2. Digite uma mensagem, por exemplo: "Olá! Como você está?"
3. Pressione Enter
4. Aguarde a resposta do bot

**Pronto! O chatbot está funcionando! 🎉**

---

## Testes Rápidos

### Calculadora
```
User: Quanto é 25 * 37?
```

### Data/Hora
```
User: Que horas são?
```

### Conversação Normal
```
User: Me explique o que é inteligência artificial
```

---

## Acessar Documentação da API

Com o backend rodando, acesse:
- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI**: http://localhost:8000/openapi.json

### ⚠️ Modelo Atualizado
O projeto agora usa o modelo `llama-3.3-70b-versatile` que é mais recente e estável. Se encontrar erros, verifique se este modelo está disponível na sua conta Groq.

---

## Estrutura de Pastas

```
lang-graph/
├── backend/           ← API FastAPI (Porta 8000)
│   └── app/
│       ├── main.py   ← Ponto de entrada
│       └── ...
└── frontend/          ← Interface Web
    └── index.html    ← Abrir no navegador
```

---

## Problemas Comuns

### ❌ "ModuleNotFoundError"
**Solução**: Ative o venv e instale as dependências
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### ❌ "GROQ_API_KEY not found"
**Solução**: Verifique se o arquivo `.env` existe e tem a chave
```bash
cd backend
cat .env  # Deve mostrar GROQ_API_KEY=...
```

### ❌ Frontend não conecta
**Solução**: Verifique se o backend está rodando na porta 8000
```bash
curl http://localhost:8000/api/health
```

### ❌ Porta 8000 já em uso
**Solução**: Mate o processo ou mude a porta em `main.py`
```bash
lsof -i :8000  # Ver quem está usando
kill -9 <PID>  # Matar processo
```

---

## Próximos Passos

1. **Adicionar documentos ao RAG**:
   - Use o endpoint `/api/rag/ingest`
   - Consulte a documentação completa no README.md

2. **Explorar a API**:
   - Acesse http://localhost:8000/docs
   - Teste os endpoints interativamente

3. **Personalizar**:
   - Edite o `style.css` para mudar a aparência
   - Adicione novas tools em `backend/app/tools/`

---

## Comandos Úteis

```bash
# Ativar venv
source venv/bin/activate

# Rodar backend
python -m app.main

# Rodar com reload automático
uvicorn app.main:app --reload

# Instalar nova dependência
pip install <pacote>
pip freeze > requirements.txt

# Verificar logs
tail -f logs/app.log  # Se configurado
```

---

**Precisa de ajuda?** Consulte o [README.md completo](README.md) para mais detalhes.

**Divirta-se construindo! 🚀**

