# carrinho-mongodb

API REST de carrinho de compras construída com FastAPI e MongoDB, com CRUD de produtos e carrinho para gestão de compra.

## Stack

- **FastAPI** + **Pydantic v2** (validação e serialização)
- **PyMongo** (acesso direto ao MongoDB, sem ODM)
- **MongoDB 8** via **Docker Compose**
- **Uvicorn** (servidor ASGI)
- **uv** (gerenciamento de dependências) · **Python 3.14**

## Arquitetura

```mermaid
flowchart LR
    C[Cliente] --> R[Rotas FastAPI]
    R --> S[Services]
    S --> DB[(MongoDB)]
    R -. valida .-> M[Models Pydantic]
```

```
app/
├── config/     # conexão com o MongoDB (lifespan, ping)
├── models/     # schemas Pydantic
├── routes/     # endpoints HTTP
├── services/   # regras de negócio e acesso ao banco
└── main.py     # criação da app FastAPI
```

## Como rodar

1. Configure as variáveis de ambiente a partir de `.env.example`:

```bash
cp .env.example .env
```

2. Suba o MongoDB:

```bash
docker compose up -d
```

3. Instale as dependências e inicie a API:

```bash
uv sync
uv run uvicorn app.main:app --reload
```

- Documentação interativa: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Endpoints

### Produtos

| Método | Rota                  | Status           |
| ------ | --------------------- | ---------------- |
| POST   | `/products/`          | 201              |
| GET    | `/products/`          | 200              |
| GET    | `/products/{id}`      | 200 · 400 · 404  |
| PATCH  | `/products/{id}`      | 200 · 400 · 404  |
| DELETE | `/products/{id}`      | 204 · 404        |

### Carrinho

| Método | Rota                                    | Status           |
| ------ | --------------------------------------- | ---------------- |
| POST   | `/carts/`                               | 201 · 409        |
| GET    | `/carts/{user_id}`                      | 200 · 404        |
| POST   | `/carts/{user_id}/items`                | 200 · 400 · 404  |
| PATCH  | `/carts/{user_id}/items/{product_id}`   | 200 · 404        |
| DELETE | `/carts/{user_id}/items/{product_id}`   | 200 · 404        |

## Modelo de dados

**`products`**

- `_id` (ObjectId), `name`, `description`, `price` (float), `category`, `specifications` (dict)

**`carts`**

- `_id` (ObjectId), `user_id`, `status` (`active`)
- `items[]`: `product_id`, `name`, `price_cent` (int), `quantity`
- `created_at`, `updated_at`