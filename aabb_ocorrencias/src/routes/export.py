from flask import Blueprint, request, jsonify, session, make_response
from src.models.user import db, User, Ocorrencia
from src.utils.security import (
    sanitize_input, log_security_event, rate_limit_check, require_auth
)
import csv
import io
from datetime import datetime

export_bp = Blueprint('export', __name__)

@export_bp.route('/export/ocorrencias', methods=['POST'])
@require_auth
def exportar_ocorrencias(current_user):
    """Exportar ocorrências filtradas para CSV"""
    try:
        # Rate limiting
        if not rate_limit_check(current_user.id, 'export_data'):
            log_security_event(current_user.id, 'RATE_LIMIT_EXCEEDED', f'Export attempt')
            return jsonify({'error': 'Muitas tentativas. Tente novamente mais tarde.'}), 429
        
        data = request.get_json()
        
        # Parâmetros de filtro
        data_ocorrencia = data.get('data_ocorrencia', '')
        local = sanitize_input(data.get('local', ''))
        associado_nome = sanitize_input(data.get('associado_nome', ''))
        associado_codigo = sanitize_input(data.get('associado_codigo', ''))
        registrado_por = sanitize_input(data.get('registrado_por', ''))
        formato = data.get('formato', 'csv').lower()
        
        # IDs específicos para exportar (se fornecidos)
        ocorrencia_ids = data.get('ocorrencia_ids', [])
        
        # Construir query base
        query = Ocorrencia.query
        
        # Se não for master, só pode ver suas próprias ocorrências
        if not current_user.is_master:
            query = query.filter(Ocorrencia.registrado_por_id == current_user.id)
        
        # Aplicar filtros se não há IDs específicos
        if not ocorrencia_ids:
            if data_ocorrencia:
                try:
                    data_filtro = datetime.strptime(data_ocorrencia, '%Y-%m-%d').date()
                    query = query.filter(db.func.date(Ocorrencia.data_ocorrencia) == data_filtro)
                except ValueError:
                    pass
            
            if local:
                query = query.filter(Ocorrencia.local.ilike(f'%{local}%'))
            
            if associado_nome:
                query = query.filter(Ocorrencia.associado_nome.ilike(f'%{associado_nome}%'))
            
            if associado_codigo:
                query = query.filter(Ocorrencia.associado_codigo.ilike(f'%{associado_codigo}%'))
            
            if registrado_por and current_user.is_master:
                user_registrador = User.query.filter(User.username.ilike(f'%{registrado_por}%')).first()
                if user_registrador:
                    query = query.filter(Ocorrencia.registrado_por_id == user_registrador.id)
        else:
            # Filtrar por IDs específicos
            query = query.filter(Ocorrencia.id.in_(ocorrencia_ids))
            # Se não for master, garantir que só pode exportar suas próprias
            if not current_user.is_master:
                query = query.filter(Ocorrencia.registrado_por_id == current_user.id)
        
        # Executar query
        ocorrencias = query.order_by(Ocorrencia.data_ocorrencia.desc()).all()
        
        if not ocorrencias:
            log_security_event(current_user.id, 'EXPORT_EMPTY', f'No data to export')
            return jsonify({'error': 'Nenhuma ocorrência encontrada para exportar'}), 404
        
        # Gerar arquivo baseado no formato
        if formato == 'csv':
            output = gerar_csv(ocorrencias)
            filename = f'ocorrencias_aabb_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            mimetype = 'text/csv'
        else:
            return jsonify({'error': 'Formato não suportado'}), 400
        
        # Criar resposta
        response = make_response(output)
        response.headers['Content-Type'] = mimetype
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        
        log_security_event(current_user.id, 'EXPORT_SUCCESS', f'Exported {len(ocorrencias)} records as {formato}')
        
        return response
        
    except Exception as e:
        log_security_event(current_user.id, 'EXPORT_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

def gerar_csv(ocorrencias):
    """Gerar arquivo CSV das ocorrências"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Cabeçalho
    writer.writerow([
        'ID',
        'Data da Ocorrência',
        'Hora da Ocorrência',
        'Local',
        'Descrição',
        'Nome do Associado',
        'Código do Associado',
        'Registrado Por',
        'Data de Registro',
        'Última Edição',
        'Editado Por'
    ])
    
    # Dados
    for ocorrencia in ocorrencias:
        writer.writerow([
            ocorrencia.id,
            ocorrencia.data_ocorrencia.strftime('%d/%m/%Y') if ocorrencia.data_ocorrencia else '',
            ocorrencia.hora_ocorrencia.strftime('%H:%M') if ocorrencia.hora_ocorrencia else '',
            ocorrencia.local or '',
            ocorrencia.descricao or '',
            ocorrencia.associado_nome or '',
            ocorrencia.associado_codigo or '',
            ocorrencia.registrado_por.username if ocorrencia.registrado_por else '',
            ocorrencia.created_at.strftime('%d/%m/%Y %H:%M:%S') if ocorrencia.created_at else '',
            ocorrencia.updated_at.strftime('%d/%m/%Y %H:%M:%S') if ocorrencia.updated_at else '',
            ocorrencia.editado_por.username if ocorrencia.editado_por else ''
        ])
    
    output.seek(0)
    return output.getvalue()

@export_bp.route('/export/preview', methods=['POST'])
@require_auth
def preview_exportacao(current_user):
    """Preview dos dados que serão exportados"""
    try:
        data = request.get_json()
        
        # Parâmetros de filtro
        data_ocorrencia = data.get('data_ocorrencia', '')
        local = sanitize_input(data.get('local', ''))
        associado_nome = sanitize_input(data.get('associado_nome', ''))
        associado_codigo = sanitize_input(data.get('associado_codigo', ''))
        registrado_por = sanitize_input(data.get('registrado_por', ''))
        
        # IDs específicos para exportar (se fornecidos)
        ocorrencia_ids = data.get('ocorrencia_ids', [])
        
        # Construir query base
        query = Ocorrencia.query
        
        # Se não for master, só pode ver suas próprias ocorrências
        if not current_user.is_master:
            query = query.filter(Ocorrencia.registrado_por_id == current_user.id)
        
        # Aplicar filtros se não há IDs específicos
        if not ocorrencia_ids:
            if data_ocorrencia:
                try:
                    data_filtro = datetime.strptime(data_ocorrencia, '%Y-%m-%d').date()
                    query = query.filter(db.func.date(Ocorrencia.data_ocorrencia) == data_filtro)
                except ValueError:
                    pass
            
            if local:
                query = query.filter(Ocorrencia.local.ilike(f'%{local}%'))
            
            if associado_nome:
                query = query.filter(Ocorrencia.associado_nome.ilike(f'%{associado_nome}%'))
            
            if associado_codigo:
                query = query.filter(Ocorrencia.associado_codigo.ilike(f'%{associado_codigo}%'))
            
            if registrado_por and current_user.is_master:
                user_registrador = User.query.filter(User.username.ilike(f'%{registrado_por}%')).first()
                if user_registrador:
                    query = query.filter(Ocorrencia.registrado_por_id == user_registrador.id)
        else:
            # Filtrar por IDs específicos
            query = query.filter(Ocorrencia.id.in_(ocorrencia_ids))
            # Se não for master, garantir que só pode exportar suas próprias
            if not current_user.is_master:
                query = query.filter(Ocorrencia.registrado_por_id == current_user.id)
        
        # Contar total
        total = query.count()
        
        # Pegar amostra (primeiras 5)
        amostra = query.order_by(Ocorrencia.data_ocorrencia.desc()).limit(5).all()
        
        log_security_event(current_user.id, 'EXPORT_PREVIEW', f'Preview for {total} records')
        
        return jsonify({
            'total': total,
            'amostra': [ocorrencia.to_dict() for ocorrencia in amostra]
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'EXPORT_PREVIEW_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

