from fastapi import APIRouter, HTTPException, Query

from app.models.product import ProductCreate, ProductResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Produtos"])


@router.post("", response_model=ProductResponse)
def create_product(product_data: ProductCreate):
    try:
        produto = ProductService.create_product(product_data)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro ao cadastrar produto."
        )

    return {
        "id": str(produto["_id"]),
        "sku": produto["sku"],
        "nome": produto["nome"],
        "descricao": produto["descricao"],
        "preco": produto["preco"],
        "estoque_total": produto["estoque_total"],
        "estoque_reservado": produto["estoque_reservado"],
        "estoque_confirmado": produto["estoque_confirmado"],
        "estoque_disponivel": produto["estoque_disponivel"],
        "status": produto["status"],
        "criado_em": produto["criado_em"],
        "atualizado_em": produto["atualizado_em"]
    }


@router.get("")
def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    produtos = ProductService.list_products(page, limit)

    return {
        "page": page,
        "limit": limit,
        "items": [
            {
                "id": str(produto["_id"]),
                "sku": produto["sku"],
                "nome": produto["nome"],
                "descricao": produto["descricao"],
                "preco": produto["preco"],
                "estoque_total": produto["estoque_total"],
                "estoque_reservado": produto["estoque_reservado"],
                "estoque_confirmado": produto["estoque_confirmado"],
                "estoque_disponivel": produto["estoque_disponivel"],
                "status": produto["status"],
                "criado_em": produto["criado_em"],
                "atualizado_em": produto["atualizado_em"]
            }
            for produto in produtos
        ]
    }


@router.get("/available")
def list_available_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    produtos = ProductService.list_available_products(page, limit)

    return {
        "page": page,
        "limit": limit,
        "items": [
            {
                "id": str(produto["_id"]),
                "sku": produto["sku"],
                "nome": produto["nome"],
                "preco": produto["preco"],
                "estoque_disponivel": produto["estoque_disponivel"],
                "status": produto["status"]
            }
            for produto in produtos
        ]
    }


@router.get("/{product_id}")
def get_product(product_id: str):
    produto = ProductService.get_product(product_id)

    if not produto:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )

    return {
        "id": str(produto["_id"]),
        "sku": produto["sku"],
        "nome": produto["nome"],
        "descricao": produto["descricao"],
        "preco": produto["preco"],
        "estoque_total": produto["estoque_total"],
        "estoque_reservado": produto["estoque_reservado"],
        "estoque_confirmado": produto["estoque_confirmado"],
        "estoque_disponivel": produto["estoque_disponivel"],
        "status": produto["status"],
        "criado_em": produto["criado_em"],
        "atualizado_em": produto["atualizado_em"]
    }