import os
from flask import Flask, g
from sqlalchemy import inspect, text
from controllers.evento_controller import evento_bp
from controllers.auth_controller import autenticacao_bp
from controllers.api_controller import api_bp
from database import criar_tabelas, conectar_banco
from extensions import db
from utils.auth import carregar_usuario_atual, eh_admin


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chave-secreta-desenvolvimento")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024
app.config["EVENTOS_UPLOAD_FOLDER"] = os.path.join(
    app.root_path, "static", "uploads", "eventos"
)

conectar_banco(app)


@app.before_request
def _before_request():
    carregar_usuario_atual()


@app.context_processor
def _inject_auth():
    return {
        "usuario_atual": getattr(g, "usuario", None),
        "eh_admin": eh_admin(),
    }


@app.errorhandler(403)
def _forbidden(e):
    return "Acesso negado para o seu perfil.", 403


app.register_blueprint(evento_bp)
app.register_blueprint(autenticacao_bp)
app.register_blueprint(api_bp)

with app.app_context():
    criar_tabelas(app)
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("evento")}
    if "imagem" not in colunas:
        with db.engine.begin() as conexao:
            conexao.execute(text("ALTER TABLE evento ADD COLUMN imagem VARCHAR(255)"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")