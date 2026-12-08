from flask import (
    g, session, Blueprint, render_template, request, redirect, url_for, flash
)
from werkzeug.security import check_password_hash, generate_password_hash
from dao.usuario_dao import UsuarioDAO
from dao.participante_dao import ParticipanteDAO
from models.usuario import Usuario
from models.participante import Participante

autenticacao_bp = Blueprint("autenticacao", __name__)


def _pagina_inicial(perfil):
    """Admin/organizador vão ao painel de gestão; os demais, à área de inscrição."""
    if (perfil or "").lower() in {"admin", "organizador"}:
        return redirect(url_for("eventos.index"))
    return redirect(url_for("eventos.area_participante"))


def _validar_cadastro(nome, email, senha, confirmar):
    if not nome or len(nome) > 120:
        return "Informe seu nome (até 120 caracteres)."
    if "@" not in email or "." not in email.split("@")[-1] or len(email) > 120:
        return "Informe um e-mail válido."
    if not 6 <= len(senha) <= 20:
        return "A senha deve ter de 6 a 20 caracteres."
    if senha != confirmar:
        return "As senhas não conferem."
    return None


@autenticacao_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        nome = request.form.get("nome", "").strip()
        confirmar = request.form.get("confirmar", senha)

        erro = _validar_cadastro(nome, email, senha, confirmar)
        if erro:
            flash(erro, "error")
            return render_template("cadastro.html", nome=nome, email=email)

        if UsuarioDAO.buscar_usuario_por_email(email):
            flash("Email já cadastrado. Por favor, use outro email.", "error")
            return render_template("cadastro.html", nome=nome, email=email)

        senha_hash = generate_password_hash(senha)
        usuario = Usuario(
            nome=nome,
            email=email,
            senha_hash=senha_hash,
            perfil="participante",
        )
        UsuarioDAO.salvar(usuario)

        participante = ParticipanteDAO.buscar_por_email(email)
        if participante is None:
            participante = Participante(
                nome=nome,
                email=email,
                senha=senha_hash,
                usuario_id=usuario.id_usuario,
            )
            ParticipanteDAO.salvar(participante)

        flash("Cadastro realizado com sucesso! Faça login para continuar.", "success")
        return redirect(url_for("autenticacao.login"))

    if getattr(g, "usuario", None):
        return _pagina_inicial(g.usuario.perfil)
    return render_template("cadastro.html")


@autenticacao_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        if autenticar_usuario(email, senha):
            flash("Login realizado com sucesso!", "success")
            return _pagina_inicial(session.get("usuario_perfil"))
        flash("E-mail ou senha incorretos. Tente novamente.", "error")
        return render_template("login.html", email=email)

    # Já autenticado? Não mostra o login de novo.
    if getattr(g, "usuario", None):
        return _pagina_inicial(g.usuario.perfil)
    return render_template("login.html")


@autenticacao_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("Você saiu da sua conta.", "success")
    return redirect(url_for("autenticacao.login"))


def autenticar_usuario(email, senha):
    usuario = Usuario.query.filter_by(email=email).first()
    if usuario and check_password_hash(usuario.senha_hash, senha):
        session.clear()  # evita fixação de sessão
        session["usuario_id"] = usuario.id_usuario
        session["usuario_nome"] = usuario.nome
        session["usuario_perfil"] = usuario.perfil
        return True
    return False

