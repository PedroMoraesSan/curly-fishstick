# ⚡ Quick Start Guide

Guia rápido para iniciar o backend em 5 minutos!

## 🚀 Setup Rápido

### 1. Instalar Dependências

```bash
cd backend
poetry install
```

### 2. Configurar API Keys

```bash
cp .env.example .env
```

Edite `.env` e adicione suas chaves:

```env
GROQ_API_KEY=gsk_sua_chave_aqui
COHERE_API_KEY=sua_chave_cohere_aqui
```

**Obter API Keys:**

- Groq: https://console.groq.com/
- Cohere: https://dashboard.cohere.com/

### 3. Executar

```bash
poetry run python src/main.py
```

✨ Pronto! O servidor está rodando em http://localhost:8000

## 📖 Próximos Passos

### Ver Documentação da API

Abra no navegador: http://localhost:8000/docs

### Testar via CLI

```bash
poetry run python scripts/test_chat.py "Olá!"
poetry run python scripts/test_chat.py "Quanto é 10 + 5?"
```

### Testar via cURL

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá, como você está?"}'
```

### Adicionar Documentos

```bash
# Via API
curl -X POST http://localhost:8000/api/documents/upload \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Python é uma linguagem de programação...",
    "metadata": {"source": "tutorial.txt"}
  }'

# Ou via script
poetry run python scripts/ingest_documents.py ./data/documents
```

### Listar Ferramentas

```bash
curl http://localhost:8000/api/tools
```

## 🧪 Executar Testes

```bash
poetry run pytest
```

## 🎯 Exemplos de Perguntas

### Para usar calculadora:

- "Quanto é 15 * 25?"
- "Calcule a raiz quadrada de 144"
- "Qual o resultado de (10 + 5) * 2?"

### Para usar busca web:

- "Buscar informações sobre Python"
- "Pesquisar notícias sobre IA"

### Para usar RAG (após adicionar documentos):

- "O que diz a documentação sobre X?"
- "Explique o conceito Y baseado nos documentos"

## 📚 Leia Mais

- [README Completo](README.md)
- [Documentação da API](http://localhost:8000/docs)
- [Como Adicionar Tools](README.md#como-adicionar-componentes)

## ⚠️ Troubleshooting Rápido

**Erro de API Key:**

```bash
# Verifique se o .env está correto
cat .env | grep API_KEY
```

**Porta em uso:**

```bash
# Mude a porta no .env
echo "API_PORT=8001" >> .env
```

**ChromaDB Error:**

```bash
# Delete e recrie
rm -rf data/vectorstore
poetry run python src/main.py
```

---

**Dúvidas?** Veja o [README completo](README.md) ou abra uma issue!

