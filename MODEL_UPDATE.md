# 🔄 Atualização do Modelo LLM

## Problema Identificado

O modelo `llama3-70b-8192` foi **descontinuado** pela Groq em janeiro de 2025.

**Erro:**
```
Error code: 400 - 'The model llama3-70b-8192 has been decommissioned 
and is no longer supported'
```

## ✅ Solução - Atualizar o Modelo

### Passo 1: Atualizar o arquivo `.env`

Edite o arquivo `backend/.env` e altere a linha:

```env
# ANTES (descontinuado)
MODEL_NAME=llama3-70b-8192

# DEPOIS (corrigido)
MODEL_NAME=llama-3.3-70b-versatile
```

### Passo 2: Reiniciar o Servidor

Pare o servidor (Ctrl+C) e inicie novamente:

```bash
python -m app.main
```

### Passo 3: Testar

Envie uma mensagem no chat e verifique se funciona sem erros.

---

## Modelos Disponíveis (Janeiro 2025)

| Modelo | Descrição | Velocidade | Precisão |
|--------|-----------|------------|----------|
| `llama-3.3-70b-versatile` | ⭐ Recomendado - Mais recente | Média | Muito Alta |
| `llama-3.1-70b-versatile` | Versão anterior estável | Média | Alta |
| `llama-3.1-8b-instant` | Versão rápida | Muito Rápida | Boa |
| `gemma2-9b-it` | Modelo compacto | Rápida | Boa |

---

## Mudança Feita no Código

O arquivo `backend/app/config.py` foi atualizado para usar o modelo mais recente por padrão:

```python
# Model
model_name: str = "llama-3.3-70b-versatile"  # Atualizado
```

---

## Se o Modelo Ainda Não Funcionar

Se `llama-3.3-70b-versatile` não estiver disponível na sua conta, tente:

1. **Modelo alternativo rápido:**
```env
MODEL_NAME=llama-3.1-8b-instant
```

2. **Modelo gemma:**
```env
MODEL_NAME=gemma2-9b-it
```

3. **Verificar modelos disponíveis na sua conta Groq:**
   - Acesse: https://console.groq.com/docs/models
   - Veja quais modelos estão disponíveis para sua conta

---

**Pronto! O chatbot deve funcionar normalmente agora.** 🚀

