# Publicação (PythonAnywhere, plano gratuito)

1. Crie conta em pythonanywhere.com (usuário = `SEU-USUARIO`).
2. Aba **Consoles → Bash**:
   ```bash
   git clone <URL_DO_REPOSITORIO> dw2-eventos
   cd dw2-eventos
   python3.12 -m venv ~/venv-eventos && source ~/venv-eventos/bin/activate
   pip install -r requirements.txt
   ```
3. Aba **Web → Add a new web app → Manual configuration** (mesma versão do Python do venv).
   - **Virtualenv:** `/home/SEU-USUARIO/venv-eventos`
   - **WSGI file:** substitua o conteúdo por:
     ```python
     import os, sys
     sys.path.insert(0, "/home/SEU-USUARIO/dw2-eventos")
     os.environ["SECRET_KEY"] = "gere-uma-chave-longa-e-aleatoria"
     os.environ["FLASK_DEBUG"] = "0"
     from wsgi import application
     ```
   - **Static files:** URL `/static/` → `/home/SEU-USUARIO/dw2-eventos/static`
4. Clique em **Reload**. O site abre em `https://SEU-USUARIO.pythonanywhere.com`.
5. Coloque esse link no topo do `README.md` e faça commit.
6. Crie o primeiro admin (comando no README, seção *Perfis*) pelo console Bash.

Atualizar depois de novos commits: `git pull` no console e **Reload**.
No plano gratuito é preciso clicar em "Run until 3 months from today" periodicamente para o app não expirar.
