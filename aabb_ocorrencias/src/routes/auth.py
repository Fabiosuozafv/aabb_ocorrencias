from flask import Blueprint, request, jsonify, session
from src.models.user import db, User
from src.utils.security import (
    validate_password, validate_email, validate_username, 
    sanitize_input, log_security_event, rate_limit_check
)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = sanitize_input(data.get('username'))
        password = data.get('password')
        
        if not username or not password:
            log_security_event(None, 'LOGIN_FAILED', 'Missing credentials')
            return jsonify({'error': 'Username e password são obrigatórios'}), 400
        
        # Rate limiting check
        if not rate_limit_check(username, 'login'):
            log_security_event(None, 'RATE_LIMIT_EXCEEDED', f'Username: {username}')
            return jsonify({'error': 'Muitas tentativas de login. Tente novamente mais tarde.'}), 429
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            # Verificar se o usuário está aprovado
            if not user.is_approved:
                log_security_event(user.id, 'LOGIN_DENIED_NOT_APPROVED', f'User {username} tried to login but not approved')
                return jsonify({
                    'error': 'Sua conta ainda não foi aprovada por um administrador. Entre em contato com a administração do clube.',
                    'status': 'not_approved'
                }), 403
            
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_master'] = user.is_master
            
            log_security_event(user.id, 'LOGIN_SUCCESS', f'Username: {username}')
            
            return jsonify({
                'message': 'Login realizado com sucesso',
                'user': user.to_dict()
            }), 200
        else:
            log_security_event(None, 'LOGIN_FAILED', f'Invalid credentials for username: {username}')
            return jsonify({'error': 'Credenciais inválidas'}), 401
            
    except Exception as e:
        log_security_event(None, 'LOGIN_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    try:
        user_id = session.get('user_id')
        username = session.get('username')
        
        session.clear()
        
        if user_id:
            log_security_event(user_id, 'LOGOUT', f'Username: {username}')
        
        return jsonify({'message': 'Logout realizado com sucesso'}), 200
    except Exception as e:
        log_security_event(None, 'LOGOUT_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Usuário não autenticado'}), 401
        
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            log_security_event(session.get('user_id'), 'USER_NOT_FOUND', 'Session cleared')
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
    except Exception as e:
        log_security_event(session.get('user_id'), 'GET_USER_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = sanitize_input(data.get('username'))
        email = sanitize_input(data.get('email'))
        password = data.get('password')
        is_master = False # Novos usuários sempre começam como não-master
        is_approved = False # Novos usuários sempre começam como não-aprovados
        
        # Validações básicas
        if not username or not email or not password:
            return jsonify({'error': 'Username, email e password são obrigatórios'}), 400
        
        # Validar username
        valid, msg = validate_username(username)
        if not valid:
            return jsonify({'error': msg}), 400
        
        # Validar email
        if not validate_email(email):
            return jsonify({'error': 'Formato de email inválido'}), 400
        
        # Validar senha
        valid, msg = validate_password(password)
        if not valid:
            return jsonify({'error': msg}), 400
        
        # Rate limiting check
        if not rate_limit_check(request.remote_addr, 'register'):
            log_security_event(None, 'RATE_LIMIT_EXCEEDED', f'Registration attempt from IP: {request.remote_addr}')
            return jsonify({'error': 'Muitas tentativas de registro. Tente novamente mais tarde.'}), 429
        
        # Verificar se usuário já existe
        if User.query.filter_by(username=username).first():
            log_security_event(None, 'REGISTER_FAILED', f'Username already exists: {username}')
            return jsonify({'error': 'Username já existe'}), 400
        
        if User.query.filter_by(email=email).first():
            log_security_event(None, 'REGISTER_FAILED', f'Email already exists: {email}')
            return jsonify({'error': 'Email já existe'}), 400
        
        # Criar novo usuário (não aprovado)
        user = User(username=username, email=email, is_master=is_master, is_approved=is_approved)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        log_security_event(user.id, 'REGISTER_PENDING_APPROVAL', f'Username: {username}, Email: {email} - Pending approval')
        
        return jsonify({
            'message': 'Usuário registrado com sucesso! Aguarde aprovação de um administrador para acessar o sistema.',
            'status': 'pending_approval',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_security_event(None, 'REGISTER_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

