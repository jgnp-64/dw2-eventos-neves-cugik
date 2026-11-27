# Correções: filtros sem recarregamento e imagem nos eventos

## Filtros
- A busca por nome/local e o filtro por período são executados no navegador com JavaScript.
- O botão **Filtrar** agora é `type="button"` e não envia formulário ao servidor.
- A lista é atualizada sem recarregar a página; Enter também aplica a busca.
- **Limpar** restaura todos os eventos.

## Imagens
- O cadastro e a edição aceitam JPG, PNG e WEBP.
- Limite por imagem: 2 MB (limite total da requisição: 3 MB).
- A imagem é mostrada em prévia antes do envio e aparece como miniatura de 76 x 64 px nos cards.
- Ao editar, não escolher uma nova imagem mantém a imagem atual.
- Ao substituir ou excluir um evento, o arquivo anterior é removido quando possível.
- Os arquivos são armazenados em `static/uploads/eventos/`, com nomes aleatórios gerados pelo servidor.

## Banco de dados existente
Ao executar `python app.py`, o projeto chama `db.create_all()` e adiciona a coluna `imagem` à tabela `evento` se ela ainda não existir. Os registros antigos permanecem sem imagem e continuam funcionando.

## Executar
Ative seu ambiente virtual e execute:

```powershell
python app.py
```

Acesse o endereço local informado pelo Flask.

## Verificações realizadas
- Sintaxe dos 11 arquivos Python verificada com `py_compile`.
- JavaScript verificado com `node --check`.
- Não foi possível executar testes integrados Flask/SQLite neste ambiente porque Flask não está instalado aqui. Execute e teste no ambiente virtual do projeto antes de publicar.
