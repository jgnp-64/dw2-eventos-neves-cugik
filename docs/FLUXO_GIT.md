# Fluxo de trabalho com Git

## Branches
- `main`: sempre estável (é o que vai a deploy). Ninguém faz commit direto nela.
- `feat/<assunto>`, `fix/<assunto>`, `docs/<assunto>`: uma branch por tarefa, criada a partir da `main`.

## Passo a passo (cada integrante, em cada tarefa)
```bash
git checkout main && git pull
git checkout -b feat/filtro-eventos      # nome da tarefa
# ...trabalhe e commite com mensagens claras...
git add -A && git commit -m "feat: filtro de eventos por período"
git push -u origin feat/filtro-eventos
```
Abra o **Pull Request** no GitHub (ou `gh pr create --fill --base main`), peça revisão **do outro integrante**, resolva comentários e faça *Merge*. Quem abre o PR não aprova o próprio.
Mensagens: `feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`.

## Versões (etiquetas de entrega)
Ao fechar cada entrega, na `main` atualizada:
```bash
git tag -a v1.0.0 -m "Entrega 1: CRUD de eventos e login"
git push origin v1.0.0
```
No GitHub: **Releases → Draft a new release →** escolha a tag e descreva o que mudou. Sugestão: `v1.0.0` (CRUD + login), `v1.1.0` (inscrições), `v1.2.0` (API REST + documentação), `v2.0.0` (deploy).

## Divisão para a contribuição ficar equilibrada
Cada pessoa commita **o que realmente fez**, com a própria conta (`git config user.name/email`). Sugestão de divisão das próximas tarefas:
- Integrante A: backend (API, validações, testes das rotas).
- Integrante B: front-end (telas, CSS/JS), documentação e deploy.
Tarefas pequenas e revisadas por PR geram histórico visível dos dois.
