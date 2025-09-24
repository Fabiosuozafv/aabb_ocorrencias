// Estado global da aplicação
let currentUser = null;
let currentPage = 1;
let totalPages = 1;
let currentFilters = {};

// Inicialização da aplicação
document.addEventListener('DOMContentLoaded', function() {
    checkAuthStatus();
    setupEventListeners();
});

// Verificar status de autenticação
async function checkAuthStatus() {
    try {
        const response = await fetch('/api/me', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            currentUser = data.user;
            showDashboard();
        } else {
            showAuthForm();
        }
    } catch (error) {
        console.error('Erro ao verificar autenticação:', error);
        showAuthForm();
    }
}

// Configurar event listeners
function setupEventListeners() {
    // Formulário de login
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    
    // Formulário de registro
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
    
    // Formulário de ocorrência
    document.getElementById('ocorrenciaForm').addEventListener('submit', handleOcorrenciaSubmit);
    
    // Fechar modal ao clicar fora
    document.getElementById('ocorrenciaModal').addEventListener('click', function(e) {
        if (e.target === this) {
            closeOcorrenciaModal();
        }
    });
}

// Manipular login
async function handleLogin(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const loginData = {
        username: formData.get('username'),
        password: formData.get('password')
    };
    
    showLoading(true);
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(loginData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentUser = data.user;
            showToast('Login realizado com sucesso!', 'success');
            showDashboard();
        } else {
            showToast(data.error || 'Erro no login', 'error');
        }
    } catch (error) {
        console.error('Erro no login:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

// Manipular registro
async function handleRegister(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const registerData = {
        username: formData.get('username'),
        email: formData.get('email'),
        password: formData.get('password'),
        is_master: formData.get('is_master') === 'on'
    };
    
    showLoading(true);
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(registerData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Conta criada com sucesso!', 'success');
            showLoginForm();
            // Limpar formulário
            e.target.reset();
        } else {
            showToast(data.error || 'Erro no registro', 'error');
        }
    } catch (error) {
        console.error('Erro no registro:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

// Logout
async function logout() {
    try {
        await fetch('/api/logout', {
            method: 'POST',
            credentials: 'include'
        });
        
        currentUser = null;
        showToast('Logout realizado com sucesso!', 'success');
        showAuthForm();
    } catch (error) {
        console.error('Erro no logout:', error);
        showToast('Erro no logout', 'error');
    }
}

// Mostrar formulário de autenticação
function showAuthForm() {
    document.getElementById('authContainer').style.display = 'block';
    document.getElementById('registerContainer').style.display = 'none';
    document.getElementById('dashboard').style.display = 'none';
}

// Mostrar formulário de registro
function showRegisterForm() {
    document.getElementById('authContainer').style.display = 'none';
    document.getElementById('registerContainer').style.display = 'block';
    document.getElementById('dashboard').style.display = 'none';
}

// Mostrar formulário de login
function showLoginForm() {
    document.getElementById('authContainer').style.display = 'block';
    document.getElementById('registerContainer').style.display = 'none';
    document.getElementById('dashboard').style.display = 'none';
}

// Mostrar dashboard
function showDashboard() {
    document.getElementById('authContainer').style.display = 'none';
    document.getElementById('registerContainer').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';
    
    // Atualizar informações do usuário
    document.getElementById('userName').textContent = currentUser.username;
    document.getElementById('userInfo').style.display = 'flex';
    
    // Mostrar filtro de "Registrado por" apenas para usuários master
    const filterRegistradoPor = document.getElementById('filterRegistradoPor');
    if (currentUser.is_master) {
        filterRegistradoPor.style.display = 'block';
    } else {
        filterRegistradoPor.style.display = 'none';
    }
    
    // Carregar dados do dashboard
    loadDashboardData();
}

// Carregar dados do dashboard
async function loadDashboardData() {
    await loadOcorrencias();
    await loadStats();
}

// Carregar estatísticas
async function loadStats() {
    try {
        const response = await fetch('/api/ocorrencias', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Calcular estatísticas
            const total = data.total || 0;
            const hoje = data.ocorrencias.filter(o => {
                const dataOcorrencia = new Date(o.data_ocorrencia);
                const hoje = new Date();
                return dataOcorrencia.toDateString() === hoje.toDateString();
            }).length;
            
            const minhas = currentUser.is_master ? total : data.ocorrencias.filter(o => 
                o.registrado_por_id === currentUser.id
            ).length;
            
            // Atualizar elementos
            document.getElementById('totalOcorrencias').textContent = total;
            document.getElementById('ocorrenciasHoje').textContent = hoje;
            document.getElementById('minhasOcorrencias').textContent = minhas;
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

// Carregar ocorrências
async function loadOcorrencias(page = 1) {
    showLoading(true);
    
    try {
        let url = `/api/ocorrencias?page=${page}&per_page=10`;
        
        // Adicionar filtros se existirem
        if (currentFilters.date) {
            url += `&date=${currentFilters.date}`;
        }
        if (currentFilters.local) {
            url += `&local=${encodeURIComponent(currentFilters.local)}`;
        }
        
        const response = await fetch(url, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayOcorrencias(data.ocorrencias);
            updatePagination(data.current_page, data.pages, data.total);
            currentPage = data.current_page;
            totalPages = data.pages;
        } else {
            showToast('Erro ao carregar ocorrências', 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar ocorrências:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

// Exibir ocorrências
function displayOcorrencias(ocorrencias) {
    const container = document.getElementById('ocorrenciasList');
    
    if (ocorrencias.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: #666;">
                <i class="fas fa-inbox" style="font-size: 3rem; margin-bottom: 1rem; opacity: 0.5;"></i>
                <p>Nenhuma ocorrência encontrada</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = ocorrencias.map(ocorrencia => `
        <div class="ocorrencia-card">
            <div class="ocorrencia-header">
                <div class="ocorrencia-info">
                    <h4>${ocorrencia.local}</h4>
                    <div class="ocorrencia-meta">
                        <span><i class="fas fa-calendar"></i> ${formatDate(ocorrencia.data_ocorrencia)}</span>
                        <span><i class="fas fa-clock"></i> ${formatTime(ocorrencia.hora_ocorrencia)}</span>
                        ${ocorrencia.associado_nome ? `<span><i class="fas fa-user"></i> ${ocorrencia.associado_nome}</span>` : ''}
                        ${ocorrencia.associado_codigo ? `<span><i class="fas fa-id-card"></i> ${ocorrencia.associado_codigo}</span>` : ''}
                    </div>
                </div>
                ${currentUser.is_master ? `
                    <div class="ocorrencia-actions">
                        <button class="btn btn-outline btn-small" onclick="editOcorrencia(${ocorrencia.id})">
                            <i class="fas fa-edit"></i> Editar
                        </button>
                        <button class="btn btn-outline btn-small" onclick="deleteOcorrencia(${ocorrencia.id})" style="color: #dc3545; border-color: #dc3545;">
                            <i class="fas fa-trash"></i> Excluir
                        </button>
                    </div>
                ` : ''}
            </div>
            
            <div class="ocorrencia-description">
                ${ocorrencia.descricao}
            </div>
            
            <div class="ocorrencia-footer">
                <span>Registrado por: <strong>${ocorrencia.registrado_por}</strong></span>
                <span>${formatDateTime(ocorrencia.data_registro)}</span>
            </div>
        </div>
    `).join('');
}

// Atualizar paginação
function updatePagination(currentPage, totalPages, totalItems) {
    const container = document.getElementById('pagination');
    
    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    let paginationHTML = `
        <button onclick="loadOcorrencias(${currentPage - 1})" ${currentPage === 1 ? 'disabled' : ''}>
            <i class="fas fa-chevron-left"></i> Anterior
        </button>
    `;
    
    // Páginas numeradas
    for (let i = Math.max(1, currentPage - 2); i <= Math.min(totalPages, currentPage + 2); i++) {
        paginationHTML += `
            <button onclick="loadOcorrencias(${i})" ${i === currentPage ? 'class="active"' : ''}>
                ${i}
            </button>
        `;
    }
    
    paginationHTML += `
        <button onclick="loadOcorrencias(${currentPage + 1})" ${currentPage === totalPages ? 'disabled' : ''}>
            Próxima <i class="fas fa-chevron-right"></i>
        </button>
    `;
    
    container.innerHTML = paginationHTML;
}

// Mostrar formulário de nova ocorrência
function showOcorrenciaForm() {
    document.getElementById('modalTitle').textContent = 'Nova Ocorrência';
    document.getElementById('ocorrenciaForm').reset();
    document.getElementById('ocorrenciaForm').removeAttribute('data-edit-id');
    
    // Definir data e hora atuais como padrão
    const now = new Date();
    document.getElementById('dataOcorrencia').value = now.toISOString().split('T')[0];
    document.getElementById('horaOcorrencia').value = now.toTimeString().slice(0, 5);
    
    document.getElementById('ocorrenciaModal').classList.add('active');
}

// Fechar modal de ocorrência
function closeOcorrenciaModal() {
    document.getElementById('ocorrenciaModal').classList.remove('active');
}

// Manipular envio de ocorrência
async function handleOcorrenciaSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const ocorrenciaData = {
        data_ocorrencia: formData.get('data_ocorrencia'),
        hora_ocorrencia: formData.get('hora_ocorrencia'),
        local: formData.get('local'),
        associado_nome: formData.get('associado_nome') || null,
        associado_codigo: formData.get('associado_codigo') || null,
        descricao: formData.get('descricao')
    };
    
    const editId = e.target.getAttribute('data-edit-id');
    const isEdit = !!editId;
    
    showLoading(true);
    
    try {
        const url = isEdit ? `/api/ocorrencias/${editId}` : '/api/ocorrencias';
        const method = isEdit ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(ocorrenciaData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast(isEdit ? 'Ocorrência editada com sucesso!' : 'Ocorrência registrada com sucesso!', 'success');
            closeOcorrenciaModal();
            loadDashboardData();
        } else {
            showToast(data.error || 'Erro ao salvar ocorrência', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar ocorrência:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

// Editar ocorrência
async function editOcorrencia(id) {
    try {
        const response = await fetch(`/api/ocorrencias/${id}`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            const ocorrencia = data.ocorrencia;
            
            // Preencher formulário
            document.getElementById('modalTitle').textContent = 'Editar Ocorrência';
            document.getElementById('dataOcorrencia').value = ocorrencia.data_ocorrencia;
            document.getElementById('horaOcorrencia').value = ocorrencia.hora_ocorrencia;
            document.getElementById('localOcorrencia').value = ocorrencia.local;
            document.getElementById('associadoNome').value = ocorrencia.associado_nome || '';
            document.getElementById('associadoCodigo').value = ocorrencia.associado_codigo || '';
            document.getElementById('descricaoOcorrencia').value = ocorrencia.descricao;
            
            // Marcar como edição
            document.getElementById('ocorrenciaForm').setAttribute('data-edit-id', id);
            
            // Mostrar modal
            document.getElementById('ocorrenciaModal').classList.add('active');
        } else {
            showToast('Erro ao carregar ocorrência', 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar ocorrência:', error);
        showToast('Erro de conexão', 'error');
    }
}

// Deletar ocorrência
async function deleteOcorrencia(id) {
    if (!confirm('Tem certeza que deseja excluir esta ocorrência? Esta ação não pode ser desfeita.')) {
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`/api/ocorrencias/${id}`, {
            method: 'DELETE',
            credentials: 'include'
        });
        
        if (response.ok) {
            showToast('Ocorrência excluída com sucesso!', 'success');
            loadDashboardData();
        } else {
            const data = await response.json();
            showToast(data.error || 'Erro ao excluir ocorrência', 'error');
        }
    } catch (error) {
        console.error('Erro ao excluir ocorrência:', error);
        showToast('Erro de conexão', 'error');
    } finally {
        showLoading(false);
    }
}

// Aplicar filtros
function applyFilters() {
    const date = document.getElementById('filterDate').value;
    const local = document.getElementById('filterLocal').value;
    const associadoNome = document.getElementById('filterAssociadoNome').value;
    const associadoCodigo = document.getElementById('filterAssociadoCodigo').value;
    const registradoPor = document.getElementById('filterRegistradoPor').value;
    
    currentFilters = {};
    if (date) currentFilters.date = date;
    if (local) currentFilters.local = local;
    if (associadoNome) currentFilters.associado_nome = associadoNome;
    if (associadoCodigo) currentFilters.associado_codigo = associadoCodigo;
    if (registradoPor && currentUser.is_master) currentFilters.registrado_por = registradoPor;
    
    loadOcorrencias(1);
}

// Limpar filtros
function clearFilters() {
    document.getElementById('filterDate').value = '';
    document.getElementById('filterLocal').value = '';
    document.getElementById('filterAssociadoNome').value = '';
    document.getElementById('filterAssociadoCodigo').value = '';
    document.getElementById('filterRegistradoPor').value = '';
    currentFilters = {};
    loadOcorrencias(1);
}

// Mostrar/ocultar loading
function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (show) {
        overlay.classList.add('active');
    } else {
        overlay.classList.remove('active');
    }
}

// Mostrar toast notification
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div style="display: flex; align-items: center; gap: 0.5rem;">
            <i class="fas ${getToastIcon(type)}"></i>
            <span>${message}</span>
        </div>
    `;
    
    container.appendChild(toast);
    
    // Remover toast após 5 segundos
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Obter ícone do toast
function getToastIcon(type) {
    switch (type) {
        case 'success': return 'fa-check-circle';
        case 'error': return 'fa-exclamation-circle';
        case 'warning': return 'fa-exclamation-triangle';
        default: return 'fa-info-circle';
    }
}

// Formatar data
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR');
}

// Formatar hora
function formatTime(timeString) {
    return timeString.slice(0, 5);
}

// Formatar data e hora
function formatDateTime(dateTimeString) {
    const date = new Date(dateTimeString);
    return date.toLocaleString('pt-BR');
}

// Toggle menu mobile
function toggleMobileMenu() {
    // Implementar se necessário
}

// Teclas de atalho
document.addEventListener('keydown', function(e) {
    // ESC para fechar modal
    if (e.key === 'Escape') {
        closeOcorrenciaModal();
    }
    
    // Ctrl+N para nova ocorrência (apenas no dashboard)
    if (e.ctrlKey && e.key === 'n' && currentUser && document.getElementById('dashboard').style.display !== 'none') {
        e.preventDefault();
        showOcorrenciaForm();
    }
});


// Variáveis globais para usuários
let currentUsersPage = 1;
let totalUsersPages = 1;
let currentUserSearch = '';

// Funções do Sidebar
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const main = document.querySelector('.main');
    
    sidebar.classList.toggle('active');
    overlay.classList.toggle('active');
    
    if (window.innerWidth > 768) {
        main.classList.toggle('sidebar-open');
    }
}

function showSection(section) {
    // Esconder todas as seções
    document.getElementById('dashboard').style.display = 'none';
    document.getElementById('usersSection').style.display = 'none';
    
    // Remover classe active de todos os itens do sidebar
    document.querySelectorAll('.sidebar-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Mostrar seção selecionada
    if (section === 'dashboard') {
        document.getElementById('dashboard').style.display = 'block';
        document.querySelector('[onclick="showSection(\'dashboard\')"]').classList.add('active');
        loadDashboardData();
    } else if (section === 'users') {
        document.getElementById('usersSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'users\')"]').classList.add('active');
        loadUsersData();
    }
    
    // Fechar sidebar em dispositivos móveis
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
}

// Funções de Gerenciamento de Usuários
async function loadUsersData() {
    await loadUsers();
    await loadUserStats();
}

async function loadUsers(page = 1) {
    try {
        showLoading(true);
        
        const params = new URLSearchParams({
            page: page,
            per_page: 10
        });
        
        if (currentUserSearch) {
            params.append('search', currentUserSearch);
        }
        
        const response = await fetch(`/api/users?${params}`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayUsers(data.usuarios);
            updateUsersPagination(data.current_page, data.pages);
            currentUsersPage = data.current_page;
            totalUsersPages = data.pages;
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao carregar usuários', 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar usuários:', error);
        showToast('Erro ao carregar usuários', 'error');
    } finally {
        showLoading(false);
    }
}

async function loadUserStats() {
    try {
        const response = await fetch('/api/users/stats', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('totalUsuarios').textContent = data.total_usuarios;
            document.getElementById('usuariosMaster').textContent = data.usuarios_master;
            document.getElementById('usuariosComuns').textContent = data.usuarios_comuns;
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas de usuários:', error);
    }
}

function displayUsers(usuarios) {
    const container = document.getElementById('usersList');
    
    if (usuarios.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-users"></i>
                <h3>Nenhum usuário encontrado</h3>
                <p>Não há usuários que correspondam aos critérios de busca.</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = usuarios.map(user => `
        <div class="user-card">
            <div class="user-header">
                <div class="user-info">
                    <h4>${user.username}</h4>
                    <p>${user.email}</p>
                </div>
                <span class="user-badge ${user.is_master ? 'master' : 'comum'}">
                    ${user.is_master ? 'Master' : 'Comum'}
                </span>
            </div>
            
            <div class="user-meta">
                <span>
                    <i class="fas fa-calendar"></i>
                    Criado em: ${formatDate(user.created_at)}
                </span>
                <span>
                    <i class="fas fa-clock"></i>
                    Último acesso: ${user.last_login ? formatDate(user.last_login) : 'Nunca'}
                </span>
            </div>
            
            <div class="user-actions">
                ${!user.is_master ? `
                    <button class="btn btn-success btn-sm" onclick="promoteUser(${user.id}, '${user.username}')">
                        <i class="fas fa-arrow-up"></i> Promover a Master
                    </button>
                ` : `
                    <button class="btn btn-warning btn-sm" onclick="demoteUser(${user.id}, '${user.username}')">
                        <i class="fas fa-arrow-down"></i> Rebaixar para Comum
                    </button>
                `}
                <button class="btn btn-danger btn-sm" onclick="deleteUser(${user.id}, '${user.username}')">
                    <i class="fas fa-trash"></i> Deletar
                </button>
            </div>
        </div>
    `).join('');
}

function updateUsersPagination(currentPage, totalPages) {
    const container = document.getElementById('usersPagination');
    
    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    let paginationHTML = '';
    
    // Botão anterior
    if (currentPage > 1) {
        paginationHTML += `<button class="btn btn-outline" onclick="loadUsers(${currentPage - 1})">Anterior</button>`;
    }
    
    // Números das páginas
    for (let i = Math.max(1, currentPage - 2); i <= Math.min(totalPages, currentPage + 2); i++) {
        const activeClass = i === currentPage ? 'btn-primary' : 'btn-outline';
        paginationHTML += `<button class="btn ${activeClass}" onclick="loadUsers(${i})">${i}</button>`;
    }
    
    // Botão próximo
    if (currentPage < totalPages) {
        paginationHTML += `<button class="btn btn-outline" onclick="loadUsers(${currentPage + 1})">Próximo</button>`;
    }
    
    container.innerHTML = paginationHTML;
}

async function promoteUser(userId, username) {
    if (!confirm(`Tem certeza que deseja promover ${username} a usuário master?`)) {
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch(`/api/users/${userId}/promote`, {
            method: 'POST',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            loadUsersData();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao promover usuário', 'error');
        }
    } catch (error) {
        console.error('Erro ao promover usuário:', error);
        showToast('Erro ao promover usuário', 'error');
    } finally {
        showLoading(false);
    }
}

async function demoteUser(userId, username) {
    if (!confirm(`Tem certeza que deseja rebaixar ${username} para usuário comum?`)) {
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch(`/api/users/${userId}/demote`, {
            method: 'POST',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            loadUsersData();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao rebaixar usuário', 'error');
        }
    } catch (error) {
        console.error('Erro ao rebaixar usuário:', error);
        showToast('Erro ao rebaixar usuário', 'error');
    } finally {
        showLoading(false);
    }
}

async function deleteUser(userId, username) {
    if (!confirm(`ATENÇÃO: Tem certeza que deseja DELETAR permanentemente o usuário ${username}? Esta ação não pode ser desfeita!`)) {
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch(`/api/users/${userId}`, {
            method: 'DELETE',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            loadUsersData();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao deletar usuário', 'error');
        }
    } catch (error) {
        console.error('Erro ao deletar usuário:', error);
        showToast('Erro ao deletar usuário', 'error');
    } finally {
        showLoading(false);
    }
}

function searchUsers() {
    const searchTerm = document.getElementById('searchUsers').value.trim();
    currentUserSearch = searchTerm;
    loadUsers(1);
}

function clearUserSearch() {
    document.getElementById('searchUsers').value = '';
    currentUserSearch = '';
    loadUsers(1);
}

// Atualizar a função showDashboard para mostrar o menu de usuários para masters
function showDashboard() {
    document.getElementById('authContainer').style.display = 'none';
    document.getElementById('registerContainer').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';
    
    // Atualizar informações do usuário
    document.getElementById('userName').textContent = currentUser.username;
    document.getElementById('userInfo').style.display = 'flex';
    
    // Mostrar filtro de "Registrado por" apenas para usuários master
    const filterRegistradoPor = document.getElementById('filterRegistradoPor');
    if (currentUser.is_master) {
        filterRegistradoPor.style.display = 'block';
        // Mostrar item do menu de usuários para masters
        document.getElementById('usersMenuItem').style.display = 'block';
    } else {
        filterRegistradoPor.style.display = 'none';
        // Esconder item do menu de usuários para usuários comuns
        document.getElementById('usersMenuItem').style.display = 'none';
    }
    
    // Carregar dados do dashboard
    loadDashboardData();
}

// Adicionar event listener para busca de usuários com Enter
document.addEventListener('DOMContentLoaded', function() {
    // Event listener existente...
    
    // Adicionar event listener para busca de usuários
    const searchUsersInput = document.getElementById('searchUsers');
    if (searchUsersInput) {
        searchUsersInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchUsers();
            }
        });
    }
});

// Função auxiliar para formatar data
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR') + ' ' + date.toLocaleTimeString('pt-BR', {
        hour: '2-digit',
        minute: '2-digit'
    });
}


// Funções de Exportação
async function previewExport() {
    try {
        showLoading(true);
        
        const filters = {
            data_ocorrencia: document.getElementById('exportDataOcorrencia').value,
            local: document.getElementById('exportLocal').value,
            associado_nome: document.getElementById('exportAssociadoNome').value,
            associado_codigo: document.getElementById('exportAssociadoCodigo').value,
            registrado_por: document.getElementById('exportRegistradoPor').value
        };
        
        const response = await fetch('/api/export/preview', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(filters)
        });
        
        if (response.ok) {
            const data = await response.json();
            displayExportPreview(data);
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao gerar preview', 'error');
        }
    } catch (error) {
        console.error('Erro ao gerar preview:', error);
        showToast('Erro ao gerar preview', 'error');
    } finally {
        showLoading(false);
    }
}

function displayExportPreview(data) {
    const previewSection = document.getElementById('exportPreview');
    const previewTotal = document.getElementById('previewTotal');
    const previewTable = document.getElementById('previewTable');
    
    previewTotal.textContent = `${data.total} registros`;
    
    if (data.total === 0) {
        previewTable.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <h3>Nenhum registro encontrado</h3>
                <p>Ajuste os filtros para encontrar ocorrências para exportar.</p>
            </div>
        `;
    } else {
        let tableHTML = `
            <table>
                <thead>
                    <tr>
                        <th>Data</th>
                        <th>Local</th>
                        <th>Associado</th>
                        <th>Código</th>
                        <th>Descrição</th>
                        <th>Registrado Por</th>
                    </tr>
                </thead>
                <tbody>
        `;
        
        data.amostra.forEach(ocorrencia => {
            tableHTML += `
                <tr>
                    <td>${formatDate(ocorrencia.data_ocorrencia)}</td>
                    <td>${ocorrencia.local || 'N/A'}</td>
                    <td>${ocorrencia.associado_nome || 'N/A'}</td>
                    <td>${ocorrencia.associado_codigo || 'N/A'}</td>
                    <td>${ocorrencia.descricao.substring(0, 50)}${ocorrencia.descricao.length > 50 ? '...' : ''}</td>
                    <td>${ocorrencia.registrado_por || 'N/A'}</td>
                </tr>
            `;
        });
        
        tableHTML += `
                </tbody>
            </table>
        `;
        
        if (data.total > 5) {
            tableHTML += `<p class="preview-note"><em>Mostrando apenas os primeiros 5 registros de ${data.total} total.</em></p>`;
        }
        
        previewTable.innerHTML = tableHTML;
    }
    
    previewSection.style.display = 'block';
}

async function exportData(format) {
    try {
        showLoading(true);
        
        const filters = {
            data_ocorrencia: document.getElementById('exportDataOcorrencia').value,
            local: document.getElementById('exportLocal').value,
            associado_nome: document.getElementById('exportAssociadoNome').value,
            associado_codigo: document.getElementById('exportAssociadoCodigo').value,
            registrado_por: document.getElementById('exportRegistradoPor').value,
            formato: format
        };
        
        const response = await fetch('/api/export/ocorrencias', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(filters)
        });
        
        if (response.ok) {
            // Criar download do arquivo
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = `ocorrencias_aabb_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showToast('Arquivo exportado com sucesso!', 'success');
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao exportar dados', 'error');
        }
    } catch (error) {
        console.error('Erro ao exportar dados:', error);
        showToast('Erro ao exportar dados', 'error');
    } finally {
        showLoading(false);
    }
}

function clearExportFilters() {
    document.getElementById('exportDataOcorrencia').value = '';
    document.getElementById('exportLocal').value = '';
    document.getElementById('exportAssociadoNome').value = '';
    document.getElementById('exportAssociadoCodigo').value = '';
    document.getElementById('exportRegistradoPor').value = '';
    document.getElementById('exportPreview').style.display = 'none';
}

// Funções de Notificações
async function checkLimits() {
    try {
        showLoading(true);
        
        const limite = document.getElementById('limitOcorrencias').value;
        const periodo = document.getElementById('periodoDias').value;
        
        const response = await fetch(`/api/notifications/limits?limite=${limite}&periodo=${periodo}`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayLimitsResults(data);
            await loadNotificationStats(periodo);
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao verificar limites', 'error');
        }
    } catch (error) {
        console.error('Erro ao verificar limites:', error);
        showToast('Erro ao verificar limites', 'error');
    } finally {
        showLoading(false);
    }
}

async function loadNotificationStats(periodo) {
    try {
        const response = await fetch(`/api/notifications/stats?periodo=${periodo}`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('totalAssociadosLimite').textContent = data.associados_limite;
            document.getElementById('totalOcorrenciasPeriodo').textContent = data.total_ocorrencias;
            document.getElementById('totalAssociadosUnicos').textContent = data.associados_unicos;
            
            document.getElementById('notificationStats').style.display = 'block';
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

function displayLimitsResults(data) {
    const container = document.getElementById('limitsContainer');
    const listContainer = document.getElementById('limitsList');
    
    if (data.associados_limite.length === 0) {
        listContainer.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-check-circle"></i>
                <h3>Nenhum associado no limite</h3>
                <p>Todos os associados estão dentro do limite de ${data.limite_configurado} ocorrências nos últimos ${data.periodo_dias} dias.</p>
            </div>
        `;
    } else {
        listContainer.innerHTML = data.associados_limite.map(associado => `
            <div class="limit-card ${associado.status}">
                <div class="limit-header">
                    <div class="limit-info">
                        <h4>${associado.nome}</h4>
                        <p>Código: ${associado.codigo}</p>
                    </div>
                    <span class="limit-badge ${associado.status}">
                        ${associado.status === 'critico' ? 'Crítico' : 'Atenção'}
                    </span>
                </div>
                
                <div class="limit-meta">
                    <span>
                        <i class="fas fa-exclamation-triangle"></i>
                        ${associado.total_ocorrencias} ocorrências
                    </span>
                    <span>
                        <i class="fas fa-calendar"></i>
                        Última: ${associado.ultima_ocorrencia}
                    </span>
                </div>
                
                <div class="limit-actions">
                    <button class="btn btn-outline btn-sm" onclick="viewMemberDetails('${associado.nome}')">
                        <i class="fas fa-eye"></i> Ver Detalhes
                    </button>
                    <button class="btn btn-outline btn-sm" onclick="exportMemberData('${associado.nome}')">
                        <i class="fas fa-download"></i> Exportar
                    </button>
                </div>
            </div>
        `).join('');
    }
    
    container.style.display = 'block';
}

async function viewMemberDetails(memberName) {
    try {
        showLoading(true);
        
        const periodo = document.getElementById('periodoDias').value;
        const response = await fetch(`/api/notifications/associado/${encodeURIComponent(memberName)}?periodo=${periodo}`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showMemberDetailsModal(data);
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao carregar detalhes', 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar detalhes:', error);
        showToast('Erro ao carregar detalhes', 'error');
    } finally {
        showLoading(false);
    }
}

function showMemberDetailsModal(data) {
    // Criar modal dinamicamente
    const modalHTML = `
        <div class="modal-overlay" id="memberDetailsModal" onclick="closeMemberDetailsModal()">
            <div class="modal-content" onclick="event.stopPropagation()">
                <div class="modal-header">
                    <h2>Detalhes do Associado</h2>
                    <button class="modal-close" onclick="closeMemberDetailsModal()">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                
                <div class="modal-body">
                    <div class="member-summary">
                        <h3>${data.associado.nome}</h3>
                        <p>Código: ${data.associado.codigo}</p>
                        <p><strong>${data.total_ocorrencias} ocorrências</strong> nos últimos ${data.periodo_dias} dias</p>
                    </div>
                    
                    <div class="locations-summary">
                        <h4>Locais Mais Frequentes:</h4>
                        <ul>
                            ${Object.entries(data.locais_frequentes).map(([local, count]) => 
                                `<li>${local}: ${count} ocorrência${count > 1 ? 's' : ''}</li>`
                            ).join('')}
                        </ul>
                    </div>
                    
                    <div class="recent-occurrences">
                        <h4>Ocorrências Recentes:</h4>
                        <div class="occurrences-list">
                            ${data.ocorrencias.map(ocorrencia => `
                                <div class="occurrence-item">
                                    <div class="occurrence-date">${formatDate(ocorrencia.data_ocorrencia)}</div>
                                    <div class="occurrence-location">${ocorrencia.local || 'N/A'}</div>
                                    <div class="occurrence-description">${ocorrencia.descricao}</div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
                
                <div class="modal-actions">
                    <button class="btn btn-outline" onclick="closeMemberDetailsModal()">Fechar</button>
                    <button class="btn btn-primary" onclick="exportMemberData('${data.associado.nome}')">
                        <i class="fas fa-download"></i> Exportar Dados
                    </button>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
}

function closeMemberDetailsModal() {
    const modal = document.getElementById('memberDetailsModal');
    if (modal) {
        modal.remove();
    }
}

async function exportMemberData(memberName) {
    try {
        showLoading(true);
        
        const filters = {
            associado_nome: memberName,
            formato: 'csv'
        };
        
        const response = await fetch('/api/export/ocorrencias', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(filters)
        });
        
        if (response.ok) {
            // Criar download do arquivo
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = `ocorrencias_${memberName.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showToast(`Dados de ${memberName} exportados com sucesso!`, 'success');
            closeMemberDetailsModal();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao exportar dados', 'error');
        }
    } catch (error) {
        console.error('Erro ao exportar dados:', error);
        showToast('Erro ao exportar dados', 'error');
    } finally {
        showLoading(false);
    }
}

// Atualizar a função showSection para incluir as novas seções
function showSection(section) {
    // Esconder todas as seções
    document.getElementById('dashboard').style.display = 'none';
    document.getElementById('usersSection').style.display = 'none';
    document.getElementById('exportSection').style.display = 'none';
    document.getElementById('notificationsSection').style.display = 'none';
    
    // Remover classe active de todos os itens do sidebar
    document.querySelectorAll('.sidebar-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Mostrar seção selecionada
    if (section === 'dashboard') {
        document.getElementById('dashboard').style.display = 'block';
        document.querySelector('[onclick="showSection(\'dashboard\')"]').classList.add('active');
        loadDashboardData();
    } else if (section === 'users') {
        document.getElementById('usersSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'users\')"]').classList.add('active');
        loadUsersData();
    } else if (section === 'export') {
        document.getElementById('exportSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'export\')"]').classList.add('active');
        // Limpar filtros ao entrar na seção
        clearExportFilters();
    } else if (section === 'notifications') {
        document.getElementById('notificationsSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'notifications\')"]').classList.add('active');
        // Resetar configurações
        document.getElementById('limitOcorrencias').value = 4;
        document.getElementById('periodoDias').value = 30;
        document.getElementById('notificationStats').style.display = 'none';
        document.getElementById('limitsContainer').style.display = 'none';
    }
    
    // Fechar sidebar em dispositivos móveis
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
}

// Atualizar a função showDashboard para mostrar os novos menus para masters
function showDashboard() {
    document.getElementById('authContainer').style.display = 'none';
    document.getElementById('registerContainer').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';
    
    // Atualizar informações do usuário
    document.getElementById('userName').textContent = currentUser.username;
    document.getElementById('userInfo').style.display = 'flex';
    
    // Mostrar filtro de "Registrado por" apenas para usuários master
    const filterRegistradoPor = document.getElementById('filterRegistradoPor');
    const exportFilterRegistradoPor = document.getElementById('exportFilterRegistradoPor');
    
    if (currentUser.is_master) {
        filterRegistradoPor.style.display = 'block';
        exportFilterRegistradoPor.style.display = 'block';
        
        // Mostrar itens do menu para masters
        document.getElementById('usersMenuItem').style.display = 'block';
        document.getElementById('exportMenuItem').style.display = 'block';
        document.getElementById('notificationsMenuItem').style.display = 'block';
    } else {
        filterRegistradoPor.style.display = 'none';
        exportFilterRegistradoPor.style.display = 'none';
        
        // Esconder itens do menu para usuários comuns
        document.getElementById('usersMenuItem').style.display = 'none';
        document.getElementById('exportMenuItem').style.display = 'none';
        document.getElementById('notificationsMenuItem').style.display = 'none';
    }
    
    // Carregar dados do dashboard
    loadDashboardData();
}


// Funções de Notificação Automática
async function testEmail() {
    try {
        showLoading(true);
        
        const emailTeste = document.getElementById('emailTeste').value;
        if (!emailTeste) {
            showToast('Por favor, digite um e-mail para teste', 'error');
            return;
        }
        
        const response = await fetch('/api/notifications/test-email', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ email: emailTeste })
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao enviar e-mail de teste', 'error');
        }
    } catch (error) {
        console.error('Erro ao testar e-mail:', error);
        showToast('Erro ao testar e-mail', 'error');
    } finally {
        showLoading(false);
    }
}

async function sendNotificationNow() {
    try {
        showLoading(true);
        
        const limite = document.getElementById('autoLimitOcorrencias').value;
        const periodo = document.getElementById('autoPeriodoDias').value;
        
        if (!limite || !periodo) {
            showToast('Por favor, configure o limite e período', 'error');
            return;
        }
        
        const response = await fetch('/api/notifications/send-now', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ 
                limite: parseInt(limite), 
                periodo: parseInt(periodo) 
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            
            // Atualizar também a verificação manual com os mesmos parâmetros
            document.getElementById('limitOcorrencias').value = limite;
            document.getElementById('periodoDias').value = periodo;
            
            // Executar verificação para mostrar os resultados
            await checkLimits();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao enviar notificação', 'error');
        }
    } catch (error) {
        console.error('Erro ao enviar notificação:', error);
        showToast('Erro ao enviar notificação', 'error');
    } finally {
        showLoading(false);
    }
}

async function loadAutoNotificationInfo() {
    try {
        const response = await fetch('/api/notifications/schedule-info', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayAutoNotificationInfo(data);
        }
    } catch (error) {
        console.error('Erro ao carregar informações de automação:', error);
    }
}

function displayAutoNotificationInfo(info) {
    const autoInfoDiv = document.getElementById('autoInfo');
    
    const infoHTML = `
        <div class="auto-info-content">
            <h4><i class="fas fa-info-circle"></i> Informações sobre Automação</h4>
            
            <div class="info-section">
                <h5>Status Atual:</h5>
                <p><strong>${info.status === 'manual' ? 'Manual' : 'Automático'}</strong> - ${info.descricao}</p>
            </div>
            
            <div class="info-section">
                <h5>Recomendação:</h5>
                <p>${info.recomendacao}</p>
                <p><strong>Frequência recomendada:</strong> ${info.frequencia_recomendada}</p>
            </div>
            
            <div class="info-section">
                <h5>Para Automação Completa:</h5>
                <p>Configure um cron job no servidor com o seguinte comando:</p>
                <div class="code-block">
                    <code>${info.comando_cron}</code>
                </div>
                <p><strong>Exemplo de agendamento:</strong> <code>${info.exemplo_cron}</code></p>
            </div>
            
            <div class="info-section">
                <h5>Próximas Melhorias:</h5>
                <ul>
                    ${info.proximas_melhorias.map(item => `<li>${item}</li>`).join('')}
                </ul>
            </div>
        </div>
    `;
    
    autoInfoDiv.innerHTML = infoHTML;
    autoInfoDiv.style.display = 'block';
}

// Atualizar a função showSection para carregar informações de automação
function showSection(section) {
    // Esconder todas as seções
    document.getElementById('dashboard').style.display = 'none';
    document.getElementById('usersSection').style.display = 'none';
    document.getElementById('exportSection').style.display = 'none';
    document.getElementById('notificationsSection').style.display = 'none';
    
    // Remover classe active de todos os itens do sidebar
    document.querySelectorAll('.sidebar-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Mostrar seção selecionada
    if (section === 'dashboard') {
        document.getElementById('dashboard').style.display = 'block';
        document.querySelector('[onclick="showSection(\'dashboard\')"]').classList.add('active');
        loadDashboardData();
    } else if (section === 'users') {
        document.getElementById('usersSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'users\')"]').classList.add('active');
        loadUsersData();
    } else if (section === 'export') {
        document.getElementById('exportSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'export\')"]').classList.add('active');
        // Limpar filtros ao entrar na seção
        clearExportFilters();
    } else if (section === 'notifications') {
        document.getElementById('notificationsSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'notifications\')"]').classList.add('active');
        // Resetar configurações
        document.getElementById('limitOcorrencias').value = 4;
        document.getElementById('periodoDias').value = 30;
        document.getElementById('autoLimitOcorrencias').value = 4;
        document.getElementById('autoPeriodoDias').value = 30;
        document.getElementById('emailTeste').value = currentUser ? currentUser.email || '' : '';
        document.getElementById('notificationStats').style.display = 'none';
        document.getElementById('limitsContainer').style.display = 'none';
        
        // Carregar informações de automação
        loadAutoNotificationInfo();
    }
    
    // Fechar sidebar em dispositivos móveis
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
}


// Funções de Aprovação de Usuários
async function loadPendingUsers() {
    try {
        showLoading(true);
        
        const response = await fetch('/api/users/pending', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayPendingUsers(data.pending_users);
            updatePendingBadge(data.total_pending);
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao carregar usuários pendentes', 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar usuários pendentes:', error);
        showToast('Erro ao carregar usuários pendentes', 'error');
    } finally {
        showLoading(false);
    }
}

async function loadApprovalStats() {
    try {
        const response = await fetch('/api/users/approval-stats', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayApprovalStats(data);
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas de aprovação:', error);
    }
}

function displayApprovalStats(stats) {
    const statsContainer = document.getElementById('approvalStats');
    
    const statsHTML = `
        <div class="approval-stat-card">
            <div class="approval-stat-number">${stats.total_users}</div>
            <div class="approval-stat-label">Total de Usuários</div>
        </div>
        <div class="approval-stat-card">
            <div class="approval-stat-number">${stats.approved_users}</div>
            <div class="approval-stat-label">Usuários Aprovados</div>
        </div>
        <div class="approval-stat-card pending">
            <div class="approval-stat-number">${stats.pending_users}</div>
            <div class="approval-stat-label">Aguardando Aprovação</div>
        </div>
        <div class="approval-stat-card">
            <div class="approval-stat-number">${stats.master_users}</div>
            <div class="approval-stat-label">Usuários Master</div>
        </div>
        ${stats.old_pending_users > 0 ? `
        <div class="approval-stat-card old-pending">
            <div class="approval-stat-number">${stats.old_pending_users}</div>
            <div class="approval-stat-label">Pendentes há +7 dias</div>
        </div>
        ` : ''}
    `;
    
    statsContainer.innerHTML = statsHTML;
}

function displayPendingUsers(pendingUsers) {
    const listContainer = document.getElementById('pendingUsersList');
    
    if (!pendingUsers || pendingUsers.length === 0) {
        listContainer.innerHTML = `
            <div class="empty-pending">
                <i class="fas fa-user-check"></i>
                <h3>Nenhum usuário pendente</h3>
                <p>Todos os usuários foram aprovados ou não há novas solicitações.</p>
            </div>
        `;
        return;
    }
    
    const usersHTML = pendingUsers.map(user => {
        const isOld = user.days_waiting >= 7;
        const waitingText = user.days_waiting === 0 ? 'Hoje' : 
                           user.days_waiting === 1 ? '1 dia' : 
                           `${user.days_waiting} dias`;
        
        return `
            <div class="pending-user-card ${isOld ? 'old' : ''}">
                <div class="pending-user-header">
                    <div class="pending-user-info">
                        <h3>${user.username}</h3>
                        <p>${user.email}</p>
                    </div>
                </div>
                
                <div class="pending-user-meta">
                    <span>Registrado: ${new Date(user.created_at).toLocaleDateString('pt-BR')}</span>
                    <span class="${isOld ? 'old-badge' : 'waiting-badge'}">
                        Aguardando há ${waitingText}
                    </span>
                </div>
                
                <div class="pending-user-actions">
                    <button class="btn btn-approve" onclick="approveUser(${user.id}, '${user.username}')">
                        <i class="fas fa-check"></i> Aprovar
                    </button>
                    <button class="btn btn-reject" onclick="rejectUser(${user.id}, '${user.username}')">
                        <i class="fas fa-times"></i> Rejeitar
                    </button>
                </div>
            </div>
        `;
    }).join('');
    
    listContainer.innerHTML = usersHTML;
}

async function approveUser(userId, username) {
    if (!confirm(`Tem certeza que deseja aprovar o usuário "${username}"?`)) {
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch(`/api/users/${userId}/approve`, {
            method: 'POST',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            
            // Recarregar listas
            await loadPendingUsers();
            await loadApprovalStats();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao aprovar usuário', 'error');
        }
    } catch (error) {
        console.error('Erro ao aprovar usuário:', error);
        showToast('Erro ao aprovar usuário', 'error');
    } finally {
        showLoading(false);
    }
}

async function rejectUser(userId, username) {
    if (!confirm(`Tem certeza que deseja REJEITAR e EXCLUIR o usuário "${username}"?\n\nEsta ação não pode ser desfeita!`)) {
        return;
    }
    
    try {
        showLoading(true);
        
        const response = await fetch(`/api/users/${userId}/reject`, {
            method: 'POST',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast(data.message, 'success');
            
            // Recarregar listas
            await loadPendingUsers();
            await loadApprovalStats();
        } else {
            const error = await response.json();
            showToast(error.error || 'Erro ao rejeitar usuário', 'error');
        }
    } catch (error) {
        console.error('Erro ao rejeitar usuário:', error);
        showToast('Erro ao rejeitar usuário', 'error');
    } finally {
        showLoading(false);
    }
}

function updatePendingBadge(count) {
    const badge = document.getElementById('pendingBadge');
    if (count > 0) {
        badge.textContent = count;
        badge.style.display = 'inline-block';
    } else {
        badge.style.display = 'none';
    }
}

// Atualizar a função showSection para incluir aprovações
function showSection(section) {
    // Esconder todas as seções
    document.getElementById('dashboard').style.display = 'none';
    document.getElementById('usersSection').style.display = 'none';
    document.getElementById('exportSection').style.display = 'none';
    document.getElementById('notificationsSection').style.display = 'none';
    document.getElementById('approvalsSection').style.display = 'none';
    
    // Remover classe active de todos os itens do sidebar
    document.querySelectorAll('.sidebar-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Mostrar seção selecionada
    if (section === 'dashboard') {
        document.getElementById('dashboard').style.display = 'block';
        document.querySelector('[onclick="showSection(\'dashboard\')"]').classList.add('active');
        loadDashboardData();
    } else if (section === 'users') {
        document.getElementById('usersSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'users\')"]').classList.add('active');
        loadUsersData();
    } else if (section === 'approvals') {
        document.getElementById('approvalsSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'approvals\')"]').classList.add('active');
        loadPendingUsers();
        loadApprovalStats();
    } else if (section === 'export') {
        document.getElementById('exportSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'export\')"]').classList.add('active');
        clearExportFilters();
    } else if (section === 'notifications') {
        document.getElementById('notificationsSection').style.display = 'block';
        document.querySelector('[onclick="showSection(\'notifications\')"]').classList.add('active');
        document.getElementById('limitOcorrencias').value = 4;
        document.getElementById('periodoDias').value = 30;
        document.getElementById('autoLimitOcorrencias').value = 4;
        document.getElementById('autoPeriodoDias').value = 30;
        document.getElementById('emailTeste').value = currentUser ? currentUser.email || '' : '';
        document.getElementById('notificationStats').style.display = 'none';
        document.getElementById('limitsContainer').style.display = 'none';
        loadAutoNotificationInfo();
    }
    
    // Fechar sidebar em dispositivos móveis
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
}

// Atualizar a função showDashboard para carregar badge de pendentes
function showDashboard() {
    if (currentUser && currentUser.is_master) {
        document.getElementById('usersMenuItem').style.display = 'block';
        document.getElementById('approvalsMenuItem').style.display = 'block';
        document.getElementById('exportMenuItem').style.display = 'block';
        document.getElementById('notificationsMenuItem').style.display = 'block';
        
        // Carregar contagem de usuários pendentes
        loadPendingUsersCount();
        
        // Mostrar filtro de registrado por apenas para masters
        const registradoPorGroup = document.querySelector('.filter-group:has(#filterRegistradoPor)');
        if (registradoPorGroup) {
            registradoPorGroup.style.display = 'block';
        }
    } else {
        document.getElementById('usersMenuItem').style.display = 'none';
        document.getElementById('approvalsMenuItem').style.display = 'none';
        document.getElementById('exportMenuItem').style.display = 'none';
        document.getElementById('notificationsMenuItem').style.display = 'none';
        
        // Esconder filtro de registrado por para usuários comuns
        const registradoPorGroup = document.querySelector('.filter-group:has(#filterRegistradoPor)');
        if (registradoPorGroup) {
            registradoPorGroup.style.display = 'none';
        }
    }
    
    document.getElementById('dashboard').style.display = 'block';
    loadDashboardData();
}

async function loadPendingUsersCount() {
    try {
        const response = await fetch('/api/users/pending', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            updatePendingBadge(data.total_pending);
        }
    } catch (error) {
        console.error('Erro ao carregar contagem de usuários pendentes:', error);
    }
}

