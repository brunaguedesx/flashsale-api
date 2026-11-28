from fastapi import APIRouter, HTTPException

from app.models.reservation import ReservationCreate, ReservationResponse
from app.services.reservation_service import ReservationService


router = APIRouter(prefix="/reservations", tags=["Reservas"])

def format_reservation(reserva):
    return {
        "id": str(reserva["_id"]),
        "usuario_id": reserva.get("usuario_id"),
        "product_id": str(reserva["product_id"]),
        "quantidade": reserva["quantidade"],
        "status": reserva["status"],
        "expira_em": reserva["expira_em"],
        "criado_em": reserva["criado_em"],
        "confirmado_em": reserva["confirmado_em"]
    }

@router.post("", response_model=ReservationResponse)
def create_reservation(reservation_data: ReservationCreate):
    try:
        reserva = ReservationService.create_reservation(reservation_data)
    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro ao criar reserva."
        )

    return {
        "id": str(reserva["_id"]),
        "usuario_id": reserva.get("usuario_id"),
        "product_id": str(reserva["product_id"]),
        "quantidade": reserva["quantidade"],
        "status": reserva["status"],
        "expira_em": reserva["expira_em"],
        "criado_em": reserva["criado_em"],
        "confirmado_em": reserva["confirmado_em"]
    }


@router.post("/{reservation_id}/confirm", response_model=ReservationResponse)
def confirm_reservation(reservation_id: str):
    try:
        reserva = ReservationService.confirm_reservation(reservation_id)
    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )
    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao confirmar reserva: {erro}"
        )

    return {
        "id": str(reserva["_id"]),
        "usuario_id": reserva.get("usuario_id"),
        "product_id": str(reserva["product_id"]),
        "quantidade": reserva["quantidade"],
        "status": reserva["status"],
        "expira_em": reserva["expira_em"],
        "criado_em": reserva["criado_em"],
        "confirmado_em": reserva["confirmado_em"]
    }


@router.delete("/{reservation_id}", response_model=ReservationResponse)
def cancel_reservation(reservation_id: str):
    try:
        reserva = ReservationService.cancel_reservation(reservation_id)
    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro ao cancelar reserva."
        )

    return {
        "id": str(reserva["_id"]),
        "usuario_id": reserva.get("usuario_id"),
        "product_id": str(reserva["product_id"]),
        "quantidade": reserva["quantidade"],
        "status": reserva["status"],
        "expira_em": reserva["expira_em"],
        "criado_em": reserva["criado_em"],
        "confirmado_em": reserva["confirmado_em"]
    }

@router.get("/user/{usuario_id}", response_model=list[ReservationResponse])
def list_reservations_by_user(usuario_id: str):
    try:
        reservas = ReservationService.list_reservations_by_user(usuario_id)
    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao listar reservas: {erro}"
        )


    return [format_reservation(reserva) for reserva in reservas]

@router.get("/product/{product_id}/history")
def list_reservation_history_by_product(product_id: str):
    try:
        historico = ReservationService.list_reservation_history_by_product(product_id)
    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )
    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao listar histórico: {erro}"
        )


    return [
        {
            "id": str(evento["_id"]),
            "reservation_id": str(evento["reservation_id"]),
            "product_id": str(evento["product_id"]),
            "quantidade": evento["quantidade"],
            "evento": evento["evento"],
            "criado_em": evento["criado_em"]
        }
        for evento in historico
    ]
