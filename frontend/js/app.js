/**
 * Cursor Bot - Frontend Application
 * Comunicação com API LangGraph
 */

// Configuração
const API_BASE_URL = 'http://localhost:8000/api';

// Estado da aplicação
const appState = {
    sessionId: null,
    toolsUsed: 0,
    ragDocs: 0,
    isConnected: false
};

// Elementos do DOM
const chatArea = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const loadingIndicator = document.getElementById('loadingIndicator');
const connectionStatus = document.getElementById('connectionStatus');
const toolsUsed = document.getElementById('toolsUsed');
const ragDocs = document.getElementById('ragDocs');

/**
 * Inicialização
 */
function init() {
    console.log('🚀 Cursor Bot Frontend iniciado');
    
    // Event listeners
    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    // Checa conexão
    checkConnection();
    
    // Foca no input
    userInput.focus();
}

/**
 * Verifica conexão com a API
 */
async function checkConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            appState.isConnected = true;
            connectionStatus.textContent = 'CONNECTED';
            connectionStatus.style.color = '#00ff41';
        }
    } catch (error) {
        console.error('Erro ao conectar:', error);
        appState.isConnected = false;
        connectionStatus.textContent = 'DISCONNECTED';
        connectionStatus.style.color = '#ff0055';
    }
}

/**
 * Envia mensagem para o bot
 */
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) {
        return;
    }
    
    if (!appState.isConnected) {
        addMessage('bot', 'Erro: API desconectada. Verifique a conexão.');
        return;
    }
    
    // Adiciona mensagem do usuário
    addMessage('user', message);
    userInput.value = '';
    
    // Mostra loading
    showLoading(true);
    
    try {
        // Prepara requisição
        const requestBody = {
            message: message,
            session_id: appState.sessionId,
            use_rag: true,
            use_tools: true
        };
        
        // Faz requisição
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Atualiza session ID
        if (data.session_id) {
            appState.sessionId = data.session_id;
        }
        
        // Atualiza estatísticas
        if (data.tools_used && data.tools_used.length > 0) {
            appState.toolsUsed += data.tools_used.length;
            updateStatus();
            
            // Adiciona indicadores de tools
            data.response += `\n\n[Tools usadas: ${data.tools_used.join(', ')}]`;
        }
        
        if (data.rag_docs_count > 0) {
            appState.ragDocs += data.rag_docs_count;
            updateStatus();
        }
        
        // Adiciona resposta do bot
        addMessage('bot', data.response);
        
    } catch (error) {
        console.error('Erro ao enviar mensagem:', error);
        addMessage('bot', `❌ Erro: ${error.message}\n\nVerifique se o backend está rodando em http://localhost:8000`);
    } finally {
        showLoading(false);
        userInput.focus();
    }
}

/**
 * Adiciona mensagem ao chat
 */
function addMessage(sender, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const timestamp = new Date().toLocaleTimeString();
    const label = sender === 'bot' ? 'BOT' : 'USER';
    const labelClass = sender === 'bot' ? 'bot-label' : 'user-label';
    
    messageDiv.innerHTML = `
        <span class="timestamp">[${timestamp}]</span>
        <span class="${labelClass}">${label}</span>:
        <div class="message-content">
            ${formatMessage(content)}
        </div>
    `;
    
    chatArea.appendChild(messageDiv);
    chatArea.scrollTop = chatArea.scrollHeight;
}

/**
 * Formata mensagem com quebras de linha
 */
function formatMessage(content) {
    // Se contém tools, destaca
    if (content.includes('[Tools usadas:')) {
        const parts = content.split('[Tools usadas:');
        return `${parts[0].replace(/\n/g, '<br>')}<br><span class="tool-indicator">📦 ${parts[1].replace(/]/g, '').trim()}</span>`;
    }
    
    return content.replace(/\n/g, '<br>');
}

/**
 * Mostra/esconde indicador de loading
 */
function showLoading(show) {
    if (show) {
        loadingIndicator.style.display = 'flex';
    } else {
        loadingIndicator.style.display = 'none';
    }
}

/**
 * Atualiza status bar
 */
function updateStatus() {
    toolsUsed.textContent = `Tools: ${appState.toolsUsed}`;
    ragDocs.textContent = `RAG Docs: ${appState.ragDocs}`;
}

// Inicializa quando DOM carregar
document.addEventListener('DOMContentLoaded', init);
