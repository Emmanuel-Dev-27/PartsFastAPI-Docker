from fastapi import APIRouter

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/")
async def list_products():
    return {"msg": "Listado de productos - endpoint placeholder"}
