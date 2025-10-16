// ===== CONFIGURAÇÃO =====
const API_BASE_URL = 'http://localhost:8000';
let currentSessionId = null;
let currentCollection = 'ecommerce';
let currentPage = 'home';

// ===== TEMPLATES =====
const TEMPLATES = [
    {
        id: 'healthcare',
        name: 'Healthcare',
        company: 'Clínica Saúde+',
        bot: 'Dr. Assistant',
        emoji: '🩺',
        docs: 10,
        color: '#10b981',
        quickActions: [
            'Como agendar consulta?',
            'Quais especialidades?',
            'Convênios aceitos?',
            'Preparo para exames'
        ]
    },
    {
        id: 'ecommerce',
        name: 'E-commerce',
        company: 'Loja Fashion',
        bot: 'Shopping Assistant',
        emoji: '🛍️',
        docs: 9,
        color: '#8b5cf6',
        quickActions: [
            'Ver produtos',
            'Política de troca',
            'Formas de pagamento',
            'Rastrear pedido'
        ]
    },
    {
        id: 'saas',
        name: 'SaaS',
        company: 'TaskFlow',
        bot: 'TaskFlow Assistant',
        emoji: '🚀',
        docs: 9,
        color: '#6366f1',
        quickActions: [
            'Como começar?',
            'Integrar com Slack',
            'Documentação API',
            'Reportar bug'
        ]
    },
    {
        id: 'rh',
        name: 'RH',
        company: 'Empresa RH+',
        bot: 'RH Assistant',
        emoji: '👔',
        docs: 9,
        color: '#10b981',
        quickActions: [
            'Solicitar férias',
            'Meus benefícios',
            'Política de ponto',
            'Treinamentos'
        ]
    },
    {
        id: 'financeiro',
        name: 'Financeiro',
        company: 'Banco Digital+',
        bot: 'Assistente Financeiro',
        emoji: '💰',
        docs: 9,
        color: '#1d4ed8',
        quickActions: [
            'Como investir?',
            'Abrir conta',
            'Cartão de crédito',
            'Empréstimo pessoal'
        ]
    }
];

// ===== INICIALIZAÇÃO =====
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

async function initializeApp() {
    await checkHealth();
    await loadStats();
    newSession();
    
    initializeNavigation();
    initializeTemplateSelector();
    setupEventListeners();
    
    // Atualiza stats a cada 30s
    setInterval(loadStats, 30000);
}

// ===== NAVEGAÇÃO =====
function initializeNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const page = item.dataset.page;
            navigateToPage(page);
        });
    });
}

function navigateToPage(page) {
    currentPage = page;
    
    // Atualiza nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.page === page) {
            item.classList.add('active');
        }
    });
    
    // Atualiza pages
    document.querySelectorAll('.page').forEach(p => {
        p.classList.remove('active');
    });
    document.getElementById(`${page}Page`).classList.add('active');
    
    // Atualiza breadcrumb
    const breadcrumbNames = {
        'home': 'Home',
        'analytics': 'Analytics',
        'documents': 'Documents',
        'settings': 'Settings'
    };
    document.getElementById('currentPageBreadcrumb').textContent = breadcrumbNames[page];
    
    // CARREGA ANALYTICS SE FOR A PÁGINA DE ANALYTICS
    if (page === 'analytics') {
        setTimeout(() => {
            console.log('🎨 Renderizando gráficos...');
            loadAnalyticsCharts(30);
        }, 500);
    }
}

// ===== TEMPLATE SELECTOR =====
function initializeTemplateSelector() {
    renderTemplateList();
    renderQuickActions();
    updateTemplateDocsCount();
    
    const toggleBtn = document.getElementById('templateToggle');
    const dropdown = document.getElementById('templateDropdown');
    
    if (toggleBtn && dropdown) {
        toggleBtn.addEventListener('click', () => {
            dropdown.classList.toggle('active');
        });
        
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.template-selector')) {
                dropdown.classList.remove('active');
            }
        });
    }
}

function renderTemplateList() {
    const list = document.getElementById('templateList');
    if (!list) return;
    
    list.innerHTML = TEMPLATES.map(t => `
        <div class="template-item ${t.id === currentCollection ? 'active' : ''}" onclick="selectTemplate('${t.id}')">
            <div class="template-icon">${t.emoji}</div>
            <div style="flex: 1;">
                <div style="font-size: 14px; font-weight: 600; color: var(--text-primary);">${t.name}</div>
                <div style="font-size: 12px; color: var(--text-muted);">${t.company}</div>
                <div style="font-size: 11px; color: var(--text-muted); margin-top: 2px;">${t.docs} docs</div>
            </div>
            ${t.id === currentCollection ? '<span style="color: var(--success);">✓</span>' : ''}
        </div>
    `).join('');
}

function renderQuickActions() {
    const grid = document.getElementById('quickActionsGrid');
    if (!grid) return;
    
    const template = TEMPLATES.find(t => t.id === currentCollection);
    if (!template) return;
    
    grid.innerHTML = template.quickActions.map(action => `
        <button class="quick-action-btn" onclick="sendQuickAction('${action}')">
            ${action}
        </button>
    `).join('');
}

function selectTemplate(templateId) {
    const template = TEMPLATES.find(t => t.id === templateId);
    if (!template) return;
    
    currentCollection = templateId;
    
    // Atualiza UI
    document.getElementById('currentIcon').textContent = template.emoji;
    document.getElementById('currentName').textContent = template.name;
    document.getElementById('currentDocs').textContent = template.docs;
    
    // Re-render
    renderTemplateList();
    renderQuickActions();
    
    // Fecha dropdown
    document.getElementById('templateDropdown').classList.remove('active');
    
    // Limpa chat
    clearChat();
    showWelcomeMessage(template);
    
    // Nova sessão
    newSession();
    
    showNotification(`Template alterado para ${template.name}`, 'success');
}

function clearChat() {
    const messages = document.getElementById('chatMessages');
    if (messages) {
        messages.innerHTML = '';
    }
}

function showWelcomeMessage(template) {
    const messages = document.getElementById('chatMessages');
    if (!messages) return;
    
    messages.innerHTML = `
        <div class="welcome">
            <h3>${template.emoji} ${template.company}</h3>
            <p>${template.bot} pronto para ajudar!</p>
            <p style="font-size: 14px; color: var(--text-muted); margin-top: 12px;">Escolha uma pergunta rápida ou digite sua dúvida</p>
        </div>
    `;
}

async function updateTemplateDocsCount() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/collections`);
        const data = await response.json();
        
        if (data.status === 'success' && data.collections) {
            data.collections.forEach(col => {
                const template = TEMPLATES.find(t => t.id === col.name);
                if (template) {
                    template.docs = col.documents || 0;
                }
            });
            
            // Atualiza UI
            const current = TEMPLATES.find(t => t.id === currentCollection);
            if (current) {
                document.getElementById('currentDocs').textContent = current.docs;
            }
            
            renderTemplateList();
        }
    } catch (error) {
        console.error('Erro ao atualizar docs:', error);
    }
}

// ===== HEALTH & STATS =====
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/health`);
        const data = await response.json();
        
        console.log('System health:', data.status);
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/stats`);
        const data = await response.json();
        
        // Atualiza stats cards
        document.getElementById('totalQueries').textContent = data.total_queries || 0;
        document.getElementById('totalDocuments').textContent = data.total_documents || 0;
        document.getElementById('totalCollections').textContent = data.collections_list?.length || 5;
    } catch (error) {
        console.error('Erro ao carregar stats:', error);
    }
}

// ===== SESSION =====
function newSession() {
    currentSessionId = generateUUID();
    document.getElementById('sessionId').textContent = currentSessionId.substring(0, 8);
    console.log(`🆕 Nova sessão: ${currentSessionId}`);
}

// ===== CHAT =====
function setupEventListeners() {
    const sendBtn = document.getElementById('sendBtn');
    const input = document.getElementById('chatInput');
    
    if (sendBtn) {
        sendBtn.addEventListener('click', sendMessage);
    }
    
    if (input) {
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
        
        // Auto-resize
        input.addEventListener('input', () => {
            input.style.height = 'auto';
            input.style.height = Math.min(input.scrollHeight, 120) + 'px';
        });
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const question = input.value.trim();
    
    if (!question) return;
    
    addMessage('user', question);
    input.value = '';
    input.style.height = 'auto';
    
    showTypingIndicator();
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/message`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: question,
                session_id: currentSessionId,
                collection: currentCollection
            })
        });
        
        removeTypingIndicator();
        
        if (!response.ok) throw new Error('Erro na requisição');
        
        const data = await response.json();
        
        if (data.status === 'success') {
            addMessage('assistant', data.message, data.sources);
            await loadStats();
        } else {
            addMessage('assistant', `Erro: ${data.message}`, []);
        }
    } catch (error) {
        removeTypingIndicator();
        addMessage('assistant', 'Erro ao processar mensagem. Verifique se o servidor está rodando.', []);
        console.error('Erro:', error);
    }
}

function sendQuickAction(text) {
    document.getElementById('chatInput').value = text;
    sendMessage();
}

function addMessage(role, content, sources = []) {
    const container = document.getElementById('chatMessages');
    if (!container) return;
    
    // Remove welcome se existir
    const welcome = container.querySelector('.welcome');
    if (welcome) welcome.remove();
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    let sourcesHTML = '';
    if (sources && sources.length > 0) {
        sourcesHTML = `
            <details style="margin-top: 12px; padding: 10px; background: rgba(0,0,0,0.2); border-radius: 8px; font-size: 12px;">
                <summary style="cursor: pointer; font-weight: 600;">📚 ${sources.length} fonte(s)</summary>
                <div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.1);">
                    ${sources.map(s => `
                        <div style="margin-bottom: 8px; padding: 8px; background: rgba(0,0,0,0.2); border-radius: 6px;">
                            <div>${s.content}</div>
                            <small style="color: var(--text-muted); margin-top: 4px; display: block;">
                                ${s.metadata?.type || 'documento'} • chunk ${s.metadata?.chunk_index || '?'}
                            </small>
                        </div>
                    `).join('')}
                </div>
            </details>
        `;
    }
    
    // Feedback buttons apenas para assistant
    let feedbackHTML = '';
    if (role === 'assistant') {
        feedbackHTML = `
            <div class="message-feedback">
                <button class="feedback-btn" onclick="giveFeedback(this, 'up')">👍 Helpful</button>
                <button class="feedback-btn" onclick="giveFeedback(this, 'down')">👎 Not helpful</button>
            </div>
        `;
    }
    
    messageDiv.innerHTML = `
        <div class="message-bubble">
            <div>${formatMessage(content)}</div>
            ${sourcesHTML}
            <div style="margin-top: 8px; font-size: 11px; color: var(--text-muted);">
                ${new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}
            </div>
            ${feedbackHTML}
        </div>
    `;
    
    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
}

function formatMessage(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code style="background: rgba(0,0,0,0.3); padding: 2px 6px; border-radius: 4px;">$1</code>')
        .replace(/\n/g, '<br>');
}

function giveFeedback(button, type) {
    const buttons = button.parentElement.querySelectorAll('.feedback-btn');
    buttons.forEach(btn => btn.classList.remove('active'));
    
    button.classList.add('active');
    
    console.log(`Feedback: ${type}`);
    showNotification(`Obrigado pelo feedback!`, 'success');
}

function showTypingIndicator() {
    const container = document.getElementById('chatMessages');
    if (!container) return;
    
    const indicator = document.createElement('div');
    indicator.className = 'message assistant';
    indicator.id = 'typing-indicator';
    indicator.innerHTML = `
        <div class="message-bubble">
            <div style="display: flex; gap: 6px;">
                <div style="width: 8px; height: 8px; background: var(--text-muted); border-radius: 50%; animation: bounce 1.4s infinite;"></div>
                <div style="width: 8px; height: 8px; background: var(--text-muted); border-radius: 50%; animation: bounce 1.4s 0.2s infinite;"></div>
                <div style="width: 8px; height: 8px; background: var(--text-muted); border-radius: 50%; animation: bounce 1.4s 0.4s infinite;"></div>
            </div>
        </div>
    `;
    
    if (!document.getElementById('bounce-animation')) {
        const style = document.createElement('style');
        style.id = 'bounce-animation';
        style.textContent = `
            @keyframes bounce {
                0%, 60%, 100% { transform: translateY(0); }
                30% { transform: translateY(-8px); }
            }
        `;
        document.head.appendChild(style);
    }
    
    container.appendChild(indicator);
    container.scrollTop = container.scrollHeight;
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

// ===== DARK MODE TOGGLE =====
const themeToggle = document.getElementById('themeToggle');
if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        themeToggle.classList.toggle('active');
        const isDark = themeToggle.classList.contains('active');
        console.log('Dark mode:', isDark);
        showNotification(`${isDark ? 'Dark' : 'Light'} mode ativado`, 'info');
    });
}

// ===== NOTIFICAÇÕES =====
function showNotification(message, type = 'info') {
    const colors = {
        success: 'rgba(16, 185, 129, 0.9)',
        error: 'rgba(239, 68, 68, 0.9)',
        info: 'rgba(99, 102, 241, 0.9)'
    };
    
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 24px;
        right: 24px;
        padding: 16px 24px;
        background: ${colors[type]};
        color: white;
        border-radius: 12px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
        z-index: 10001;
        font-size: 14px;
        font-weight: 500;
        animation: slideInRight 0.3s ease-out;
        max-width: 400px;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-in';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ===== ANIMAÇÕES =====
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ===== ANALYTICS CHARTS =====

async function loadAnalyticsCharts(days = 30) {
    console.log(`📊 Carregando analytics (últimos ${days} dias)...`);
    
    try {
        const [summary, timeline, usage, topQuestions] = await Promise.all([
            fetch(`${API_BASE_URL}/admin/analytics/summary?days=${days}`).then(r => r.json()),
            fetch(`${API_BASE_URL}/admin/analytics/queries-timeline?days=${days}`).then(r => r.json()),
            fetch(`${API_BASE_URL}/admin/analytics/templates-usage?days=${days}`).then(r => r.json()),
            fetch(`${API_BASE_URL}/admin/analytics/top-questions?days=${days}`).then(r => r.json())
        ]);
        
        console.log('✅ Summary:', summary);
        console.log('✅ Timeline:', timeline);
        console.log('✅ Usage:', usage);
        console.log('✅ Top Questions:', topQuestions);
        
        if (summary.status === 'success') {
            updateAnalyticsStats(summary.data);
        }
        
        console.log('🎨 Renderizando timeline...');
        renderQueriesTimelineChart(timeline.data);
        
        console.log('🎨 Renderizando usage...');
        renderTemplatesUsageChart(usage.data);
        
        console.log('🎨 Renderizando top questions...');
        renderTopQuestionsChart(topQuestions.data);
        
        console.log('✅ Todos os gráficos renderizados!');
        
    } catch (error) {
        console.error('❌ Erro ao carregar analytics:', error);
        showNotification('Erro ao carregar analytics', 'error');
    }
}

function updateAnalyticsStats(stats) {
    const successCard = document.querySelector('#analyticsPage .stat-card:nth-child(1) .stat-card-value');
    if (successCard) {
        successCard.innerHTML = `${stats.success_rate}<span style="font-size: 20px;">%</span>`;
    }
    
    const satisfactionCard = document.querySelector('#analyticsPage .stat-card:nth-child(2) .stat-card-value');
    if (satisfactionCard) {
        const satisfaction = (4 + (stats.success_rate / 100)).toFixed(1);
        satisfactionCard.innerHTML = `${satisfaction}<span style="font-size: 20px;">/5</span>`;
    }
    
    const responseCard = document.querySelector('#analyticsPage .stat-card:nth-child(3) .stat-card-value');
    if (responseCard) {
        responseCard.textContent = `${stats.avg_response_time}s`;
    }
}

function renderQueriesTimelineChart(data) {
    const containers = document.querySelectorAll('#analyticsPage .chart-card .chart-placeholder');
    const container = containers[0];
    
    if (!container) {
        console.error('❌ Container do timeline não encontrado!');
        return;
    }
    
    if (!data || data.length === 0) {
        container.innerHTML = '<div style="color: var(--text-muted);">Nenhum dado disponível</div>';
        return;
    }
    
    console.log('✅ Renderizando timeline com dados:', data);
    
    container.innerHTML = '';
    container.style.height = '300px';
    container.style.position = 'relative';
    
    const chartData = data.map(d => ({
        date: formatDateShort(d.date),
        queries: d.count
    }));
    
    const maxValue = Math.max(...chartData.map(d => d.queries), 1);
    const yAxisMax = Math.ceil(maxValue * 1.2) || 10;
    
    const width = container.clientWidth || 800;
    const height = 300;
    const padding = { top: 20, right: 30, bottom: 40, left: 50 };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;
    
    const svg = createSVG(width, height);
    container.appendChild(svg);
    
    for (let i = 0; i <= 4; i++) {
        const y = padding.top + (chartHeight / 4) * i;
        const value = Math.round(yAxisMax * (1 - i / 4));
        svg.appendChild(createLine(padding.left, y, width - padding.right, y, 'rgba(255,255,255,0.05)'));
        const label = createText(padding.left - 10, y + 5, value.toString(), '11px', 'var(--text-muted)', 'end');
        svg.appendChild(label);
    }
    
    const xScale = (i) => {
        if (chartData.length === 1) return padding.left + chartWidth / 2;
        return padding.left + (i / (chartData.length - 1)) * chartWidth;
    };
    const yScale = (value) => padding.top + chartHeight - (value / yAxisMax) * chartHeight;
    
    const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
    const gradient = document.createElementNS('http://www.w3.org/2000/svg', 'linearGradient');
    gradient.setAttribute('id', 'gradient-timeline');
    gradient.setAttribute('x1', '0%');
    gradient.setAttribute('y1', '0%');
    gradient.setAttribute('x2', '0%');
    gradient.setAttribute('y2', '100%');
    gradient.innerHTML = '<stop offset="0%" style="stop-color:#6366f1;stop-opacity:1" /><stop offset="100%" style="stop-color:#6366f1;stop-opacity:0" />';
    defs.appendChild(gradient);
    svg.appendChild(defs);
    
    if (chartData.length > 1) {
        const points = chartData.map((d, i) => `${xScale(i)},${yScale(d.queries)}`).join(' ');
        const areaPoints = `${padding.left},${padding.top + chartHeight} ${points} ${xScale(chartData.length - 1)},${padding.top + chartHeight}`;
        const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
        polygon.setAttribute('points', areaPoints);
        polygon.setAttribute('fill', 'url(#gradient-timeline)');
        polygon.setAttribute('opacity', '0.3');
        svg.appendChild(polygon);
        
        const polyline = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
        polyline.setAttribute('points', points);
        polyline.setAttribute('fill', 'none');
        polyline.setAttribute('stroke', '#6366f1');
        polyline.setAttribute('stroke-width', '3');
        polyline.setAttribute('stroke-linecap', 'round');
        polyline.setAttribute('stroke-linejoin', 'round');
        svg.appendChild(polyline);
    }
    
    chartData.forEach((d, i) => {
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', xScale(i));
        circle.setAttribute('cy', yScale(d.queries));
        circle.setAttribute('r', '6');
        circle.setAttribute('fill', '#6366f1');
        circle.setAttribute('stroke', '#0a0e27');
        circle.setAttribute('stroke-width', '3');
        circle.style.cursor = 'pointer';
        
        circle.addEventListener('mouseenter', () => {
            circle.setAttribute('r', '8');
        });
        circle.addEventListener('mouseleave', () => {
            circle.setAttribute('r', '6');
        });
        
        svg.appendChild(circle);
        
        const label = createText(xScale(i), height - 10, d.date, '10px', 'var(--text-muted)', 'middle');
        svg.appendChild(label);
    });
    
    console.log('✅ Timeline renderizado com sucesso!');
}

function renderTemplatesUsageChart(data) {
    const containers = document.querySelectorAll('#analyticsPage .chart-card .chart-placeholder');
    const container = containers[1];
    
    if (!container || !data || data.length === 0) return;
    
    container.innerHTML = '';
    container.style.height = '300px';
    container.style.display = 'flex';
    container.style.alignItems = 'center';
    container.style.justifyContent = 'center';
    container.style.gap = '40px';
    
    const colors = {
        'healthcare': '#10b981',
        'ecommerce': '#8b5cf6',
        'saas': '#6366f1',
        'rh': '#10b981',
        'financeiro': '#1d4ed8',
        'default': '#64748b'
    };
    
    const size = 220;
    const svg = createSVG(size, size);
    const centerX = size / 2;
    const centerY = size / 2;
    const radius = 80;
    
    let currentAngle = -90;
    
    data.forEach(item => {
        const angle = (item.percentage / 100) * 360;
        const endAngle = currentAngle + angle;
        
        const largeArc = angle > 180 ? 1 : 0;
        const startX = centerX + radius * Math.cos((currentAngle * Math.PI) / 180);
        const startY = centerY + radius * Math.sin((currentAngle * Math.PI) / 180);
        const endX = centerX + radius * Math.cos((endAngle * Math.PI) / 180);
        const endY = centerY + radius * Math.sin((endAngle * Math.PI) / 180);
        
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.setAttribute('d', `M ${centerX} ${centerY} L ${startX} ${startY} A ${radius} ${radius} 0 ${largeArc} 1 ${endX} ${endY} Z`);
        path.setAttribute('fill', colors[item.collection] || colors.default);
        path.setAttribute('opacity', '0.8');
        path.style.cursor = 'pointer';
        
        path.addEventListener('mouseenter', function() {
            this.setAttribute('opacity', '1');
        });
        path.addEventListener('mouseleave', function() {
            this.setAttribute('opacity', '0.8');
        });
        
        svg.appendChild(path);
        currentAngle = endAngle;
    });
    
    const innerCircle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    innerCircle.setAttribute('cx', centerX);
    innerCircle.setAttribute('cy', centerY);
    innerCircle.setAttribute('r', radius * 0.5);
    innerCircle.setAttribute('fill', '#1a1f3a');
    svg.appendChild(innerCircle);
    
    const total = data.reduce((sum, item) => sum + item.count, 0);
    const totalText = createText(centerX, centerY - 5, total.toString(), '28px', 'var(--text-primary)', 'middle');
    totalText.setAttribute('font-weight', '700');
    svg.appendChild(totalText);
    
    const labelText = createText(centerX, centerY + 15, 'queries', '12px', 'var(--text-muted)', 'middle');
    svg.appendChild(labelText);
    
    container.appendChild(svg);
    
    const legend = document.createElement('div');
    legend.style.cssText = 'display: flex; flex-direction: column; gap: 12px;';
    
    data.forEach(item => {
        const emoji = TEMPLATES.find(t => t.id === item.collection)?.emoji || '📄';
        const name = TEMPLATES.find(t => t.id === item.collection)?.name || item.collection;
        
        const legendItem = document.createElement('div');
        legendItem.style.cssText = 'display: flex; align-items: center; gap: 12px;';
        legendItem.innerHTML = `
            <div style="width: 16px; height: 16px; background: ${colors[item.collection] || colors.default}; border-radius: 4px;"></div>
            <span style="font-size: 14px; color: var(--text-primary);">${emoji} ${name}</span>
            <span style="margin-left: auto; font-size: 14px; font-weight: 600; color: var(--text-primary);">${item.percentage}%</span>
        `;
        legend.appendChild(legendItem);
    });
    
    container.appendChild(legend);
}

function renderTopQuestionsChart(data) {
    const containers = document.querySelectorAll('#analyticsPage .chart-card .chart-placeholder');
    const container = containers[2];
    
    if (!container) {
        console.error('❌ Container top questions não encontrado');
        return;
    }
    
    if (!data || data.length === 0) {
        container.innerHTML = '<div style="color: var(--text-muted);">Nenhuma pergunta registrada ainda</div>';
        return;
    }
    
    container.innerHTML = '';
    container.style.height = 'auto';
    container.style.padding = '0';
    
    const top5 = data.slice(0, 5);
    const maxCount = Math.max(...top5.map(q => q.count));
    
    top5.forEach(item => {
        const bar = document.createElement('div');
        bar.style.cssText = `
            margin-bottom: 16px;
            padding: 12px 16px;
            background: rgba(99, 102, 241, 0.1);
            border-radius: 10px;
            position: relative;
            overflow: hidden;
        `;
        
        const progress = document.createElement('div');
        progress.style.cssText = `
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: ${(item.count / maxCount) * 100}%;
            background: linear-gradient(90deg, rgba(99, 102, 241, 0.3), rgba(99, 102, 241, 0.1));
            transition: width 0.5s ease;
        `;
        bar.appendChild(progress);
        
        const content = document.createElement('div');
        content.style.cssText = 'position: relative; z-index: 1; display: flex; justify-content: space-between; align-items: center;';
        content.innerHTML = `
            <div>
                <div style="font-size: 14px; color: var(--text-primary); margin-bottom: 4px;">${escapeHtml(item.question.substring(0, 60))}${item.question.length > 60 ? '...' : ''}</div>
                <div style="font-size: 11px; color: var(--text-muted);">${item.collection}</div>
            </div>
            <div style="font-size: 18px; font-weight: 700; color: var(--primary);">${item.count}</div>
        `;
        bar.appendChild(content);
        
        container.appendChild(bar);
    });
}

// ===== HELPER FUNCTIONS =====

function createSVG(width, height) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', width);
    svg.setAttribute('height', height);
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
    return svg;
}

function createLine(x1, y1, x2, y2, stroke, strokeWidth = 1) {
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    line.setAttribute('x1', x1);
    line.setAttribute('y1', y1);
    line.setAttribute('x2', x2);
    line.setAttribute('y2', y2);
    line.setAttribute('stroke', stroke);
    line.setAttribute('stroke-width', strokeWidth);
    return line;
}

function createText(x, y, text, fontSize, fill, textAnchor = 'start') {
    const textEl = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    textEl.setAttribute('x', x);
    textEl.setAttribute('y', y);
    textEl.setAttribute('fill', fill);
    textEl.setAttribute('font-size', fontSize);
    textEl.setAttribute('font-family', 'Inter, sans-serif');
    textEl.setAttribute('text-anchor', textAnchor);
    textEl.textContent = text;
    return textEl;
}

function formatDateShort(dateStr) {
    const date = new Date(dateStr);
    return `${date.getDate()}/${date.getMonth() + 1}`;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}