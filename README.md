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

## Requisitos

Para executar o projeto, é necessário ter instalados:

- Git
- Docker Desktop

Não é necessário instalar Python, MongoDB, Redis ou bibliotecas separadamente, pois a aplicação, o banco de dados e o cache são executados através do Docker Compose.

## Como executar

Para executar o projeto em outro computador, abra o terminal do computador. Pode ser o Prompt de Comando, o PowerShell ou o terminal integrado do VS Code.

Primeiro, clone o repositório com o comando:

```bash
git clone https://github.com/brunaguedesx/flashsale-api.git
```

Esse comando baixa uma cópia do projeto para o computador.

Após o clone, será criada uma pasta chamada `flashsale-api`. Para entrar nessa pasta, execute:

```bash
cd flashsale-api
```

O comando `cd` significa “change directory” e serve para entrar em uma pasta no terminal.

Depois de entrar na pasta do projeto, execute o Docker Compose:

```bash
docker compose up --build
```

Esse comando cria e inicia os containers da aplicação, do MongoDB e do Redis.

A API estará disponível em:

```text
http://localhost:8000/docs
```

Nessa página, é possível testar os endpoints da API através do Swagger.

## Como parar a aplicação

Para interromper a execução no terminal, pressione:

```text
Ctrl + C
```

Para parar e remover os containers criados pelo Docker Compose, execute:

```bash
docker compose down
```

## Como executar novamente

Para executar o projeto novamente, entre na pasta do projeto e rode:

```bash
cd flashsale-api
docker compose up --build
```

## Observação

Não é necessário instalar MongoDB ou Redis separadamente, pois ambos são executados automaticamente pelo Docker Compose.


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

## Script Lua para reservas simultâneas

O projeto possui o script `app/scripts/reserve_stock.lua`, utilizado para realizar operações de reserva de estoque de forma atômica no Redis.

O objetivo do script é evitar problemas de concorrência quando vários usuários tentam reservar o mesmo produto ao mesmo tempo.

Sem esse controle, duas reservas poderiam ser aceitas simultaneamente mesmo quando o estoque disponível fosse insuficiente.

Com o script Lua, as verificações e atualizações de estoque são executadas como uma única operação. Dessa forma, apenas uma reserva consegue utilizar a última unidade disponível.

Isso ajuda a garantir que o sistema não permita que o número de itens reservados ultrapasse o estoque existente.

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