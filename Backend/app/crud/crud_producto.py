from sqlmodel import Session, select

from app.db.models.catalogo import Producto


def get_all_products(session: Session):
    statement = select(Producto)
    return session.exec(statement).all()
