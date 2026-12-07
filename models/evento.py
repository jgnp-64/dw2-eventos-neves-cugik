from extensions import db


class Evento(db.Model):
    __tablename__ = "evento"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    data = db.Column(db.String(10), nullable=False)
    local = db.Column(db.String(120))
    vagas = db.Column(db.Integer)
    imagem = db.Column(db.String(255), nullable=True)

    inscricoes = db.relationship(
        "Inscricao",
        back_populates="evento",
        cascade="all, delete-orphan",
    )