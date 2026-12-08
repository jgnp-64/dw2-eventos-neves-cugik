from datetime import date
from flask import Blueprint, g, jsonify, request
from dao.evento_dao import EventoDAO
from dao.inscricao_dao import InscricaoDAO
from dao.participante_dao import ParticipanteDAO
from models.evento import Evento
from models.inscricao import Inscricao
from models.participante import Participante
from utils.auth import eh_admin

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _serializar_evento(evento, inscricoes_ids=None):
    inscricoes_ids = inscricoes_ids or set()
    total_inscritos = len(evento.inscricoes)
    vagas_restantes = (
        max(0, evento.vagas - total_inscritos) if evento.vagas is not None else None
    )
    return {
        "id": evento.id,
        "nome": evento.nome,
        "data": evento.data,
        "local": evento.local or "",
        "vagas": evento.vagas,
        "total_inscritos": total_inscritos,
        "vagas_restantes": vagas_restantes,
        "imagem": evento.imagem,
        "inscrito": evento.id in inscricoes_ids,
    }


def _obter_participante_atual():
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


def _validar_payload_evento(dados):
    if not isinstance(dados, dict):
        return None, "Corpo da requisição JSON inválido."

    nome = str(dados.get("nome", "")).strip()
    data_evento = str(dados.get("data", "")).strip()
    local = str(dados.get("local", "")).strip()
    vagas_raw = dados.get("vagas")

    if not nome or len(nome) > 120:
        return None, "Informe um nome de evento válido (1 a 120 caracteres)."
    try:
        date.fromisoformat(data_evento)
    except ValueError:
        return None, "Informe uma data válida no formato AAAA-MM-DD."
    if len(local) > 120:
        return None, "O local deve ter no máximo 120 caracteres."

    vagas = None
    if vagas_raw not in (None, ""):
        try:
            vagas = int(vagas_raw)
        except (TypeError, ValueError):
            return None, "O número de vagas deve ser um inteiro."
        if vagas < 0:
            return None, "O número de vagas não pode ser negativo."

    return {
        "nome": nome,
        "data": data_evento,
        "local": local,
        "vagas": vagas,
    }, None


# GET /api/eventos -> 200 OK
@api_bp.route("/eventos", methods=["GET"])
def listar_eventos():
    participante = _obter_participante_atual()
    inscricoes_ids = (
        {
            ins.id_evento
            for ins in InscricaoDAO.listar_por_participante(participante.id_participante)
        }
        if participante
        else set()
    )
    eventos = EventoDAO.listar()
    return jsonify([_serializar_evento(e, inscricoes_ids) for e in eventos]), 200


# GET /api/eventos/<id> -> 200 OK ou 404 Not Found
@api_bp.route("/eventos/<int:id>", methods=["GET"])
def obter_evento(id):
    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        return jsonify({"erro": "Evento não encontrado."}), 404
    return jsonify(_serializar_evento(evento)), 200


# POST /api/eventos -> 201 Created, 400 Bad Request, 401/403
@api_bp.route("/eventos", methods=["POST"])
def criar_evento():
    if getattr(g, "usuario", None) is None:
        return jsonify({"erro": "Autenticação necessária."}), 401
    if not eh_admin():
        return jsonify({"erro": "Apenas administradores podem criar eventos."}), 403

    dados, erro = _validar_payload_evento(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    evento = Evento(
        nome=dados["nome"],
        data=dados["data"],
        local=dados["local"],
        vagas=dados["vagas"],
    )
    EventoDAO.salvar(evento)
    return jsonify(_serializar_evento(evento)), 201


# PUT /api/eventos/<id> -> 200 OK, 400, 401, 403, 404
@api_bp.route("/eventos/<int:id>", methods=["PUT"])
def atualizar_evento(id):
    if getattr(g, "usuario", None) is None:
        return jsonify({"erro": "Autenticação necessária."}), 401
    if not eh_admin():
        return jsonify({"erro": "Apenas administradores podem editar eventos."}), 403

    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        return jsonify({"erro": "Evento não encontrado."}), 404

    dados, erro = _validar_payload_evento(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400

    EventoDAO.atualizar(
        evento,
        dados["nome"],
        dados["data"],
        dados["local"],
        dados["vagas"],
    )
    return jsonify(_serializar_evento(evento)), 200


# DELETE /api/eventos/<id> -> 200 OK, 401, 403, 404
@api_bp.route("/eventos/<int:id>", methods=["DELETE"])
def deletar_evento(id):
    if getattr(g, "usuario", None) is None:
        return jsonify({"erro": "Autenticação necessária."}), 401
    if not eh_admin():
        return jsonify({"erro": "Apenas administradores podem excluir eventos."}), 403

    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        return jsonify({"erro": "Evento não encontrado."}), 404

    EventoDAO.deletar(evento)
    return jsonify({"mensagem": "Evento excluído com sucesso.", "id": id}), 200


# POST /api/eventos/<id>/inscricao -> 201 Created, 400, 401, 404
@api_bp.route("/eventos/<int:id>/inscricao", methods=["POST"])
def inscrever_evento(id):
    if getattr(g, "usuario", None) is None:
        return jsonify({"erro": "Autenticação necessária."}), 401

    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        return jsonify({"erro": "Evento não encontrado."}), 404

    participante = _obter_participante_atual()
    existente = InscricaoDAO.buscar_por_evento_e_participante(
        evento.id, participante.id_participante
    )
    if existente:
        return jsonify({"erro": "Você já está inscrito neste evento."}), 400

    if evento.vagas is not None and len(evento.inscricoes) >= evento.vagas:
        return jsonify({"erro": "Não há mais vagas disponíveis."}), 400

    inscricao = Inscricao(
        id_evento=evento.id,
        id_participante=participante.id_participante,
        data_inscricao=date.today(),
    )
    InscricaoDAO.salvar(inscricao)
    return (
        jsonify(
            {
                "mensagem": "Inscrição realizada com sucesso!",
                "evento": _serializar_evento(evento, {evento.id}),
            }
        ),
        201,
    )


# DELETE /api/eventos/<id>/inscricao -> 200 OK, 401, 404
@api_bp.route("/eventos/<int:id>/inscricao", methods=["DELETE"])
def cancelar_inscricao_evento(id):
    if getattr(g, "usuario", None) is None:
        return jsonify({"erro": "Autenticação necessária."}), 401

    evento = EventoDAO.buscar_por_id(id)
    if evento is None:
        return jsonify({"erro": "Evento não encontrado."}), 404

    participante = _obter_participante_atual()
    existente = InscricaoDAO.buscar_por_evento_e_participante(
        evento.id, participante.id_participante
    )
    if existente is None:
        return jsonify({"erro": "Inscrição não encontrada para este evento."}), 404

    InscricaoDAO.deletar(existente)
    return (
        jsonify(
            {
                "mensagem": "Inscrição cancelada com sucesso.",
                "evento": _serializar_evento(evento, set()),
            }
        ),
        200,
    )