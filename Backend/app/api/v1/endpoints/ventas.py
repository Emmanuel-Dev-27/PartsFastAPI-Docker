from fastapi import APIRouter

router = APIRouter(prefix="/ventas", tags=["ventas"])


@router.get("/")
async def list_sales():
    return {"msg": "Listado de ventas - endpoint placeholder"}
