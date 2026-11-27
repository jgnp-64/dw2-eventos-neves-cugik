import os
import uuid
from datetime import date
from pathlib import Path

from flask import (
    flash, request, session, redirect, url_for, render_template,
    Blueprint, abort, current_app
)
from werkzeug.utils import secure_filename

from dao.evento_dao import EventoDAO
from models.evento import Evento

evento_bp = Blueprint('eventos', __name__)

EXTENSOES_IMAGEM = {'.jpg', '.jpeg', '.png', '.webp'}
TAMANHO_MAXIMO_IMAGEM = 2 * 1024 * 1024  # 2 MB


@evento_bp.before_request
def exigir_login():
    if 'usuario_id' not in session:
        flash("Você precisa estar logado para acessar esta página.")
        return redirect(url_for('autenticacao.login'))


def salvar_imagem(upload):
    """Valida e armazena a imagem; retorna o nome seguro do arquivo."""
    if not upload or not upload.filename:
        return None

    nome_seguro = secure_filename(upload.filename)
    extensao = Path(nome_seguro).suffix.lower()
    if extensao not in EXTENSOES_IMAGEM:
        raise ValueError("Formato inválido. Use JPG, PNG ou WEBP.")

    conteudo = upload.read(TAMANHO_MAXIMO_IMAGEM + 1)
    upload.stream.seek(0)
    if not conteudo:
        raise ValueError("O arquivo de imagem está vazio.")
    if len(conteudo) > TAMANHO_MAXIMO_IMAGEM:
        raise ValueError("A imagem deve ter no máximo 2 MB.")

    # Verificação simples de assinatura para evitar arquivos não-imagem renomeados.
    assinaturas = {
        '.jpg': (b'\xff\xd8\xff',),
        '.jpeg': (b'\xff\xd8\xff',),
        '.png': (b'\x89PNG\r\n\x1a\n',),
        '.webp': (b'RIFF',),
    }
    if not any(conteudo.startswith(sig) for sig in assinaturas[extensao]):
        raise ValueError("O arquivo enviado não parece ser uma imagem válida.")
    if extensao == '.webp' and conteudo[8:12] != b'WEBP':
        raise ValueError("O arquivo WEBP enviado não é válido.")

    pasta = current_app.config['EVENTOS_UPLOAD_FOLDER']
    os.makedirs(pasta, exist_ok=True)
    nome_arquivo = f"{uuid.uuid4().hex}{extensao}"
    caminho = os.path.join(pasta, nome_arquivo)
    with open(caminho, 'wb') as destino:
        destino.write(conteudo)
    return nome_arquivo


def excluir_imagem(nome_arquivo):
    if not nome_arquivo:
        return
    caminho = os.path.join(current_app.config['EVENTOS_UPLOAD_FOLDER'], nome_arquivo)
    try:
        if os.path.isfile(caminho):
            os.remove(caminho)
    except OSError:
        current_app.logger.warning("Não foi possível remover a imagem %s", nome_arquivo)


def dados_evento_validos():
    nome = request.form.get("nome", "").strip()
    data_evento = request.form.get("data", "").strip()
    local = request.form.get("local", "").strip()
    vagas_texto = request.form.get("vagas", "").strip()

    if not nome or len(nome) > 120:
        raise ValueError("Informe um nome de evento com até 120 caracteres.")
    try:
        date.fromisoformat(data_evento)
    except ValueError:
        raise ValueError("Informe uma data válida.")
    if len(local) > 120:
        raise ValueError("O local deve ter até 120 caracteres.")

    vagas = None
    if vagas_texto:
        try:
            vagas = int(vagas_texto)
        except ValueError:
            raise ValueError("O número de vagas deve ser um número inteiro.")
        if vagas < 0:
            raise ValueError("O número de vagas não pode ser negativo.")
    return nome, data_evento, local, vagas


@evento_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        imagem_salva = None
        try:
            nome, data_evento, local, vagas = dados_evento_validos()
            imagem_salva = salvar_imagem(request.files.get("imagem"))
            evento = Evento(
                nome=nome,
                data=data_evento,
                local=local,
                vagas=vagas,
                imagem=imagem_salva
            )
            EventoDAO.salvar(evento)
            flash("Evento cadastrado com sucesso!")
        except ValueError as erro:
            if imagem_salva:
                excluir_imagem(imagem_salva)
            flash(str(erro))
        return redirect(url_for("eventos.index"))

    return render_template("index.html", eventos=EventoDAO.listar())


@evento_bp.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        abort(404)

    if request.method == "POST":
        nova_imagem = None
        try:
            nome, data_evento, local, vagas = dados_evento_validos()
            nova_imagem = salvar_imagem(request.files.get("imagem"))
            imagem_anterior = evento.imagem
            EventoDAO.atualizar(
                evento, nome, data_evento, local, vagas,
                imagem=nova_imagem if nova_imagem else None
            )
            if nova_imagem and imagem_anterior:
                excluir_imagem(imagem_anterior)
            flash("Evento atualizado com sucesso!")
            return redirect(url_for("eventos.index"))
        except ValueError as erro:
            if nova_imagem:
                excluir_imagem(nova_imagem)
            flash(str(erro))

    return render_template("editar.html", evento=evento)


@evento_bp.route("/deletar/<int:id>", methods=["POST"])
def deletar(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        abort(404)

    imagem = evento.imagem
    EventoDAO.deletar(evento)
    excluir_imagem(imagem)
    flash("Evento excluído com sucesso!")
    return redirect(url_for("eventos.index"))
