import os
from sqlalchemy import inspect, text
from flask import Flask
from controllers.evento_controller import evento_bp
from controllers.auth_controller import autenticacao_bp
from database import criar_tabelas, conectar_banco
from extensions import db 

# Cria o app Flask e
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'chave-secreta-desenvolvimento')
app.config['MAX_CONTENT_LENGTH'] = 3 * 1024 * 1024
app.config['EVENTOS_UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads', 'eventos')

# Conecta o ORM ao app (precisa estar fora do __main__ para que outros
# arquivos, como consultar.py, tambem encontrem o ORM configurado).
#conectar_banco(app)
# Agrupa as rotas do Blueprint "evento" no app. Todas as rotas do
# Blueprint comecam com /evento.

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///eventos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False 

db.init_app(app)

app.register_blueprint(evento_bp)
app.register_blueprint(autenticacao_bp)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Migração compatível com bancos SQLite já existentes.
        colunas = {coluna['name'] for coluna in inspect(db.engine).get_columns('evento')}
        if 'imagem' not in colunas:
            with db.engine.begin() as conexao:
                conexao.execute(text('ALTER TABLE evento ADD COLUMN imagem VARCHAR(255)'))

    app.run(debug=True)