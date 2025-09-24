from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, Ocorrencia, LogEdicao
from src.utils.security import (
    require_auth, require_master, validate_ocorrencia_data, 
    log_security_event, sanitize_input
)
from datetime import datetime, date, time

ocorrencias_bp = Blueprint('ocorrencias', __name__)

@ocorrencias_bp.route('/ocorrencias', methods=['POST'])
@require_auth
def criar_ocorrencia(current_user):
    try:
        data = request.get_json()
        
        # Validar e sanitizar dados
        errors, clean_data = validate_ocorrencia_data(data)
        if errors:
            log_security_event(current_user.id, 'OCORRENCIA_CREATE_FAILED', f'Validation errors: {errors}')
            return jsonify({'error': '; '.join(errors)}), 400
        
        # Converter strings para objetos date e time
        try:
            data_ocorrencia = datetime.strptime(clean_data['data_ocorrencia'], '%Y-%m-%d').date()
            hora_ocorrencia = datetime.strptime(clean_data['hora_ocorrencia'], '%H:%M').time()
        except ValueError as e:
            log_security_event(current_user.id, 'OCORRENCIA_CREATE_FAILED', f'Date/time parsing error: {str(e)}')
            return jsonify({'error': 'Formato de data ou hora inválido'}), 400
        
        # Criar nova ocorrência
        ocorrencia = Ocorrencia(
            data_ocorrencia=data_ocorrencia,
            hora_ocorrencia=hora_ocorrencia,
            local=clean_data['local'],
            associado_nome=clean_data.get('associado_nome'),
            associado_codigo=clean_data.get('associado_codigo'),
            descricao=clean_data['descricao'],
            registrado_por_id=current_user.id
        )
        
        db.session.add(ocorrencia)
        db.session.commit()
        
        log_security_event(current_user.id, 'OCORRENCIA_CREATED', f'Ocorrencia ID: {ocorrencia.id}, Local: {ocorrencia.local}')
        
        return jsonify({
            'message': 'Ocorrência registrada com sucesso',
            'ocorrencia': ocorrencia.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'OCORRENCIA_CREATE_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@ocorrencias_bp.route('/ocorrencias', methods=['GET'])
@require_auth
def listar_ocorrencias(current_user):
    try:
        # Parâmetros de paginação
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 10, type=int), 50)  # Limitar a 50 por página
        
        # Parâmetros de filtro (sanitizados)
        filter_date = sanitize_input(request.args.get('date'))
        filter_local = sanitize_input(request.args.get('local'))
        filter_associado_nome = sanitize_input(request.args.get('associado_nome'))
        filter_associado_codigo = sanitize_input(request.args.get('associado_codigo'))
        filter_registrado_por = sanitize_input(request.args.get('registrado_por'))
        
        # Construir query base
        query = Ocorrencia.query
        
        # Se não for usuário master, só pode ver suas próprias ocorrências
        if not current_user.is_master:
            query = query.filter_by(registrado_por_id=current_user.id)
        
        # Aplicar filtros
        if filter_date:
            try:
                filter_date_obj = datetime.strptime(filter_date, '%Y-%m-%d').date()
                query = query.filter(Ocorrencia.data_ocorrencia == filter_date_obj)
            except ValueError:
                return jsonify({'error': 'Formato de data inválido para filtro'}), 400
        
        if filter_local:
            query = query.filter(Ocorrencia.local.ilike(f'%{filter_local}%'))
        
        if filter_associado_nome:
            query = query.filter(Ocorrencia.associado_nome.ilike(f'%{filter_associado_nome}%'))
        
        if filter_associado_codigo:
            query = query.filter(Ocorrencia.associado_codigo.ilike(f'%{filter_associado_codigo}%'))
        
        if filter_registrado_por and current_user.is_master:
            # Buscar por nome de usuário que registrou (apenas para masters)
            query = query.join(User, Ocorrencia.registrado_por_id == User.id).filter(
                User.username.ilike(f'%{filter_registrado_por}%')
            )
        
        # Ordenar e paginar
        ocorrencias = query.order_by(Ocorrencia.data_registro.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        log_security_event(current_user.id, 'OCORRENCIAS_LISTED', f'Page: {page}, Total: {ocorrencias.total}')
        
        return jsonify({
            'ocorrencias': [ocorrencia.to_dict() for ocorrencia in ocorrencias.items],
            'total': ocorrencias.total,
            'pages': ocorrencias.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'OCORRENCIAS_LIST_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@ocorrencias_bp.route('/ocorrencias/<int:ocorrencia_id>', methods=['GET'])
@require_auth
def obter_ocorrencia(current_user, ocorrencia_id):
    try:
        ocorrencia = Ocorrencia.query.get_or_404(ocorrencia_id)
        
        # Verificar permissão
        if not current_user.is_master and ocorrencia.registrado_por_id != current_user.id:
            log_security_event(current_user.id, 'OCORRENCIA_ACCESS_DENIED', f'Attempted to access ocorrencia {ocorrencia_id}')
            return jsonify({'error': 'Sem permissão para visualizar esta ocorrência'}), 403
        
        log_security_event(current_user.id, 'OCORRENCIA_VIEWED', f'Ocorrencia ID: {ocorrencia_id}')
        
        return jsonify({'ocorrencia': ocorrencia.to_dict()}), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'OCORRENCIA_VIEW_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@ocorrencias_bp.route('/ocorrencias/<int:ocorrencia_id>', methods=['PUT'])
@require_master
def editar_ocorrencia(current_user, ocorrencia_id):
    try:
        ocorrencia = Ocorrencia.query.get_or_404(ocorrencia_id)
        data = request.get_json()
        
        # Validar e sanitizar dados
        errors, clean_data = validate_ocorrencia_data(data)
        if errors:
            log_security_event(current_user.id, 'OCORRENCIA_EDIT_FAILED', f'Validation errors: {errors}')
            return jsonify({'error': '; '.join(errors)}), 400
        
        # Campos editáveis
        editable_fields = ['data_ocorrencia', 'hora_ocorrencia', 'local', 'associado_nome', 
                          'associado_codigo', 'descricao']
        
        logs_edicao = []
        changes_made = []
        
        for field in editable_fields:
            if field in clean_data:
                old_value = getattr(ocorrencia, field)
                new_value = clean_data[field]
                
                # Converter strings para objetos date e time se necessário
                if field == 'data_ocorrencia' and isinstance(new_value, str):
                    try:
                        new_value = datetime.strptime(new_value, '%Y-%m-%d').date()
                    except ValueError:
                        return jsonify({'error': 'Formato de data inválido'}), 400
                elif field == 'hora_ocorrencia' and isinstance(new_value, str):
                    try:
                        new_value = datetime.strptime(new_value, '%H:%M').time()
                    except ValueError:
                        return jsonify({'error': 'Formato de hora inválido'}), 400
                
                # Se o valor mudou, criar log de edição
                if old_value != new_value:
                    log = LogEdicao(
                        ocorrencia_id=ocorrencia.id,
                        editado_por_id=current_user.id,
                        campo_editado=field,
                        valor_anterior=str(old_value) if old_value else None,
                        valor_novo=str(new_value) if new_value else None
                    )
                    logs_edicao.append(log)
                    changes_made.append(f'{field}: {old_value} -> {new_value}')
                    setattr(ocorrencia, field, new_value)
        
        # Salvar alterações
        for log in logs_edicao:
            db.session.add(log)
        
        db.session.commit()
        
        log_security_event(current_user.id, 'OCORRENCIA_EDITED', 
                          f'Ocorrencia ID: {ocorrencia_id}, Changes: {changes_made}')
        
        return jsonify({
            'message': 'Ocorrência editada com sucesso',
            'ocorrencia': ocorrencia.to_dict(),
            'logs_edicao': len(logs_edicao)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'OCORRENCIA_EDIT_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@ocorrencias_bp.route('/ocorrencias/<int:ocorrencia_id>/logs', methods=['GET'])
@require_master
def obter_logs_edicao(current_user, ocorrencia_id):
    try:
        logs = LogEdicao.query.filter_by(ocorrencia_id=ocorrencia_id).order_by(
            LogEdicao.data_edicao.desc()
        ).all()
        
        log_security_event(current_user.id, 'LOGS_VIEWED', f'Ocorrencia ID: {ocorrencia_id}')
        
        return jsonify({
            'logs': [log.to_dict() for log in logs]
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'LOGS_VIEW_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@ocorrencias_bp.route('/ocorrencias/<int:ocorrencia_id>', methods=['DELETE'])
@require_master
def deletar_ocorrencia(current_user, ocorrencia_id):
    try:
        ocorrencia = Ocorrencia.query.get_or_404(ocorrencia_id)
        
        # Salvar informações para log antes de deletar
        ocorrencia_info = {
            'id': ocorrencia.id,
            'local': ocorrencia.local,
            'data_ocorrencia': str(ocorrencia.data_ocorrencia),
            'registrado_por': ocorrencia.registrador.username if ocorrencia.registrador else 'Unknown'
        }
        
        # Deletar logs de edição relacionados
        LogEdicao.query.filter_by(ocorrencia_id=ocorrencia_id).delete()
        
        # Deletar ocorrência
        db.session.delete(ocorrencia)
        db.session.commit()
        
        log_security_event(current_user.id, 'OCORRENCIA_DELETED', f'Ocorrencia info: {ocorrencia_info}')
        
        return jsonify({'message': 'Ocorrência deletada com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        log_security_event(current_user.id, 'OCORRENCIA_DELETE_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

