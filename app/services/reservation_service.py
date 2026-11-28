from datetime import datetime, timedelta, timezone

from bson import ObjectId

from app.database.mongo import (
    products_collection,
    reservations_collection,
    reservation_events_collection
)
from app.database.redis import redis_client, invalidate_product_cache
from app.models.reservation import ReservationCreate
from app.config import settings


class ReservationService:

    @staticmethod
    def create_reservation(reservation_data: ReservationCreate):
        try:
            product_id = ObjectId(reservation_data.product_id)
        except Exception:
            raise ValueError("ID de produto inválido.")

        agora = datetime.now(timezone.utc)
        expira_em = agora + timedelta(
            seconds=settings.reservation_ttl_seconds
        )

        resultado = products_collection.update_one(
            {
                "_id": product_id,
                "status": "ativo",
                "estoque_disponivel": {
                    "$gte": reservation_data.quantidade
                }
            },
            {
                "$inc": {
                    "estoque_disponivel": -reservation_data.quantidade,
                    "estoque_reservado": reservation_data.quantidade
                },
                "$set": {
                    "atualizado_em": agora
                }
            }
        )

        if resultado.modified_count == 0:
            raise ValueError(
                "Produto não encontrado, indisponível ou estoque insuficiente."
            )

        reserva = {
            "usuario_id": reservation_data.usuario_id,
            "product_id": product_id,
            "quantidade": reservation_data.quantidade,
            "status": "pendente",
            "expira_em": expira_em,
            "criado_em": agora,
            "confirmado_em": None
        }

        try:
            resultado_reserva = reservations_collection.insert_one(reserva)
        except Exception:
            products_collection.update_one(
                {"_id": product_id},
                {
                    "$inc": {
                        "estoque_disponivel": reservation_data.quantidade,
                        "estoque_reservado": -reservation_data.quantidade
                    }
                }
            )
            raise

        reserva["_id"] = resultado_reserva.inserted_id

        redis_client.setex(
            f"reservation:{reserva['_id']}",
            settings.reservation_ttl_seconds,
            str(product_id)
        )

        invalidate_product_cache()

        reservation_events_collection.insert_one({
            "reservation_id": reserva["_id"],
            "product_id": product_id,
            "quantidade": reservation_data.quantidade,
            "evento": "reserva_criada",
            "criado_em": agora
        })

        return reserva

    @staticmethod
    def list_reservations_by_user(usuario_id: str):
        return list(
            reservations_collection.find({
                "usuario_id": usuario_id
            }).sort("criado_em", -1)
        )

    @staticmethod
    def list_reservation_history_by_product(product_id: str):
        try:
            product_object_id = ObjectId(product_id)
        except Exception:
            raise ValueError("ID de produto inválido.")


        return list(
            reservation_events_collection.find({
                "product_id": product_object_id
            }).sort("criado_em", -1)
        )


    @staticmethod
    def confirm_reservation(reservation_id: str):
        try:
            reservation_object_id = ObjectId(reservation_id)
        except Exception:
            raise ValueError("ID de reserva inválido.")

        reserva = reservations_collection.find_one({
            "_id": reservation_object_id
        })

        if not reserva:
            raise ValueError("Reserva não encontrada.")

        agora = datetime.now(timezone.utc)

        resultado_reserva = reservations_collection.update_one(
            {
                "_id": reservation_object_id,
                "status": "pendente",
                "expira_em": {"$gt": agora}
            },
            {
                "$set": {
                    "status": "confirmada",
                    "confirmado_em": agora
                }
            }
        )

        if resultado_reserva.modified_count == 0:
            raise ValueError(
                "Reserva expirada, cancelada ou já confirmada."
            )

        products_collection.update_one(
            {"_id": reserva["product_id"]},
            {
                "$inc": {
                    "estoque_reservado": -reserva["quantidade"],
                    "estoque_confirmado": reserva["quantidade"]
                },
                "$set": {
                    "atualizado_em": agora
                }
            }
        )

        redis_client.delete(
            f"reservation:{reservation_object_id}"
        )

        reservation_events_collection.insert_one({
            "reservation_id": reservation_object_id,
            "product_id": reserva["product_id"],
            "quantidade": reserva["quantidade"],
            "evento": "reserva_confirmada",
            "criado_em": agora
        })

        invalidate_product_cache()
        
        return reservations_collection.find_one({
            "_id": reservation_object_id
        })

    @staticmethod
    def expire_reservation(reserva, agora):
        resultado_reserva = reservations_collection.update_one(
            {
                "_id": reserva["_id"],
                "status": "pendente"
            },
            {
                "$set": {
                    "status": "expirada"
                }
            }
        )

        if resultado_reserva.modified_count == 0:
            return

        products_collection.update_one(
            {"_id": reserva["product_id"]},
            {
                "$inc": {
                    "estoque_disponivel": reserva["quantidade"],
                    "estoque_reservado": -reserva["quantidade"]
                },
                "$set": {
                    "atualizado_em": agora
                }
            }
        )

        redis_client.delete(
            f"reservation:{reserva['_id']}"
        )

        reservation_events_collection.insert_one({
            "reservation_id": reserva["_id"],
            "product_id": reserva["product_id"],
            "quantidade": reserva["quantidade"],
            "evento": "reserva_expirada",
            "criado_em": agora
        })

        invalidate_product_cache()
        
    @staticmethod
    def cancel_reservation(reservation_id: str):
        try:
            reservation_object_id = ObjectId(reservation_id)
        except Exception:
            raise ValueError("ID de reserva inválido.")

        reserva = reservations_collection.find_one({
            "_id": reservation_object_id
        })

        if not reserva:
            raise ValueError("Reserva não encontrada.")

        agora = datetime.now(timezone.utc)

        resultado_reserva = reservations_collection.update_one(
            {
                "_id": reservation_object_id,
                "status": "pendente"
            },
            {
                "$set": {
                    "status": "cancelada"
                }
            }
        )

        if resultado_reserva.modified_count == 0:
            raise ValueError("Reserva não pode mais ser cancelada.")

        products_collection.update_one(
            {"_id": reserva["product_id"]},
            {
                "$inc": {
                    "estoque_disponivel": reserva["quantidade"],
                    "estoque_reservado": -reserva["quantidade"]
                },
                "$set": {
                    "atualizado_em": agora
                }
            }
        )

        redis_client.delete(
            f"reservation:{reservation_object_id}"
        )

        reservation_events_collection.insert_one({
            "reservation_id": reservation_object_id,
            "product_id": reserva["product_id"],
            "quantidade": reserva["quantidade"],
            "evento": "reserva_cancelada",
            "criado_em": agora
        })

        invalidate_product_cache()
        
        return reservations_collection.find_one({
            "_id": reservation_object_id
        })

    @staticmethod
    def expire_pending_reservations():
        agora = datetime.now(timezone.utc)

        reservas = list(
            reservations_collection.find({
                "status": "pendente",
                "expira_em": {"$lte": agora}
            })
        )

        for reserva in reservas:
            ReservationService.expire_reservation(reserva, agora)

        return len(reservas)