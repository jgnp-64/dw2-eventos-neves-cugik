import os
import uuid
from datetime import date
from pathlib import Path

from flask import (
    flash, request, redirect, url_for, render_template,
    Blueprint, abort, current_app, g
)
from werkzeug.utils import secure_filename

from dao.evento_dao import EventoDAO
from dao.inscricao_dao import InscricaoDAO
from dao.participante_dao import ParticipanteDAO
from models.evento import Evento
from models.inscricao import Inscricao
from models.participante import Participante
from utils.auth import login_obrigatorio, perfil_requerido, eh_admin

evento_bp = Blueprint("eventos", __name__)

EXTENSOES_IMAGEM = {".jpg", ".jpeg", ".png", ".webp"}
TAMANHO_MAXIMO_IMAGEM = 2 * 1024 * 1024  # 2 MB


@evento_bp.before_request
def exigir_login():
    usuario = getattr(g, "usuario", None)
    if usuario is None:
        # Primeira visita (abrir o site na raiz): vai direto para o login, sem mensagem de erro.
        if request.endpoint != "eventos.index":
            flash("Você precisa estar logado para acessar esta página.", "warning")
        return redirect(url_for("autenticacao.login"))


def _obter_ou_criar_participante_atual():
    usuario = getattr(g, "usuario", None)
    if not usuario:
        return None
    participante = ParticipanteDAO.buscar_por_usuario_id(usuario.id_usuario)
    if participante is None:
        participante = ParticipanteDAO.buscar_por_email(usuario.email)
        if participante and participante.usuario_id is None:
            participante.usuario_id = usuario.id_usuario
            ParticipanteDAO.salvar(participante)
    if participante is None:
        participante = Participante(
            nome=usuario.nome,
            email=usuario.email,
            senha=usuario.senha_hash,
            usuario_id=usuario.id_usuario,
        )
        ParticipanteDAO.salvar(participante)
    return participante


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

    assinaturas = {
        ".jpg": (b"\xff\xd8\xff",),
        ".jpeg": (b"\xff\xd8\xff",),
        ".png": (b"\x89PNG\r\n\x1a\n",),
        ".webp": (b"RIFF",),
    }
    if not any(conteudo.startswith(sig) for sig in assinaturas[extensao]):
        raise ValueError("O arquivo enviado não parece ser uma imagem válida.")
    if extensao == ".webp" and conteudo[8:12] != b"WEBP":
        raise ValueError("O arquivo WEBP enviado não é válido.")

    pasta = current_app.config["EVENTOS_UPLOAD_FOLDER"]
    os.makedirs(pasta, exist_ok=True)
    nome_arquivo = f"{uuid.uuid4().hex}{extensao}"
    caminho = os.path.join(pasta, nome_arquivo)
    with open(caminho, "wb") as destino:
        destino.write(conteudo)
    return nome_arquivo


def excluir_imagem(nome_arquivo):
    if not nome_arquivo:
        return
    caminho = os.path.join(current_app.config["EVENTOS_UPLOAD_FOLDER"], nome_arquivo)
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
        if not eh_admin():
            abort(403)
        imagem_salva = None
        try:
            nome, data_evento, local, vagas = dados_evento_validos()
            imagem_salva = salvar_imagem(request.files.get("imagem"))
            evento = Evento(
                nome=nome,
                data=data_evento,
                local=local,
                vagas=vagas,
                imagem=imagem_salva,
            )
            EventoDAO.salvar(evento)
            flash("Evento cadastrado com sucesso!")
        except ValueError as erro:
            if imagem_salva:
                excluir_imagem(imagem_salva)
            flash(str(erro))
        return redirect(url_for("eventos.index"))

    # O painel de gestão (criar/editar/excluir) é só do administrador.
    # Participantes caem direto na área de inscrição.
    if not eh_admin():
        return redirect(url_for("eventos.area_participante"))

    return render_template("index.html", eventos=EventoDAO.listar())


@evento_bp.route("/editar/<int:id>", methods=["GET", "POST"])
@perfil_requerido("admin", "organizador")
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
                evento,
                nome,
                data_evento,
                local,
                vagas,
                imagem=nova_imagem if nova_imagem else None,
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
@perfil_requerido("admin", "organizador")
def deletar(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        abort(404)

    imagem = evento.imagem
    EventoDAO.deletar(evento)
    excluir_imagem(imagem)
    flash("Evento excluído com sucesso!")
    return redirect(url_for("eventos.index"))


@evento_bp.route("/inscrever/<int:id>", methods=["POST"])
@login_obrigatorio
def inscrever(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        abort(404)

    participante = _obter_ou_criar_participante_atual()
    existente = InscricaoDAO.buscar_por_evento_e_participante(
        evento.id, participante.id_participante
    )
    if existente:
        flash("Você já está inscrito neste evento.")
        return redirect(url_for("eventos.area_participante"))

    if evento.vagas is not None and len(evento.inscricoes) >= evento.vagas:
        flash("Não há mais vagas disponíveis para este evento.")
        return redirect(url_for("eventos.area_participante"))

    inscricao = Inscricao(
        id_evento=evento.id,
        id_participante=participante.id_participante,
        data_inscricao=date.today(),
    )
    InscricaoDAO.salvar(inscricao)
    flash("Inscrição realizada com sucesso!")
    return redirect(url_for("eventos.area_participante"))


@evento_bp.route("/cancelar-inscricao/<int:id>", methods=["POST"])
@login_obrigatorio
def cancelar_inscricao(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        abort(404)

    participante = _obter_ou_criar_participante_atual()
    existente = InscricaoDAO.buscar_por_evento_e_participante(
        evento.id, participante.id_participante
    )
    if existente:
        InscricaoDAO.deletar(existente)
        flash("Inscrição cancelada.")
    return redirect(url_for("eventos.area_participante"))

@evento_bp.route("/participar", methods=["GET"])
@login_obrigatorio
def area_participante():
    participante = _obter_ou_criar_participante_atual()
    eventos = EventoDAO.listar()
    inscricoes_ids = (
        {
            ins.id_evento
            for ins in InscricaoDAO.listar_por_participante(participante.id_participante)
        }
        if participante
        else set()
    )
    return render_template(
        "participante.html",
        eventos=eventos,
        inscricoes_ids=inscricoes_ids,
    )