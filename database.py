from extensions import db
from models.evento import Evento
from models.inscricao import Inscricao
from models.participante import Participante
from models.usuario import Usuario


def conectar_banco(app):
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///eventos.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)


def criar_tabelas(app):
    with app.app_context():
        db.create_all()