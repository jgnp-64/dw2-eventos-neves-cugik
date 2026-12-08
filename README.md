# Eventos Acadêmicos · FATEC Porto Ferreira

Aplicação web para divulgar eventos acadêmicos, gerenciá-los (admin/organizador) e permitir que participantes se inscrevam.
Projeto da disciplina **Desenvolvimento Web II**.

**Aplicação publicada:** https://SEU-USUARIO.pythonanywhere.com  <!-- troque pelo link real após o deploy (veja docs/DEPLOY.md) -->

## Autores
| Nome | GitHub |
|---|---|
| João Gabriel Neves Palombo | _(usuário)_ |
| Eric Cugik de Morais | _(usuário)_ |

## Tecnologias
Python 3.10+ · Flask 3 · Flask-SQLAlchemy 3 (SQLite) · Jinja2 · HTML/CSS/JS puros · BrasilAPI (feriados nacionais).

## Estrutura
```
app.py                  cria o app, registra os blueprints e as tabelas
database.py             configuração do banco (SQLite em instance/eventos.db)
extensions/             objeto db (SQLAlchemy)
models/                 Evento, Usuario, Participante, Inscricao
dao/                    acesso a dados (um DAO por modelo)
controllers/
  auth_controller.py    /login, /cadastro, /logout
  evento_controller.py  telas: gestão, edição, inscrição
  api_controller.py     API REST em /api (JSON)
utils/auth.py           login_obrigatorio, perfil_requerido, eh_admin
templates/ static/      telas, CSS e JS
docs/                   API.md, DEPLOY.md, FLUXO_GIT.md
```

## Instalação
```bash
git clone <URL_DO_REPOSITORIO>
cd dw2-eventos-neves-cugik (se o projeto estiver em outra pasta)

python -m venv venv
# Windows:  venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

pip install -r requirements.txt      # Flask, Flask-SQLAlchemy, SQLAlchemy e dependências
```

## Uso
```bash
python app.py                        # abre em http://127.0.0.1:5000
```
Variáveis de ambiente opcionais:

| Variável | Padrão | Para quê |
|---|---|---|
| `SECRET_KEY` | `chave-secreta-desenvolvimento` | assina a sessão — **defina uma chave forte em produção** |
| `FLASK_DEBUG` | `1` | `0` desliga o modo debug |

O banco (`instance/eventos.db`) e as tabelas são criados na primeira execução.

### Perfis
- **participante** (padrão ao se cadastrar em `/cadastro`): vê os eventos, se inscreve e cancela a inscrição.
- **admin / organizador**: cria, edita e exclui eventos. Para promover um usuário:
```bash
python -c "from app import app; from extensions import db; from models.usuario import Usuario
with app.app_context():
    u = Usuario.query.filter_by(email='seu@email.com').first(); u.perfil = 'admin'; db.session.commit()"
```

### Fluxo
1. Abrir `/` sem login leva ao **login**.
2. Admin entra no painel de gestão (`/`); participante vai para `/participar`.

## Rotas das telas (HTML)
| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| GET | `/` | admin | painel: criar e listar eventos (participante é redirecionado a `/participar`) |
| POST | `/` | admin | cria evento (formulário com imagem opcional) |
| GET/POST | `/editar/<id>` | admin | edita evento |
| POST | `/deletar/<id>` | admin | exclui evento |
| GET | `/participar` | logado | lista eventos e inscrições |
| POST | `/inscrever/<id>` · `/cancelar-inscricao/<id>` | logado | inscrição / cancelamento |
| GET/POST | `/login` · `/cadastro` | público | autenticação |
| GET | `/logout` | logado | encerra a sessão |

## API REST
Resumo (detalhes de parâmetros, exemplos e respostas em **[docs/API.md](docs/API.md)**). A autenticação é a mesma sessão (cookie) do site.

| Método | Endpoint | Auth | Sucesso | Erros |
|---|---|---|---|---|
| GET | `/api/eventos` | não | 200 | — |
| GET | `/api/eventos/<id>` | não | 200 | 404 |
| POST | `/api/eventos` | admin | 201 | 400, 401, 403 |
| PUT | `/api/eventos/<id>` | admin | 200 | 400, 401, 403, 404 |
| DELETE | `/api/eventos/<id>` | admin | 200 | 401, 403, 404 |
| POST | `/api/eventos/<id>/inscricao` | logado | 201 | 400, 401, 404 |
| DELETE | `/api/eventos/<id>/inscricao` | logado | 200 | 401, 404 |

## Modelagem
`modelagem_BD.png` (conceitual) e `modelagem_der.png` (lógico): Usuario 1—1 Participante, Participante N—N Evento via Inscricao (única por par evento+participante).

## Publicação e fluxo de trabalho
- Deploy passo a passo: [docs/DEPLOY.md](docs/DEPLOY.md)
- Branches, pull requests e releases: [docs/FLUXO_GIT.md](docs/FLUXO_GIT.md)
