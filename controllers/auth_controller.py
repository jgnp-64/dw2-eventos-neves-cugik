from flask import (
    session, Blueprint, render_template, request, redirect, url_for, flash
)
from werkzeug.security import check_password_hash, generate_password_hash
from dao.usuario_dao import UsuarioDAO
from dao.participante_dao import ParticipanteDAO
from models.usuario import Usuario
from models.participante import Participante

autenticacao_bp = Blueprint("autenticacao", __name__)


@autenticacao_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        senha = request.form["senha"]
        nome = request.form["nome"].strip()
        confirmar = request.form.get("confirmar", senha)

        if senha != confirmar:
            flash("As senhas não conferem.", "error")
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

    return render_template("cadastro.html")


@autenticacao_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        senha = request.form["senha"]
        if autenticar_usuario(email, senha):
            flash("Login realizado com sucesso!", "success")
            return redirect(url_for("eventos.index"))
        else:
            flash("Email ou senha incorretos. Por favor, tente novamente.", "error")

    return render_template("login.html")


@autenticacao_bp.route("/logout")
def logout():
    session.clear()
    flash("Você saiu da sua conta.", "success")
    return redirect(url_for("autenticacao.login"))


def autenticar_usuario(email, senha):
    usuario = Usuario.query.filter_by(email=email).first()
    if usuario and check_password_hash(usuario.senha_hash, senha):
        session["usuario_id"] = usuario.id_usuario
        session["usuario_nome"] = usuario.nome
        session["usuario_perfil"] = usuario.perfil
        return True
    return False