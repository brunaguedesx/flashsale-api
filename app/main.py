import asyncio

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routes import products
from app.routes import reservations

from app.services.reservation_service import ReservationService


async def expire_reservations_task():
    while True:
        try:
            ReservationService.expire_pending_reservations()
        except Exception as error:
            print(f"Erro ao expirar reservas: {error}")

        await asyncio.sleep(30)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(expire_reservations_task())

    yield

    task.cancel()


app = FastAPI(
    title="FlashSale API",
    description="API para controle de estoque e reservas temporárias.",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(products.router)
app.include_router(reservations.router)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "flashsale-api"
    }