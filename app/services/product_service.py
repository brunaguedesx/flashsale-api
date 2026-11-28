import json

from datetime import datetime, timezone

from bson import ObjectId

from app.database.mongo import products_collection
from app.database.redis import redis_client
from app.models.product import ProductCreate
from app.config import settings


class ProductService:
    @staticmethod
    def create_product(product_data: ProductCreate):
        agora = datetime.now(timezone.utc)

        produto = {
            "sku": product_data.sku,
            "nome": product_data.nome,
            "descricao": product_data.descricao,
            "preco": product_data.preco,
            "estoque_total": product_data.estoque_total,
            "estoque_reservado": 0,
            "estoque_confirmado": 0,
            "estoque_disponivel": product_data.estoque_total,
            "status": "ativo",
            "criado_em": agora,
            "atualizado_em": agora
        }

        resultado = products_collection.insert_one(produto)

        produto["_id"] = resultado.inserted_id

        redis_client.set(
            f"stock:available:{produto['_id']}",
            product_data.estoque_total
        )

        redis_client.delete("products:page:1:limit:10")
        redis_client.delete("products:available:page:1:limit:10")

        return produto

    @staticmethod
    def list_products(page: int, limit: int):
        cache_key = f"products:page:{page}:limit:{limit}"

        cache = redis_client.get(cache_key)

        if cache:
            return json.loads(cache)

        skip = (page - 1) * limit

        produtos = list(
            products_collection
            .find()
            .sort("criado_em", -1)
            .skip(skip)
            .limit(limit)
        )

        redis_client.setex(
            cache_key,
            settings.product_cache_ttl_seconds,
            json.dumps(produtos, default=str)
        )

        return produtos

    @staticmethod
    def list_available_products(page: int, limit: int):
        cache_key = f"products:available:page:{page}:limit:{limit}"

        cache = redis_client.get(cache_key)

        if cache:
            return json.loads(cache)

        skip = (page - 1) * limit

        produtos = list(
            products_collection
            .find({
                "status": "ativo",
                "estoque_disponivel": {"$gt": 0}
            })
            .sort("estoque_disponivel", -1)
            .skip(skip)
            .limit(limit)
        )

        redis_client.setex(
            cache_key,
            settings.product_cache_ttl_seconds,
            json.dumps(produtos, default=str)
        )

        return produtos

    @staticmethod
    def get_product(product_id: str):
        try:
            object_id = ObjectId(product_id)
        except Exception:
            return None

        produto = products_collection.find_one({
            "_id": object_id
        })

        return produto