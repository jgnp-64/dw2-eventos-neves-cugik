from extensions import db
from models.inscricao import Inscricao


class InscricaoDAO:
    @staticmethod
    def buscar_por_evento_e_participante(id_evento, id_participante):
        return Inscricao.query.filter_by(
            id_evento=id_evento,
            id_participante=id_participante,
        ).first()

    @staticmethod
    def listar_por_participante(id_participante):
        return Inscricao.query.filter_by(id_participante=id_participante).all()

    @staticmethod
    def salvar(inscricao):
        db.session.add(inscricao)
        db.session.commit()

    @staticmethod
    def deletar(inscricao):
        db.session.delete(inscricao)
        db.session.commit()