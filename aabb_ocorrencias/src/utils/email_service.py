import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from src.models.user import db, User, Ocorrencia
from src.utils.security import log_security_event
from sqlalchemy import func, and_
import os

class EmailService:
    def __init__(self):
        # Configurações de e-mail (podem ser configuradas via variáveis de ambiente)
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_user = os.getenv('EMAIL_USER', 'sistema@aabb.com')
        self.email_password = os.getenv('EMAIL_PASSWORD', '')
        self.from_name = 'Sistema de Ocorrências AABB'
        
    def send_email(self, to_emails, subject, html_content, text_content=None):
        """Enviar e-mail para uma lista de destinatários"""
        try:
            # Criar mensagem
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.from_name} <{self.email_user}>"
            message["To"] = ", ".join(to_emails)
            
            # Adicionar conteúdo texto (fallback)
            if text_content:
                text_part = MIMEText(text_content, "plain")
                message.attach(text_part)
            
            # Adicionar conteúdo HTML
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)
            
            # Configurar conexão SSL
            context = ssl.create_default_context()
            
            # Enviar e-mail
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                if self.email_password:
                    server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, to_emails, message.as_string())
            
            return True, "E-mail enviado com sucesso"
            
        except Exception as e:
            return False, f"Erro ao enviar e-mail: {str(e)}"
    
    def get_admin_emails(self):
        """Obter lista de e-mails dos administradores (usuários master)"""
        try:
            masters = User.query.filter(User.is_master == True).all()
            return [master.email for master in masters if master.email]
        except Exception as e:
            print(f"Erro ao obter e-mails de administradores: {e}")
            return []
    
    def check_limits_and_notify(self, limite=4, periodo_dias=30):
        """Verificar limites e enviar notificação por e-mail se necessário"""
        try:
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
            
            if not resultados:
                # Não há associados no limite, não enviar e-mail
                log_security_event(0, 'AUTO_NOTIFICATION_EMPTY', f'No members over limit ({limite} in {periodo_dias} days)')
                return True, "Nenhum associado no limite"
            
            # Preparar dados para o e-mail
            associados_limite = []
            for resultado in resultados:
                associados_limite.append({
                    'nome': resultado.associado_nome,
                    'codigo': resultado.associado_codigo or 'N/A',
                    'total_ocorrencias': resultado.total_ocorrencias,
                    'ultima_ocorrencia': resultado.ultima_ocorrencia.strftime('%d/%m/%Y') if resultado.ultima_ocorrencia else 'N/A',
                    'status': 'crítico' if resultado.total_ocorrencias >= limite + 2 else 'atenção'
                })
            
            # Obter e-mails dos administradores
            admin_emails = self.get_admin_emails()
            if not admin_emails:
                log_security_event(0, 'AUTO_NOTIFICATION_NO_ADMINS', 'No admin emails found')
                return False, "Nenhum e-mail de administrador encontrado"
            
            # Gerar conteúdo do e-mail
            subject = f"🚨 AABB - {len(associados_limite)} associado(s) atingiram o limite de ocorrências"
            html_content = self.generate_notification_email_html(associados_limite, limite, periodo_dias)
            text_content = self.generate_notification_email_text(associados_limite, limite, periodo_dias)
            
            # Enviar e-mail
            success, message = self.send_email(admin_emails, subject, html_content, text_content)
            
            if success:
                log_security_event(0, 'AUTO_NOTIFICATION_SENT', f'Notification sent to {len(admin_emails)} admins for {len(associados_limite)} members')
            else:
                log_security_event(0, 'AUTO_NOTIFICATION_FAILED', f'Failed to send notification: {message}')
            
            return success, message
            
        except Exception as e:
            log_security_event(0, 'AUTO_NOTIFICATION_ERROR', f'Exception: {str(e)}')
            return False, f"Erro interno: {str(e)}"
    
    def generate_notification_email_html(self, associados_limite, limite, periodo_dias):
        """Gerar conteúdo HTML do e-mail de notificação"""
        data_atual = datetime.now().strftime('%d/%m/%Y às %H:%M')
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #1976d2, #42a5f5); color: white; padding: 20px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .header p {{ margin: 5px 0 0 0; opacity: 0.9; }}
                .content {{ padding: 20px; }}
                .alert {{ background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px; padding: 15px; margin-bottom: 20px; }}
                .alert-icon {{ font-size: 20px; margin-right: 10px; }}
                .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                .stat {{ text-align: center; }}
                .stat-number {{ font-size: 24px; font-weight: bold; color: #1976d2; }}
                .stat-label {{ font-size: 12px; color: #666; text-transform: uppercase; }}
                .member-list {{ margin: 20px 0; }}
                .member-item {{ background-color: #f8f9fa; border-left: 4px solid #ff9800; padding: 15px; margin-bottom: 10px; border-radius: 5px; }}
                .member-item.critico {{ border-left-color: #f44336; }}
                .member-name {{ font-weight: bold; font-size: 16px; color: #333; }}
                .member-details {{ color: #666; font-size: 14px; margin-top: 5px; }}
                .member-badge {{ display: inline-block; padding: 3px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase; }}
                .badge-atencao {{ background-color: #fff3e0; color: #f57c00; }}
                .badge-critico {{ background-color: #ffebee; color: #d32f2f; }}
                .footer {{ background-color: #f8f9fa; padding: 15px; text-align: center; color: #666; font-size: 12px; }}
                .button {{ display: inline-block; background-color: #1976d2; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚨 Alerta de Limite de Ocorrências</h1>
                    <p>Sistema de Ocorrências AABB - Mogi Mirim</p>
                </div>
                
                <div class="content">
                    <div class="alert">
                        <span class="alert-icon">⚠️</span>
                        <strong>Atenção!</strong> {len(associados_limite)} associado(s) atingiram ou excederam o limite de {limite} ocorrências nos últimos {periodo_dias} dias.
                    </div>
                    
                    <div class="stats">
                        <div class="stat">
                            <div class="stat-number">{len(associados_limite)}</div>
                            <div class="stat-label">Associados no Limite</div>
                        </div>
                        <div class="stat">
                            <div class="stat-number">{limite}</div>
                            <div class="stat-label">Limite Configurado</div>
                        </div>
                        <div class="stat">
                            <div class="stat-number">{periodo_dias}</div>
                            <div class="stat-label">Dias Analisados</div>
                        </div>
                    </div>
                    
                    <div class="member-list">
                        <h3>Associados que Requerem Atenção:</h3>
        """
        
        for associado in associados_limite:
            badge_class = "badge-critico" if associado['status'] == 'crítico' else "badge-atencao"
            item_class = "critico" if associado['status'] == 'crítico' else ""
            
            html += f"""
                        <div class="member-item {item_class}">
                            <div class="member-name">
                                {associado['nome']}
                                <span class="member-badge {badge_class}">{associado['status']}</span>
                            </div>
                            <div class="member-details">
                                Código: {associado['codigo']} | 
                                {associado['total_ocorrencias']} ocorrências | 
                                Última: {associado['ultima_ocorrencia']}
                            </div>
                        </div>
            """
        
        html += f"""
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="https://e5h6i7cvko3g.manus.space" class="button">
                            Acessar Sistema de Ocorrências
                        </a>
                    </div>
                    
                    <p style="color: #666; font-size: 14px;">
                        <strong>Recomendações:</strong><br>
                        • Analise os detalhes de cada associado no sistema<br>
                        • Verifique os locais mais frequentes das ocorrências<br>
                        • Considere ações preventivas ou educativas<br>
                        • Documente as medidas tomadas
                    </p>
                </div>
                
                <div class="footer">
                    Relatório gerado automaticamente em {data_atual}<br>
                    Sistema de Ocorrências AABB - Associação Atlética do Banco do Brasil - Mogi Mirim
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def generate_notification_email_text(self, associados_limite, limite, periodo_dias):
        """Gerar conteúdo texto do e-mail de notificação (fallback)"""
        data_atual = datetime.now().strftime('%d/%m/%Y às %H:%M')
        
        text = f"""
ALERTA DE LIMITE DE OCORRÊNCIAS
Sistema de Ocorrências AABB - Mogi Mirim

ATENÇÃO! {len(associados_limite)} associado(s) atingiram ou excederam o limite de {limite} ocorrências nos últimos {periodo_dias} dias.

ESTATÍSTICAS:
- Associados no Limite: {len(associados_limite)}
- Limite Configurado: {limite} ocorrências
- Período Analisado: {periodo_dias} dias

ASSOCIADOS QUE REQUEREM ATENÇÃO:
"""
        
        for i, associado in enumerate(associados_limite, 1):
            text += f"""
{i}. {associado['nome']} ({associado['status'].upper()})
   Código: {associado['codigo']}
   Total de Ocorrências: {associado['total_ocorrencias']}
   Última Ocorrência: {associado['ultima_ocorrencia']}
"""
        
        text += f"""

RECOMENDAÇÕES:
• Analise os detalhes de cada associado no sistema
• Verifique os locais mais frequentes das ocorrências
• Considere ações preventivas ou educativas
• Documente as medidas tomadas

Acesse o sistema: https://e5h6i7cvko3g.manus.space

---
Relatório gerado automaticamente em {data_atual}
Sistema de Ocorrências AABB - Associação Atlética do Banco do Brasil - Mogi Mirim
        """
        
        return text.strip()

# Instância global do serviço de e-mail
email_service = EmailService()

