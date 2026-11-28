from datetime import datetime
from typing import Optional


from pydantic import BaseModel, Field



class ReservationCreate(BaseModel):
    usuario_id: str = Field(..., min_length=1)
    product_id: str = Field(..., min_length=1)
    quantidade: int = Field(..., gt=0)



class ReservationResponse(BaseModel):
    id: str
    usuario_id: Optional[str] = None
    product_id: str
    quantidade: int
    status: str
    expira_em: datetime
    criado_em: datetime
    confirmado_em: Optional[datetime] = None