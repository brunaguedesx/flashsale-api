# FlashSale API

API para controle de estoque e reservas temporárias em campanhas promocionais.

A aplicação utiliza FastAPI, MongoDB e Redis. O MongoDB é responsável pela persistência dos dados e o Redis é utilizado como cache para consultas frequentes.

## Tecnologias

- Python
- FastAPI
- MongoDB
- Redis
- Docker
- Docker Compose

## Como executar

Na raiz do projeto, execute:

```bash
docker compose up --build
```

Para parar os containers:

```bash
docker compose down
```

A documentação interativa da API estará disponível em:

http://localhost:8000/docs

## Variáveis de ambiente

As variáveis de ambiente já estão configuradas no arquivo `docker-compose.yml`.

O arquivo `.env.example` é apenas um exemplo das variáveis utilizadas pela aplicação e não é obrigatório para executar o projeto com Docker Compose.

## Collections do MongoDB

### products

A collection `products` armazena os produtos disponíveis para reserva.

```json
{
  "_id": "ObjectId",
  "sku": "FLASH-001",
  "nome": "Produto Teste",
  "descricao": "Produto utilizado para validação",
  "preco": 100.0,
  "estoque_total": 10,
  "estoque_disponivel": 10,
  "estoque_reservado": 0,
  "estoque_confirmado": 0,
  "status": "ativo",
  "criado_em": "2026-11-28T12:00:00Z",
  "atualizado_em": "2026-11-28T12:00:00Z"
}
```

### reservations

A collection `reservations` armazena as reservas realizadas pelos usuários.

```json
{
  "_id": "ObjectId",
  "usuario_id": "usuario-123",
  "product_id": "ObjectId",
  "quantidade": 1,
  "status": "pendente",
  "expira_em": "2026-11-28T12:05:00Z",
  "criado_em": "2026-11-28T12:00:00Z",
  "confirmado_em": null
}
```

Os possíveis valores do campo `status` são:

```text
pendente
confirmada
cancelada
expirada
```

### reservation_events

A collection `reservation_events` armazena o histórico de eventos relacionados às reservas.

```json
{
  "_id": "ObjectId",
  "reservation_id": "ObjectId",
  "product_id": "ObjectId",
  "quantidade": 1,
  "evento": "reserva_criada",
  "criado_em": "2026-11-28T12:00:00Z"
}
```

Os principais eventos registrados são:

```text
reserva_criada
reserva_confirmada
reserva_cancelada
reserva_expirada
```

## Justificativa da modelagem

Produtos, reservas e eventos foram separados em collections diferentes porque possuem responsabilidades e ciclos de vida distintos.

Os produtos são dados relativamente estáveis. Eles armazenam informações como nome, descrição, preço e estoque.

As reservas são dados transacionais e temporários. Cada reserva possui usuário, produto, quantidade, status e horário de expiração.

Os eventos de reserva foram separados em uma collection própria porque podem crescer de forma ilimitada. Dessa forma, o histórico de reservas não sobrecarrega o documento principal da reserva.

## Embedding ou referências

O projeto utiliza referências entre reservas e produtos.

O campo `product_id` dentro de uma reserva armazena o `_id` do produto correspondente.

Essa decisão evita duplicação de dados e permite que informações do produto, como nome, preço e estoque, sejam atualizadas em apenas um local.

## Índices utilizados

Os índices foram criados para suportar as consultas mais frequentes da aplicação.

| Collection | Índice | Finalidade |
|---|---|---|
| `reservations` | `usuario_id` | Consultar reservas de um usuário |
| `reservations` | `product_id` | Consultar reservas de um produto |
| `reservations` | `status` | Filtrar reservas por status |
| `reservation_events` | `product_id` | Consultar histórico de reservas de um produto |

Esses índices evitam que o MongoDB precise examinar todos os documentos da collection conforme o volume de dados aumentar.

## Uso do Redis

O Redis é utilizado como cache das listagens de produtos.

Ele reduz a quantidade de consultas repetidas ao MongoDB, especialmente durante campanhas promocionais, quando muitos usuários podem consultar os mesmos produtos ao mesmo tempo.

### Chaves utilizadas

As seguintes chaves são utilizadas no Redis:

```text
products:page:1:limit:10
products:available:page:1:limit:10
```

### TTL

O TTL configurado para o cache é de 60 segundos.

Isso significa que os dados em cache expiram automaticamente após 60 segundos.

### Invalidação de cache

O cache é invalidado quando ocorrem mudanças que podem afetar as listagens de produtos.

As principais situações são:

- Criação de um produto.
- Criação de uma reserva.
- Confirmação de uma reserva.
- Cancelamento de uma reserva.
- Expiração de uma reserva.

A invalidação evita que o usuário visualize informações desatualizadas sobre o estoque disponível.

## Regras de negócio

### Reserva temporária

Toda reserva possui um horário de expiração.

Se a reserva não for confirmada dentro do prazo definido, ela perde a validade e passa para o status `expirada`.

### Controle de estoque

O sistema não permite que o número de itens confirmados ultrapasse o estoque existente.

Quando uma reserva é criada, o estoque disponível é reduzido temporariamente.

Se a reserva for confirmada, o estoque permanece reduzido.

Se a reserva for cancelada ou expirada, o estoque é devolvido.

## Endpoints principais

### Produtos

```text
POST /products
GET /products
GET /products/available
```

### Reservas

```text
POST /reservations
POST /reservations/{reservation_id}/confirm
DELETE /reservations/{reservation_id}
GET /reservations/user/{usuario_id}
GET /reservations/product/{product_id}/history
```

## Exemplos de requisições

### Criar produto

```http
POST /products
```

Corpo da requisição:

```json
{
  "sku": "FLASH-001",
  "nome": "Produto Teste",
  "descricao": "Produto utilizado para validação",
  "preco": 100.0,
  "estoque_total": 10
}
```

### Criar reserva

```http
POST /reservations
```

Corpo da requisição:

```json
{
  "usuario_id": "usuario-123",
  "product_id": "COLE_AQUI_O_ID_DO_PRODUTO",
  "quantidade": 1
}
```

### Confirmar reserva

```http
POST /reservations/{reservation_id}/confirm
```

### Cancelar reserva

```http
DELETE /reservations/{reservation_id}
```

### Consultar reservas do usuário

```http
GET /reservations/user/usuario-123
```

### Consultar histórico de reservas do produto

```http
GET /reservations/product/{product_id}/history
```

## Fluxo de validação

Para validar a aplicação, siga este fluxo:

1. Criar um produto.
2. Consultar os produtos disponíveis.
3. Criar uma reserva.
4. Confirmar a reserva.
5. Consultar as reservas do usuário.
6. Consultar o histórico de reservas do produto.
7. Criar outra reserva.
8. Cancelar a reserva.
9. Criar outra reserva.
10. Aguardar a expiração.