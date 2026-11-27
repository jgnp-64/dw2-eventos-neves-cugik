# DAO (Data Access Object) - concentra o acesso aos dados.
from extensions import db
from models.evento import Evento


class EventoDAO:
    @staticmethod
    def salvar(evento):
        db.session.add(evento)
        db.session.commit()

    @staticmethod
    def listar():
        return Evento.query.order_by(Evento.data.asc(), Evento.id.desc()).all()

    @staticmethod
    def buscar_por_id(id):
        return db.session.get(Evento, id)

    @staticmethod
    def atualizar(evento, nome, data, local, vagas, imagem=None):
        evento.nome = nome
        evento.data = data
        evento.local = local
        evento.vagas = vagas
        if imagem is not None:
            evento.imagem = imagem
        db.session.commit()

    @staticmethod
    def deletar(evento):
        db.session.delete(evento)
        db.session.commit()
