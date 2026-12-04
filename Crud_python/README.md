# A Cidadela de Westeros - API de personagens

API em **FastAPI + Pydantic + SQLModel + SQLite** para cadastrar, consultar, atualizar e
remover personagens de Westeros. Atividade *CRUD Python - A Cidadela de Westeros* (Plataforma GC).

## Como instalar e rodar

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Swagger: http://127.0.0.1:8000/docs  
Os dados ficam salvos no arquivo `cidadela.db` e não se perdem ao reiniciar a API.

## Modelo do personagem

| Campo | Tipo | Regra |
|---|---|---|
| id | inteiro | gerado automaticamente |
| nome | texto | obrigatório |
| casa | texto | obrigatório (ex.: Stark, Lannister, Targaryen) |
| titulo | texto | opcional (ex.: "Rei do Norte") |
| idade | inteiro | opcional, não pode ser negativa |
| vivo | booleano | padrão `true` |

Nome ou casa ausentes e idade negativa retornam `422`.

Exemplo de JSON:

```json
{
  "nome": "Arya Stark",
  "casa": "Stark",
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```

## Endpoints

| Método | Rota | O que faz | Status |
|---|---|---|---|
| POST | /personagens | cadastra um personagem | 201 |
| GET | /personagens | lista todos (filtro `?casa=Stark`, paginação `?offset=0&limit=10`) | 200 |
| GET | /personagens/{id} | busca um personagem | 200 / 404 |
| PUT | /personagens/{id} | atualiza um personagem | 200 / 404 |
| DELETE | /personagens/{id} | remove um personagem | 204 / 404 |
| POST | /casas | cadastra uma casa (nome, lema, região) | 201 |
| GET | /casas | lista as casas | 200 |
| GET | /casas/{id} | busca uma casa | 200 / 404 |
| GET | /casas/{id}/personagens | personagens de uma casa | 200 / 404 |

Ao cadastrar um personagem, ele é ligado automaticamente à `Casa` de mesmo nome (campo `casa_id`).

## Testes

```bash
pytest -v
```

## Prints do /docs

(adicione aqui os prints do Swagger com as rotas funcionando)
