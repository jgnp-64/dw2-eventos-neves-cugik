# Documentação da API

- **Base URL:** `http://127.0.0.1:5000` (local) ou o link publicado no README.
- **Formato:** JSON (`Content-Type: application/json` nas requisições com corpo).
- **Autenticação:** sessão por cookie. Faça login em `/login` (formulário) e reutilize o cookie.
  Sem sessão → `401`; sem permissão → `403`.
- **Erros:** sempre `{"erro": "mensagem"}`.

## Objeto Evento
```json
{
  "id": 1, "nome": "Semana de Tecnologia", "data": "2026-12-20",
  "local": "Auditório", "vagas": 80,
  "total_inscritos": 3, "vagas_restantes": 77,
  "imagem": "a1b2c3.png", "inscrito": false
}
```
`vagas` e `vagas_restantes` são `null` quando não há limite. `inscrito` só é `true` quando a rota sabe quem é o usuário (veja `GET /api/eventos`).

## Endpoints

### GET `/api/eventos`
Lista todos os eventos ordenados por data. **Auth:** não obrigatória (com sessão, `inscrito` indica as inscrições do usuário).
**200** → `[Evento, ...]`

### GET `/api/eventos/<id>`
Retorna um evento. **200** → `Evento` · **404** `{"erro":"Evento não encontrado."}`

### POST `/api/eventos`  — admin
Cria um evento (a imagem só pode ser enviada pelo formulário da tela).

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| `nome` | string | sim | 1–120 caracteres |
| `data` | string | sim | `AAAA-MM-DD` |
| `local` | string | não | até 120 |
| `vagas` | inteiro | não | ≥ 0; vazio = ilimitado |

```bash
curl -b cookies.txt -X POST http://127.0.0.1:5000/api/eventos \
  -H "Content-Type: application/json" \
  -d '{"nome":"Hackathon","data":"2026-12-08","local":"Lab 3","vagas":40}'
```
**201** → `Evento` · **400** dados inválidos · **401** sem login · **403** não é admin

### PUT `/api/eventos/<id>`  — admin
Substitui `nome`, `data`, `local` e `vagas` (mesmas regras do POST).
**200** → `Evento` · **400** · **401** · **403** · **404**

### DELETE `/api/eventos/<id>`  — admin
**200** → `{"mensagem":"Evento excluído com sucesso.","id":1}` · **401** · **403** · **404**

### POST `/api/eventos/<id>/inscricao`  — logado
Inscreve o usuário atual. Sem corpo.
**201** → `{"mensagem":"Inscrição realizada com sucesso!","evento":Evento}`
**400** já inscrito ou sem vagas · **401** · **404**

### DELETE `/api/eventos/<id>/inscricao`  — logado
Cancela a inscrição do usuário atual.
**200** → `{"mensagem":"Inscrição cancelada com sucesso.","evento":Evento}` · **401** · **404** (evento ou inscrição inexistente)

## Resumo dos códigos
| Código | Significado |
|---|---|
| 200 | sucesso |
| 201 | criado |
| 400 | dados inválidos / regra de negócio |
| 401 | autenticação necessária |
| 403 | perfil sem permissão |
| 404 | não encontrado |

## API externa consumida
`GET https://brasilapi.com.br/api/feriados/v1/{ano}` — o `static/js/script.js` marca eventos que caem em feriado nacional.
