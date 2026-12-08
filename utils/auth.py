from functools import wraps
from flask import abort, flash, g, redirect, session, url_for
from extensions import db
from models.usuario import Usuario


def carregar_usuario_atual():
    usuario_id = session.get("usuario_id")
    if usuario_id is None:
        g.usuario = None
        return None

    g.usuario = db.session.get(Usuario, usuario_id)
    if g.usuario is None:
        session.pop("usuario_id", None)
        session.pop("usuario_nome", None)
        session.pop("usuario_perfil", None)
    return g.usuario


def login_obrigatorio(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        usuario = getattr(g, "usuario", None)
        if usuario is None:
            usuario = carregar_usuario_atual()
        if usuario is None:
            flash("Faça login para acessar esta página.", "warning")
            return redirect(url_for("autenticacao.login"))
        return view_func(*args, **kwargs)

    return wrapped


def perfil_requerido(*perfis_permitidos):
    perfis_normalizados = {p.lower() for p in perfis_permitidos}

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            usuario = getattr(g, "usuario", None)
            if usuario is None:
                usuario = carregar_usuario_atual()
            if usuario is None:
                flash("Faça login para continuar.", "warning")
                return redirect(url_for("autenticacao.login"))

            perfil_atual = (usuario.perfil or "").lower()
            if perfil_atual not in perfis_normalizados:
                flash("Você não tem permissão para acessar esta funcionalidade.", "danger")
                return abort(403)

            return view_func(*args, **kwargs)

        return wrapped

    return decorator


def eh_admin(usuario=None):
    u = usuario if usuario is not None else getattr(g, "usuario", None)
    return bool(u and (u.perfil or "").lower() in {"admin", "organizador"})