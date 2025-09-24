from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_master = db.Column(db.Boolean, default=False, nullable=False)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)  # Novo campo para aprovação
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_master': self.is_master,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Ocorrencia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data_ocorrencia = db.Column(db.Date, nullable=False)
    hora_ocorrencia = db.Column(db.Time, nullable=False)
    local = db.Column(db.String(200), nullable=False)
    associado_nome = db.Column(db.String(200), nullable=True)
    associado_codigo = db.Column(db.String(50), nullable=True)
    descricao = db.Column(db.Text, nullable=False)
    
    # Campos de auditoria (imutáveis)
    registrado_por_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    editado_por_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Relacionamentos
    registrado_por = db.relationship('User', foreign_keys=[registrado_por_id], backref='ocorrencias_registradas')
    editado_por = db.relationship('User', foreign_keys=[editado_por_id], backref='ocorrencias_editadas')
    logs_edicao = db.relationship('LogEdicao', backref='ocorrencia', lazy=True)

    def __repr__(self):
        return f'<Ocorrencia {self.id} - {self.data_ocorrencia}>'

    def to_dict(self):
        return {
            'id': self.id,
            'data_ocorrencia': self.data_ocorrencia.isoformat() if self.data_ocorrencia else None,
            'hora_ocorrencia': self.hora_ocorrencia.isoformat() if self.hora_ocorrencia else None,
            'local': self.local,
            'associado_nome': self.associado_nome,
            'associado_codigo': self.associado_codigo,
            'descricao': self.descricao,
            'registrado_por': self.registrado_por.username if self.registrado_por else None,
            'registrado_por_id': self.registrado_por_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'editado_por': self.editado_por.username if self.editado_por else None
        }

class LogEdicao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey('ocorrencia.id'), nullable=False)
    editado_por_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    campo_editado = db.Column(db.String(100), nullable=False)
    valor_anterior = db.Column(db.Text, nullable=True)
    valor_novo = db.Column(db.Text, nullable=True)
    data_edicao = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relacionamentos
    editado_por = db.relationship('User', backref='edicoes_realizadas')

    def __repr__(self):
        return f'<LogEdicao {self.id} - Ocorrencia {self.ocorrencia_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'ocorrencia_id': self.ocorrencia_id,
            'editado_por': self.editado_por.username if self.editado_por else None,
            'campo_editado': self.campo_editado,
            'valor_anterior': self.valor_anterior,
            'valor_novo': self.valor_novo,
            'data_edicao': self.data_edicao.isoformat() if self.data_edicao else None
        }

