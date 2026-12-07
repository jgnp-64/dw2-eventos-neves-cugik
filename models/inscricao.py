from datetime import date
from extensions import db


class Inscricao(db.Model):
    __tablename__ = "inscricao"
    __table_args__ = (
        db.UniqueConstraint(
            "id_evento",
            "id_participante",
            name="uq_inscricao_evento_participante",
        ),
    )

    id_inscricao = db.Column(db.Integer, primary_key=True)
    id_evento = db.Column(
        db.Integer,
        db.ForeignKey("evento.id", ondelete="CASCADE"),
        nullable=False,
    )
    id_participante = db.Column(
        db.Integer,
        db.ForeignKey("participante.id_participante", ondelete="CASCADE"),
        nullable=False,
    )
    data_inscricao = db.Column(db.Date, nullable=False, default=date.today)

    evento = db.relationship("Evento", back_populates="inscricoes")
    participante = db.relationship("Participante", back_populates="inscricoes")