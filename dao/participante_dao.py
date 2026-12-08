from extensions import db
from models.participante import Participante


class ParticipanteDAO:
    @staticmethod
    def buscar_por_usuario_id(usuario_id):
        return Participante.query.filter_by(usuario_id=usuario_id).first()

    @staticmethod
    def buscar_por_email(email):
        return Participante.query.filter_by(email=email).first()

    @staticmethod
    def salvar(participante):
        db.session.add(participante)
        db.session.commit()