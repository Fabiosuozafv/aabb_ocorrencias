from flask import Blueprint, request, jsonify, session
from src.models.user import db, User
from src.utils.security import (
    sanitize_input, log_security_event, rate_limit_check, require_auth, require_master
)

users_bp = Blueprint('users', __name__)

@users_bp.route('/users', methods=['GET'])
@require_auth
@require_master
def listar_usuarios(current_user):
    """Listar todos os usuários (apenas para masters)"""
    try:
        # Parâmetros de paginação
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 50)
        
        # Parâmetros de filtro
        search = sanitize_input(request.args.get('search', ''))
        
        # Construir query
        query = User.query
        
        # Aplicar filtro de busca
        if search:
            query = query.filter(
                db.or_(
                    User.username.ilike(f'%{search}%'),
                    User.email.ilike(f'%{search}%')
                )
            )
        
        # Ordenar e paginar
        usuarios = query.order_by(User.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        log_security_event(current_user.id, 'USERS_LISTED', f'Page: {page}, Search: {search}')
        
        return jsonify({
            'usuarios': [user.to_dict() for user in usuarios.items],
            'total': usuarios.total,
            'pages': usuarios.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'USERS_LIST_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/<int:user_id>/promote', methods=['POST'])
@require_auth
@require_master
def promover_usuario(current_user, user_id):
    """Promover usuário a master"""
    try:
        # Rate limiting
        if not rate_limit_check(current_user.id, 'user_promotion'):
            log_security_event(current_user.id, 'RATE_LIMIT_EXCEEDED', f'User promotion attempt')
            return jsonify({'error': 'Muitas tentativas. Tente novamente mais tarde.'}), 429
        
        user = User.query.get(user_id)
        if not user:
            log_security_event(current_user.id, 'USER_PROMOTION_FAILED', f'User not found: {user_id}')
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if user.is_master:
            log_security_event(current_user.id, 'USER_PROMOTION_FAILED', f'User already master: {user_id}')
            return jsonify({'error': 'Usuário já é master'}), 400
        
        # Promover usuário
        user.is_master = True
        db.session.commit()
        
        log_security_event(current_user.id, 'USER_PROMOTED', f'User {user.username} (ID: {user_id}) promoted to master')
        
        return jsonify({
            'message': f'Usuário {user.username} promovido a master com sucesso',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'USER_PROMOTION_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/<int:user_id>/demote', methods=['POST'])
@require_auth
@require_master
def rebaixar_usuario(current_user, user_id):
    """Rebaixar usuário master para comum"""
    try:
        # Rate limiting
        if not rate_limit_check(current_user.id, 'user_demotion'):
            log_security_event(current_user.id, 'RATE_LIMIT_EXCEEDED', f'User demotion attempt')
            return jsonify({'error': 'Muitas tentativas. Tente novamente mais tarde.'}), 429
        
        user = User.query.get(user_id)
        if not user:
            log_security_event(current_user.id, 'USER_DEMOTION_FAILED', f'User not found: {user_id}')
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if not user.is_master:
            log_security_event(current_user.id, 'USER_DEMOTION_FAILED', f'User not master: {user_id}')
            return jsonify({'error': 'Usuário não é master'}), 400
        
        # Verificar se não é o próprio usuário
        if user.id == current_user.id:
            log_security_event(current_user.id, 'USER_DEMOTION_FAILED', f'Attempt to demote self')
            return jsonify({'error': 'Você não pode rebaixar a si mesmo'}), 400
        
        # Rebaixar usuário
        user.is_master = False
        db.session.commit()
        
        log_security_event(current_user.id, 'USER_DEMOTED', f'User {user.username} (ID: {user_id}) demoted from master')
        
        return jsonify({
            'message': f'Usuário {user.username} rebaixado para comum com sucesso',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'USER_DEMOTION_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth
@require_master
def deletar_usuario(current_user, user_id):
    """Deletar usuário (apenas para masters)"""
    try:
        # Rate limiting
        if not rate_limit_check(current_user.id, 'user_deletion'):
            log_security_event(current_user.id, 'RATE_LIMIT_EXCEEDED', f'User deletion attempt')
            return jsonify({'error': 'Muitas tentativas. Tente novamente mais tarde.'}), 429
        
        user = User.query.get(user_id)
        if not user:
            log_security_event(current_user.id, 'USER_DELETION_FAILED', f'User not found: {user_id}')
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        # Verificar se não é o próprio usuário
        if user.id == current_user.id:
            log_security_event(current_user.id, 'USER_DELETION_FAILED', f'Attempt to delete self')
            return jsonify({'error': 'Você não pode deletar a si mesmo'}), 400
        
        username = user.username
        
        # Deletar usuário
        db.session.delete(user)
        db.session.commit()
        
        log_security_event(current_user.id, 'USER_DELETED', f'User {username} (ID: {user_id}) deleted')
        
        return jsonify({
            'message': f'Usuário {username} deletado com sucesso'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'USER_DELETION_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/stats', methods=['GET'])
@require_auth
@require_master
def estatisticas_usuarios(current_user):
    """Obter estatísticas de usuários"""
    try:
        total_usuarios = User.query.count()
        usuarios_master = User.query.filter_by(is_master=True).count()
        usuarios_comuns = total_usuarios - usuarios_master
        
        log_security_event(current_user.id, 'USER_STATS_ACCESSED', f'Total: {total_usuarios}')
        
        return jsonify({
            'total_usuarios': total_usuarios,
            'usuarios_master': usuarios_master,
            'usuarios_comuns': usuarios_comuns
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'USER_STATS_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500


@users_bp.route('/users/pending', methods=['GET'])
@require_auth
@require_master
def get_pending_users(current_user):
    """Obter lista de usuários pendentes de aprovação"""
    try:
        pending_users = User.query.filter_by(is_approved=False).all()
        
        users_data = []
        for user in pending_users:
            user_dict = user.to_dict()
            user_dict['days_waiting'] = (datetime.utcnow() - user.created_at).days
            users_data.append(user_dict)
        
        # Ordenar por data de criação (mais antigos primeiro)
        users_data.sort(key=lambda x: x['created_at'])
        
        return jsonify({
            'pending_users': users_data,
            'total_pending': len(users_data)
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'GET_PENDING_USERS_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/<int:user_id>/approve', methods=['POST'])
@require_auth
@require_master
def approve_user(current_user, user_id):
    """Aprovar um usuário pendente"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if user.is_approved:
            return jsonify({'error': 'Usuário já está aprovado'}), 400
        
        # Aprovar usuário
        user.is_approved = True
        db.session.commit()
        
        log_security_event(current_user.id, 'USER_APPROVED', f'Approved user {user.username} (ID: {user_id})')
        
        return jsonify({
            'message': f'Usuário {user.username} aprovado com sucesso',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'APPROVE_USER_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/<int:user_id>/reject', methods=['POST'])
@require_auth
@require_master
def reject_user(current_user, user_id):
    """Rejeitar e excluir um usuário pendente"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if user.is_approved:
            return jsonify({'error': 'Não é possível rejeitar usuário já aprovado'}), 400
        
        # Verificar se não é o próprio usuário
        if user.id == current_user.id:
            return jsonify({'error': 'Não é possível rejeitar sua própria conta'}), 400
        
        username = user.username
        
        # Excluir usuário
        db.session.delete(user)
        db.session.commit()
        
        log_security_event(current_user.id, 'USER_REJECTED', f'Rejected and deleted user {username} (ID: {user_id})')
        
        return jsonify({
            'message': f'Usuário {username} rejeitado e removido do sistema'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'REJECT_USER_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@users_bp.route('/users/approval-stats', methods=['GET'])
@require_auth
@require_master
def get_approval_stats(current_user):
    """Obter estatísticas de aprovação de usuários"""
    try:
        from datetime import timedelta
        
        total_users = User.query.count()
        approved_users = User.query.filter_by(is_approved=True).count()
        pending_users = User.query.filter_by(is_approved=False).count()
        master_users = User.query.filter_by(is_master=True, is_approved=True).count()
        
        # Usuários pendentes há mais de 7 dias
        week_ago = datetime.utcnow() - timedelta(days=7)
        old_pending = User.query.filter(
            User.is_approved == False,
            User.created_at < week_ago
        ).count()
        
        return jsonify({
            'total_users': total_users,
            'approved_users': approved_users,
            'pending_users': pending_users,
            'master_users': master_users,
            'old_pending_users': old_pending
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'APPROVAL_STATS_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

