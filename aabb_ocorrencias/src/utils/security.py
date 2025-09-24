from functools import wraps
from flask import session, jsonify, request
from src.models.user import User
import re
from datetime import datetime, timedelta

def require_auth(f):
    """Decorator para exigir autenticação"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Usuário não autenticado'}), 401
        
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        return f(user, *args, **kwargs)
    return decorated_function

def require_master(f):
    """Decorator para exigir acesso master"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Usuário não autenticado'}), 401
        
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if not user.is_master:
            return jsonify({'error': 'Acesso negado. Apenas usuários master podem realizar esta ação'}), 403
        
        return f(user, *args, **kwargs)
    return decorated_function

def validate_password(password):
    """Validar força da senha"""
    if len(password) < 6:
        return False, "Senha deve ter pelo menos 6 caracteres"
    
    if not re.search(r"[A-Za-z]", password):
        return False, "Senha deve conter pelo menos uma letra"
    
    if not re.search(r"\d", password):
        return False, "Senha deve conter pelo menos um número"
    
    return True, "Senha válida"

def validate_email(email):
    """Validar formato do email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """Validar formato do username"""
    if len(username) < 3:
        return False, "Username deve ter pelo menos 3 caracteres"
    
    if len(username) > 50:
        return False, "Username deve ter no máximo 50 caracteres"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username deve conter apenas letras, números e underscore"
    
    return True, "Username válido"

def sanitize_input(text):
    """Sanitizar entrada de texto"""
    if not text:
        return text
    
    # Remover caracteres perigosos
    text = re.sub(r'[<>"\']', '', str(text))
    
    # Limitar tamanho
    if len(text) > 1000:
        text = text[:1000]
    
    return text.strip()

def validate_date_range(start_date, end_date=None):
    """Validar intervalo de datas"""
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        
        # Não permitir datas futuras muito distantes
        max_future = datetime.now().date() + timedelta(days=30)
        if start > max_future:
            return False, "Data não pode ser muito distante no futuro"
        
        # Não permitir datas muito antigas
        min_past = datetime.now().date() - timedelta(days=365 * 5)  # 5 anos
        if start < min_past:
            return False, "Data não pode ser muito antiga"
        
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            if end < start:
                return False, "Data final deve ser posterior à data inicial"
        
        return True, "Data válida"
    except ValueError:
        return False, "Formato de data inválido"

def validate_time(time_str):
    """Validar formato de hora"""
    try:
        datetime.strptime(time_str, '%H:%M')
        return True, "Hora válida"
    except ValueError:
        return False, "Formato de hora inválido (use HH:MM)"

def log_security_event(user_id, event_type, details, ip_address=None):
    """Log de eventos de segurança"""
    # Em uma implementação real, isso seria salvo em um log de auditoria
    timestamp = datetime.now().isoformat()
    ip = ip_address or request.remote_addr if request else 'unknown'
    
    log_entry = {
        'timestamp': timestamp,
        'user_id': user_id,
        'event_type': event_type,
        'details': details,
        'ip_address': ip
    }
    
    # Por enquanto, apenas print (em produção, salvar em arquivo ou banco)
    print(f"SECURITY LOG: {log_entry}")
    
    return log_entry

def rate_limit_check(user_id, action, max_attempts=5, window_minutes=15):
    """Verificação básica de rate limiting"""
    # Em uma implementação real, isso usaria Redis ou cache
    # Por enquanto, retorna sempre True (sem limitação)
    return True

def validate_ocorrencia_data(data):
    """Validar dados de ocorrência"""
    errors = []
    
    # Validar campos obrigatórios
    required_fields = ['data_ocorrencia', 'hora_ocorrencia', 'local', 'descricao']
    for field in required_fields:
        if not data.get(field):
            errors.append(f"Campo '{field}' é obrigatório")
    
    # Validar data
    if data.get('data_ocorrencia'):
        valid, msg = validate_date_range(data['data_ocorrencia'])
        if not valid:
            errors.append(f"Data da ocorrência: {msg}")
    
    # Validar hora
    if data.get('hora_ocorrencia'):
        valid, msg = validate_time(data['hora_ocorrencia'])
        if not valid:
            errors.append(f"Hora da ocorrência: {msg}")
    
    # Validar tamanho dos campos
    if data.get('local') and len(data['local']) > 200:
        errors.append("Local deve ter no máximo 200 caracteres")
    
    if data.get('associado_nome') and len(data['associado_nome']) > 200:
        errors.append("Nome do associado deve ter no máximo 200 caracteres")
    
    if data.get('associado_codigo') and len(data['associado_codigo']) > 50:
        errors.append("Código do associado deve ter no máximo 50 caracteres")
    
    if data.get('descricao') and len(data['descricao']) > 2000:
        errors.append("Descrição deve ter no máximo 2000 caracteres")
    
    # Sanitizar campos de texto
    text_fields = ['local', 'associado_nome', 'associado_codigo', 'descricao']
    for field in text_fields:
        if data.get(field):
            data[field] = sanitize_input(data[field])
    
    return errors, data

