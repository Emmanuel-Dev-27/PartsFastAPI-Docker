from typing import List, Optional
from sqlmodel import Session, select
from fastapi import HTTPException
from app.db.models.cliente import Cliente, ClienteCreate, ClienteUpdate


def create_cliente(session: Session, cliente_in: ClienteCreate) -> Cliente:
    statement = select(Cliente).where(Cliente.email == cliente_in.email)
    found = session.exec(statement).first()
    if found:
        raise HTTPException(status_code=400, detail="Ya existe un cliente con ese email")
    
    cliente = Cliente(**cliente_in.model_dump())
    session.add(cliente)
    session.commit()
    session.refresh(cliente)
    return cliente


def get_cliente(session: Session, id_cliente: int) -> Cliente:
    cliente = session.get(Cliente, id_cliente)
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return cliente


def get_clientes(session: Session, skip: int = 0, limit: int = 100, q: Optional[str] = None) -> List[Cliente]:
    statement = select(Cliente)
    if q:
        search = f"%{q}%"
        statement = statement.where(
            (Cliente.nombre.ilike(search)) | 
            (Cliente.email.ilike(search)) |
            (Cliente.identificacion.ilike(search))
        )
    statement = statement.offset(skip).limit(limit)
    return list(session.exec(statement).all())


def update_cliente(session: Session, id_cliente: int, cliente_in: ClienteUpdate) -> Cliente:
    cliente = get_cliente(session, id_cliente)
    update_data = cliente_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(cliente, key, value)
    session.add(cliente)
    session.commit()
    session.refresh(cliente)
    return cliente


def add_fidelidad_puntos(session: Session, id_cliente: int, puntos: int) -> Cliente:
    cliente = get_cliente(session, id_cliente)
    cliente.puntos_fidelidad += puntos
    session.add(cliente)
    session.commit()
    session.refresh(cliente)
    return cliente
