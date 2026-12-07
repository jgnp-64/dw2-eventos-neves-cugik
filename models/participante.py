from extensions import db


class Participante(db.Model):
    __tablename__ = "participante"

    id_participante = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    senha = db.Column(db.String(255), nullable=False)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id_usuario", ondelete="SET NULL"),
        nullable=True,
        unique=True,
    )
    usuario = db.relationship(
        "Usuario",
        backref=db.backref("participante", uselist=False),
    )

    inscricoes = db.relationship(
        "Inscricao",
        back_populates="participante",
        cascade="all, delete-orphan",
    )