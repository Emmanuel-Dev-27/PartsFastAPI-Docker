import logging
from sqlmodel import Session, select

from app.db.session import engine
from app.db.models.auth import User, UserRole
from app.auth.security import get_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db() -> None:
    with Session(engine) as session:
        user = session.exec(
            select(User).where(User.username == "admin")
        ).first()
        
        if not user:
            logger.info("Creating default superuser user")
            user_in = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin"),
                role=UserRole.ADMIN,
                disabled=False,
                full_name="Super Admin"
            )
            session.add(user_in)
            session.commit()
            session.refresh(user_in)
            logger.info("Superuser created successfully")
        else:
            logger.info("Superuser already exists")

def main() -> None:
    logger.info("Creating initial data")
    init_db()
    logger.info("Initial data created")

if __name__ == "__main__":
    main()
