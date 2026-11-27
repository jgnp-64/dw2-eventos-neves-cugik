# Implementação — Eventos Acadêmicos

## O que foi alterado
1. Dashboard com quatro indicadores calculados a partir dos eventos cadastrados.
2. Busca por nome e local e filtro entre próximos e encerrados.
3. Ordenação por data, com eventos mais próximos primeiro.
4. Estados visuais nos cards: próximo, hoje, encerrado e sem vagas.
5. Validação no servidor para criação e edição de eventos.
6. Validação no servidor do cadastro de usuários, incluindo confirmação de senha.
7. Encerramento de sessão por formulário POST.
8. Mensagens de feedback categorizadas.
9. Configuração da chave secreta por variável de ambiente e atributos de cookie HttpOnly/SameSite.

## Compatibilidade preservada
- Mantidos Flask, SQLAlchemy e SQLite.
- Mantidos os nomes das rotas e os campos dos formulários existentes.
- Não foi necessária alteração no esquema do banco de dados.
- O CSS original foi estendido, não substituído por outra identidade visual.

## Limites desta entrega
- Esta etapa cobre a primeira fase de evolução (dashboard e experiência).
- Inscrição de alunos, lista de participantes e permissões administrativas granulares ainda não foram implementadas.
- O sistema original permite que qualquer usuário autenticado crie, edite e exclua eventos; a política de papéis/permissões precisa ser definida antes de restringir essas ações.
- A execução de testes integrados não foi possível neste ambiente porque Flask/Flask-SQLAlchemy não estão instalados. Os arquivos Python foram verificados por compilação sintática; instale `requirements.txt` e valide o fluxo localmente antes de publicar.
- Para produção, defina uma `SECRET_KEY` forte via variável de ambiente, desative `debug` e use HTTPS. Consulte a documentação oficial do Flask sobre sessões e cookies: https://flask.palletsprojects.com/en/stable/config/
