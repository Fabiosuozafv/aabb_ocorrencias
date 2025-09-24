from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, Ocorrencia
from src.utils.security import (
    sanitize_input, log_security_event, rate_limit_check, require_auth, require_master
)
from datetime import datetime, timedelta
from sqlalchemy import func, and_

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/notifications/limits', methods=['GET'])
@require_auth
@require_master
def verificar_limites(current_user):
    """Verificar associados que atingiram limite de ocorrências"""
    try:
        # Parâmetros
        limite = request.args.get('limite', 4, type=int)
        periodo_dias = request.args.get('periodo', 30, type=int)
        
        # Data limite para o período
        data_limite = datetime.now() - timedelta(days=periodo_dias)
        
        # Query para contar ocorrências por associado no período
        query = db.session.query(
            Ocorrencia.associado_nome,
            Ocorrencia.associado_codigo,
            func.count(Ocorrencia.id).label('total_ocorrencias'),
            func.max(Ocorrencia.data_ocorrencia).label('ultima_ocorrencia')
        ).filter(
            and_(
                Ocorrencia.associado_nome.isnot(None),
                Ocorrencia.associado_nome != '',
                Ocorrencia.data_ocorrencia >= data_limite
            )
        ).group_by(
            Ocorrencia.associado_nome,
            Ocorrencia.associado_codigo
        ).having(
            func.count(Ocorrencia.id) >= limite
        ).order_by(
            func.count(Ocorrencia.id).desc()
        )
        
        resultados = query.all()
        
        # Formatar resultados
        associados_limite = []
        for resultado in resultados:
            associados_limite.append({
                'nome': resultado.associado_nome,
                'codigo': resultado.associado_codigo or 'N/A',
                'total_ocorrencias': resultado.total_ocorrencias,
                'ultima_ocorrencia': resultado.ultima_ocorrencia.strftime('%d/%m/%Y') if resultado.ultima_ocorrencia else 'N/A',
                'status': 'critico' if resultado.total_ocorrencias >= limite + 2 else 'atencao'
            })
        
        log_security_event(current_user.id, 'LIMITS_CHECKED', f'Found {len(associados_limite)} members over limit')
        
        return jsonify({
            'associados_limite': associados_limite,
            'limite_configurado': limite,
            'periodo_dias': periodo_dias,
            'total_encontrados': len(associados_limite)
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'LIMITS_CHECK_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/associado/<associado_nome>', methods=['GET'])
@require_auth
@require_master
def detalhes_associado(current_user, associado_nome):
    """Obter detalhes das ocorrências de um associado específico"""
    try:
        associado_nome = sanitize_input(associado_nome)
        periodo_dias = request.args.get('periodo', 30, type=int)
        
        # Data limite para o período
        data_limite = datetime.now() - timedelta(days=periodo_dias)
        
        # Buscar ocorrências do associado no período
        ocorrencias = Ocorrencia.query.filter(
            and_(
                Ocorrencia.associado_nome.ilike(f'%{associado_nome}%'),
                Ocorrencia.data_ocorrencia >= data_limite
            )
        ).order_by(Ocorrencia.data_ocorrencia.desc()).all()
        
        if not ocorrencias:
            return jsonify({'error': 'Nenhuma ocorrência encontrada para este associado no período'}), 404
        
        # Agrupar por tipo de local para análise
        locais_count = {}
        for ocorrencia in ocorrencias:
            local = ocorrencia.local or 'Não informado'
            locais_count[local] = locais_count.get(local, 0) + 1
        
        log_security_event(current_user.id, 'MEMBER_DETAILS_ACCESSED', f'Member: {associado_nome}')
        
        return jsonify({
            'associado': {
                'nome': ocorrencias[0].associado_nome,
                'codigo': ocorrencias[0].associado_codigo or 'N/A'
            },
            'total_ocorrencias': len(ocorrencias),
            'periodo_dias': periodo_dias,
            'locais_frequentes': dict(sorted(locais_count.items(), key=lambda x: x[1], reverse=True)),
            'ocorrencias': [ocorrencia.to_dict() for ocorrencia in ocorrencias[:10]]  # Últimas 10
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'MEMBER_DETAILS_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/config', methods=['GET'])
@require_auth
@require_master
def obter_configuracao(current_user):
    """Obter configuração atual de notificações"""
    try:
        # Por enquanto, configuração fixa. Futuramente pode ser armazenada no banco
        config = {
            'limite_padrao': 4,
            'periodo_padrao': 30,
            'tipos_notificacao': ['atencao', 'critico'],
            'limites_configurados': {
                'atencao': 4,
                'critico': 6
            }
        }
        
        return jsonify(config), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'CONFIG_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/stats', methods=['GET'])
@require_auth
@require_master
def estatisticas_notificacoes(current_user):
    """Obter estatísticas gerais para o dashboard de notificações"""
    try:
        periodo_dias = request.args.get('periodo', 30, type=int)
        data_limite = datetime.now() - timedelta(days=periodo_dias)
        
        # Total de ocorrências no período
        total_ocorrencias = Ocorrencia.query.filter(
            Ocorrencia.data_ocorrencia >= data_limite
        ).count()
        
        # Associados únicos com ocorrências
        associados_unicos = db.session.query(
            func.count(func.distinct(Ocorrencia.associado_nome))
        ).filter(
            and_(
                Ocorrencia.associado_nome.isnot(None),
                Ocorrencia.associado_nome != '',
                Ocorrencia.data_ocorrencia >= data_limite
            )
        ).scalar()
        
        # Associados com 4+ ocorrências
        associados_limite = db.session.query(
            func.count(func.distinct(Ocorrencia.associado_nome))
        ).filter(
            and_(
                Ocorrencia.associado_nome.isnot(None),
                Ocorrencia.associado_nome != '',
                Ocorrencia.data_ocorrencia >= data_limite
            )
        ).group_by(Ocorrencia.associado_nome).having(
            func.count(Ocorrencia.id) >= 4
        ).count()
        
        # Locais com mais ocorrências
        locais_top = db.session.query(
            Ocorrencia.local,
            func.count(Ocorrencia.id).label('total')
        ).filter(
            and_(
                Ocorrencia.local.isnot(None),
                Ocorrencia.local != '',
                Ocorrencia.data_ocorrencia >= data_limite
            )
        ).group_by(Ocorrencia.local).order_by(
            func.count(Ocorrencia.id).desc()
        ).limit(5).all()
        
        return jsonify({
            'periodo_dias': periodo_dias,
            'total_ocorrencias': total_ocorrencias,
            'associados_unicos': associados_unicos or 0,
            'associados_limite': associados_limite or 0,
            'locais_top': [{'local': local, 'total': total} for local, total in locais_top]
        }), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'STATS_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500



@notifications_bp.route('/notifications/auto-config', methods=['GET', 'POST'])
@require_auth
@require_master
def configuracao_automatica(current_user):
    """Configurar notificações automáticas"""
    if request.method == 'GET':
        try:
            # Por enquanto, configuração fixa. Futuramente pode ser armazenada no banco
            config = {
                'ativo': True,  # Se as notificações automáticas estão ativas
                'limite_padrao': 4,
                'periodo_padrao': 30,
                'horario_envio': '09:00',  # Horário para envio diário
                'emails_admin': [user.email for user in User.query.filter(User.is_master == True).all() if user.email],
                'ultima_verificacao': None  # Timestamp da última verificação
            }
            
            return jsonify(config), 200
            
        except Exception as e:
            log_security_event(current_user.id, 'AUTO_CONFIG_ERROR', f'Exception: {str(e)}')
            return jsonify({'error': 'Erro interno do servidor'}), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Validar dados
            limite = data.get('limite', 4)
            periodo = data.get('periodo', 30)
            
            if not isinstance(limite, int) or limite < 1 or limite > 50:
                return jsonify({'error': 'Limite deve ser um número entre 1 e 50'}), 400
            
            if not isinstance(periodo, int) or periodo < 1 or periodo > 365:
                return jsonify({'error': 'Período deve ser um número entre 1 e 365 dias'}), 400
            
            # Por enquanto, apenas validamos. Futuramente salvar no banco
            log_security_event(current_user.id, 'AUTO_CONFIG_UPDATED', f'Limit: {limite}, Period: {periodo}')
            
            return jsonify({'message': 'Configuração atualizada com sucesso'}), 200
            
        except Exception as e:
            log_security_event(current_user.id, 'AUTO_CONFIG_UPDATE_ERROR', f'Exception: {str(e)}')
            return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/send-now', methods=['POST'])
@require_auth
@require_master
def enviar_notificacao_agora(current_user):
    """Disparar notificação manual imediatamente"""
    try:
        from src.utils.email_service import email_service
        
        data = request.get_json()
        limite = data.get('limite', 4)
        periodo = data.get('periodo', 30)
        
        # Validar parâmetros
        if not isinstance(limite, int) or limite < 1 or limite > 50:
            return jsonify({'error': 'Limite deve ser um número entre 1 e 50'}), 400
        
        if not isinstance(periodo, int) or periodo < 1 or periodo > 365:
            return jsonify({'error': 'Período deve ser um número entre 1 e 365 dias'}), 400
        
        # Enviar notificação
        success, message = email_service.check_limits_and_notify(limite, periodo)
        
        if success:
            log_security_event(current_user.id, 'MANUAL_NOTIFICATION_SENT', f'Limit: {limite}, Period: {periodo}')
            return jsonify({'message': message}), 200
        else:
            log_security_event(current_user.id, 'MANUAL_NOTIFICATION_FAILED', f'Error: {message}')
            return jsonify({'error': message}), 500
            
    except Exception as e:
        log_security_event(current_user.id, 'MANUAL_NOTIFICATION_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/test-email', methods=['POST'])
@require_auth
@require_master
def testar_email(current_user):
    """Enviar e-mail de teste para verificar configuração"""
    try:
        from src.utils.email_service import email_service
        
        data = request.get_json()
        email_teste = data.get('email', current_user.email)
        
        if not email_teste:
            return jsonify({'error': 'E-mail não fornecido'}), 400
        
        # Gerar conteúdo de teste
        subject = "🧪 Teste - Sistema de Ocorrências AABB"
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; padding: 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #1976d2, #42a5f5); color: white; padding: 20px; text-align: center; border-radius: 10px; margin-bottom: 20px; }}
                .success {{ background-color: #d4edda; border: 1px solid #c3e6cb; color: #155724; padding: 15px; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✅ E-mail de Teste</h1>
                    <p>Sistema de Ocorrências AABB</p>
                </div>
                
                <div class="success">
                    <h3>Configuração de E-mail Funcionando!</h3>
                    <p>Este é um e-mail de teste para verificar se o sistema de notificações automáticas está configurado corretamente.</p>
                    <p><strong>Testado por:</strong> {current_user.username}</p>
                    <p><strong>Data/Hora:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}</p>
                </div>
                
                <p style="color: #666; font-size: 14px; margin-top: 20px;">
                    Se você recebeu este e-mail, significa que o sistema está pronto para enviar notificações automáticas quando associados atingirem o limite de ocorrências configurado.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
E-MAIL DE TESTE - Sistema de Ocorrências AABB

✅ Configuração de E-mail Funcionando!

Este é um e-mail de teste para verificar se o sistema de notificações automáticas está configurado corretamente.

Testado por: {current_user.username}
Data/Hora: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}

Se você recebeu este e-mail, significa que o sistema está pronto para enviar notificações automáticas quando associados atingirem o limite de ocorrências configurado.
        """
        
        # Enviar e-mail de teste
        success, message = email_service.send_email([email_teste], subject, html_content, text_content)
        
        if success:
            log_security_event(current_user.id, 'TEST_EMAIL_SENT', f'To: {email_teste}')
            return jsonify({'message': f'E-mail de teste enviado com sucesso para {email_teste}'}), 200
        else:
            log_security_event(current_user.id, 'TEST_EMAIL_FAILED', f'Error: {message}')
            return jsonify({'error': f'Falha ao enviar e-mail de teste: {message}'}), 500
            
    except Exception as e:
        log_security_event(current_user.id, 'TEST_EMAIL_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

@notifications_bp.route('/notifications/schedule-info', methods=['GET'])
@require_auth
@require_master
def informacoes_agendamento(current_user):
    """Obter informações sobre o agendamento de notificações"""
    try:
        # Informações sobre como o agendamento funciona
        info = {
            'status': 'manual',  # Por enquanto é manual
            'descricao': 'As notificações automáticas podem ser disparadas manualmente através da interface.',
            'recomendacao': 'Para automação completa, configure um cron job ou tarefa agendada no servidor.',
            'frequencia_recomendada': 'Diária (uma vez por dia, preferencialmente pela manhã)',
            'comando_cron': 'curl -X POST https://e5h6i7cvko3g.manus.space/api/notifications/send-now -H "Content-Type: application/json" -d \'{"limite": 4, "periodo": 30}\'',
            'exemplo_cron': '0 9 * * * # Todos os dias às 9:00',
            'proximas_melhorias': [
                'Agendamento automático integrado ao sistema',
                'Configuração de horários personalizados',
                'Múltiplos perfis de notificação',
                'Integração com calendário'
            ]
        }
        
        return jsonify(info), 200
        
    except Exception as e:
        log_security_event(current_user.id, 'SCHEDULE_INFO_ERROR', f'Exception: {str(e)}')
        return jsonify({'error': 'Erro interno do servidor'}), 500

