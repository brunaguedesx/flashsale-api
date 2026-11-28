from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    sku: str = Field(..., min_length=1, max_length=50)
    nome: str = Field(..., min_length=1, max_length=100)
    descricao: Optional[str] = None
    preco: float = Field(..., gt=0)
    estoque_total: int = Field(..., ge=0)


class ProductResponse(BaseModel):
    id: str
    sku: str
    nome: str
    descricao: Optional[str] = None
    preco: float
    estoque_total: int
    estoque_reservado: int
    estoque_confirmado: int
    estoque_disponivel: int
    status: str
    criado_em: datetime
    atualizado_em: datetime